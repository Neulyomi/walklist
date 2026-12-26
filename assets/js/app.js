/**
 * WalkList v3 - Naver Map V5 Mobile-First & Desktop Client Controller
 * - True visible-canvas bounds TOP 5 filtering
 * - Refined polygons + Entry/Spot 2-stage map pins (5.0m Congestion Protection Cap)
 * - 6~12m Golden Zone visual gauge + Color-coded 4-metric strength/weakness bars
 * - Real On/Off Walk Layer mode + DataLab Search vs Walkability comparison tab
 */

(function () {
  const {
    PRESET_CONFIGS,
    MOOD_ORDER,
    THEME_LABELS,
    GRADE_META,
    DATALAB_BENCHMARK,
    WalkEngine,
    trackWalklistEvent
  } = window.WalkListEngine;

  const STORAGE_KEYS = {
    saved: 'walklist_saved_streets'
  };

  const SORT_SHORT_LABELS = {
    score_desc: '추천',
    pop_desc: '여유간격',
    env_desc: '도보 환경',
    length_desc: '산책길이'
  };

  const STATE = {
    map: null,
    mapLoaded: false,
    mapStyleMode: 'standard',
    mapFontStack: ['Noto Sans Regular'],
    walkLayerVisible: true,
    regionsIndex: null,
    currentRegion: 'seoul',
    cachedRegions: {},
    currentGeojson: null,
    activePreset: 'balanced',
    activeCategory: 'all',
    searchQuery: '',
    sortOption: 'score_desc',
    selectedId: null,
    hoveredId: null,
    activeTab: 'list',
    compareMode: 'swing', // 'swing' | 'datalab'
    datalabScope: 'featured', // 'featured' (6곳) | 'all' (12곳)
    sheetSnap: 'half',
    pcCollapsed: false,
    isSelectingFocus: false,
    isFlyingRegion: false,
    pendingResearchRegion: null,
    lastTop5Ids: '',
    lastTopIdsKey: '',
    topMarkers: [],
    contextMarkers: [],
    hoverMarker: null,
    mapTimeoutTimer: null,
    savedIds: new Set()
  };

  // ============================================================================
  // Helpers: Storage, Toast, URL Sync, Top-Layer Animation, Viewport Geometry
  // ============================================================================
  function loadStoredSets() {
    try {
      const savedObj = JSON.parse(localStorage.getItem(STORAGE_KEYS.saved) || '{}');
      STATE.savedIds = new Set(Object.keys(savedObj).filter((k) => savedObj[k]));
    } catch (_) {
      STATE.savedIds = new Set();
    }
    syncSavedBadges();
  }

  function persistSet(key, set) {
    const obj = {};
    set.forEach((id) => { obj[id] = true; });
    try {
      localStorage.setItem(key, JSON.stringify(obj));
    } catch (_) {}
  }

  function syncSavedBadges() {
    const count = STATE.savedIds.size;
    ['mobile-saved-badge', 'pc-saved-badge'].forEach((id) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.textContent = count > 99 ? '99+' : String(count);
      el.hidden = count === 0;
    });
  }

  function showToast(msg) {
    let toast = document.getElementById('walklist-toast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'walklist-toast';
      toast.className = 'walklist-toast';
      toast.setAttribute('role', 'status');
      toast.setAttribute('aria-live', 'polite');
      const host = document.getElementById('app-shell') || document.body;
      host.appendChild(toast);
    }
    toast.textContent = msg;
    toast.classList.add('visible');
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => {
      toast.classList.remove('visible');
    }, 2200);
  }

  function syncUrlState() {
    try {
      const url = new URL(window.location.href);
      if (STATE.currentRegion && STATE.currentRegion !== 'seoul') url.searchParams.set('region', STATE.currentRegion);
      else url.searchParams.delete('region');

      if (STATE.activePreset && STATE.activePreset !== 'balanced') url.searchParams.set('mood', STATE.activePreset);
      else url.searchParams.delete('mood');

      if (STATE.selectedId) url.searchParams.set('street', STATE.selectedId);
      else url.searchParams.delete('street');

      window.history.replaceState(null, '', url.toString());
    } catch (_) {}
  }

  function scrollChipIntoView(chipEl) {
    if (!chipEl || chipEl.offsetParent === null) return;
    try {
      chipEl.scrollIntoView({ block: 'nearest', inline: 'nearest', container: 'nearest' });
    } catch (_) {
      chipEl.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    }
  }

  function initHorizontalScrollHints() {
    if (window.CSS?.supports?.('animation-timeline', 'scroll()')) return;
    document.querySelectorAll('.mood-chips-scroll, .theme-chips-row').forEach((scroller) => {
      const [first, last] = [scroller.firstElementChild, scroller.lastElementChild];
      if (!first || !last || typeof IntersectionObserver !== 'function') return;
      const observer = new IntersectionObserver((entries) => {
        for (const { target, intersectionRatio } of entries) {
          scroller.classList.toggle(target === first ? 'more-start' : 'more-end', intersectionRatio < 1);
        }
      }, { root: scroller, threshold: 1, rootMargin: '1px' });
      observer.observe(first);
      observer.observe(last);
    });
  }

  let supportsDisplayTransition;
  function canTransitionDisplay() {
    if (supportsDisplayTransition !== undefined) return supportsDisplayTransition;
    if (!window.CSS?.supports?.('transition-behavior', 'allow-discrete') || !document.body) {
      return false;
    }
    const probe = document.createElement('div');
    probe.style.cssText = 'transition: display 1s allow-discrete !important; display: block;';
    document.body.appendChild(probe);
    getComputedStyle(probe).display;
    probe.style.display = 'none';
    supportsDisplayTransition = getComputedStyle(probe).display === 'block';
    probe.remove();
    return supportsDisplayTransition;
  }

  function supportsTopLayerExit() {
    return window.CSS?.supports?.('overlay', 'auto') && canTransitionDisplay();
  }

  async function closeTopLayer(element) {
    if (!element || !element.hasAttribute('open')) return;
    if (!supportsTopLayerExit()) {
      element.setAttribute('data-closing', '');
      const animations = typeof element.getAnimations === 'function'
        ? element.getAnimations({ subtree: true })
        : [];
      if (animations.length > 0) {
        await Promise.race([
          Promise.allSettled(animations.map((a) => a.finished)),
          new Promise((r) => setTimeout(r, 1000))
        ]);
      }
      if (!element.hasAttribute('data-closing')) return;
      element.removeAttribute('data-closing');
    }
    if (typeof element.close === 'function') element.close();
    else element.removeAttribute('open');
  }

  function isDesktop() {
    return window.innerWidth >= 768;
  }

  function isWideDesktop() {
    return window.innerWidth >= 1100;
  }

  // 21개 실제 사용 아이콘만 인라인 SVG로 경량화 (외부 1.2MB lucide CDN 의존성 완전 제거)
  const LUCIDE_ICONS = {
    'arrow-left-right': '<path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/>',
    'chevron-left': '<path d="m15 18-6-6 6-6"/>',
    'chevron-right': '<path d="m9 18 6-6-6-6"/>',
    'coffee': '<path d="M10 2v2"/><path d="M14 2v2"/><path d="M16 8a1 1 0 0 1 1 1v8a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1h14a4 4 0 1 1 0 8h-1"/><path d="M6 2v2"/>',
    'compass': '<path d="m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z"/><circle cx="12" cy="12" r="10"/>',
    'footprints': '<path d="M4 16v-2.38C4 11.5 2.97 10.5 3 8c.03-2.72 1.49-6 4.5-6C9.37 2 10 3.8 10 5.5c0 3.11-2 5.66-2 8.68V16a2 2 0 1 1-4 0Z"/><path d="M20 20v-2.38c0-2.12 1.03-3.12 1-5.62-.03-2.72-1.49-6-4.5-6C14.63 6 14 7.8 14 9.5c0 3.11 2 5.66 2 8.68V20a2 2 0 1 0 4 0Z"/><path d="M16 17h4"/><path d="M4 13h4"/>',
    'layers': '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    'list': '<path d="M3 12h.01"/><path d="M3 18h.01"/><path d="M3 6h.01"/><path d="M8 12h13"/><path d="M8 18h13"/><path d="M8 6h13"/>',
    'locate-fixed': '<line x1="2" x2="5" y1="12" y2="12"/><line x1="19" x2="22" y1="12" y2="12"/><line x1="12" x2="12" y1="2" y2="5"/><line x1="12" x2="12" y1="19" y2="22"/><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="3"/>',
    'map': '<path d="M14.106 5.553a2 2 0 0 0 1.788 0l3.659-1.83A1 1 0 0 1 21 4.619v12.764a1 1 0 0 1-.553.894l-4.553 2.277a2 2 0 0 1-1.788 0l-4.212-2.106a2 2 0 0 0-1.788 0l-3.659 1.83A1 1 0 0 1 3 19.381V6.618a1 1 0 0 1 .553-.894l4.553-2.277a2 2 0 0 1 1.788 0z"/><path d="M15 5.764v15"/><path d="M9 3.236v15"/>',
    'map-pin': '<path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>',
    'minus': '<path d="M5 12h14"/>',
    'navigation': '<polygon points="3 11 22 2 13 21 11 13 3 11"/>',
    'plus': '<path d="M5 12h14"/><path d="M12 5v14"/>',
    'rotate-cw': '<path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/>',
    'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    'share-2': '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" x2="15.42" y1="13.51" y2="17.49"/><line x1="15.41" x2="8.59" y1="6.51" y2="10.49"/>',
    'sliders-horizontal': '<line x1="21" x2="14" y1="4" y2="4"/><line x1="10" x2="3" y1="4" y2="4"/><line x1="21" x2="12" y1="12" y2="12"/><line x1="8" x2="3" y1="12" y2="12"/><line x1="21" x2="16" y1="20" y2="20"/><line x1="12" x2="3" y1="20" y2="20"/><line x1="14" x2="14" y1="2" y2="6"/><line x1="8" x2="8" y1="10" y2="14"/><line x1="16" x2="16" y1="18" y2="22"/>',
    'star': '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    'trees': '<path d="M10 10v.2A3 3 0 0 1 8.9 16H5a3 3 0 0 1-1-5.8V10a3 3 0 0 1 6 0Z"/><path d="M7 16v6"/><path d="M13 19v3"/><path d="M12 19h8.3a1 1 0 0 0 .7-1.7L18 14h.3a1 1 0 0 0 .7-1.7L16 9h.2a1 1 0 0 0 .8-1.7L13 3l-1.4 1.5"/>',
    'x': '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'
  };

  function refreshIcons(root = document) {
    const scope = root && root.querySelectorAll ? root : document;
    scope.querySelectorAll('[data-lucide]').forEach((el) => {
      const name = el.getAttribute('data-lucide');
      const inner = LUCIDE_ICONS[name];
      if (!inner) return;
      if (el.tagName.toLowerCase() === 'svg') {
        if (el.dataset.renderedIcon !== name) {
          el.innerHTML = inner;
          el.dataset.renderedIcon = name;
        }
        return;
      }
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.setAttribute('viewBox', '0 0 24 24');
      svg.setAttribute('width', '20');
      svg.setAttribute('height', '20');
      svg.setAttribute('fill', 'none');
      svg.setAttribute('stroke', 'currentColor');
      svg.setAttribute('stroke-width', '2');
      svg.setAttribute('stroke-linecap', 'round');
      svg.setAttribute('stroke-linejoin', 'round');
      svg.setAttribute('data-lucide', name);
      svg.dataset.renderedIcon = name;
      if (el.id) svg.id = el.id;
      const cls = el.getAttribute('class');
      svg.setAttribute('class', cls ? `lucide lucide-${name} ${cls}` : `lucide lucide-${name}`);
      if (el.hasAttribute('aria-hidden')) svg.setAttribute('aria-hidden', el.getAttribute('aria-hidden'));
      svg.innerHTML = inner;
      el.replaceWith(svg);
    });
  }

  /**
   * 실제 UI(모바일 바텀시트/상단바, PC 레일/패널/상세블레이드)에 가려지지 않은
   * 순수 가시 지도 캔버스의 픽셀 사각형 반환
   */
  function getVisibleCanvasRect() {
    const w = window.innerWidth;
    const h = window.innerHeight;
    if (isDesktop()) {
      const panelEdge = STATE.pcCollapsed ? 63 : 443;
      const bladeOpen = isWideDesktop() && Boolean(STATE.selectedId);
      const left = bladeOpen ? Math.min(w - 180, panelEdge + 384) : panelEdge;
      return { left, top: 60, right: w - 52, bottom: h - 24 };
    }
    const sheetEl = document.getElementById('main-panel');
    const sheetTop = sheetEl ? sheetEl.getBoundingClientRect().top : Math.round(h * 0.50);
    const top = 104;
    const bottom = Math.max(top + 90, sheetTop - 8);
    return { left: 8, top, right: w - 8, bottom };
  }

  function getVisibleMapBounds() {
    if (!STATE.map || !STATE.mapLoaded) return null;
    try {
      const r = getVisibleCanvasRect();
      const sw = STATE.map.unproject([r.left, r.bottom]);
      const ne = STATE.map.unproject([r.right, r.top]);
      return {
        west: Math.min(sw.lng, ne.lng),
        east: Math.max(sw.lng, ne.lng),
        south: Math.min(sw.lat, ne.lat),
        north: Math.max(sw.lat, ne.lat)
      };
    } catch (_) {
      return null;
    }
  }

  // ============================================================================
  // Initialization
  // ============================================================================
  document.addEventListener('DOMContentLoaded', async () => {
    loadStoredSets();
    applyUrlParams();
    bindUIEvents();
    initHorizontalScrollHints();
    initBottomSheetDrag();

    await loadRegionsIndex();
    await loadRegionData(STATE.currentRegion, { autoFitMap: false });

    initMap();
    refreshIcons();
  });

  function applyUrlParams() {
    const params = new URLSearchParams(window.location.search);
    const region = params.get('region');
    const mood = params.get('mood');
    const street = params.get('street');
    if (region) STATE.currentRegion = region;
    if (mood && PRESET_CONFIGS[mood]) STATE.activePreset = mood;
    if (street) STATE.pendingDeepLinkStreet = street;
  }

  // ============================================================================
  // UI Event Bindings
  // ============================================================================
  function bindUIEvents() {
    // 1. Mood chips
    document.querySelectorAll('[data-preset]').forEach((btn) => {
      btn.addEventListener('click', () => {
        if (!STATE.walkLayerVisible) toggleWalkLayer();
        applyPreferencePreset(btn.dataset.preset);
      });
    });

    // 2. Walk Layer On/Off Toggle (includes standby banner button)
    document.querySelectorAll('[data-action="toggle-layer"], #btn-pc-layer').forEach((btn) => {
      btn.addEventListener('click', () => toggleWalkLayer());
    });

    // 3. Region selects (Mobile + PC synced)
    [document.getElementById('mobile-region-select'), document.getElementById('pc-region-select')]
      .filter(Boolean)
      .forEach((sel) => {
        sel.addEventListener('change', (e) => switchRegion(e.target.value, 'select'));
      });

    // 4. Search inputs (Mobile + PC synced, IME-safe Enter jump & cross-region lookup)
    const mSearch = document.getElementById('mobile-street-search');
    const pSearch = document.getElementById('pc-street-search');
    const mForm = document.getElementById('mobile-search-form');
    const pForm = document.getElementById('pc-search-form');
    const mClear = document.getElementById('mobile-search-clear');
    const pClear = document.getElementById('pc-search-clear');
    let searchTimer = null;

    function matchesQuery(p, q) {
      return (
        (p.street_name && p.street_name.toLowerCase().includes(q)) ||
        (p.dong_name && p.dong_name.toLowerCase().includes(q)) ||
        (p.vibe_desc && p.vibe_desc.toLowerCase().includes(q)) ||
        (p.highlight_tag && p.highlight_tag.toLowerCase().includes(q))
      );
    }

    function updateSearchQuery(val, sourceEl) {
      STATE.searchQuery = val.trim().toLowerCase();
      if (mSearch && sourceEl !== mSearch) mSearch.value = val;
      if (pSearch && sourceEl !== pSearch) pSearch.value = val;
      const hasText = val.trim().length > 0;
      if (mClear) mClear.hidden = !hasText;
      if (pClear) pClear.hidden = !hasText;

      if (!STATE.walkLayerVisible && hasText) toggleWalkLayer();
      if (STATE.activeTab !== 'list') switchPanelTab('list');
      renderStreetList();

      clearTimeout(searchTimer);
      if (STATE.searchQuery.length >= 2) {
        searchTimer = setTimeout(() => {
          trackWalklistEvent('search_keyword', {
            keyword: STATE.searchQuery,
            region: STATE.currentRegion
          });
        }, 500);
      }
    }

    async function submitStreetSearch(sourceInput) {
      const raw = (sourceInput?.value ?? STATE.searchQuery ?? '').trim();
      if (!raw) return;
      updateSearchQuery(raw, sourceInput);

      const localMatches = getFilteredFeatures();
      if (localMatches.length > 0) {
        if (!isDesktop()) sourceInput?.blur();
        selectStreet(localMatches[0].properties.id, false);
        return;
      }

      // 현재 권역에 없으면 전국 타 권역에서 검색해 자동 이동
      const q = raw.toLowerCase();
      const regionCodes = Object.keys(STATE.regionsIndex?.regions || {});
      for (const code of regionCodes) {
        if (code === STATE.currentRegion) continue;
        if (!STATE.cachedRegions[code]) {
          try {
            const res = await fetch(`data/regions/${code}.geojson`);
            if (res.ok) {
              STATE.cachedRegions[code] = await res.json();
              recalculateGeojson(STATE.cachedRegions[code], PRESET_CONFIGS[STATE.activePreset].weights);
            }
          } catch (_) {}
        }
        const hit = STATE.cachedRegions[code]?.features?.find((f) => matchesQuery(f.properties, q));
        if (hit) {
          if (!isDesktop()) sourceInput?.blur();
          const rName = STATE.regionsIndex.regions[code]?.short_name || STATE.regionsIndex.regions[code]?.name_ko || code;
          await switchRegion(code, 'cross_region_search');
          selectStreet(hit.properties.id, false);
          showToast(`${rName} 권역에서 '${hit.properties.street_name}'을 찾았어요`);
          return;
        }
      }

      showToast('일치하는 산책길을 찾지 못했어요');
    }

    [mSearch, pSearch].filter(Boolean).forEach((inp) => {
      let lastCompositionEndAt = null;
      inp.addEventListener('compositionend', (event) => {
        lastCompositionEndAt = event.timeStamp;
      });
      inp.addEventListener('input', (e) => updateSearchQuery(e.target.value, inp));
      inp.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && inp.value) {
          event.preventDefault();
          event.stopPropagation();
          updateSearchQuery('', null);
          return;
        }
        if (event.key === 'Enter') {
          event.preventDefault();
          if (event.isComposing || event.keyCode === 229) return;
          if (lastCompositionEndAt !== null && Math.abs(event.timeStamp - lastCompositionEndAt) < 50) return;
          submitStreetSearch(inp);
        }
      });
      inp.addEventListener('focus', () => {
        if (!isDesktop() && STATE.sheetSnap === 'peek' && STATE.walkLayerVisible) {
          setSheetSnap('half');
        }
      });
    });

    [
      [mForm, mSearch],
      [pForm, pSearch]
    ].forEach(([formEl, inputEl]) => {
      formEl?.addEventListener('submit', (event) => {
        event.preventDefault();
        submitStreetSearch(inputEl);
      });
    });

    [mClear, pClear].filter(Boolean).forEach((btn) => {
      btn.addEventListener('click', () => updateSearchQuery('', null));
    });

    document.getElementById('btn-active-filter-reset')?.addEventListener('click', () => {
      resetListFilters({ refitMap: false });
    });

    // 5. Category theme chips
    document.querySelectorAll('#category-pills .theme-chip').forEach((chip) => {
      chip.addEventListener('click', () => {
        STATE.activeCategory = chip.dataset.cat;
        document.querySelectorAll('#category-pills .theme-chip').forEach((c) => {
          const active = c === chip;
          c.classList.toggle('active', active);
          c.setAttribute('aria-pressed', active ? 'true' : 'false');
        });
        scrollChipIntoView(chip);
        renderStreetList();
      });
    });

    // 6. Sort select
    document.getElementById('sort-select')?.addEventListener('change', (e) => {
      STATE.sortOption = e.target.value;
      renderStreetList();
    });

    // 7. Navigation Tabs
    document.querySelectorAll('.bottom-tab-btn[data-tab], .pc-rail-btn[data-tab]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;
        if (tab === 'formula') {
          openFormulaModal();
          return;
        }
        if (!STATE.walkLayerVisible) toggleWalkLayer();
        switchPanelTab(tab);
        if (!isDesktop() && STATE.sheetSnap === 'peek') {
          setSheetSnap('half');
        }
      });
    });

    document.getElementById('btn-pc-home')?.addEventListener('click', () => {
      if (!STATE.walkLayerVisible) toggleWalkLayer();
      switchPanelTab('list');
      closeDetail();
      if (STATE.pcCollapsed) togglePcCollapse(false);
    });

    // 8. Compare Segmented Toggle (타입별 변화 큰 곳 / 인기 검색지 실제 평가) with ARIA Tablist Keyboard Nav
    const compareTabs = Array.from(document.querySelectorAll('.compare-seg-btn'));
    function setCompareMode(mode, { focusTab = false } = {}) {
      STATE.compareMode = mode;
      const panel = document.getElementById('compare-list');
      compareTabs.forEach((b) => {
        const active = b.dataset.compareMode === mode;
        b.setAttribute('aria-selected', active ? 'true' : 'false');
        b.setAttribute('tabindex', active ? '0' : '-1');
        if (active && panel && b.id) panel.setAttribute('aria-labelledby', b.id);
        if (active && focusTab) b.focus();
      });
      renderCompareList();
    }

    compareTabs.forEach((btn, idx) => {
      btn.addEventListener('click', () => setCompareMode(btn.dataset.compareMode));
      btn.addEventListener('keydown', (e) => {
        if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) return;
        e.preventDefault();
        let nextIdx = idx;
        if (e.key === 'ArrowRight') nextIdx = (idx + 1) % compareTabs.length;
        else if (e.key === 'ArrowLeft') nextIdx = (idx - 1 + compareTabs.length) % compareTabs.length;
        else if (e.key === 'Home') nextIdx = 0;
        else if (e.key === 'End') nextIdx = compareTabs.length - 1;
        setCompareMode(compareTabs[nextIdx].dataset.compareMode, { focusTab: true });
      });
    });

    // 9. PC Panel Collapse Tab
    document.getElementById('btn-pc-collapse')?.addEventListener('click', () => togglePcCollapse());

    // 10. Mobile sheet quick toggle button
    document.getElementById('btn-sheet-toggle')?.addEventListener('click', () => {
      setSheetSnap(STATE.sheetSnap === 'peek' ? 'half' : 'peek');
    });

    // 11. Detail close & back buttons
    document.getElementById('btn-detail-back')?.addEventListener('click', closeDetail);
    document.getElementById('btn-detail-close')?.addEventListener('click', () => {
      closeDetail();
      if (!isDesktop()) setSheetSnap('peek');
    });
    document.getElementById('btn-blade-close')?.addEventListener('click', closeDetail);

    // 12. GPS & Map Controls
    document.getElementById('btn-mobile-gps')?.addEventListener('click', triggerGPSLocation);
    document.getElementById('btn-pc-gps')?.addEventListener('click', triggerGPSLocation);
    document.getElementById('btn-zoom-in')?.addEventListener('click', () => STATE.map?.zoomIn({ duration: 240 }));
    document.getElementById('btn-zoom-out')?.addEventListener('click', () => STATE.map?.zoomOut({ duration: 240 }));
    document.getElementById('btn-reset-north')?.addEventListener('click', () => STATE.map?.resetNorthPitch({ duration: 300 }));

    // 13. Map Style Toggle
    document.querySelectorAll('.map-type-btn').forEach((btn) => {
      btn.addEventListener('click', () => switchMapStyle(btn.dataset.mapstyle));
    });

    // 14. Remote Area Research Button
    document.getElementById('btn-research-area')?.addEventListener('click', async () => {
      if (!STATE.pendingResearchRegion) return;
      const target = STATE.pendingResearchRegion;
      document.getElementById('btn-research-area').hidden = true;
      STATE.pendingResearchRegion = null;
      await switchRegion(target, 'research_button');
    });

    // 15. Retry Map Button
    document.getElementById('btn-map-retry')?.addEventListener('click', () => {
      document.getElementById('map-fallback').style.display = 'none';
      document.getElementById('map-skeleton').classList.remove('hidden');
      initMap();
    });

    // 16. Formula Modal (<dialog> with light-dismiss & smooth top-layer exit fallback)
    document.getElementById('btn-mobile-formula')?.addEventListener('click', openFormulaModal);
    document.getElementById('btn-close-formula')?.addEventListener('click', closeFormulaModal);
    const modal = document.getElementById('formula-modal');
    if (modal) {
      modal.addEventListener('cancel', (event) => {
        event.preventDefault();
        closeFormulaModal();
      });
      if (!('closedBy' in HTMLDialogElement.prototype)) {
        modal.addEventListener('click', (e) => {
          if (e.target !== modal) return;
          const rect = modal.getBoundingClientRect();
          const inside = (
            rect.top <= e.clientY && e.clientY <= rect.top + rect.height &&
            rect.left <= e.clientX && e.clientX <= rect.left + rect.width
          );
          if (!inside) closeFormulaModal();
        });
      }
    }

    // 17. Delegated clicks & bidirectional List <-> Map hover sync
    document.getElementById('street-list')?.addEventListener('click', handleListClick);
    document.getElementById('saved-list')?.addEventListener('click', handleListClick);
    document.getElementById('compare-list')?.addEventListener('click', handleCompareClick);
    document.getElementById('detail-content-inline')?.addEventListener('click', handleDetailClick);
    document.getElementById('detail-content-blade')?.addEventListener('click', handleDetailClick);

    ['street-list', 'saved-list', 'compare-list'].forEach((cid) => {
      const listEl = document.getElementById(cid);
      if (!listEl) return;
      listEl.addEventListener('pointerover', (e) => {
        if (e.pointerType === 'touch') return;
        const card = e.target.closest('[data-id]');
        if (card?.dataset.id) setHoveredStreet(card.dataset.id, { fromMap: false });
      });
      listEl.addEventListener('pointerleave', () => {
        setHoveredStreet(null, { fromMap: false });
      });
    });

    window.addEventListener('resize', () => {
      if (STATE.selectedId) renderActiveDetailView();
      if (STATE.mapLoaded) renderStreetList();
    });
  }

  function openFormulaModal() {
    const modal = document.getElementById('formula-modal');
    if (!modal) return;
    modal.removeAttribute('data-closing');
    if (typeof modal.showModal === 'function') {
      if (!modal.open) modal.showModal();
    } else {
      modal.setAttribute('open', '');
    }
    refreshIcons();
  }

  function closeFormulaModal() {
    const modal = document.getElementById('formula-modal');
    if (!modal) return;
    closeTopLayer(modal);
  }

  // ============================================================================
  // Bottom Sheet Drag & Snap Controller
  // ============================================================================
  function setSheetSnap(snap) {
    STATE.sheetSnap = snap;
    const shell = document.getElementById('app-shell');
    if (shell) {
      shell.style.removeProperty('--sheet-h');
      shell.dataset.snap = snap;
    }
    const label = document.getElementById('sheet-toggle-label');
    const iconEl = document.querySelector('#btn-sheet-toggle i, #btn-sheet-toggle svg');
    if (label) {
      label.textContent = snap === 'peek' ? '목록보기 (TOP 5)' : '지도보기';
    }
    if (iconEl) {
      iconEl.setAttribute('data-lucide', snap === 'peek' ? 'list' : 'map');
      refreshIcons();
    }
    // 시트 높이가 바뀌면 가시 지도 범위가 변하므로 트랜지션 후 TOP 5 재계산
    if (!isDesktop() && STATE.mapLoaded && STATE.walkLayerVisible) {
      setTimeout(() => renderStreetList(), 300);
    }
  }

  function initBottomSheetDrag() {
    const grabBar = document.getElementById('sheet-grab-bar');
    const shell = document.getElementById('app-shell');
    const sheet = document.getElementById('main-panel');
    if (!grabBar || !shell || !sheet) return;

    let startY = 0;
    let startHeight = 0;
    let moved = false;

    grabBar.addEventListener('pointerdown', (e) => {
      if (isDesktop() || !STATE.walkLayerVisible) return;
      startY = e.clientY;
      startHeight = sheet.getBoundingClientRect().height;
      moved = false;
      shell.classList.add('dragging');
      grabBar.setPointerCapture(e.pointerId);
    });

    grabBar.addEventListener('pointermove', (e) => {
      if (!shell.classList.contains('dragging')) return;
      const dy = startY - e.clientY;
      if (Math.abs(dy) > 4) moved = true;
      const maxH = window.innerHeight - 130;
      const nextH = Math.max(106, Math.min(maxH, startHeight + dy));
      shell.style.setProperty('--sheet-h', `${nextH}px`);
    });

    function finishDrag() {
      if (!shell.classList.contains('dragging')) return;
      shell.classList.remove('dragging');
      const currentH = sheet.getBoundingClientRect().height;
      shell.style.removeProperty('--sheet-h');

      if (!moved) {
        const nextSnap = STATE.sheetSnap === 'peek' ? 'half' : (STATE.sheetSnap === 'half' ? 'full' : 'half');
        setSheetSnap(nextSnap);
        return;
      }

      const ratio = currentH / window.innerHeight;
      if (ratio < 0.24) setSheetSnap('peek');
      else if (ratio > 0.64) setSheetSnap('full');
      else setSheetSnap('half');
    }

    grabBar.addEventListener('pointerup', finishDrag);
    grabBar.addEventListener('pointercancel', finishDrag);
    grabBar.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        setSheetSnap(STATE.sheetSnap === 'peek' ? 'half' : (STATE.sheetSnap === 'half' ? 'full' : 'peek'));
      }
    });
  }

  function togglePcCollapse(forceState = null) {
    STATE.pcCollapsed = forceState !== null ? forceState : !STATE.pcCollapsed;
    const shell = document.getElementById('app-shell');
    const btn = document.getElementById('btn-pc-collapse');
    shell?.classList.toggle('pc-collapsed', STATE.pcCollapsed);
    btn?.setAttribute('aria-expanded', STATE.pcCollapsed ? 'false' : 'true');
    btn?.setAttribute('aria-label', STATE.pcCollapsed ? '패널 펼치기' : '패널 접기');
    setTimeout(() => { if (STATE.mapLoaded) renderStreetList(); }, 300);
  }

  // ============================================================================
  // Panel Tabs
  // ============================================================================
  function switchPanelTab(tab) {
    STATE.activeTab = tab;
    if (STATE.pcCollapsed && isDesktop()) togglePcCollapse(false);

    document.querySelectorAll('.bottom-tab-btn[data-tab], .pc-rail-btn[data-tab]').forEach((b) => {
      const isActive = b.dataset.tab === tab;
      b.classList.toggle('active', isActive);
      if (isActive) b.setAttribute('aria-current', 'page');
      else b.removeAttribute('aria-current');
    });

    showPanelView(tab);
    if (tab === 'saved') renderSavedList();
    if (tab === 'compare') renderCompareList();
  }

  function showPanelView(viewName) {
    const viewMap = {
      list: 'panel-list-view',
      detail: 'panel-detail-view',
      saved: 'panel-saved-view',
      compare: 'panel-compare-view'
    };
    document.querySelectorAll('.sheet-panel .panel-view').forEach((sec) => {
      sec.classList.toggle('active', sec.id === viewMap[viewName]);
    });
  }

  // ============================================================================
  // Region Data Loading & Scoring
  // ============================================================================
  async function loadRegionsIndex() {
    try {
      const res = await fetch('data/regions/index.json');
      if (!res.ok) throw new Error('index.json load failed');
      STATE.regionsIndex = await res.json();
      populateRegionSelects(STATE.regionsIndex.regions);
    } catch (err) {
      console.error('권역 인덱스 로딩 오류:', err);
    }
  }

  function populateRegionSelects(regions) {
    if (!regions) return;
    const mSel = document.getElementById('mobile-region-select');
    const pSel = document.getElementById('pc-region-select');

    if (mSel) {
      mSel.innerHTML = '';
      for (const [code, info] of Object.entries(regions)) {
        const opt = document.createElement('option');
        opt.value = code;
        opt.textContent = info.short_name || info.name_ko;
        if (code === STATE.currentRegion) opt.selected = true;
        mSel.appendChild(opt);
      }
    }
    if (pSel) {
      pSel.innerHTML = '';
      for (const [code, info] of Object.entries(regions)) {
        const opt = document.createElement('option');
        opt.value = code;
        opt.textContent = `${info.short_name || info.name_ko} (${info.count})`;
        if (code === STATE.currentRegion) opt.selected = true;
        pSel.appendChild(opt);
      }
    }
  }

  async function loadRegionData(sidoCode, options = { autoFitMap: true }) {
    if (!STATE.cachedRegions[sidoCode]) {
      try {
        const res = await fetch(`data/regions/${sidoCode}.geojson`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        STATE.cachedRegions[sidoCode] = await res.json();
      } catch (err) {
        console.error(`권역 ${sidoCode} 로딩 실패:`, err);
        showToast('지역 데이터를 불러오지 못했습니다.');
        return null;
      }
    }

    const geojson = STATE.cachedRegions[sidoCode];
    STATE.currentGeojson = geojson;

    const cfg = PRESET_CONFIGS[STATE.activePreset] || PRESET_CONFIGS.balanced;
    recalculateGeojson(geojson, cfg.weights);
    syncMoodChipsUI();

    if (STATE.mapLoaded) {
      STATE.lastTopIdsKey = '';
      pushMapData();
      if (options.autoFitMap !== false) flyToRegion(sidoCode);
    }

    renderStreetList();
    if (STATE.activeTab === 'compare') renderCompareList();

    if (STATE.pendingDeepLinkStreet) {
      const targetId = STATE.pendingDeepLinkStreet;
      STATE.pendingDeepLinkStreet = null;
      const found = geojson.features.find((f) => f.properties.id === targetId);
      if (found) selectStreet(targetId, false);
    }

    return geojson;
  }

  function recalculateGeojson(geojson, weights) {
    if (!geojson?.features) return;
    geojson.features.forEach((f) => {
      const p = f.properties;
      const ev = WalkEngine.evaluate(p, weights);
      p.score_100 = ev.score100;
      p.score_precise = ev.scorePrecise;
      p.grade = ev.grade;
      p.grade_label = ev.gradeLabel;
      p.vibe = ev.vibe;
      p.is_top5 = false;
    });
  }

  async function switchRegion(sidoCode, triggerSource = 'select') {
    if (!STATE.regionsIndex?.regions[sidoCode]) return;
    STATE.currentRegion = sidoCode;
    STATE.selectedId = null;
    closeDetail();

    ['mobile-region-select', 'pc-region-select'].forEach((id) => {
      const el = document.getElementById(id);
      if (el && el.value !== sidoCode) el.value = sidoCode;
    });

    const meta = STATE.regionsIndex.regions[sidoCode];
    const geojson = await loadRegionData(sidoCode, { autoFitMap: true });
    syncUrlState();

    trackWalklistEvent('region_filter_change', {
      region_code: sidoCode,
      region_name: meta.name_ko,
      street_count: geojson ? geojson.features.length : 0,
      trigger_source: triggerSource
    });
  }

  function getRegionCameraPadding() {
    if (isDesktop()) {
      const leftPad = STATE.pcCollapsed ? 72 : 452;
      return { top: 64, bottom: 32, left: leftPad, right: 56 };
    }
    return {
      top: 108,
      bottom: Math.round(window.innerHeight * 0.45),
      left: 16,
      right: 16
    };
  }

  function flyToRegion(sidoCode) {
    const meta = STATE.regionsIndex?.regions[sidoCode];
    if (!meta || !STATE.map || !STATE.mapLoaded) return;
    STATE.isFlyingRegion = true;
    STATE.map.flyTo({
      center: meta.center,
      zoom: isDesktop() ? (meta.default_zoom || 12.2) : Math.max(11.4, (meta.default_zoom || 12.2) - 0.5),
      padding: getRegionCameraPadding(),
      speed: 1.35,
      essential: true
    });
  }

  // ============================================================================
  // Mood Preset & True On/Off Walk Layer Controls
  // ============================================================================
  function syncMoodChipsUI() {
    const cfg = PRESET_CONFIGS[STATE.activePreset] || PRESET_CONFIGS.balanced;
    document.querySelectorAll('[data-preset]').forEach((btn) => {
      const active = btn.dataset.preset === STATE.activePreset;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      if (active) scrollChipIntoView(btn);
    });
    const descEl = document.getElementById('preset-active-desc');
    if (descEl) descEl.textContent = cfg.shortLabel;
  }

  function applyPreferencePreset(presetKey) {
    if (!PRESET_CONFIGS[presetKey]) return;
    STATE.activePreset = presetKey;
    const cfg = PRESET_CONFIGS[presetKey];

    syncMoodChipsUI();
    Object.values(STATE.cachedRegions).forEach((g) => recalculateGeojson(g, cfg.weights));

    STATE.lastTopIdsKey = '';
    pushMapData();
    renderStreetList();
    if (STATE.activeTab === 'compare') renderCompareList();
    if (STATE.activeTab === 'saved') renderSavedList();
    if (STATE.selectedId) {
      updateSelectedMapVisuals(STATE.selectedId);
      renderActiveDetailView();
    }
    syncUrlState();

    trackWalklistEvent('preset_click', {
      preset_id: presetKey,
      preset_label: cfg.label,
      weights_env: cfg.weights.env,
      weights_pop: cfg.weights.pop,
      weights_eve: cfg.weights.eve,
      weights_tra: cfg.weights.tra
    });
  }

  function toggleWalkLayer() {
    STATE.walkLayerVisible = !STATE.walkLayerVisible;
    const shell = document.getElementById('app-shell');
    shell?.classList.toggle('layer-off', !STATE.walkLayerVisible);

    document.querySelectorAll('[data-action="toggle-layer"], #btn-pc-layer').forEach((btn) => {
      btn.classList.toggle('active', STATE.walkLayerVisible);
      btn.setAttribute('aria-pressed', STATE.walkLayerVisible ? 'true' : 'false');
    });

    const vis = STATE.walkLayerVisible ? 'visible' : 'none';
    const layerIds = [
      'walklist-polygons-fill',
      'walklist-polygons-glow',
      'walklist-polygons-stroke',
      'walklist-minor-circles',
      'walklist-minor-labels'
    ];
    if (STATE.map && STATE.mapLoaded) {
      layerIds.forEach((lid) => {
        if (STATE.map.getLayer(lid)) STATE.map.setLayoutProperty(lid, 'visibility', vis);
      });
    }

    if (!STATE.walkLayerVisible) {
      setHoveredStreet(null);
      clearTopMarkers();
      clearContextMarkers();
      const blade = document.getElementById('pc-detail-blade');
      if (blade) blade.hidden = true;
      showPanelView('list');
      showToast('걷기 좋은 동네 레이어를 껐어요');
    } else {
      renderStreetList();
      if (STATE.selectedId) {
        updateSelectedMapVisuals(STATE.selectedId);
        renderActiveDetailView();
      }
      showToast('걷기 좋은 동네 레이어를 켰어요');
    }
  }

  // ============================================================================
  // MapLibre GL Initialization, Refined Polygons & Pins
  // ============================================================================
  function isWebGLSupported() {
    try {
      const canvas = document.createElement('canvas');
      return !!(window.WebGLRenderingContext && (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')));
    } catch (_) {
      return false;
    }
  }

  async function initMap() {
    const skeletonEl = document.getElementById('map-skeleton');
    const fallbackEl = document.getElementById('map-fallback');
    const fallbackMsg = document.getElementById('fallback-msg');

    if (!isWebGLSupported()) {
      skeletonEl?.classList.add('hidden');
      if (fallbackEl) {
        fallbackEl.style.display = 'flex';
        if (fallbackMsg) fallbackMsg.textContent = 'WebGL 하드웨어 가속이 꺼져 있어 지도를 띄울 수 없습니다.';
      }
      return;
    }

    clearTimeout(STATE.mapTimeoutTimer);
    STATE.mapTimeoutTimer = setTimeout(() => {
      if (!STATE.mapLoaded) {
        skeletonEl?.classList.add('hidden');
        if (fallbackEl) fallbackEl.style.display = 'flex';
      }
    }, 9000);

    const { style, fontStack, source } = await window.WalkMapStyle.fetchNaverTonedStyle(STATE.mapStyleMode);
    STATE.mapFontStack = fontStack || ['Noto Sans Regular'];
    console.info('[WalkList Map Style]', source, STATE.mapFontStack);

    const meta = STATE.regionsIndex?.regions[STATE.currentRegion];
    const center = meta?.center || [126.9780, 37.5665];
    const zoom = isDesktop() ? (meta?.default_zoom || 12.3) : Math.max(11.4, (meta?.default_zoom || 12.3) - 0.5);

    try {
      STATE.map = new maplibregl.Map({
        container: 'map',
        style,
        center,
        zoom,
        minZoom: 6,
        maxZoom: 18,
        attributionControl: false
      });

      STATE.map.addControl(new maplibregl.AttributionControl({ compact: true }), 'bottom-right');

      STATE.map.on('load', () => {
        clearTimeout(STATE.mapTimeoutTimer);
        STATE.mapLoaded = true;
        skeletonEl?.classList.add('hidden');
        if (fallbackEl) fallbackEl.style.display = 'none';

        setupWalkLayers();
        pushMapData();
        if (meta) {
          STATE.map.jumpTo({
            center: meta.center,
            zoom,
            padding: getRegionCameraPadding()
          });
        }
        renderStreetList();
      });

      STATE.map.on('moveend', () => {
        STATE.isFlyingRegion = false;
        if (STATE.isSelectingFocus) {
          STATE.isSelectingFocus = false;
          renderTopMarkers(getFilteredFeatures().slice(0, 5));
        } else {
          renderStreetList();
        }
        checkRemotePan();
      });
    } catch (err) {
      clearTimeout(STATE.mapTimeoutTimer);
      skeletonEl?.classList.add('hidden');
      if (fallbackEl) {
        fallbackEl.style.display = 'flex';
        if (fallbackMsg) fallbackMsg.textContent = `지도 초기화 오류: ${err.message}`;
      }
    }
  }

  async function switchMapStyle(mode) {
    if (!STATE.map || STATE.mapStyleMode === mode) return;
    STATE.mapStyleMode = mode;
    document.querySelectorAll('.map-type-btn').forEach((b) => {
      const active = b.dataset.mapstyle === mode;
      b.classList.toggle('active', active);
      b.setAttribute('aria-pressed', active ? 'true' : 'false');
    });

    const { style, fontStack } = await window.WalkMapStyle.fetchNaverTonedStyle(mode);
    STATE.mapFontStack = fontStack || ['Noto Sans Regular'];
    STATE.mapLoaded = false;
    STATE.map.setStyle(style);
    STATE.map.once('styledata', () => {
      STATE.mapLoaded = true;
      setupWalkLayers();
      pushMapData();
      if (!STATE.walkLayerVisible) {
        ['walklist-polygons-fill', 'walklist-polygons-glow', 'walklist-polygons-stroke', 'walklist-minor-circles', 'walklist-minor-labels']
          .forEach((id) => STATE.map.getLayer(id) && STATE.map.setLayoutProperty(id, 'visibility', 'none'));
      }
      if (STATE.selectedId) updateSelectedMapVisuals(STATE.selectedId);
      renderStreetList();
    });
  }

  function setupWalkLayers() {
    if (!STATE.map) return;

    if (!STATE.map.getSource('walklist-source')) {
      STATE.map.addSource('walklist-source', {
        type: 'geojson',
        promoteId: 'id',
        data: { type: 'FeatureCollection', features: [] }
      });
    }

    if (!STATE.map.getSource('walklist-minor-source')) {
      STATE.map.addSource('walklist-minor-source', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] }
      });
    }

    const FILL_COLOR = [
      'match', ['get', 'grade'],
      'S', '#0475F4',
      'A', '#03C75A',
      'B', '#F59E0B',
      'C', '#94A3B8',
      '#94A3B8'
    ];

    const STROKE_COLOR = [
      'match', ['get', 'grade'],
      'S', '#0055CC',
      'A', '#028E40',
      'B', '#D97706',
      'C', '#94A3B8',
      '#94A3B8'
    ];

    const SELECTED = ['boolean', ['feature-state', 'selected'], false];
    const HOVERED = ['boolean', ['feature-state', 'hover'], false];
    const IS_TOP5 = ['boolean', ['get', 'is_top5'], false];

    if (!STATE.map.getLayer('walklist-polygons-fill')) {
      STATE.map.addLayer({
        id: 'walklist-polygons-fill',
        type: 'fill',
        source: 'walklist-source',
        layout: { 'fill-sort-key': ['get', 'score_100'] },
        paint: {
          'fill-color': FILL_COLOR,
          'fill-opacity': [
            'case',
            SELECTED, 0.28,
            HOVERED, 0.22,
            IS_TOP5, 0.17,
            ['match', ['get', 'grade'], 'S', 0.13, 'A', 0.11, 'B', 0.10, 0.06]
          ]
        }
      });
    }

    if (!STATE.map.getLayer('walklist-polygons-glow')) {
      STATE.map.addLayer({
        id: 'walklist-polygons-glow',
        type: 'line',
        source: 'walklist-source',
        layout: { 'line-join': 'round', 'line-cap': 'round' },
        paint: {
          'line-color': FILL_COLOR,
          'line-width': [
            'case',
            SELECTED, 12,
            HOVERED, 10,
            IS_TOP5, 8,
            5
          ],
          'line-blur': 5,
          'line-opacity': [
            'case',
            SELECTED, 0.30,
            HOVERED, 0.24,
            IS_TOP5, 0.16,
            0.08
          ]
        }
      });
    }

    if (!STATE.map.getLayer('walklist-polygons-stroke')) {
      STATE.map.addLayer({
        id: 'walklist-polygons-stroke',
        type: 'line',
        source: 'walklist-source',
        layout: { 'line-join': 'round', 'line-cap': 'round' },
        paint: {
          'line-color': STROKE_COLOR,
          'line-width': [
            'case',
            SELECTED, 2.6,
            HOVERED, 2.2,
            IS_TOP5, 1.7,
            1.0
          ],
          'line-opacity': [
            'case',
            SELECTED, 0.94,
            HOVERED, 0.90,
            IS_TOP5, 0.80,
            ['match', ['get', 'grade'], 'S', 0.65, 'A', 0.60, 'B', 0.55, 0.42]
          ]
        }
      });
    }

    if (!STATE.map.getLayer('walklist-minor-circles')) {
      STATE.map.addLayer({
        id: 'walklist-minor-circles',
        type: 'circle',
        source: 'walklist-minor-source',
        minzoom: 12.2,
        paint: {
          'circle-radius': 4,
          'circle-color': FILL_COLOR,
          'circle-stroke-color': '#FFFFFF',
          'circle-stroke-width': 1.4
        }
      });
    }

    if (!STATE.map.getLayer('walklist-minor-labels')) {
      STATE.map.addLayer({
        id: 'walklist-minor-labels',
        type: 'symbol',
        source: 'walklist-minor-source',
        minzoom: 12.0,
        layout: {
          'text-field': ['get', 'street_name'],
          'text-font': STATE.mapFontStack,
          'text-size': 11,
          'text-offset': [0, 1.15],
          'text-anchor': 'top',
          'text-allow-overlap': false,
          'text-optional': true
        },
        paint: {
          'text-color': '#4B5563',
          'text-halo-color': '#FFFFFF',
          'text-halo-width': 1.6
        }
      });
    }

    if (!STATE.map._walkEventsBound) {
      STATE.map._walkEventsBound = true;
      ['walklist-polygons-fill', 'walklist-minor-circles', 'walklist-minor-labels'].forEach((layerId) => {
        STATE.map.on('mousemove', layerId, (e) => {
          STATE.map.getCanvas().style.cursor = 'pointer';
          if (e.features?.length && isDesktop()) {
            setHoveredStreet(e.features[0].properties.id, { fromMap: true });
          }
        });
        STATE.map.on('mouseleave', layerId, () => {
          STATE.map.getCanvas().style.cursor = '';
          setHoveredStreet(null, { fromMap: true });
        });
        STATE.map.on('click', layerId, (e) => {
          if (e.features?.length) selectStreet(e.features[0].properties.id, true);
        });
      });
    }
  }

  function pushMapData() {
    if (!STATE.map || !STATE.mapLoaded || !STATE.currentGeojson) return;
    STATE.map.getSource('walklist-source')?.setData(STATE.currentGeojson);
  }

  function updateMinorSource(top5IdsSet) {
    if (!STATE.map || !STATE.mapLoaded || !STATE.currentGeojson) return;
    const minorFeatures = STATE.currentGeojson.features
      .filter((f) => !top5IdsSet.has(f.properties.id) && Array.isArray(f.properties.center))
      .map((f) => ({
        type: 'Feature',
        properties: {
          id: f.properties.id,
          street_name: f.properties.street_name,
          grade: f.properties.grade
        },
        geometry: { type: 'Point', coordinates: f.properties.center }
      }));
    STATE.map.getSource('walklist-minor-source')?.setData({
      type: 'FeatureCollection',
      features: minorFeatures
    });
  }

  function createMarkerHost(childEl, { zIndex = null, selected = false, hovered = false } = {}) {
    const host = document.createElement('div');
    host.className = `walk-marker-host${selected ? ' is-selected' : ''}${hovered ? ' is-hovered' : ''}`;
    if (zIndex !== null) host.style.zIndex = String(zIndex);
    host.appendChild(childEl);
    return host;
  }

  function clearTopMarkers() {
    STATE.topMarkers.forEach((m) => m.remove());
    STATE.topMarkers = [];
  }

  function clearContextMarkers() {
    STATE.contextMarkers.forEach((m) => m.remove());
    STATE.contextMarkers = [];
  }

  function clearHoverMarker() {
    if (STATE.hoverMarker) {
      STATE.hoverMarker.remove();
      STATE.hoverMarker = null;
    }
  }

  function setHoveredStreet(targetId, { fromMap = false } = {}) {
    if (STATE.hoveredId === targetId) return;
    const prevId = STATE.hoveredId;
    STATE.hoveredId = targetId;

    if (STATE.map && STATE.mapLoaded && STATE.currentGeojson?.features) {
      [prevId, targetId].forEach((sid) => {
        if (!sid) return;
        const feat = STATE.currentGeojson.features.find((f) => f.properties.id === sid);
        if (feat && feat.id !== undefined) {
          try {
            STATE.map.setFeatureState(
              { source: 'walklist-source', id: feat.id },
              { hover: sid === targetId }
            );
          } catch (_) {}
        }
      });
    }

    document.querySelectorAll('.walk-pin-marker').forEach((pin) => {
      const active = Boolean(targetId) && pin.dataset.streetId === targetId;
      pin.classList.toggle('is-hovered', active);
      pin.closest('.walk-marker-host')?.classList.toggle('is-hovered', active);
    });

    document.querySelectorAll('.street-row').forEach((row) => {
      row.classList.toggle('map-hovered', fromMap && Boolean(targetId) && row.dataset.id === targetId);
    });

    clearHoverMarker();
    if (targetId && STATE.walkLayerVisible && STATE.map && STATE.mapLoaded && isDesktop()) {
      const hasVisiblePin = Array.from(document.querySelectorAll('.walk-pin-marker'))
        .some((pin) => pin.dataset.streetId === targetId);
      if (!hasVisiblePin) {
        const feat = STATE.currentGeojson?.features?.find((f) => f.properties.id === targetId);
        if (feat && Array.isArray(feat.properties?.center)) {
          const p = feat.properties;
          const tip = document.createElement('div');
          tip.className = 'map-hover-tooltip tabular-nums';
          tip.innerHTML = `<span class="mht-grade">${p.grade} ${p.score_100}</span><span>${shortenPinName(p.street_name, false)}</span>`;
          const host = createMarkerHost(tip, { zIndex: 34 });
          STATE.hoverMarker = new maplibregl.Marker({ element: host, anchor: 'bottom', offset: [0, -6] })
            .setLngLat(p.center)
            .addTo(STATE.map);
        }
      }
    }
  }

  function shortenPinName(name, mobile) {
    const clean = (name || '').replace(/\s*\([^)]*\)/g, '').trim();
    const maxLen = mobile ? 7 : 10;
    return clean.length > maxLen ? `${clean.slice(0, maxLen)}…` : clean;
  }

  function renderTopMarkers(top5Features) {
    clearTopMarkers();
    if (!STATE.map || !STATE.mapLoaded || !STATE.walkLayerVisible) return;

    const topIds = new Set(top5Features.map((f) => f.properties.id));
    const topIdsKey = `${STATE.currentRegion}|${STATE.activePreset}|${top5Features.map((f) => f.properties.id).join(',')}`;
    if (STATE.currentGeojson?.features && topIdsKey !== STATE.lastTopIdsKey) {
      STATE.lastTopIdsKey = topIdsKey;
      STATE.currentGeojson.features.forEach((f) => {
        f.properties.is_top5 = topIds.has(f.properties.id);
      });
      pushMapData();
    }

    const pinFeatures = [...top5Features];
    if (STATE.selectedId && !pinFeatures.some((f) => f.properties.id === STATE.selectedId)) {
      const selFeat = STATE.currentGeojson?.features?.find((f) => f.properties.id === STATE.selectedId);
      if (selFeat) pinFeatures.push(selFeat);
    }

    const visRect = getVisibleCanvasRect();
    const mobile = !isDesktop();
    const placedBoxes = [];
    const renderedPinIds = new Set();

    const boxesOverlap = (a, b) => !(
      a.right <= b.left || a.left >= b.right || a.bottom <= b.top || a.top >= b.bottom
    );

    // 선택된 핀을 최우선으로 배치해 충돌 시 비선택 핀이 양보하도록 정렬
    pinFeatures.sort((a, b) => (b.properties.id === STATE.selectedId ? 1 : 0) - (a.properties.id === STATE.selectedId ? 1 : 0));

    pinFeatures.forEach((f, idx) => {
      const p = f.properties;
      if (!Array.isArray(p.center)) return;

      const isSelected = p.id === STATE.selectedId;
      const pt = STATE.map.project(p.center);
      const labelText = shortenPinName(p.street_name, mobile);
      const halfW = Math.max(54, Math.round((46 + labelText.length * 10.5) / 2));
      const pinH = 30;
      const pad = 4;

      const makeBox = (anchor) => (anchor === 'bottom'
        ? { left: pt.x - halfW - pad, right: pt.x + halfW + pad, top: pt.y - pinH - 6 - pad, bottom: pt.y + pad }
        : { left: pt.x - halfW - pad, right: pt.x + halfW + pad, top: pt.y - pad, bottom: pt.y + pinH + 6 + pad });

      let chosenAnchor = 'bottom';
      if (!isSelected) {
        if (mobile) {
          const insideSafe = (
            pt.x >= visRect.left + 36 &&
            pt.x <= visRect.right - 36 &&
            pt.y >= visRect.top + 16 &&
            pt.y <= visRect.bottom - 36
          );
          if (!insideSafe) return;
        }
        // 같은 중심점(p.center) 위에서 bottom 충돌 시 top 방향(꼬리 반전)으로 우선 회피
        const bottomBox = makeBox('bottom');
        if (placedBoxes.some((other) => boxesOverlap(bottomBox, other))) {
          const topBox = makeBox('top');
          if (!placedBoxes.some((other) => boxesOverlap(topBox, other))) {
            chosenAnchor = 'top';
          } else {
            return;
          }
        }
      }

      placedBoxes.push(makeBox(chosenAnchor));
      renderedPinIds.add(p.id);

      const gradeLower = (p.grade || 'b').toLowerCase();
      const isHovered = p.id === STATE.hoveredId;
      const el = document.createElement('button');
      el.type = 'button';
      el.dataset.streetId = p.id;
      el.dataset.anchor = chosenAnchor;
      el.className = `walk-pin-marker grade-${gradeLower}${chosenAnchor === 'top' ? ' tail-top' : ''}${isSelected ? ' selected' : ''}${isHovered ? ' is-hovered' : ''}`;
      el.setAttribute('aria-label', `${p.street_name} ${p.grade}등급 ${p.score_100}점`);
      el.innerHTML = `<span class="walk-pin-badge tabular-nums">${p.grade} ${p.score_100}</span><span>${labelText}</span>`;

      el.addEventListener('click', (ev) => {
        ev.stopPropagation();
        selectStreet(p.id, true);
      });
      if (!mobile) {
        el.addEventListener('mouseenter', () => setHoveredStreet(p.id, { fromMap: true }));
        el.addEventListener('mouseleave', () => setHoveredStreet(null, { fromMap: true }));
      }

      const host = createMarkerHost(el, {
        zIndex: isSelected ? 40 : 20 - idx,
        selected: isSelected,
        hovered: isHovered
      });
      const offsetY = chosenAnchor === 'bottom' ? -6 : 6;
      const marker = new maplibregl.Marker({ element: host, anchor: chosenAnchor, offset: [0, offsetY] })
        .setLngLat(p.center)
        .addTo(STATE.map);
      STATE.topMarkers.push(marker);
    });

    // 실제로 DOM 핀이 올라간 구역만 minor-labels에서 제외 -> 이름 없는 고아 초록 구역 원천 방지
    updateMinorSource(renderedPinIds);
  }

  function updateSelectedMapVisuals(targetId) {
    clearContextMarkers();
    if (!STATE.map || !STATE.mapLoaded || !STATE.currentGeojson) return;

    STATE.currentGeojson.features.forEach((f) => {
      if (f.id !== undefined) {
        try {
          STATE.map.setFeatureState({ source: 'walklist-source', id: f.id }, { selected: f.properties.id === targetId });
        } catch (_) {}
      }
    });

    const feat = targetId ? STATE.currentGeojson.features.find((f) => f.properties.id === targetId) : null;
    if (!feat || !STATE.walkLayerVisible) return;

    const p = feat.properties;
    if (Array.isArray(p.line_coords) && p.line_coords.length >= 1) {
      // 최단 진입 지점(출발) 마커 표시 (3점 직선 근사 점선은 실제 보행로와 오차가 있어 제거)
      const entryEl = document.createElement('div');
      entryEl.className = 'walk-entry-marker';
      entryEl.textContent = '출발';
      const entryHost = createMarkerHost(entryEl, { zIndex: 25 });
      STATE.contextMarkers.push(
        new maplibregl.Marker({ element: entryHost, anchor: 'center' })
          .setLngLat(p.line_coords[0])
          .addTo(STATE.map)
      );
    }
  }

  // ============================================================================
  // Remote Region Pan Detection & GPS
  // ============================================================================
  function findBestMatchingRegion(lon, lat) {
    if (!STATE.regionsIndex?.regions) return null;
    const regions = STATE.regionsIndex.regions;

    for (const [code, meta] of Object.entries(regions)) {
      const [minLon, minLat, maxLon, maxLat] = meta.bbox;
      if (lon >= minLon && lon <= maxLon && lat >= minLat && lat <= maxLat) return code;
    }

    let closest = null;
    let minDist = Infinity;
    for (const [code, meta] of Object.entries(regions)) {
      const d = Math.hypot(lon - meta.center[0], lat - meta.center[1]);
      if (d < minDist) {
        minDist = d;
        closest = code;
      }
    }
    return closest;
  }

  function checkRemotePan() {
    const btn = document.getElementById('btn-research-area');
    const txt = document.getElementById('btn-research-text');
    if (!btn || !STATE.map || !STATE.regionsIndex) return;

    const center = STATE.map.getCenter();
    const curMeta = STATE.regionsIndex.regions[STATE.currentRegion];
    if (!curMeta) return;

    const [minLon, minLat, maxLon, maxLat] = curMeta.bbox;
    const insideCurrent = (
      center.lng >= minLon && center.lng <= maxLon &&
      center.lat >= minLat && center.lat <= maxLat
    );

    if (insideCurrent) {
      btn.hidden = true;
      STATE.pendingResearchRegion = null;
      return;
    }

    const target = findBestMatchingRegion(center.lng, center.lat);
    if (target && target !== STATE.currentRegion) {
      const targetMeta = STATE.regionsIndex.regions[target];
      STATE.pendingResearchRegion = target;
      if (txt) txt.textContent = `${targetMeta.short_name || targetMeta.name_ko} 산책길 탐색`;
      btn.hidden = false;
      refreshIcons();
    } else {
      btn.hidden = true;
      STATE.pendingResearchRegion = null;
    }
  }

  function triggerGPSLocation() {
    if (!('geolocation' in navigator)) {
      showToast('이 브라우저는 위치 정보를 지원하지 않습니다.');
      return;
    }
    showToast('현재 위치를 확인하고 있어요...');

    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const { latitude: lat, longitude: lon } = pos.coords;
        const matched = findBestMatchingRegion(lon, lat);
        if (matched && matched !== STATE.currentRegion) {
          await switchRegion(matched, 'gps_button');
        }
        if (STATE.map && STATE.mapLoaded) {
          STATE.map.flyTo({ center: [lon, lat], zoom: 14.2, padding: getRegionCameraPadding(), speed: 1.4 });
        }
        showToast('현재 위치 주변 산책길로 이동했어요');
      },
      () => {
        showToast('위치 권한이 꺼져 있어 기본 지역으로 유지합니다');
      },
      { enableHighAccuracy: true, timeout: 6000 }
    );
  }

  // ============================================================================
  // Filtering, True-Visible TOP 5 Rendering & Honest Empty State
  // ============================================================================
  function isFeatureInVisibleBounds(f, bounds) {
    if (!bounds) return true;
    const p = f.properties;
    if (Array.isArray(p?.center)) {
      const [lon, lat] = p.center;
      return lon >= bounds.west && lon <= bounds.east && lat >= bounds.south && lat <= bounds.north;
    }
    if (Array.isArray(p?.bbox)) {
      return !(p.bbox[2] < bounds.west || p.bbox[0] > bounds.east ||
               p.bbox[3] < bounds.south || p.bbox[1] > bounds.north);
    }
    return true;
  }

  function getFilteredFeatures() {
    if (!STATE.currentGeojson?.features) return [];
    let features = [...STATE.currentGeojson.features];

    // 1. 실제 UI에 가려지지 않은 가시 지도 캔버스 내 산책길만 필터링 (검색 시·지역 전환 비행 중에는 시/도 전체)
    if (STATE.map && STATE.mapLoaded && !STATE.searchQuery && !STATE.isFlyingRegion) {
      const visBounds = getVisibleMapBounds();
      if (visBounds) {
        features = features.filter((f) => isFeatureInVisibleBounds(f, visBounds));
      }
    }

    // 2. 공간 테마 필터
    if (STATE.activeCategory !== 'all') {
      features = features.filter((f) => f.properties.category === STATE.activeCategory);
    }

    // 3. 검색어
    if (STATE.searchQuery) {
      const q = STATE.searchQuery;
      features = features.filter((f) => {
        const p = f.properties;
        return (
          (p.street_name && p.street_name.toLowerCase().includes(q)) ||
          (p.dong_name && p.dong_name.toLowerCase().includes(q)) ||
          (p.vibe_desc && p.vibe_desc.toLowerCase().includes(q)) ||
          (p.highlight_tag && p.highlight_tag.toLowerCase().includes(q))
        );
      });
    }

    // 4. 정렬
    features.sort((a, b) => {
      const pa = a.properties;
      const pb = b.properties;
      if (STATE.sortOption === 'score_desc') return (pb.score_100 || 0) - (pa.score_100 || 0);
      if (STATE.sortOption === 'pop_desc') return (pb.sub_score_pop || 0) - (pa.sub_score_pop || 0);
      if (STATE.sortOption === 'env_desc') return (pb.sub_score_env || 0) - (pa.sub_score_env || 0);
      if (STATE.sortOption === 'length_desc') return (pb.total_length_m || 0) - (pa.total_length_m || 0);
      return 0;
    });

    return features;
  }

  function renderStreetList() {
    const container = document.getElementById('street-list');
    const statusLabel = document.getElementById('list-status-label');
    const resetChip = document.getElementById('btn-active-filter-reset');
    const peekTitle = document.getElementById('peek-top-name');
    const peekMeta = document.getElementById('peek-top-meta');
    if (!container) return;

    const filteredAll = getFilteredFeatures();
    const top5 = filteredAll.slice(0, 5);
    const sortPrefix = SORT_SHORT_LABELS[STATE.sortOption] || '추천';
    const hasActiveFilter = STATE.activeCategory !== 'all' || Boolean(STATE.searchQuery);

    if (resetChip) {
      resetChip.hidden = !hasActiveFilter;
    }

    if (statusLabel) {
      if (STATE.searchQuery) {
        statusLabel.textContent = filteredAll.length > 5
          ? `검색 결과 ${filteredAll.length}곳 중 TOP 5`
          : `검색 결과 ${filteredAll.length}곳`;
      } else if (filteredAll.length === 0) {
        statusLabel.textContent = `이 화면 ${sortPrefix} 0곳`;
      } else if (top5.length === 5) {
        statusLabel.textContent = `이 화면 ${sortPrefix} TOP 5 · 전체 ${filteredAll.length}곳`;
      } else {
        statusLabel.textContent = `이 화면 ${sortPrefix} ${top5.length}곳`;
      }
    }

    if (peekTitle && peekMeta) {
      if (top5.length > 0) {
        const first = top5[0].properties;
        peekTitle.textContent = `1위 ${first.street_name} · ${first.grade} ${first.score_100}점`;
        peekMeta.textContent = `${first.vibe?.label || '산책추천'} · 위로 올려 TOP ${top5.length}`;
      } else {
        peekTitle.textContent = '이 화면에 맞는 산책길이 없어요';
        peekMeta.textContent = '반경 넓히기';
      }
    }

    renderTopMarkers(top5);

    const idsSignature = top5.map((f) => f.properties.id).join(',');
    if (STATE.lastTop5Ids !== idsSignature) {
      STATE.lastTop5Ids = idsSignature;
      trackWalklistEvent('walk_card_view', {
        region: STATE.currentRegion,
        mood_id: STATE.activePreset,
        top_count: top5.length
      });
    }

    if (top5.length === 0) {
      container.innerHTML = `
        <div class="empty-state-box">
          <div class="empty-state-title">현재 지도 화면에 조건과 맞는 산책길이 없어요</div>
          <p class="empty-state-desc">지도를 조금 넓히거나 테마·검색 필터를 초기화하면 가까운 추천 거리를 바로 찾아드립니다.</p>
          <div class="empty-state-actions">
            <button type="button" class="btn-solid-green" data-action="expand-radius">주변 반경 넓혀서 다시 찾기</button>
            <button type="button" class="btn-outline-neutral" data-action="reset-filters">필터 초기화</button>
          </div>
        </div>
      `;
      return;
    }

    container.innerHTML = top5.map((f, idx) => buildStreetRowHTML(f.properties, idx + 1)).join('');
    refreshIcons();
  }

  function buildStreetRowHTML(p, rankNumber) {
    const isSelected = p.id === STATE.selectedId;
    const isSaved = STATE.savedIds.has(p.id);
    const gradeLower = (p.grade || 'b').toLowerCase();
    const themeName = THEME_LABELS[p.category] || '로컬산책';
    const vibe = p.vibe || WalkEngine.calcVibe(p.density_dist_m);
    const walkMin = WalkEngine.estimateWalkMinutes(p.total_length_m);
    const spotsText = p.spots_per_100m ? `100m당 카페·가게 ${Number(p.spots_per_100m).toFixed(1)}곳` : '';
    const carLabel = (p.car_control_label || '보행 우선').split('(')[0].trim();

    return `
      <article class="street-row${isSelected ? ' selected' : ''}" data-id="${p.id}">
        <div class="row-top">
          <div class="row-title-wrap">
            ${rankNumber ? `<span class="row-rank tabular-nums">${rankNumber}</span>` : ''}
            <span class="row-title">${p.street_name}</span>
            <span class="row-category">${themeName}</span>
          </div>
          <div class="row-right-controls">
            <span class="grade-pill grade-${gradeLower} tabular-nums">${p.grade} ${p.score_100}</span>
            <button type="button" class="btn-save-star${isSaved ? ' saved' : ''}" data-action="toggle-save" data-id="${p.id}" aria-label="${p.street_name} 저장" aria-pressed="${isSaved}">
              <i data-lucide="star" aria-hidden="true"></i>
            </button>
          </div>
        </div>
        <div class="row-meta tabular-nums">
          <span>${p.dong_name || ''}</span>
          <span class="row-meta-sep" aria-hidden="true">·</span>
          <span>${Math.round(p.total_length_m || 500)}m (약 ${walkMin}분)</span>
          <span class="row-meta-sep" aria-hidden="true">·</span>
          <span>보도 ${Number(p.width_m || 3.5).toFixed(1)}m</span>
        </div>
        <div class="row-chips">
          <span class="vibe-badge ${vibe.tag} tabular-nums">
            <span class="vibe-dot" aria-hidden="true"></span>
            <span>${vibe.text}</span>
          </span>
          <span class="soft-tag-chip">${carLabel}</span>
          ${vibe.isOvercrowdedCap
            ? `<span class="soft-tag-chip cap-note">혼잡 주의</span>`
            : (spotsText ? `<span class="soft-tag-chip tabular-nums">${spotsText}</span>` : '')}
        </div>
      </article>
    `;
  }

  function resetListFilters({ refitMap = false } = {}) {
    STATE.activeCategory = 'all';
    STATE.searchQuery = '';
    ['mobile-street-search', 'pc-street-search'].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.value = '';
    });
    ['mobile-search-clear', 'pc-search-clear'].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.hidden = true;
    });
    document.querySelectorAll('#category-pills .theme-chip').forEach((c) => {
      const active = c.dataset.cat === 'all';
      c.classList.toggle('active', active);
      c.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    if (refitMap) flyToRegion(STATE.currentRegion);
    renderStreetList();
  }

  function handleListClick(e) {
    if (e.target.closest('[data-action="expand-radius"]')) {
      flyToRegion(STATE.currentRegion);
      return;
    }

    if (e.target.closest('[data-action="reset-filters"]')) {
      resetListFilters({ refitMap: true });
      return;
    }

    const saveBtn = e.target.closest('[data-action="toggle-save"]');
    if (saveBtn) {
      e.stopPropagation();
      toggleSaveStreet(saveBtn.dataset.id);
      return;
    }

    const row = e.target.closest('.street-row');
    if (row?.dataset.id) selectStreet(row.dataset.id, false);
  }

  async function handleCompareClick(e) {
    const scopeBtn = e.target.closest('[data-dl-scope]');
    if (scopeBtn) {
      STATE.datalabScope = scopeBtn.dataset.dlScope;
      renderCompareList();
      return;
    }

    const dlCard = e.target.closest('.datalab-card');
    if (dlCard?.dataset.id) {
      const targetRegion = dlCard.dataset.region || 'seoul';
      if (STATE.currentRegion !== targetRegion) {
        await switchRegion(targetRegion, 'datalab_compare');
      }
      selectStreet(dlCard.dataset.id, false);
      return;
    }

    const row = e.target.closest('.compare-row');
    if (!row?.dataset.id) return;
    const moodJump = e.target.closest('[data-jump-mood]');
    if (moodJump) {
      e.stopPropagation();
      applyPreferencePreset(moodJump.dataset.jumpMood);
      return;
    }
    selectStreet(row.dataset.id, false);
  }

  // ============================================================================
  // Street Selection & Upgraded Detail Report
  // ============================================================================
  function findFeatureAnywhere(streetId) {
    const cur = STATE.currentGeojson?.features?.find((f) => f.properties.id === streetId);
    if (cur) return { feature: cur, region: STATE.currentRegion };
    for (const [rCode, geo] of Object.entries(STATE.cachedRegions)) {
      const f = geo.features?.find((item) => item.properties.id === streetId);
      if (f) return { feature: f, region: rCode };
    }
    return null;
  }

  function selectStreet(id, fromMap = false) {
    const found = findFeatureAnywhere(id);
    if (!found) return;

    if (!STATE.walkLayerVisible) toggleWalkLayer();

    STATE.selectedId = id;
    const p = found.feature.properties;
    const vibeTag = p.vibe?.tag || 'optimal';

    document.querySelectorAll('.street-row').forEach((row) => {
      row.classList.toggle('selected', row.dataset.id === id);
    });

    updateSelectedMapVisuals(id);
    renderTopMarkers(getFilteredFeatures().slice(0, 5));
    renderActiveDetailView();
    syncUrlState();

    if (STATE.map && STATE.mapLoaded) {
      STATE.isSelectingFocus = true;
      const padding = computeMapFocusPadding();
      if (Array.isArray(p.bbox) && p.bbox.length === 4) {
        STATE.map.fitBounds(
          [[p.bbox[0], p.bbox[1]], [p.bbox[2], p.bbox[3]]],
          { padding, maxZoom: 15.2, duration: 680 }
        );
      } else if (Array.isArray(p.center)) {
        STATE.map.flyTo({ center: p.center, zoom: 15.0, padding, duration: 680 });
      }
    }

    trackWalklistEvent('walk_card_click', {
      street_id: id,
      score_100: p.score_100,
      vibe_tag: vibeTag
    });
    trackWalklistEvent('walk_detail_expand', {
      street_id: id,
      score_100: p.score_100,
      vibe_tag: vibeTag
    });
  }

  function computeMapFocusPadding() {
    if (isDesktop()) {
      const panelOffset = STATE.pcCollapsed ? 63 : 443;
      const bladeOffset = isWideDesktop() ? 384 : 0;
      return { top: 76, bottom: 56, left: panelOffset + bladeOffset + 24, right: 64 };
    }
    const sheetEl = document.getElementById('main-panel');
    const sheetH = sheetEl ? sheetEl.getBoundingClientRect().height : window.innerHeight * 0.45;
    return {
      top: 118,
      bottom: Math.min(window.innerHeight * 0.62, Math.round(sheetH + 68)),
      left: 28,
      right: 28
    };
  }

  function renderActiveDetailView() {
    if (!STATE.selectedId || !STATE.walkLayerVisible) return;
    const found = findFeatureAnywhere(STATE.selectedId);
    if (!found) return;

    const p = found.feature.properties;
    const html = buildDetailHTML(p);
    const blade = document.getElementById('pc-detail-blade');
    const bladeBody = document.getElementById('detail-content-blade');
    const inlineBody = document.getElementById('detail-content-inline');

    if (isWideDesktop()) {
      if (blade && bladeBody) {
        bladeBody.innerHTML = html;
        blade.hidden = false;
      }
      if (STATE.activeTab === 'list') showPanelView('list');
    } else {
      if (blade) blade.hidden = true;
      if (inlineBody) {
        inlineBody.innerHTML = html;
        showPanelView('detail');
        if (!isDesktop() && STATE.sheetSnap === 'peek') setSheetSnap('half');
      }
    }
    refreshIcons();
    loadNearbyHotspots(p);
  }

  async function loadNearbyHotspots(p) {
    const slotIds = ['hotspots-slot'];
    const containers = slotIds
      .map(() => document.querySelectorAll(`[data-hotspots-for="${p.id}"]`))
      .flatMap((nl) => Array.from(nl));
    if (!containers.length) return;

    const dong = (p.dong_name || p.street_name || '').trim();
    const query = `${dong} 카페 맛집`;

    try {
      const res = await fetch(`/api/naver-local?query=${encodeURIComponent(query)}&display=3`);
      if (!res.ok) return;
      const data = await res.json();
      if (!data.configured || !Array.isArray(data.items) || data.items.length === 0) return;

      const listHtml = `
        <div class="hotspots-list">
          ${data.items.map((item) => `
            <a href="${item.link}" target="_blank" rel="noopener noreferrer" class="hotspot-item">
              <div class="hotspot-info">
                <span class="hotspot-title">${item.title}</span>
                <span class="hotspot-meta">${item.category ? `${item.category} · ` : ''}${item.address}</span>
              </div>
              <i data-lucide="chevron-right" class="hotspot-arrow" aria-hidden="true"></i>
            </a>
          `).join('')}
        </div>
      `;
      containers.forEach((el) => {
        el.innerHTML = listHtml;
        const badge = el.closest('.detail-block')?.querySelector('.detail-block-sub');
        if (badge) badge.textContent = '네이버 지역검색 · 리뷰순';
      });
      refreshIcons();
    } catch (_) {
      // 정적 호스팅이거나 API 미연동 시 기본 네이버 지도 바로가기 버튼 유지
    }
  }

  function closeDetail() {
    STATE.selectedId = null;
    const blade = document.getElementById('pc-detail-blade');
    if (blade) blade.hidden = true;
    showPanelView(STATE.activeTab || 'list');

    document.querySelectorAll('.street-row').forEach((r) => r.classList.remove('selected'));
    updateSelectedMapVisuals(null);
    renderTopMarkers(getFilteredFeatures().slice(0, 5));
    syncUrlState();
  }

  function metricTierClass(fillRatio) {
    if (fillRatio >= 0.85) return 'tier-top';
    if (fillRatio >= 0.72) return 'tier-strong';
    if (fillRatio >= 0.56) return 'tier-mid';
    return 'tier-weak';
  }

  function buildDetailHTML(p) {
    const ev = WalkEngine.evaluate(p, PRESET_CONFIGS[STATE.activePreset].weights);
    const allMoods = WalkEngine.evaluateAllMoods(p);
    const gradeLower = ev.grade.toLowerCase();
    const isSaved = STATE.savedIds.has(p.id);
    const walkMin = WalkEngine.estimateWalkMinutes(p.total_length_m);
    const navUrl = WalkEngine.buildNaverWalkUrl(p);
    const dongShort = (p.dong_name || p.street_name || '').replace(/^서울\s+/, '').trim();
    const cafeSearchUrl = `https://map.naver.com/p/search/${encodeURIComponent(`${p.dong_name || ''} 인기 카페`.trim())}`;
    const landmarkSearchUrl = `https://map.naver.com/p/search/${encodeURIComponent(`${p.dong_name || ''} 가볼 만한 곳`.trim())}`;

    // 6~12m 골든존 게이지 마커 위치 (2m ~ 14m -> 0% ~ 100%)
    const distVal = Number(p.density_dist_m || 6.0);
    const markerPct = Math.max(4, Math.min(96, ((distVal - 2.0) / 12.0) * 100));

    const metricDefs = [
      { key: 'env', name: '도보 환경' },
      { key: 'pop', name: '인구밀도' },
      { key: 'eve', name: '로컬 콘텐츠' },
      { key: 'tra', name: '대중교통 접근성' }
    ];
    const topWeightKey = metricDefs.reduce(
      (best, cur) => (ev.weights[cur.key] > ev.weights[best.key] ? cur : best),
      metricDefs[0]
    ).key;
    const metrics = metricDefs.map(({ key, name }) => {
      const budget = Number((ev.weights[key] * 100).toFixed(1));
      const contrib = ev.contributions[key];
      const rawScore = Math.round(ev.subScores[key] * 100);
      const ratio = budget > 0 ? contrib / budget : 0;
      const budgetBarPct = Math.min(100, (budget / 60) * 100);
      const fillBarPct = Math.min(budgetBarPct, (contrib / 60) * 100);
      return {
        key,
        name,
        isKey: key === topWeightKey,
        budget,
        contrib,
        rawScore,
        ratio,
        budgetBarPct,
        fillBarPct
      };
    });

    const swingCells = MOOD_ORDER.map((mId) => {
      const m = allMoods.byMood[mId];
      const active = mId === STATE.activePreset;
      const gLower = m.grade.toLowerCase();
      return `
        <button type="button" class="swing-cell${active ? ' active' : ''}" data-action="detail-mood" data-mood="${mId}">
          <span class="swing-mood">${m.label}</span>
          <span class="swing-grade-wrap tabular-nums">
            <strong class="swing-grade grade-text-${gLower}">${m.grade}</strong>
            <span class="swing-score">(${m.score100})</span>
          </span>
        </button>
      `;
    }).join('');

    return `
      <div class="detail-body-wrap">
        <div class="detail-hero">
          <div class="detail-hero-top">
            <div>
              <h3 class="detail-street-title">${p.street_name}</h3>
              <div class="detail-sub-meta tabular-nums">
                ${p.dong_name || ''} · ${Math.round(p.total_length_m || 500)}m (약 ${walkMin}분)
              </div>
            </div>
            <div class="detail-score-badge grade-${gradeLower}">
              <span class="detail-score-grade">${ev.grade}등급</span>
              <span class="detail-score-num tabular-nums">${ev.score100}</span>
            </div>
          </div>
          <p class="detail-vibe-desc">${p.vibe_desc || ''}</p>
        </div>

        <div class="detail-action-bar">
          <a href="${navUrl}" target="_blank" rel="noopener noreferrer" class="btn-card-primary" data-action="navigate" data-id="${p.id}" data-name="${p.street_name}">
            <i data-lucide="navigation" aria-hidden="true"></i>
            <span>길찾기 (약 ${walkMin}분)</span>
          </a>
          <div class="detail-secondary-actions">
            <button type="button" class="btn-action-pill saved${isSaved ? ' active' : ''}" data-action="save-detail" data-id="${p.id}" aria-pressed="${isSaved}">
              <i data-lucide="star" aria-hidden="true"></i>
              <span>${isSaved ? '저장됨' : '저장'}</span>
            </button>
            <button type="button" class="btn-action-pill" data-action="share" data-id="${p.id}" data-name="${p.street_name}">
              <i data-lucide="share-2" aria-hidden="true"></i>
              <span>공유</span>
            </button>
          </div>
        </div>

        <div class="detail-block">
          <div class="detail-block-title">
            <span>산책 타입별 점수 변화</span>
            <span class="detail-block-sub">눌러서 바로 전환</span>
          </div>
          <div class="swing-strip">${swingCells}</div>
        </div>

        <!-- 주변 인기 장소 (네이버 지역검색 API 선택 연동 + 기본 바로가기) -->
        <div class="detail-block">
          <div class="detail-block-title">
            <span>${dongShort} 주변 인기 장소</span>
            <span class="detail-block-sub">네이버 지도 연동</span>
          </div>
          ${ev.vibe.isOvercrowdedCap ? `
            <div class="cap-inline-notice tabular-nums">
              <span>사람이 많이 붐비는 구간(${ev.vibe.d.toFixed(1)}m) · 조용한 산책보다 활기찬 나들이에 어울려요</span>
            </div>
          ` : ''}
          <div data-hotspots-for="${p.id}">
            <div class="hotspot-shortcuts">
              <a href="${cafeSearchUrl}" target="_blank" rel="noopener noreferrer" class="hotspot-shortcut-btn">
                <i data-lucide="coffee" aria-hidden="true"></i>
                <span>인기 카페 보기</span>
              </a>
              <a href="${landmarkSearchUrl}" target="_blank" rel="noopener noreferrer" class="hotspot-shortcut-btn">
                <i data-lucide="map-pin" aria-hidden="true"></i>
                <span>가볼 만한 곳</span>
              </a>
            </div>
          </div>
        </div>

        <div class="detail-block">
          <div class="detail-block-title">
            <span>항목별 산책 평가</span>
            <span class="detail-block-sub">${PRESET_CONFIGS[STATE.activePreset].label} 기준</span>
          </div>
          <div class="metric-bars-list">
            ${metrics.map((m) => `
              <div class="metric-bar-row" data-metric-key="${m.key}">
                <div class="metric-bar-head">
                  <span class="metric-bar-name">${m.name}${m.isKey ? '<span class="metric-key-pill">핵심</span>' : ''} <small class="tabular-nums">원점수 ${m.rawScore}</small></span>
                  <span class="metric-bar-score tabular-nums" data-contrib="${m.contrib.toFixed(1)}" data-budget="${m.budget.toFixed(1)}"><strong>${m.contrib.toFixed(1)}점</strong> <small>/ ${m.budget.toFixed(1)}</small></span>
                </div>
                <div class="metric-track">
                  <div class="metric-budget" style="width: ${m.budgetBarPct.toFixed(1)}%"></div>
                  <div class="metric-fill ${metricTierClass(m.ratio)}" style="width: ${m.fillBarPct.toFixed(1)}%"></div>
                </div>
              </div>
            `).join('')}
          </div>
          <div class="metric-sum-row">
            <span>4개 항목 반영 합계 <small>(현재 타입 총점)</small></span>
            <strong class="tabular-nums">${ev.score100}점</strong>
          </div>

          <div class="golden-gauge-card">
            <div class="golden-gauge-head">
              <span class="metric-bar-name">거리 여유도</span>
              <strong class="tabular-nums">${ev.vibe.text}</strong>
            </div>
            <div class="golden-gauge-bar" aria-hidden="true">
              <span class="golden-gauge-marker" style="left: ${markerPct.toFixed(1)}%;"></span>
            </div>
            <div class="golden-gauge-scale tabular-nums">
              <span>혼잡 &lt;5m</span>
              <span class="gz-highlight">6~12m 가장 쾌적</span>
              <span>한적 12m+</span>
            </div>
          </div>
        </div>

        <div class="detail-block">
          <div class="detail-block-title"><span>거리 기본 정보</span></div>
          <div class="spec-grid tabular-nums">
            <div class="spec-box">
              <span class="spec-label">보도 폭</span>
              <span class="spec-value">${Number(p.width_m || 3.5).toFixed(1)}m</span>
            </div>
            <div class="spec-box">
              <span class="spec-label">경사도</span>
              <span class="spec-value">${Number(p.slope_pct || 1.0).toFixed(1)}%</span>
            </div>
            <div class="spec-box">
              <span class="spec-label">가까운 역</span>
              <span class="spec-value">도보 ${Number(p.transit_walk_min || 3.0).toFixed(1)}분</span>
            </div>
            <div class="spec-box">
              <span class="spec-label">차량 통행</span>
              <span class="spec-value">${(p.car_control_label || '보행 우선').split('(')[0].trim()}</span>
            </div>
          </div>
        </div>

        ${Array.isArray(p.events_list) && p.events_list.length ? `
          <div class="detail-block">
            <div class="detail-block-title">
              <span>주변 행사 · 볼거리</span>
              <span class="detail-block-sub tabular-nums">100m당 ${Number(p.spots_per_100m || 5.0).toFixed(1)}곳</span>
            </div>
            <div class="events-pill-list">
              ${p.events_list.map((evName) => `<span class="event-chip">${evName}</span>`).join('')}
            </div>
          </div>
        ` : ''}
      </div>
    `;
  }

  function handleDetailClick(e) {
    const moodBtn = e.target.closest('[data-action="detail-mood"]');
    if (moodBtn) {
      applyPreferencePreset(moodBtn.dataset.mood);
      return;
    }

    const navLink = e.target.closest('[data-action="navigate"]');
    if (navLink) {
      trackWalklistEvent('walk_navigate_click', {
        street_id: navLink.dataset.id,
        street_name: navLink.dataset.name,
        mood_id: STATE.activePreset,
        region: STATE.currentRegion
      });
      return;
    }

    const saveBtn = e.target.closest('[data-action="save-detail"]');
    if (saveBtn) {
      toggleSaveStreet(saveBtn.dataset.id);
      renderActiveDetailView();
      return;
    }

    const shareBtn = e.target.closest('[data-action="share"]');
    if (shareBtn) {
      const url = new URL(window.location.href);
      url.searchParams.set('region', STATE.currentRegion);
      url.searchParams.set('mood', STATE.activePreset);
      url.searchParams.set('street', shareBtn.dataset.id);
      navigator.clipboard?.writeText(url.toString()).catch(() => {});
      showToast('산책길 링크를 클립보드에 복사했어요');
    }
  }

  function toggleSaveStreet(streetId) {
    const wasSaved = STATE.savedIds.has(streetId);
    if (wasSaved) STATE.savedIds.delete(streetId);
    else STATE.savedIds.add(streetId);
    persistSet(STORAGE_KEYS.saved, STATE.savedIds);
    syncSavedBadges();

    renderStreetList();
    if (STATE.activeTab === 'saved') renderSavedList();
    showToast(wasSaved ? '저장에서 해제했어요' : '산책길을 저장했어요');
  }

  // ============================================================================
  // Saved Tab & Compare Tab (Dynamic Swing TOP + DataLab Search vs Walkability)
  // ============================================================================
  function renderSavedList() {
    const el = document.getElementById('saved-list');
    if (!el) return;

    const savedFeatures = [];
    const seen = new Set();
    Object.values(STATE.cachedRegions).forEach((geo) => {
      geo.features?.forEach((f) => {
        if (STATE.savedIds.has(f.properties.id) && !seen.has(f.properties.id)) {
          seen.add(f.properties.id);
          savedFeatures.push(f);
        }
      });
    });

    if (savedFeatures.length === 0) {
      el.innerHTML = `
        <div class="empty-state-box">
          <div class="empty-state-title">아직 저장한 산책길이 없어요</div>
          <p class="empty-state-desc">목록이나 상세 화면에서 별표(☆)를 누르면 여기에 모아볼 수 있습니다.</p>
        </div>
      `;
      return;
    }

    el.innerHTML = savedFeatures.map((f) => buildStreetRowHTML(f.properties, null)).join('');
    refreshIcons();
  }

  function renderCompareList() {
    const el = document.getElementById('compare-list');
    if (!el) return;

    if (STATE.compareMode === 'datalab') {
      renderDataLabBenchmarkList(el);
      return;
    }

    if (!STATE.currentGeojson?.features) return;

    const ranked = STATE.currentGeojson.features.map((f) => {
      const all = WalkEngine.evaluateAllMoods(f.properties);
      return { feature: f, all };
    }).sort((a, b) => b.all.swingRange - a.all.swingRange).slice(0, 8);

    el.innerHTML = ranked.map(({ feature, all }) => {
      const p = feature.properties;
      const badgeText = all.sGradeCount >= 2
        ? `${all.sGradeCount}개 타입 S등급`
        : `타입별 최대 ${all.swingRange}점 변동`;
      const cells = MOOD_ORDER.map((mId) => {
        const m = all.byMood[mId];
        const gLower = m.grade.toLowerCase();
        return `
          <button type="button" class="swing-cell${mId === STATE.activePreset ? ' active' : ''}" data-jump-mood="${mId}">
            <span class="swing-mood">${m.label}</span>
            <span class="swing-grade-wrap tabular-nums">
              <strong class="swing-grade grade-text-${gLower}">${m.grade}</strong>
              <span class="swing-score">(${m.score100})</span>
            </span>
          </button>
        `;
      }).join('');

      return `
        <article class="compare-row" data-id="${p.id}">
          <div class="compare-row-head">
            <div>
              <span class="row-title">${p.street_name}</span>
              <span class="row-category"> · ${p.dong_name}</span>
            </div>
            <span class="compare-swing-tag tabular-nums">${badgeText}</span>
          </div>
          <div class="swing-strip">${cells}</div>
        </article>
      `;
    }).join('');
  }

  async function renderDataLabBenchmarkList(container) {
    // Ensure Seoul data is cached so exact scores render even if another province is active
    if (!STATE.cachedRegions.seoul) {
      try {
        const res = await fetch('data/regions/seoul.geojson');
        if (res.ok) {
          STATE.cachedRegions.seoul = await res.json();
          recalculateGeojson(STATE.cachedRegions.seoul, PRESET_CONFIGS[STATE.activePreset].weights);
        }
      } catch (_) {}
    }

    const seoulMap = new Map(
      (STATE.cachedRegions.seoul?.features || []).map((f) => [f.properties.id, f.properties])
    );

    const items = STATE.datalabScope === 'all'
      ? DATALAB_BENCHMARK
      : DATALAB_BENCHMARK.filter((d) => d.featured);

    const filterBarHtml = `
      <div class="datalab-filter-bar">
        <div class="datalab-filter-pills" role="group" aria-label="데이터랩 대조 거리 범위">
          <button type="button" class="dl-filter-btn" data-dl-scope="featured" aria-pressed="${STATE.datalabScope === 'featured'}">주요 반전 6곳</button>
          <button type="button" class="dl-filter-btn" data-dl-scope="all" aria-pressed="${STATE.datalabScope === 'all'}">서울 12곳 전체</button>
        </div>
        <span class="datalab-source-caption tabular-nums">데이터랩 25.12~26.11</span>
      </div>
    `;

    const cardsHtml = items.map((item) => {
      const p = seoulMap.get(item.id);
      if (!p) return '';
      const bal = WalkEngine.evaluate(p, PRESET_CONFIGS.balanced.weights);
      const gradeLower = bal.grade.toLowerCase();
      let activeMoodBadge = '';
      if (STATE.activePreset !== 'balanced') {
        const cur = WalkEngine.evaluate(p, PRESET_CONFIGS[STATE.activePreset].weights);
        const presetLabel = PRESET_CONFIGS[STATE.activePreset].shortLabel;
        activeMoodBadge = `<span class="dl-active-mood-pill">${presetLabel} ${cur.grade} ${cur.score100}점</span>`;
      }
      return `
        <article class="datalab-card" data-id="${item.id}" data-region="${item.region}">
          <div class="datalab-head">
            <span class="row-title">${p.street_name}</span>
            <span class="grade-pill grade-${gradeLower} tabular-nums">${bal.grade} ${bal.score100}점</span>
          </div>
          <div class="datalab-badges tabular-nums">
            <span class="dl-rank-pill">네이버 검색 ${item.searchRank} (지수 ${item.searchIndex})</span>
            <span class="dl-verdict ${item.verdictTone}">${item.verdict}</span>
            ${activeMoodBadge}
          </div>
          <p class="datalab-note">${item.note}</p>
        </article>
      `;
    }).join('');

    container.innerHTML = filterBarHtml + cardsHtml;
  }

  window.__walklistDebug = {
    STATE,
    selectStreet,
    applyPreferencePreset,
    toggleWalkLayer,
    setSheetSnap,
    getVisibleMapBounds,
    loadRegionData
  };
})();
