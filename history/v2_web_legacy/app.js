
/**
 * 사용자 피드백 안내용 토스트 알림 헬퍼
 */
function showToast(msg) {
  let toast = document.getElementById('walklist-toast');
  if (!toast) {
    toast = document.createElement('div');
    toast.id = 'walklist-toast';
    toast.style.cssText = 'position:fixed;bottom:24px;left:50%;transform:translateX(-50%) translateY(20px);background:rgba(17,24,39,0.92);color:#FFFFFF;padding:9px 18px;border-radius:999px;font-size:0.82rem;font-weight:600;z-index:9999;opacity:0;transition:all 0.25s cubic-bezier(0.22,1,0.36,1);pointer-events:none;box-shadow:0 8px 24px rgba(0,0,0,0.2);';
    document.body.appendChild(toast);
  }
  toast.textContent = msg;
  toast.style.opacity = '1';
  toast.style.transform = 'translateX(-50%) translateY(0)';
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(-50%) translateY(20px)';
  }, 2200);
}

/**
 * WalkList v2.0 - Client Application Engine
 * Vanilla JS + MapLibre GL JS + OSRM Foot Routing + HTML5 Geolocation
 */

// ==============================================================================
// 1. Phase 2 4대 보행 지표 클라이언트 엔진 (파이썬 ETL과 100% 동일 수식)
// ==============================================================================
class ClientWalkabilityEngine {
  static calcEnv(width_m, car_control, slope_pct) {
    const sWidth = Math.min(1.0, Math.max(0.0, width_m / 3.5));
    const sCar = Math.min(1.0, Math.max(0.0, car_control));
    const sSlope = Math.max(0.0, Math.min(1.0, 1.0 - Math.max(0.0, slope_pct - 3.0) / 12.0));
    const subEnv = 0.35 * sWidth + 0.35 * sCar + 0.30 * sSlope;
    return {
      subEnv: Number(subEnv.toFixed(4)),
      sWidth: Number(sWidth.toFixed(4)),
      sCar: Number(sCar.toFixed(4)),
      sSlope: Number(sSlope.toFixed(4)),
    };
  }

  static calcPop(density_dist_m) {
    const d = Number(density_dist_m);
    let subPop = 1.0;
    let sigma = 0.0;
    let status = '한적 여유';
    let statusTag = 'quiet';

    // 사다리꼴 플래토(Plateau) 비대칭 가우시안 모델
    if (d >= 6.0 && d <= 12.0) {
      subPop = 1.0;
      sigma = 0.0;
    } else if (d < 6.0) {
      sigma = 1.8;
      subPop = Math.exp(-Math.pow(d - 6.0, 2) / (2.0 * Math.pow(sigma, 2)));
    } else { // d > 12.0
      sigma = 6.0;
      const rawDecay = Math.exp(-Math.pow(d - 12.0, 2) / (2.0 * Math.pow(sigma, 2)));
      subPop = Math.max(0.60, rawDecay);
    }

    // 사용자 체감형 4대 산책 바이브 레이블 (4글자 말맛 세트)
    if (d < 5.0) {
      status = `북적북적 (${d.toFixed(1)}m)`;
      statusTag = 'crowded';
    } else if (d < 6.5) {
      status = `도란도란 (${d.toFixed(1)}m)`;
      statusTag = 'vibrant';
    } else if (d < 8.5) {
      status = `오순도순 (${d.toFixed(1)}m)`;
      statusTag = 'optimal';
    } else {
      status = `설렁설렁 (${d.toFixed(1)}m)`;
      statusTag = 'quiet';
    }

    return {
      subPop: Number(subPop.toFixed(4)),
      d: Number(d.toFixed(1)),
      sigma,
      status,
      statusTag,
    };
  }

  static calcEve(event_freq, local_spot) {
    const sEvent = Math.min(1.0, Math.max(0.0, Number(event_freq)));
    const sSpot = Math.min(1.0, Math.max(0.0, Number(local_spot)));
    const subEve = 0.50 * sEvent + 0.50 * sSpot;
    return {
      subEve: Number(subEve.toFixed(4)),
      sEvent: Number(sEvent.toFixed(4)),
      sSpot: Number(sSpot.toFixed(4)),
    };
  }

  static calcTra(transit_walk_min, transit_diversity) {
    const walkMin = Number(transit_walk_min);
    const sWalk = Math.max(0.0, Math.min(1.0, 1.0 - Math.max(0.0, walkMin - 3.0) / 12.0));
    const sDiv = Math.min(1.0, Math.max(0.0, Number(transit_diversity)));
    const subTra = 0.60 * sWalk + 0.40 * sDiv;
    return {
      subTra: Number(subTra.toFixed(4)),
      sWalk: Number(sWalk.toFixed(4)),
      sDiv: Number(sDiv.toFixed(4)),
      walkMin: Number(walkMin.toFixed(1)),
    };
  }

  static evaluate(props, weights = null) {
    const w = Object.assign({}, weights || { env: 0.331, pop: 0.306, eve: 0.128, tra: 0.235 });

    // 보행안전 하한선(Safety Floor): 어떤 모드라도 도보환경 W_env >= 0.10(10%) 강제 보장
    if (w.env < 0.10) {
      const deficit = 0.10 - w.env;
      w.env = 0.10;
      const otherKeys = ['pop', 'eve', 'tra'].filter(k => k in w);
      const otherSum = otherKeys.reduce((acc, k) => acc + (w[k] || 0), 0);
      if (otherSum > 0) {
        otherKeys.forEach(k => {
          w[k] = Math.max(0.05, w[k] - deficit * (w[k] / otherSum));
        });
      }
    }
    const totW = (w.env || 0) + (w.pop || 0) + (w.eve || 0) + (w.tra || 0);
    if (totW > 0) {
      w.env /= totW;
      w.pop /= totW;
      w.eve /= totW;
      w.tra /= totW;
    }

    const env = this.calcEnv(props.width_m || 3.5, props.car_control || 0.85, props.slope_pct || 1.0);
    const pop = this.calcPop(props.density_dist_m || 5.0);
    const eve = this.calcEve(props.event_freq || 0.8, props.local_spot || 0.85);
    const tra = this.calcTra(props.transit_walk_min || 4.0, props.transit_diversity || 0.85);

    // 100점 종합 점수 (가중합 산출)
    const weightedSum = (w.env * env.subEnv + w.pop * pop.subPop + w.eve * eve.subEve + w.tra * tra.subTra);

    // [다이내믹 레인지 스트레칭 - 평균 70점 짠맛 변별력 모델]
    // 원시 가중합(실측 0.82~0.985)을 40.0점~95.0점 스펙트럼(평균 70.0점)으로 다이내믹 확장
    const normRatio = Math.max(0.0, Math.min(1.0, (weightedSum - 0.82) / (0.985 - 0.82)));
    const totalScoreRaw = 40.0 + 55.0 * Math.pow(normRatio, 1.7);
    const score100 = Math.round(totalScoreRaw);

    let grade = 'B';
    let gradeLabel = '양호한 동네 산책길';
    if (score100 >= 90) {
      grade = 'S';
      gradeLabel = '최상급 웰빙 산책로';
    } else if (score100 >= 80) {
      grade = 'A';
      gradeLabel = '우수 감성 산책거리';
    } else if (score100 >= 70) {
      grade = 'B';
      gradeLabel = '양호한 동네 산책길';
    } else if (score100 >= 60) {
      grade = 'C';
      gradeLabel = '산책 환경 보완 필요';
    } else {
      grade = 'D';
      gradeLabel = '산책 비권장/과밀 구간';
    }

    return {
      score100,
      scorePrecise: Number(totalScoreRaw.toFixed(1)),
      grade,
      gradeLabel,
      weights: w,
      env,
      pop,
      eve,
      tra,
    };
  }
}

// ==============================================================================
// 1-1. 통계 K-Means 3대 취향 프리셋 설정 (NVIDIA Nemotron 100만 건 Group AHP 확정본)
// ==============================================================================
const PRESET_CONFIGS = {
  balanced: {
    id: 'balanced',
    label: '전체 추천',
    icon: 'compass',
    weights: { env: 0.331, pop: 0.306, eve: 0.128, tra: 0.235 },
    desc: '국민 표준 밸런스 · 도보환경 33% · 쾌적밀도 31% · 대중교통 24% · 로컬콘텐츠 13%'
  },
  healing: {
    id: 'healing',
    label: '조용히 힐링하기',
    icon: 'trees',
    weights: { env: 0.250, pop: 0.525, eve: 0.065, tra: 0.160 },
    desc: '조용히 힐링하기 · 쾌적밀도 53% · 도보환경 25% · 대중교통 16% · 로컬콘텐츠 6%'
  },
  living: {
    id: 'living',
    label: '편하게 마실가기',
    icon: 'footprints',
    weights: { env: 0.567, pop: 0.263, eve: 0.046, tra: 0.124 },
    desc: '편하게 마실가기 · 도보환경 57% · 쾌적밀도 26% · 대중교통 12% · 로컬콘텐츠 5%'
  },
  culture: {
    id: 'culture',
    label: '문화생활도 중요해',
    icon: 'coffee',
    weights: { env: 0.197, pop: 0.128, eve: 0.263, tra: 0.412 },
    desc: '문화생활도 중요해 · 대중교통 41% · 로컬콘텐츠 26% · 도보환경 20% · 쾌적밀도 13%'
  }
};
// 하위 호환성 키 별칭 (레거시 코드/버튼 호환)
PRESET_CONFIGS.cafe = PRESET_CONFIGS.living;
PRESET_CONFIGS.shopping = PRESET_CONFIGS.culture;

// ==============================================================================
// 2. 전역 상태 정의
// ==============================================================================
const STATE = {
  map: null,
  mapLoaded: false,
  mapTimeoutTimer: null,
  regionsIndex: null,
  currentRegion: 'seoul',
  cachedRegions: {},
  currentGeojson: null,
  activePreset: 'balanced', // 3대 취향 프리셋 키
  activeFilter: 'all',
  searchQuery: '',
  sortOption: 'score_desc',
  selectedId: null,
  markers: [],
  themeMarkers: [],
  pendingResearchRegion: null
};

/**
 * Google Analytics 4 (GA4) 통합 이벤트 트래커
 * - 실시간 콘솔 디버그 로깅 지원 (F12 콘솔에서 즉시 동작 확인 가능)
 * - gtag 미설정 시에도 에러 없이 콘솔에 정상 시뮬레이션
 */
function trackWalklistEvent(eventName, params = {}) {
  // 1. 콘솔 시각화 (초보자 학습 및 포트폴리오 시연용)
  const timestamp = new Date().toLocaleTimeString();
  console.log(
    `%c📊 [GA4 Event] ${eventName} %c(${timestamp})`,
    'color: #059669; font-weight: 800; font-size: 11px; background: #ecfdf5; padding: 2px 6px; border-radius: 4px;',
    'color: #64748b; font-size: 10px;',
    params
  );

  // 2. 실제 GA4 전송
  if (typeof window.gtag === 'function') {
    try {
      window.gtag('event', eventName, params);
    } catch (err) {
      console.warn('GA4 gtag 전송 중 경고:', err);
    }
  }
}

// ==============================================================================
// 3. 앱 초기화 및 MapLibre GL JS 설정 (비동기 분리 & WebGL 폴백)
// ==============================================================================
document.addEventListener('DOMContentLoaded', async () => {
  initUIEvents();

  // 1. 지도 로드와 무관하게 데이터 카드 리스트를 즉각 렌더링 (블로킹 제거)
  await loadInitialData();

  // 2. MapLibre GL 지도 비동기 초기화 (스켈레톤 및 Fallback 안전망)
  initMap();

  // 3. 접속 시 GPS 자동 감지 시도
  attemptGPSAutoFocus();
});

/**
 * 초기 진입 시 지역 메타데이터 및 서울 GeoJSON 즉시 로드 (사이드바 우선 렌더링)
 */
async function loadInitialData() {
  await loadRegionsIndex();
  await loadRegionData(STATE.currentRegion);
}

/**
 * 브라우저 WebGL 지원 여부 사전 검사
 */
function isWebGLSupported() {
  try {
    const canvas = document.createElement('canvas');
    return !!(window.WebGLRenderingContext && 
      (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')));
  } catch (e) {
    return false;
  }
}

/**
 * UI 이벤트 리스너 바인딩 (GA4 커스텀 이벤트 연동 & Apple Liquid Glass 인터랙션)
 */
function initUIEvents() {
  // 1. 상단 플로팅 알약 필터 바 프리셋 선택
  const presetButtons = document.querySelectorAll('.floating-filter-bar button[data-preset]');
  presetButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const presetKey = btn.dataset.preset;
      applyPreferencePreset(presetKey);
    });
  });

  // 2. 산출식 & 통계 모델링 검증 모달 토글
  const formulaModal = document.getElementById('formula-modal');
  const btnOpenFormula = document.getElementById('btn-open-formula');
  const btnInfo = document.getElementById('btn-info');
  const btnCloseFormula = document.getElementById('btn-close-formula');

  const openFormula = () => {
    if (formulaModal) {
      if (typeof formulaModal.showModal === 'function') {
        formulaModal.showModal();
      } else {
        formulaModal.setAttribute('open', '');
      }
      trackWalklistEvent('formula_modal_open');
      if (window.lucide) lucide.createIcons();
    }
  };

  const closeFormula = () => {
    if (formulaModal) {
      if (typeof formulaModal.close === 'function') {
        formulaModal.close();
      } else {
        formulaModal.removeAttribute('open');
      }
      trackWalklistEvent('formula_modal_close');
    }
  };

  if (btnOpenFormula) btnOpenFormula.addEventListener('click', openFormula);
  if (btnInfo) btnInfo.addEventListener('click', openFormula);
  if (btnCloseFormula) btnCloseFormula.addEventListener('click', closeFormula);
  if (formulaModal) {
    // closedBy 미지원 브라우저 Light-Dismiss 좌표 판별 폴백
    if (!('closedBy' in HTMLDialogElement.prototype)) {
      formulaModal.addEventListener('click', (e) => {
        const rect = formulaModal.getBoundingClientRect();
        const isInDialog = (
          rect.top <= e.clientY && e.clientY <= rect.top + rect.height &&
          rect.left <= e.clientX && e.clientX <= rect.left + rect.width
        );
        if (!isInDialog) closeFormula();
      });
    }
    formulaModal.addEventListener('cancel', () => {
      trackWalklistEvent('formula_modal_close');
    });
  }

  // 4. 통합 검색 캡슐 바 내 시/도 드롭다운
  const regionSelect = document.getElementById('region-select');
  if (regionSelect) {
    regionSelect.addEventListener('change', (e) => {
      switchRegion(e.target.value, 'select');
    });
  }

  // 5. 검색 인풋 & 지우기 버튼
  const searchInput = document.getElementById('street-search');
  const searchClear = document.getElementById('search-clear');
  let searchDebounceTimer = null;

  if (searchInput && searchClear) {
    searchInput.addEventListener('input', (e) => {
      STATE.searchQuery = e.target.value.trim().toLowerCase();
      searchClear.style.display = STATE.searchQuery ? 'flex' : 'none';
      renderStreetList();

      // GA4 이벤트 로깅 (디바운스 600ms): search_keyword
      clearTimeout(searchDebounceTimer);
      if (STATE.searchQuery.length >= 2) {
        searchDebounceTimer = setTimeout(() => {
          trackWalklistEvent('search_keyword', {
            keyword: STATE.searchQuery,
            region: STATE.currentRegion
          });
        }, 600);
      }
    });

    searchClear.addEventListener('click', () => {
      searchInput.value = '';
      STATE.searchQuery = '';
      searchClear.style.display = 'none';
      renderStreetList();
      searchInput.focus();
    });
  }

  // 6. 테마 칩 바 필터
  const themeChips = document.querySelectorAll('#category-pills .theme-chip');
  themeChips.forEach(chip => {
    chip.addEventListener('click', () => {
      const cat = chip.dataset.cat;
      STATE.activeFilter = cat;
      themeChips.forEach(c => {
        const isActive = (c === chip);
        c.classList.toggle('active', isActive);
        c.setAttribute('aria-pressed', isActive ? 'true' : 'false');
      });
      renderStreetList();

      // GA4 이벤트 로깅: category_filter_click
      trackWalklistEvent('category_filter_click', {
        category: STATE.activeFilter,
        region: STATE.currentRegion
      });
    });
  });

  // 7. 정렬 셀렉트
  const sortSelect = document.getElementById('sort-select');
  if (sortSelect) {
    sortSelect.addEventListener('change', (e) => {
      STATE.sortOption = e.target.value;
      renderStreetList();

      // GA4 이벤트 로깅: sort_change
      trackWalklistEvent('sort_change', {
        sort_option: STATE.sortOption,
        region: STATE.currentRegion
      });
    });
  }

  // 8. GPS 버튼
  const btnGps = document.getElementById('btn-gps');
  if (btnGps) {
    btnGps.addEventListener('click', () => {
      triggerGPSLocation();
    });
  }

  // 9. 지도 로드 실패 시 재시도 버튼
  document.getElementById('btn-map-retry')?.addEventListener('click', () => {
    const fallbackEl = document.getElementById('map-fallback');
    const skeletonEl = document.getElementById('map-skeleton');
    if (fallbackEl) fallbackEl.style.display = 'none';
    if (skeletonEl) skeletonEl.classList.remove('hidden');
    trackWalklistEvent('map_retry_click');
    initMap();
  });

  // 10. 지도 원거리 이동 시 '이 지역 재탐색' 플로팅 버튼
  const btnResearchArea = document.getElementById('btn-research-area');
  if (btnResearchArea) {
    btnResearchArea.addEventListener('click', async () => {
      if (STATE.pendingResearchRegion) {
        const targetRegion = STATE.pendingResearchRegion;
        btnResearchArea.style.display = 'none';
        STATE.pendingResearchRegion = null;
        trackWalklistEvent('remote_research_click', { target_region: targetRegion });
        await switchRegion(targetRegion, 'research_button');
      }
    });
  }

  // 11. 산책거리 카드 리스트 이벤트 위임 (Step 2 아코디언 전개 + Step 4 길찾기·바이브 공감 CTA)
  const streetListEl = document.getElementById('street-list');
  if (streetListEl) {
    streetListEl.addEventListener('click', (e) => {
      const navBtn = e.target.closest('[data-action="navigate"]');
      if (navBtn) {
        e.stopPropagation();
        trackWalklistEvent('walk_navigate_click', {
          street_id: navBtn.dataset.id,
          street_name: navBtn.dataset.name,
          mood_id: STATE.activePreset,
          region: STATE.currentRegion
        });
        return;
      }

      const vibeBtn = e.target.closest('[data-action="vibe"]');
      if (vibeBtn) {
        e.stopPropagation();
        const streetId = vibeBtn.dataset.id;
        const streetName = vibeBtn.dataset.name;
        const likedStreets = JSON.parse(localStorage.getItem('walklist_liked_streets') || '{}');
        const nextLiked = !likedStreets[streetId];
        if (nextLiked) likedStreets[streetId] = true;
        else delete likedStreets[streetId];
        localStorage.setItem('walklist_liked_streets', JSON.stringify(likedStreets));

        vibeBtn.classList.toggle('liked', nextLiked);
        vibeBtn.innerHTML = `
          <i data-lucide="${nextLiked ? 'check' : 'thumbs-up'}" style="width: 13px; height: 13px;" aria-hidden="true"></i>
          <span>${nextLiked ? '공감 완료 ✓' : '산책 바이브 공감'}</span>
        `;
        if (window.lucide) lucide.createIcons();

        trackWalklistEvent('walk_vibe_feedback', {
          street_id: streetId,
          street_name: streetName,
          liked: nextLiked,
          mood_id: STATE.activePreset
        });
        return;
      }

      const cardEl = e.target.closest('.street-card');
      if (cardEl && cardEl.dataset.id) {
        window.selectStreet(cardEl.dataset.id, false);
      }
    });
  }

  // Lucide 아이콘 초기 변환

  if (window.lucide) {
    lucide.createIcons();
  }
}

/**
 * data/regions/index.json 로드
 */
async function loadRegionsIndex() {
  try {
    const res = await fetch('data/regions/index.json');
    if (!res.ok) throw new Error('인덱스 로드 실패');
    const data = await res.json();
    STATE.regionsIndex = data;
    renderRegionSelect(data.regions);
  } catch (err) {
    console.error('인덱스 파일 로딩 에러:', err);
    updateStatusText('지역 메타데이터를 불러오지 못했습니다.');
  }
}

/**
 * 시/도 셀렉트 옵션 UI 렌더링
 */
function renderRegionSelect(regions) {
  const select = document.getElementById('region-select');
  if (!select || !regions) return;
  select.innerHTML = '';

  for (const [code, info] of Object.entries(regions)) {
    const opt = document.createElement('option');
    opt.value = code;
    opt.textContent = `${info.name_ko} (${info.count}곳)`;
    if (code === STATE.currentRegion) opt.selected = true;
    select.appendChild(opt);
  }
}

// 레거시 호환 래퍼
function renderRegionChips(regions) {
  renderRegionSelect(regions);
}

/**
 * MapLibre GL 지도 비동기 초기화 (스켈레톤 및 WebGL 에러 핸들러)
 */
function initMap() {
  const skeletonEl = document.getElementById('map-skeleton');
  const fallbackEl = document.getElementById('map-fallback');
  const fallbackMsg = document.getElementById('fallback-msg');

  // 1. WebGL 브라우저 지원 여부 사전 점검
  if (!isWebGLSupported()) {
    console.warn('WebGL 미지원 환경 감지: Map fallback 활성화');
    if (skeletonEl) skeletonEl.classList.add('hidden');
    if (fallbackEl) {
      fallbackEl.style.display = 'flex';
      if (fallbackMsg) fallbackMsg.textContent = '현재 브라우저에서 WebGL 하드웨어 가속이 꺼져있거나 지원되지 않습니다.';
    }
    trackWalklistEvent('map_error_webgl_unsupported');
    return;
  }

  // 2. 타일 서버 응답 타임아웃 (8초 안전망)
  clearTimeout(STATE.mapTimeoutTimer);
  STATE.mapTimeoutTimer = setTimeout(() => {
    if (!STATE.mapLoaded) {
      console.warn('OpenFreeMap 타일셋 로딩 타임아웃 (8초 경과)');
      if (skeletonEl) skeletonEl.classList.add('hidden');
      if (fallbackEl) {
        fallbackEl.style.display = 'flex';
        if (fallbackMsg) fallbackMsg.textContent = '타일 서버 네트워크 응답이 지연되고 있습니다. 재시도 버튼을 누르거나 좌측 목록을 바로 탐색하세요.';
      }
      trackWalklistEvent('map_timeout', { timeout_ms: 8000 });
    }
  }, 8000);

  try {
    // OpenFreeMap Positron 타일셋
    STATE.map = new maplibregl.Map({
      container: 'map',
      style: 'https://tiles.openfreemap.org/styles/positron',
      center: [126.9780, 37.5665], // 서울 중심 기본
      zoom: 12.5,
      minZoom: 6,
      maxZoom: 18,
      attributionControl: false
    });

    STATE.map.addControl(new maplibregl.NavigationControl({ showCompass: true }), 'top-right');
    STATE.map.addControl(new maplibregl.AttributionControl({ compact: true }), 'bottom-right');

    STATE.map.on('load', () => {
      clearTimeout(STATE.mapTimeoutTimer);
      STATE.mapLoaded = true;

      // 스켈레톤 로더 숨김 & 폴백 배너 숨김
      if (skeletonEl) skeletonEl.classList.add('hidden');
      if (fallbackEl) fallbackEl.style.display = 'none';

      initMapLayers();
      syncMapWithCurrentGeojson();
      trackWalklistEvent('map_loaded_success', { style: 'openfreemap_positron' });
    });

    STATE.map.on('error', (e) => {
      console.warn('MapLibre GL 에러 감지:', e);
      if (e.error && e.error.message && e.error.message.includes('WebGL')) {
        clearTimeout(STATE.mapTimeoutTimer);
        if (skeletonEl) skeletonEl.classList.add('hidden');
        if (fallbackEl) fallbackEl.style.display = 'flex';
        trackWalklistEvent('map_error_webgl_context_lost');
      }
    });

    // 지도 드래그 및 줌 이동 시 뷰포트 내 TOP 5 산책거리 실시간 반응 갱신 & 원거리 이동 시 재탐색 버튼 체크
    STATE.map.on('moveend', () => {
      if (STATE.isSelectingFocus) {
        STATE.isSelectingFocus = false;
      } else {
        renderStreetList();
      }
      checkRemotePan();
    });

  } catch (err) {
    console.error('MapLibre GL 인스턴스 생성 치명적 에러:', err);
    clearTimeout(STATE.mapTimeoutTimer);
    if (skeletonEl) skeletonEl.classList.add('hidden');
    if (fallbackEl) {
      fallbackEl.style.display = 'flex';
      if (fallbackMsg) fallbackMsg.textContent = `지도 초기화 오류: ${err.message}`;
    }
    trackWalklistEvent('map_init_fatal_error', { message: err.message });
  }
}

/**
 * 지도 벡터 레이어 등록 (동네 산책 권역 Polygon 면 & 외곽선 테두리)
 */
function initMapLayers() {
  // 1. 현재 시/도 산책 권역 GeoJSON 소스 (Polygon)
  STATE.map.addSource('walklist-source', {
    type: 'geojson',
    promoteId: 'id', // 문자열 id를 feature-state 키로 사용
    data: { type: 'FeatureCollection', features: [] }
  });

  // 등급별 컬러 매핑 (S: 파란색, A: 대표 초록, B: 확실히 구분되는 연초록, C/D: 진한 회색)
  const FILL_COLOR = [
    'match',
    ['get', 'grade'],
    'S', '#2563EB', // S등급 (선명한 로얄 블루)
    'A', '#00B862', // A등급 (대표 네이버 에메랄드 그린)
    'B', '#86EFAC', // B등급 (A와 확연히 구분되는 밝고 연한 소프트 라임 연초록)
    'C', '#64748B', // C등급 (가시성 있는 슬레이트 쿨 그레이)
    '#64748B'       // D등급 (가시성 있는 슬레이트 쿨 그레이)
  ];

  const STROKE_COLOR = [
    'match',
    ['get', 'grade'],
    'S', '#1D4ED8', // S등급 외곽선 (딥 블루)
    'A', '#008A48', // A등급 외곽선 (딥 그린)
    'B', '#22C55E', // B등급 외곽선 (산뜻한 연초록 테두리)
    'C', '#475569', // C등급 외곽선 (진한 차콜 그레이)
    '#334155'       // D등급 외곽선 (진한 차콜 그레이)
  ];

  const SELECTED = ['boolean', ['feature-state', 'selected'], false];

  // 1-1. 산책 권역 면 (Polygon Fill) 레이어 - 채도를 올리고 틴트를 명확하게 적용
  STATE.map.addLayer({
    id: 'walklist-polygons-fill',
    type: 'fill',
    source: 'walklist-source',
    layout: {
      'fill-sort-key': ['get', 'score_100'] // 높은 등급이 상단에 올라오도록 정렬
    },
    paint: {
      'fill-color': FILL_COLOR,
      'fill-opacity': [
        'case',
        SELECTED,
        0.58,
        [
          'match',
          ['get', 'grade'],
          'S', 0.35,
          'A', 0.32,
          'B', 0.40, // B등급은 연한 파스텔이라 투명도를 0.40으로 주어 확실한 대비 확보
          'C', 0.22, // C/D도 확실하게 영역이 눈에 들어오도록 가시성 확보
          0.22
        ]
      ]
    }
  });

  // 1-2. 산책 권역 외곽선 (Polygon Stroke) 레이어 - 얇고 단정하며 끝이 둥글게 처리
  STATE.map.addLayer({
    id: 'walklist-polygons-stroke',
    type: 'line',
    source: 'walklist-source',
    layout: {
      'line-join': 'round',
      'line-cap': 'round'
    },
    paint: {
      'line-color': STROKE_COLOR,
      'line-width': [
        'case',
        SELECTED,
        3.2,
        1.6 // 얇고 단정한 테두리
      ],
      'line-opacity': 0.95
    }
  });

  // 마우스 인터랙션 커서 & 클릭 선택
  STATE.map.on('mouseenter', 'walklist-polygons-fill', () => {
    STATE.map.getCanvas().style.cursor = 'pointer';
  });
  STATE.map.on('mouseleave', 'walklist-polygons-fill', () => {
    STATE.map.getCanvas().style.cursor = '';
  });
  STATE.map.on('click', 'walklist-polygons-fill', (e) => {
    if (e.features && e.features.length > 0) {
      selectStreet(e.features[0].properties.id, true);
    }
  });
}

// ==============================================================================
// 4. 시/도 Sharding 분할 로딩 (Lazy Loading) 및 GPS 자동 감지
// ==============================================================================

/**
 * 특정 시/도 GeoJSON 데이터 로드 및 점수 계산 (지도 로드 여부와 무관하게 즉시 실행)
 */
async function loadRegionData(sidoCode) {
  if (!STATE.cachedRegions[sidoCode]) {
    try {
      const res = await fetch(`data/regions/${sidoCode}.geojson`);
      if (!res.ok) throw new Error('파일 없음');
      const data = await res.json();
      STATE.cachedRegions[sidoCode] = data;
    } catch (err) {
      console.error(`시/도 ${sidoCode} GeoJSON 로드 실패:`, err);
      updateStatusText('데이터를 불러오지 못했습니다.');
      return null;
    }
  }

  const geojson = STATE.cachedRegions[sidoCode];
  STATE.currentGeojson = geojson;

  // 현재 활성화된 취향 프리셋 가중치 적용
  const currentPresetCfg = PRESET_CONFIGS[STATE.activePreset] || PRESET_CONFIGS.balanced;
  recalculateGeojsonScores(geojson, currentPresetCfg.weights);
  ensureBestThemes(geojson);

  // 사이드바 거리 리스트 즉시 렌더링!
  renderStreetList();

  const meta = STATE.regionsIndex?.regions[sidoCode];
  if (meta) {
    updateStatusText(`${meta.name_ko} ${geojson.features.length}개소 로드 완료 (취향: ${currentPresetCfg.label})`);
  }

  // 지도가 이미 로드되어 있다면 지도 레이어 및 카메라 동기화
  if (STATE.mapLoaded) {
    syncMapWithCurrentGeojson();
  }

  return geojson;
}

/**
 * 폴리곤 소스와 중심선 소스를 현재 점수/등급 기준으로 갱신
 */
function pushMapData() {
  if (!STATE.map || !STATE.mapLoaded || !STATE.currentGeojson) return;
  STATE.map.getSource('walklist-source')?.setData(STATE.currentGeojson);
}

/**
 * 현재 로드된 GeoJSON 데이터를 지도 소스 및 카메라에 동기화
 */
function syncMapWithCurrentGeojson() {
  if (!STATE.map || !STATE.mapLoaded || !STATE.currentGeojson) return;

  pushMapData();
  renderStreetTypeMarkers();

  const meta = STATE.regionsIndex?.regions[STATE.currentRegion];
  if (meta) {
    STATE.map.flyTo({
      center: meta.center,
      zoom: meta.default_zoom,
      essential: true,
      speed: 1.2
    });

    const regionNameEl = document.getElementById('map-region-name');
    const loadedCountEl = document.getElementById('map-loaded-count');
    if (regionNameEl) regionNameEl.textContent = meta.name_ko;
    if (loadedCountEl) loadedCountEl.textContent = `${STATE.currentGeojson.features.length}개 산책권역`;
  }
}

// 산책 유형 메타 (아이콘 모양으로만 구분, 색은 쓰지 않음)
const THEME_META = {
  healing: { icon: 'trees', label: '조용히 힐링하기' },
  living: { icon: 'footprints', label: '편하게 마실가기' },
  culture: { icon: 'coffee', label: '문화생활도 중요해' }
};

/**
 * 거리별 '가장 잘 맞는 산책 유형' 판별.
 * 3개 프리셋 가중합이 해당 권역 평균보다 얼마나 높은지(편차)를 비교해 최댓값을 고른다.
 * (프리셋마다 점수 스케일이 달라 절대값 비교는 한쪽으로 쏠리기 때문)
 */
function ensureBestThemes(geojson) {
  if (!geojson?.features?.length) return;
  const keys = Object.keys(THEME_META);
  const raw = f => {
    const p = f.properties;
    return keys.reduce((o, k) => {
      const w = PRESET_CONFIGS[k].weights;
      o[k] = w.env * (p.sub_score_env || 0) + w.pop * (p.sub_score_pop || 0) +
             w.eve * (p.sub_score_eve || 0) + w.tra * (p.sub_score_tra || 0);
      return o;
    }, {});
  };
  const scores = geojson.features.map(raw);
  const mean = {};
  keys.forEach(k => { mean[k] = scores.reduce((a, s) => a + s[k], 0) / scores.length; });
  geojson.features.forEach((f, i) => {
    f.properties.best_theme = keys.reduce((best, k) =>
      (scores[i][k] - mean[k] > scores[i][best] - mean[best]) ? k : best, keys[0]);
  });
}

/**
 * 각 거리 중심에 최적 산책 유형 아이콘 마커 렌더링 (줌과 무관하게 28px 고정, 항상 표시)
 */
function renderStreetTypeMarkers() {
  (STATE.themeMarkers || []).forEach(m => m.remove());
  STATE.themeMarkers = [];
  if (!STATE.map || !STATE.mapLoaded || !STATE.currentGeojson?.features) return;

  STATE.currentGeojson.features.forEach(f => {
    const p = f.properties;
    const center = p.center;
    if (!Array.isArray(center) || center.length < 2) return;

    const theme = THEME_META[p.best_theme] || THEME_META.healing;
    const el = document.createElement('div');
    el.className = `street-center-icon-marker theme-${p.best_theme || "healing"}`;
    el.dataset.id = p.id;
    el.title = `${p.street_name} · ${theme.label}`;
    el.innerHTML = `<i data-lucide="${theme.icon}"></i>`;
    el.addEventListener('click', (ev) => {
      ev.stopPropagation();
      selectStreet(p.id, true);
    });

    STATE.themeMarkers.push(
      new maplibregl.Marker({ element: el, anchor: 'center' }).setLngLat(center).addTo(STATE.map)
    );
  });

  if (window.lucide) lucide.createIcons();
}

/**
 * 지도 이동 후 현재 로드된 시/도 권역을 벗어났는지 감지하여 '이 지역 산책로 탐색' 플로팅 버튼 제어
 */
function checkRemotePan() {
  const btn = document.getElementById('btn-research-area');
  const btnText = document.getElementById('btn-research-text');
  if (!btn || !STATE.map || !STATE.regionsIndex) return;

  const center = STATE.map.getCenter();
  const currentMeta = STATE.regionsIndex.regions[STATE.currentRegion];
  if (!currentMeta) return;

  const [minLon, minLat, maxLon, maxLat] = currentMeta.bbox;
  const inCurrentRegion = (
    center.lng >= minLon && center.lng <= maxLon &&
    center.lat >= minLat && center.lat <= maxLat
  );

  // 같은 시/도 내부라면 평소처럼 버튼 숨김 (실시간 뷰포트 필터링만 조용히 유지)
  if (inCurrentRegion) {
    btn.style.display = 'none';
    STATE.pendingResearchRegion = null;
    return;
  }

  // 시/도를 벗어났다면 지도 중심이 위치한 새로운 시/도 판별
  const targetSido = findBestMatchingRegion(center.lng, center.lat);
  if (targetSido && targetSido !== STATE.currentRegion) {
    const targetMeta = STATE.regionsIndex.regions[targetSido];
    STATE.pendingResearchRegion = targetSido;
    if (btnText) btnText.textContent = `${targetMeta.name_ko} 산책로 탐색`;
    btn.style.display = 'inline-flex';
    if (window.lucide) lucide.createIcons();
  } else {
    btn.style.display = 'none';
    STATE.pendingResearchRegion = null;
  }
}

/**
 * 시/도 전환 (셀렉트 선택 또는 GPS 감지)
 */
async function switchRegion(sidoCode, triggerSource = 'select') {
  if (!STATE.regionsIndex || !STATE.regionsIndex.regions[sidoCode]) return;
  STATE.currentRegion = sidoCode;

  // 셀렉트 박스 동기화
  const regionSelect = document.getElementById('region-select');
  if (regionSelect && regionSelect.value !== sidoCode) {
    regionSelect.value = sidoCode;
  }

  // 레거시 칩 활성화 상태 업데이트 (있을 경우)
  document.querySelectorAll('#region-chips .chip-region').forEach(chip => {
    chip.classList.toggle('active', chip.dataset.code === sidoCode);
  });

  const meta = STATE.regionsIndex.regions[sidoCode];
  updateStatusText(`${meta.name_ko} 데이터 로딩 중...`);

  // 데이터 로드 & 카드 렌더링
  const geojson = await loadRegionData(sidoCode);

  // GA4 커스텀 이벤트 전송: region_filter_change
  trackWalklistEvent('region_filter_change', {
    region_code: sidoCode,
    region_name: meta.name_ko,
    street_count: geojson ? geojson.features.length : 0,
    trigger_source: triggerSource
  });
}

/**
 * 통계 K-Means 3대 취향 프리셋 적용 및 실시간 점수/지도 리프레시
 */
function applyPreferencePreset(presetKey) {
  if (!PRESET_CONFIGS[presetKey]) return;
  STATE.activePreset = presetKey;
  const cfg = PRESET_CONFIGS[presetKey];

  // 1. 상단 플로팅 알약 버튼 활성화 상태 갱신
  document.querySelectorAll('.floating-filter-bar button[data-preset]').forEach(btn => {
    const isActive = (btn.dataset.preset === presetKey);
    btn.classList.toggle('active', isActive);
    btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
  });

  // 레거시 칩 호환
  document.querySelectorAll('#preference-preset-chips .preset-chip').forEach(chip => {
    chip.classList.toggle('active', chip.dataset.preset === presetKey);
  });

  // 2. 설명 텍스트 갱신 (있을 경우)
  const descEl = document.getElementById('preset-active-desc');
  if (descEl) descEl.textContent = cfg.desc;

  // 3. 현재 로드된 GeoJSON 및 캐시된 GeoJSON 전체에 가중치 재계산 적용
  if (STATE.currentGeojson) {
    recalculateGeojsonScores(STATE.currentGeojson, cfg.weights);
  }
  Object.values(STATE.cachedRegions).forEach(cachedGeo => {
    if (cachedGeo !== STATE.currentGeojson) {
      recalculateGeojsonScores(cachedGeo, cfg.weights);
    }
  });

  // 4. MapLibre GL 지도 소스에 갱신된 GeoJSON 반영 (라인 색상 및 등급 실시간 동기화)
  pushMapData();

  // 5. 거리 추천 리스트 리렌더링 (재계산된 점수순 재정렬)
  renderStreetList();

  // 6. GA4 커스텀 이벤트 로깅: preset_click
  trackWalklistEvent('preset_click', {
    preset_id: presetKey,
    preset_label: cfg.label,
    weights_env: cfg.weights.env,
    weights_pop: cfg.weights.pop,
    weights_eve: cfg.weights.eve,
    weights_tra: cfg.weights.tra
  });

  updateStatusText(`[${cfg.label}] 가중치 실시간 반영 완료 (${cfg.desc})`);
}

/**
 * GeoJSON 피처들의 점수 및 등급을 특정 가중치로 재계산
 */
function recalculateGeojsonScores(geojson, weights) {
  if (!geojson || !geojson.features) return;
  geojson.features.forEach(f => {
    const p = f.properties;
    const evalResult = ClientWalkabilityEngine.evaluate(p, weights);
    p.score_100 = evalResult.score100;
    p.score_precise = evalResult.scorePrecise;
    p.grade = evalResult.grade;
    p.grade_label = evalResult.gradeLabel;
    p.pop_detail = evalResult.pop;
    p.env_detail = evalResult.env;
    p.eve_detail = evalResult.eve;
    p.tra_detail = evalResult.tra;
    p.applied_weights = weights;
  });
}

/**
 * 접속 시 GPS 좌표 기반 시/도 자동 포커싱
 */
function attemptGPSAutoFocus() {
  if (!('geolocation' in navigator)) return;

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = pos.coords.latitude;
      const lon = pos.coords.longitude;
      const matchedSido = findBestMatchingRegion(lon, lat);
      if (matchedSido && matchedSido !== STATE.currentRegion) {
        console.log(`GPS 기반 시/도 자동 감지: ${matchedSido} (좌표: ${lon.toFixed(4)}, ${lat.toFixed(4)})`);
        switchRegion(matchedSido, 'gps_auto');
        updateStatusText(`현재 위치 감지: ${STATE.regionsIndex.regions[matchedSido].name_ko}`);
        trackWalklistEvent('gps_autofocus', {
          matched_region: matchedSido,
          coords: `${lon.toFixed(4)},${lat.toFixed(4)}`
        });
      }
    },
    (err) => {
      console.log('GPS 위치 자동 감지 건너뜀 (기본 서울 포커스 유지):', err.message);
    },
    { timeout: 4000, maximumAge: 60000 }
  );
}

/**
 * '내 위치' 버튼 수동 클릭 트리거
 */
function triggerGPSLocation() {
  if (!('geolocation' in navigator)) {
    alert('이 브라우저는 위치 정보(Geolocation)를 지원하지 않습니다.');
    return;
  }
  updateStatusText('현재 GPS 좌표를 확인하는 중...');

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = pos.coords.latitude;
      const lon = pos.coords.longitude;
      const matchedSido = findBestMatchingRegion(lon, lat);

      if (matchedSido) {
        switchRegion(matchedSido, 'gps_button');
        if (STATE.map && STATE.mapLoaded) {
          STATE.map.flyTo({ center: [lon, lat], zoom: 14.5 });
        }
        updateStatusText(`내 위치 감지: ${STATE.regionsIndex.regions[matchedSido].name_ko} (${lat.toFixed(4)}, ${lon.toFixed(4)})`);
        trackWalklistEvent('gps_button_click', {
          matched_region: matchedSido,
          coords: `${lon.toFixed(4)},${lat.toFixed(4)}`
        });
      } else {
        if (STATE.map && STATE.mapLoaded) {
          STATE.map.flyTo({ center: [lon, lat], zoom: 14 });
        }
        updateStatusText(`현재 위치: ${lat.toFixed(4)}, ${lon.toFixed(4)}`);
        trackWalklistEvent('gps_button_click', {
          matched_region: 'none',
          coords: `${lon.toFixed(4)},${lat.toFixed(4)}`
        });
      }
    },
    (err) => {
      alert(`위치 정보를 가져올 수 없습니다: ${err.message}`);
      updateStatusText('위치 정보 획득 실패');
      trackWalklistEvent('gps_button_error', { error_message: err.message });
    },
    { enableHighAccuracy: true, timeout: 6000 }
  );
}

/**
 * 좌표(lon, lat)와 BBOX / 거리 매칭을 통한 시/도 판별
 */
function findBestMatchingRegion(lon, lat) {
  if (!STATE.regionsIndex) return null;
  const regions = STATE.regionsIndex.regions;

  // 1. 바운딩 박스 안에 포함되는지 검사
  for (const [code, meta] of Object.entries(regions)) {
    const bbox = meta.bbox; // [min_lon, min_lat, max_lon, max_lat]
    if (lon >= bbox[0] && lon <= bbox[2] && lat >= bbox[1] && lat <= bbox[3]) {
      return code;
    }
  }

  // 2. 바깥일 경우 중심점 기준 최단거리 시/도 매칭
  let closestCode = null;
  let minDist = Infinity;
  for (const [code, meta] of Object.entries(regions)) {
    const d = Math.hypot(lon - meta.center[0], lat - meta.center[1]);
    if (d < minDist) {
      minDist = d;
      closestCode = code;
    }
  }
  return closestCode;
}

function updateStatusText(msg) {
  const el = document.querySelector('#region-status-text .status-msg');
  if (el) el.textContent = msg;
}

// ==============================================================================
// 5. 산책거리 추천 리스트 렌더링 & 지도 뷰포트 기반 TOP 5 필터링
// ==============================================================================

function isFeatureInBounds(f, bounds) {
  if (!bounds) return true;
  const p = f.properties;
  if (p && p.center && Array.isArray(p.center)) {
    const [lon, lat] = p.center;
    return lon >= bounds.getWest() && lon <= bounds.getEast() &&
           lat >= bounds.getSouth() && lat <= bounds.getNorth();
  }
  if (p && p.bbox && Array.isArray(p.bbox)) {
    return !(p.bbox[2] < bounds.getWest() || p.bbox[0] > bounds.getEast() ||
             p.bbox[3] < bounds.getSouth() || p.bbox[1] > bounds.getNorth());
  }
  return true;
}

function renderStreetList() {
  const container = document.getElementById('street-list');
  const countEl = document.getElementById('total-count');
  if (!STATE.currentGeojson || !STATE.currentGeojson.features) {
    container.innerHTML = '<div style="text-align: center; padding: 40px 10px; color: var(--text-muted); font-size: 0.82rem;">데이터가 없습니다.</div>';
    if (countEl) countEl.textContent = '0';
    return;
  }

  let features = [...STATE.currentGeojson.features];

  // 1. 지도 뷰포트(화면 위치) 중심 실시간 필터링
  if (STATE.map && STATE.mapLoaded) {
    try {
      const bounds = STATE.map.getBounds();
      const inView = features.filter(f => isFeatureInBounds(f, bounds));
      // 현재 화면 내 산책로가 존재하면 화면 내 데이터만 우선 추출
      if (inView.length > 0) {
        features = inView;
      }
    } catch (e) {
      console.warn('뷰포트 바운드 계산 건너뜀:', e);
    }
  }

  // 2. 카테고리/테마 필터
  if (STATE.activeFilter !== 'all') {
    features = features.filter(f => f.properties.category === STATE.activeFilter);
  }

  // 3. 텍스트 검색 쿼리
  if (STATE.searchQuery) {
    const q = STATE.searchQuery;
    features = features.filter(f => {
      const p = f.properties;
      return (
        (p.street_name && p.street_name.toLowerCase().includes(q)) ||
        (p.dong_name && p.dong_name.toLowerCase().includes(q)) ||
        (p.vibe_desc && p.vibe_desc.toLowerCase().includes(q)) ||
        (p.highlight_tag && p.highlight_tag.toLowerCase().includes(q))
      );
    });
  }

  // 4. 정렬 옵션
  features.sort((a, b) => {
    const pa = a.properties;
    const pb = b.properties;
    if (STATE.sortOption === 'score_desc') return (pb.score_100 || 0) - (pa.score_100 || 0);
    if (STATE.sortOption === 'length_desc') return (pb.total_length_m || 0) - (pa.total_length_m || 0);
    if (STATE.sortOption === 'env_desc') return (pb.sub_score_env || 0) - (pa.sub_score_env || 0);
    if (STATE.sortOption === 'pop_desc') return (pb.sub_score_pop || 0) - (pa.sub_score_pop || 0);
    return 0;
  });

  // 5. 사용자의 인지 부하를 줄이기 위한 '실시간 TOP 5' 압축
  const allFilteredCount = features.length;
  features = features.slice(0, 5);

  if (countEl) countEl.textContent = features.length;
  const statusLabel = document.getElementById('dock-status-label');
  if (statusLabel) {
    if (features.length === 5) {
      statusLabel.textContent = `화면 내 추천 TOP 5 (전체 ${allFilteredCount}곳)`;
    } else {
      statusLabel.textContent = `화면 내 추천 ${features.length}곳 (전체 ${allFilteredCount}곳)`;
    }
  }

  // GA4 이벤트 택소노미: walk_card_view (중복 발화 방지)
  const currentTop5Ids = features.map(f => f.properties.id).join(',');
  if (STATE.lastTop5Ids !== currentTop5Ids) {
    STATE.lastTop5Ids = currentTop5Ids;
    trackWalklistEvent('walk_card_view', {
      region: STATE.currentRegion,
      mood_id: STATE.activePreset,
      top_count: features.length
    });
  }

  if (features.length === 0) {
    container.innerHTML = `
      <div style="text-align: center; padding: 40px 10px; color: var(--text-muted); font-size: 0.82rem;">
        현재 지도 화면에 일치하는 산책거리가 없습니다.<br>
        지도를 이동하거나 검색어를 변경해 보세요.
      </div>
    `;
    return;
  }

  const likedStreets = JSON.parse(localStorage.getItem('walklist_liked_streets') || '{}');

  container.innerHTML = features.map(f => {
    const p = f.properties;
    const isSelected = p.id === STATE.selectedId;
    const isVibeLiked = !!likedStreets[p.id];
    const gradeClass = `grade-${(p.grade || 'b').toLowerCase()}`;
    const goldenLabel = p.pop_detail?.status || '오순도순';
    const tagLabel = (p.highlight_tag || ('#' + (p.dong_name || '로컬거리'))).split(/\s+/).slice(0, 2).join(' ');
    const theme = THEME_META[p.best_theme] || THEME_META.healing;

    return `
      <article class="street-card ${isSelected ? 'selected' : ''}" data-id="${p.id}" >
        <!-- 1행: 산책 유형 아이콘 + 거리명 + 등급 글자(큰 글씨)·점수(작은 글씨) -->
        <div class="card-header-row">
          <span class="card-theme-icon theme-${p.best_theme || "healing"}" title="${theme.label}"><i data-lucide="${theme.icon}"></i></span>
          <h4 class="card-title">${p.street_name}</h4>
          <div class="grade-badge ${gradeClass}">
            <span class="grade-letter">${p.grade}</span>
            <span class="grade-score tabular-nums">${p.score_100}</span>
          </div>
        </div>

        <!-- 2행: 행정구역 · 구간 길이 · 어울리는 산책 유형 -->
        <div class="card-meta-row">
          <span>${p.dong_name}</span>
          <span class="card-meta-dot"></span>
          <span class="tabular-nums">${Math.round(p.total_length_m || 400)}m</span>
          <span class="card-meta-dot"></span>
          <span>${theme.label}</span>
        </div>

        <!-- 3행: 바이브 칩 + 대표 태그 -->
        <div class="card-tags-row">
          <span class="micro-chip highlight">${goldenLabel}</span>
          <span class="micro-chip">${tagLabel}</span>
        </div>

        <!-- 카드 아코디언 영역 (클릭 시 4대 지표 5px 게이지 전개) -->
        <div class="card-accordion">
          <div class="subscore-gauge-grid">
            <div class="subscore-gauge-item">
              <div class="gauge-label-row">
                <span>안심도보</span>
                <span class="gauge-val tabular-nums">${Math.round((p.sub_score_env || 0) * 100)}</span>
              </div>
              <div class="gauge-track">
                <div class="gauge-bar-fill" style="width: ${Math.round((p.sub_score_env || 0) * 100)}%"></div>
              </div>
            </div>
            <div class="subscore-gauge-item">
              <div class="gauge-label-row">
                <span>골든존 밀도</span>
                <span class="gauge-val tabular-nums">${Math.round((p.sub_score_pop || 0) * 100)}</span>
              </div>
              <div class="gauge-track">
                <div class="gauge-bar-fill" style="width: ${Math.round((p.sub_score_pop || 0) * 100)}%"></div>
              </div>
            </div>
            <div class="subscore-gauge-item">
              <div class="gauge-label-row">
                <span>로컬콘텐츠</span>
                <span class="gauge-val tabular-nums">${Math.round((p.sub_score_eve || 0) * 100)}</span>
              </div>
              <div class="gauge-track">
                <div class="gauge-bar-fill" style="width: ${Math.round((p.sub_score_eve || 0) * 100)}%"></div>
              </div>
            </div>
            <div class="subscore-gauge-item">
              <div class="gauge-label-row">
                <span>초역세권</span>
                <span class="gauge-val tabular-nums">${Math.round((p.sub_score_tra || 0) * 100)}</span>
              </div>
              <div class="gauge-track">
                <div class="gauge-bar-fill" style="width: ${Math.round((p.sub_score_tra || 0) * 100)}%"></div>
              </div>
            </div>
          </div>
          <p class="card-desc-snippet">${p.vibe_desc || ''}</p>

          <!-- 물리 보행 스펙 요약 칩 (Step 3 보조) -->
          <div class="card-spec-row">
            <span class="card-spec-chip">보도폭 ${p.width_m ? p.width_m.toFixed(1) : '3.5'}m</span>
            <span class="card-spec-chip">경사 ${p.slope_pct ? p.slope_pct.toFixed(1) : '1.0'}%</span>
            <span class="card-spec-chip">역 도보 ${p.transit_walk_min ? p.transit_walk_min.toFixed(1) : '3.0'}분</span>
            <span class="card-spec-chip">${p.car_control_label || '보행자우선도로'}</span>
          </div>

          <!-- Step 3. 동선 로컬 콘텐츠 & 이벤트 -->
          ${p.events_list && p.events_list.length > 0 ? `
            <div class="card-events-wrap">
              <div class="card-events-title">
                <i data-lucide="sparkles" style="width: 12px; height: 12px;" aria-hidden="true"></i>
                <span>로컬 이벤트 & 스팟</span>
              </div>
              <div>${p.events_list.slice(0, 2).join(' · ')}</div>
              <div style="font-size: 0.68rem; color: var(--text-muted); margin-top: 2px;">
                100m당 스팟 ${p.spots_per_100m || '6.5'}곳 · 카페 ${p.cafe_interval_m || '15'}m 간격
              </div>
            </div>
          ` : `
            <div class="card-events-wrap" style="border-left-color: #94A3B8;">
              <div style="font-size: 0.68rem; color: var(--text-muted);">
                100m당 스팟 ${p.spots_per_100m || '5.0'}곳 · 카페 ${p.cafe_interval_m || '20'}m 간격
              </div>
            </div>
          `}

          <!-- Step 4. 행동 전환 CTA 바 (길찾기 & 바이브 공감) -->
          <div class="card-cta-row">
            <a href="https://map.naver.com/p/search/${encodeURIComponent((p.dong_name || '') + ' ' + (p.street_name || ''))}"
               target="_blank" rel="noopener noreferrer"
               class="btn-card-primary-cta"
               data-action="navigate"
               data-id="${p.id}"
               data-name="${p.street_name}">
              <i data-lucide="navigation" style="width: 13px; height: 13px;" aria-hidden="true"></i>
              <span>네이버 지도 길찾기</span>
            </a>
            <button type="button"
                    class="btn-card-secondary-cta ${isVibeLiked ? 'liked' : ''}"
                    data-action="vibe"
                    data-id="${p.id}"
                    data-name="${p.street_name}">
              <i data-lucide="${isVibeLiked ? 'check' : 'thumbs-up'}" style="width: 13px; height: 13px;" aria-hidden="true"></i>
              <span>${isVibeLiked ? '공감 완료 ✓' : '산책 바이브 공감'}</span>
            </button>
          </div>
        </div>
      </article>
    `;
  }).join('');


  if (window.lucide) {
    lucide.createIcons();
  }
}

/**
 * 거리 선택 시 지도 포커싱 & 아코디언 카드 토글
 */
window.selectStreet = function(id, fromMap = false) {
  // 이전 선택 피처의 feature-state 해제
  if (STATE.selectedId && STATE.map && STATE.mapLoaded) {
    const prevFeat = STATE.currentGeojson?.features?.find(f => f.properties.id === STATE.selectedId);
    if (prevFeat && prevFeat.id !== undefined) {
      try {
        STATE.map.setFeatureState(
          { source: 'walklist-source', id: prevFeat.id },
          { selected: false }
        );
      } catch (e) {}
    }
  }

  // 카드 토글 (동일 카드 재클릭 시 접힘, 맵 클릭 시는 무조건 선택)
  const isSameCard = (STATE.selectedId === id);
  const targetId = (isSameCard && !fromMap) ? null : id;
  STATE.selectedId = targetId;

  // 사이드바 카드 DOM 활성화 상태 갱신
  document.querySelectorAll('.street-card').forEach(c => {
    const isTarget = c.dataset.id === targetId;
    c.classList.toggle('selected', isTarget);
    if (isTarget && !fromMap) {
      setTimeout(() => {
        c.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }, 120);
    }
  });

  if (!targetId) return;

  const selectedFeat = STATE.currentGeojson?.features?.find(f => f.properties.id === targetId);
  if (selectedFeat) {
    const sp = selectedFeat.properties;
    trackWalklistEvent('walk_card_click', {
      street_id: targetId,
      score_100: sp.score_100,
      vibe_tag: sp.pop_detail?.status_tag || 'optimal'
    });
    trackWalklistEvent('walk_detail_expand', {
      street_id: targetId,
      score_100: sp.score_100,
      vibe_tag: sp.pop_detail?.status_tag || 'optimal'
    });
  }

  // 피처 찾기
  const feature = STATE.currentGeojson?.features?.find(f => f.properties.id === targetId);
  if (!feature) return;

  const props = feature.properties;

  // 지도 피처 상태 업데이트 및 카메라 이동 (지도가 준비되었을 때만 안전 실행)
  if (STATE.map && STATE.mapLoaded) {
    try {
      if (feature.id !== undefined) {
        STATE.map.setFeatureState(
          { source: 'walklist-source', id: feature.id },
          { selected: true }
        );
      }

      const focusPad = window.innerWidth > 768
        ? { top: 80, bottom: 80, left: 430, right: 80 }
        : { top: 70, bottom: Math.round(window.innerHeight * 0.54), left: 30, right: 30 };
      STATE.isSelectingFocus = true;
      if (props.bbox) {
        STATE.map.fitBounds(
          [[props.bbox[0], props.bbox[1]], [props.bbox[2], props.bbox[3]]],
          { padding: focusPad, maxZoom: 15.2, duration: 850 }
        );
      } else if (props.center) {
        STATE.map.flyTo({ center: props.center, zoom: 15.0, padding: focusPad });
      }
    } catch (e) {
      console.warn('지도 인터랙션 처리 중 경고:', e);
    }
  }

  // GA4 커스텀 이벤트 전송: street_card_click
  trackWalklistEvent('street_card_click', {
    street_id: targetId,
    street_name: props.street_name,
    dong_name: props.dong_name,
    score_100: props.score_100,
    grade: props.grade,
    region: STATE.currentRegion,
    trigger_source: fromMap ? 'map_line' : 'sidebar_card'
  });
};

/**
 * 상세 진단 모달 팝업 (레거시 안전망)
 */
function openDetailModal(props) {
  const modal = document.getElementById('detail-modal');
  if (!modal) return;
  const content = document.getElementById('modal-content');
  if (!content) return;

  const preset = PRESET_CONFIGS[STATE.activePreset] || PRESET_CONFIGS.balanced;
  const weights = preset.weights;
  const gradeClass = `grade-${(props.grade || 'b').toLowerCase()}`;
  const eventsHtml = (props.events_list || []).map(e => `<li>${e}</li>`).join('');

  content.innerHTML = `
    <div class="detail-header">
      <span class="detail-location">${props.dong_name} · ${props.theme}</span>
      <h3 class="detail-title">${props.street_name}</h3>
      <p class="detail-desc">${props.vibe_desc}</p>
    </div>

    <div class="detail-score-box">
      <div class="score-badge ${gradeClass}" style="width: 60px; height: 60px;">
        <span class="score-val" style="font-size: 1.5rem;">${props.score_100}</span>
        <span class="score-grade">${props.grade}등급</span>
      </div>
      <div class="detail-score-info">
        <h4>${props.grade_label}</h4>
        <p>
          <span style="display: inline-block; font-size: 0.7rem; font-weight: 700; color: #4338ca; background: #e0e7ff; padding: 2px 7px; border-radius: 4px; margin-right: 4px;">
            ${preset.icon} ${preset.label} 가중치
          </span>
          정밀 진단 완료
        </p>
      </div>
    </div>

    <h4 class="detail-section-title">4대 공공데이터 산책 지표 정밀 분석</h4>
    <div class="metrics-detail-grid">
      <div class="metric-box">
        <div class="metric-title">① 안심 도보 환경 (${(weights.env * 100).toFixed(1)}%)</div>
        <div class="metric-val">${(props.sub_score_env * 100).toFixed(0)}점</div>
        <div class="metric-sub">보도폭 ${props.width_m}m · 경사도 ${props.slope_pct}%</div>
      </div>
      <div class="metric-box">
        <div class="metric-title">② 6~12m 골든존 쾌적밀도 (${(weights.pop * 100).toFixed(1)}%)</div>
        <div class="metric-val">${(props.sub_score_pop * 100).toFixed(0)}점</div>
        <div class="metric-sub">이격 ${props.density_dist_m}m (${props.pop_detail?.status || '최적'})</div>
      </div>
      <div class="metric-box">
        <div class="metric-title">③ 로컬 콘텐츠 & 이벤트 (${(weights.eve * 100).toFixed(1)}%)</div>
        <div class="metric-val">${(props.sub_score_eve * 100).toFixed(0)}점</div>
        <div class="metric-sub">행사지수 ${(props.event_freq * 100).toFixed(0)}% · 카페 ${props.cafe_interval_m}m간격</div>
      </div>
      <div class="metric-box">
        <div class="metric-title">④ 초역세권 대중교통 (${(weights.tra * 100).toFixed(1)}%)</div>
        <div class="metric-val">${(props.sub_score_tra * 100).toFixed(0)}점</div>
        <div class="metric-sub">최단 역/정류장 도보 ${props.transit_walk_min}분</div>
      </div>
    </div>

    <h4 class="detail-section-title">거리 태그 & 진행 이벤트</h4>
    <div class="events-list-wrap">
      <div style="font-size: 0.75rem; font-weight: 700; color: var(--primary-dark); margin-bottom: 6px;">
        ${props.highlight_tag || '#산책로'}
      </div>
      <ul>
        ${eventsHtml || '<li>정기 로컬 플리마켓 및 문화 행사 진행</li>'}
      </ul>
    </div>
  `;

  modal.style.display = 'flex';
}

function closeModal() {
  document.getElementById('detail-modal').style.display = 'none';
}
