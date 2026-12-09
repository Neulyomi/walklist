/**
 * WalkList v3 - Core Walkability Engine, Group AHP Presets,
 * Contextual Congestion Cap, Naver Walking Deep-Link & DataLab Benchmark
 */

const PRESET_CONFIGS = {
  balanced: {
    id: 'balanced',
    label: '전체 추천',
    shortLabel: '전체 추천',
    icon: 'compass',
    weights: { env: 0.331, pop: 0.306, eve: 0.128, tra: 0.235 },
    summary: '도보 33.1% · 밀도 30.6% · 교통 23.5% · 콘텐츠 12.8%',
    cr: '인구비 가중 통합'
  },
  healing: {
    id: 'healing',
    label: '조용히 힐링하기',
    shortLabel: '조용히 힐링',
    icon: 'trees',
    weights: { env: 0.250, pop: 0.525, eve: 0.065, tra: 0.160 },
    summary: '쾌적밀도 52.5% · 도보 25.0% · 교통 16.0% · 콘텐츠 6.5%',
    cr: 'CR 0.0342'
  },
  living: {
    id: 'living',
    label: '편하게 마실가기',
    shortLabel: '편하게 마실',
    icon: 'footprints',
    weights: { env: 0.567, pop: 0.263, eve: 0.046, tra: 0.124 },
    summary: '도보환경 56.7% · 밀도 26.3% · 교통 12.4% · 콘텐츠 4.6%',
    cr: 'CR 0.0802'
  },
  culture: {
    id: 'culture',
    label: '문화생활도 중요해',
    shortLabel: '문화·놀거리',
    icon: 'coffee',
    weights: { env: 0.197, pop: 0.128, eve: 0.263, tra: 0.412 },
    summary: '초역세권 41.2% · 로컬콘텐츠 26.3% · 도보 19.7% · 밀도 12.8%',
    cr: 'CR 0.0050'
  }
};

const MOOD_ORDER = ['balanced', 'healing', 'living', 'culture'];

const THEME_LABELS = {
  all: '전체',
  nature: '수변·자연',
  culture: '문화·팝업',
  local: '로컬·골목',
  heritage: '역사·고궁'
};

const GRADE_META = {
  S: { grade: 'S', label: '명품 산책로', color: '#0475F4', softBg: '#E6F0FF', mapFill: '#0475F4', mapStroke: '#0055CC' },
  A: { grade: 'A', label: '권역 대표 코스', color: '#029E47', softBg: '#E6F9EE', mapFill: '#03C75A', mapStroke: '#028E40' },
  B: { grade: 'B', label: '일상 추천 산책길', color: '#15803D', softBg: '#DCFCE7', mapFill: '#22C55E', mapStroke: '#15803D' },
  C: { grade: 'C', label: '테마·상권 특화', color: '#4B5563', softBg: '#F3F4F6', mapFill: '#94A3B8', mapStroke: '#64748B' },
  D: { grade: 'D', label: '혼잡·보행 주의', color: '#6B7280', softBg: '#F3F4F6', mapFill: '#94A3B8', mapStroke: '#475569' }
};

// 제안서 v3 06-3 네이버 데이터랩 서울 대표 거리 대조 데이터 (2025.12~2026.11 실측)
const DATALAB_BENCHMARK = [
  {
    id: 'seoul_songpa_songridan',
    region: 'seoul',
    searchRank: '검색 1위',
    searchIndex: 40.8,
    verdict: '핫플 과밀 주의',
    verdictTone: 'warn',
    note: '검색량 1위 핫플이나 차량 혼용 좁은 골목(3.8m)과 인파(4.9m)로 보행 피로 감점'
  },
  {
    id: 'seoul_sinsa_garosu',
    region: 'seoul',
    searchRank: '검색 3위',
    searchIndex: 36.2,
    verdict: '인식·현실 괴리',
    verdictTone: 'warn',
    note: '높은 검색 인지도 대비 보행 간격(4.6m) 혼잡과 상권 변동으로 실제 보행 D등급'
  },
  {
    id: 'seoul_ikseon_hanok',
    region: 'seoul',
    searchRank: '검색 4위',
    searchIndex: 34.8,
    verdict: '좁은 골목 과밀',
    verdictTone: 'warn',
    note: '카페·교통은 최상급이나 보도폭 2.8m·간격 4.6m 과밀로 일반 산책은 피로 누적'
  },
  {
    id: 'seoul_junggu_namsan_pine',
    region: 'seoul',
    searchRank: '검색 8위',
    searchIndex: 16.0,
    verdict: '숨은 S급 2관왕',
    verdictTone: 'good',
    note: '검색량은 상위 핫플의 절반 이하이나 힐링 90S·마실 94S 서울 유일 2관왕 달성'
  },
  {
    id: 'seoul_yongsan_park',
    region: 'seoul',
    searchRank: '검색 12위',
    searchIndex: 11.4,
    verdict: '저평가 명품길',
    verdictTone: 'good',
    note: '검색 순위는 하위권이나 광폭 공원 보행전용(5.0m)으로 국민 표준 83점 A등급'
  },
  {
    id: 'seoul_seongsu_yeonmu',
    region: 'seoul',
    searchRank: '무드 반등 사례',
    searchIndex: 38.0,
    verdict: '문화 +27점 반등',
    verdictTone: 'blue',
    note: '힐링(49D)에선 과밀로 제외되지만 문화·놀거리 전환 시 76B로 +27점 반등'
  }
];

class WalkEngine {
  static calcEnv(width_m, car_control, slope_pct) {
    const sWidth = Math.min(1.0, Math.max(0.0, Number(width_m) / 3.5));
    const sCar = Math.min(1.0, Math.max(0.0, Number(car_control)));
    const sSlope = Math.max(0.0, Math.min(1.0, 1.0 - Math.max(0.0, Number(slope_pct) - 3.0) / 12.0));
    const subEnv = 0.35 * sWidth + 0.35 * sCar + 0.30 * sSlope;
    return {
      subEnv: Number(subEnv.toFixed(4)),
      sWidth: Number(sWidth.toFixed(4)),
      sCar: Number(sCar.toFixed(4)),
      sSlope: Number(sSlope.toFixed(4))
    };
  }

  static calcVibe(density_dist_m) {
    const d = Number(density_dist_m || 6.0);
    if (d < 5.0) {
      return {
        d: Number(d.toFixed(1)),
        label: '북적북적',
        text: `북적북적 ${d.toFixed(1)}m`,
        tag: 'crowded',
        desc: '어깨가 스칠 듯 붐비는 활기·과밀 구간',
        isOvercrowdedCap: true
      };
    }
    if (d < 6.5) {
      return {
        d: Number(d.toFixed(1)),
        label: '도란도란',
        text: `도란도란 ${d.toFixed(1)}m`,
        tag: 'vibrant',
        desc: '도심의 생동감과 걸음의 여유가 공존하는 구간',
        isOvercrowdedCap: false
      };
    }
    if (d < 8.5) {
      return {
        d: Number(d.toFixed(1)),
        label: '오순도순',
        text: `오순도순 ${d.toFixed(1)}m`,
        tag: 'optimal',
        desc: '시야가 트이고 걷기 가장 쾌적한 골든존',
        isOvercrowdedCap: false
      };
    }
    return {
      d: Number(d.toFixed(1)),
      label: '설렁설렁',
      text: `설렁설렁 ${d.toFixed(1)}m`,
      tag: 'quiet',
      desc: '고즈넉하게 사색하며 걷는 한적 구간',
      isOvercrowdedCap: false
    };
  }

  static calcPop(density_dist_m) {
    const d = Number(density_dist_m);
    let subPop = 1.0;
    let sigma = 0.0;
    if (d >= 6.0 && d <= 12.0) {
      subPop = 1.0;
    } else if (d < 6.0) {
      sigma = 1.8;
      subPop = Math.exp(-Math.pow(d - 6.0, 2) / (2.0 * Math.pow(sigma, 2)));
    } else {
      sigma = 6.0;
      subPop = Math.max(0.60, Math.exp(-Math.pow(d - 12.0, 2) / (2.0 * Math.pow(sigma, 2))));
    }
    const vibe = this.calcVibe(d);
    return {
      subPop: Number(subPop.toFixed(4)),
      sigma,
      ...vibe
    };
  }

  static calcEve(event_freq, local_spot) {
    const sEvent = Math.min(1.0, Math.max(0.0, Number(event_freq)));
    const sSpot = Math.min(1.0, Math.max(0.0, Number(local_spot)));
    const subEve = 0.50 * sEvent + 0.50 * sSpot;
    return {
      subEve: Number(subEve.toFixed(4)),
      sEvent: Number(sEvent.toFixed(4)),
      sSpot: Number(sSpot.toFixed(4))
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
      walkMin: Number(walkMin.toFixed(1))
    };
  }

  static normalizeWeights(weights) {
    const w = Object.assign({}, weights || PRESET_CONFIGS.balanced.weights);
    if ((w.env || 0) < 0.10) {
      const deficit = 0.10 - (w.env || 0);
      w.env = 0.10;
      const otherKeys = ['pop', 'eve', 'tra'];
      const otherSum = otherKeys.reduce((acc, k) => acc + (w[k] || 0), 0);
      if (otherSum > 0) {
        otherKeys.forEach((k) => {
          w[k] = Math.max(0.02, (w[k] || 0) - deficit * ((w[k] || 0) / otherSum));
        });
      }
    }
    const total = (w.env || 0) + (w.pop || 0) + (w.eve || 0) + (w.tra || 0);
    if (total > 0) {
      w.env /= total;
      w.pop /= total;
      w.eve /= total;
      w.tra /= total;
    }
    return w;
  }

  static scoreToGrade(score100) {
    if (score100 >= 90) return GRADE_META.S;
    if (score100 >= 80) return GRADE_META.A;
    if (score100 >= 70) return GRADE_META.B;
    if (score100 >= 60) return GRADE_META.C;
    return GRADE_META.D;
  }

  static evaluate(props, weights = null) {
    const w = this.normalizeWeights(weights);

    const calcEnv = this.calcEnv(props.width_m ?? 3.5, props.car_control ?? 0.85, props.slope_pct ?? 1.0);
    const calcPop = this.calcPop(props.density_dist_m ?? 6.0);
    const calcEve = this.calcEve(props.event_freq ?? 0.7, props.local_spot ?? 0.75);
    const calcTra = this.calcTra(props.transit_walk_min ?? 4.0, props.transit_diversity ?? 0.8);

    const subEnv = typeof props.sub_score_env === 'number' ? props.sub_score_env : calcEnv.subEnv;
    const subPop = typeof props.sub_score_pop === 'number' ? props.sub_score_pop : calcPop.subPop;
    const subEve = typeof props.sub_score_eve === 'number' ? props.sub_score_eve : calcEve.subEve;
    const subTra = typeof props.sub_score_tra === 'number' ? props.sub_score_tra : calcTra.subTra;

    const weightedSum = w.env * subEnv + w.pop * subPop + w.eve * subEve + w.tra * subTra;
    const normRatio = Math.max(0.0, Math.min(1.0, (weightedSum - 0.82) / (0.985 - 0.82)));
    const rawScore = 40.0 + 55.0 * Math.pow(normRatio, 1.7);
    const score100 = Math.round(rawScore);
    const gradeMeta = this.scoreToGrade(score100);

    return {
      score100,
      scorePrecise: Number(rawScore.toFixed(1)),
      grade: gradeMeta.grade,
      gradeLabel: gradeMeta.label,
      gradeMeta,
      weights: w,
      subScores: { env: subEnv, pop: subPop, eve: subEve, tra: subTra },
      vibe: calcPop,
      env: calcEnv,
      pop: calcPop,
      eve: calcEve,
      tra: calcTra
    };
  }

  static evaluateAllMoods(props) {
    const results = {};
    let minScore = Infinity;
    let maxScore = -Infinity;
    let bestMood = 'balanced';

    MOOD_ORDER.forEach((moodId) => {
      const cfg = PRESET_CONFIGS[moodId];
      const res = this.evaluate(props, cfg.weights);
      results[moodId] = {
        moodId,
        label: cfg.shortLabel,
        fullLabel: cfg.label,
        score100: res.score100,
        grade: res.grade,
        gradeMeta: res.gradeMeta
      };
      if (res.score100 < minScore) minScore = res.score100;
      if (res.score100 > maxScore) {
        maxScore = res.score100;
        bestMood = moodId;
      }
    });

    const sGradeMoods = MOOD_ORDER.filter((m) => m !== 'balanced' && results[m].grade === 'S');
    return {
      byMood: results,
      swingRange: maxScore - minScore,
      cultureVsHealing: results.culture.score100 - results.healing.score100,
      bestMood,
      sGradeCount: sGradeMoods.length,
      sGradeMoods
    };
  }

  static buildNaverWalkUrl(props) {
    const label = `${props.dong_name || ''} ${props.street_name || ''}`.trim();
    const coords = Array.isArray(props.line_coords) && props.line_coords.length
      ? props.line_coords[0]
      : props.center;

    if (Array.isArray(coords) && coords.length >= 2) {
      const [lng, lat] = coords;
      // WGS84 -> Web Mercator (EPSG:3857) for Naver Map V5 web walking directions
      const x = ((lng * 20037508.34) / 180).toFixed(6);
      const y = ((Math.log(Math.tan(((90 + lat) * Math.PI) / 360)) / (Math.PI / 180)) * 20037508.34 / 180).toFixed(6);
      return `https://map.naver.com/p/directions/-/${x},${y},${encodeURIComponent(label)},,/-/walk`;
    }
    return `https://map.naver.com/p/search/${encodeURIComponent(label)}`;
  }

  static estimateWalkMinutes(length_m) {
    // 제안서 v3 기준 평균 보행 속도 분당 70m
    return Math.max(3, Math.round(Number(length_m || 500) / 70));
  }

  static getContextualSpotNote(props, activeMood = 'balanced') {
    const d = Number(props.density_dist_m || 6.0);
    const spots = props.spots_per_100m ? Number(props.spots_per_100m).toFixed(1) : '5.0';
    const interval = props.cafe_interval_m ? Math.round(props.cafe_interval_m) : 20;

    if (d < 5.0) {
      return {
        capped: true,
        badge: '과밀 보호 캡 작동',
        pinLabel: null,
        title: '보행 간격 5.0m 미만 · 스폰서 핀 자동 차단',
        message: `현재 평균 간격 ${d.toFixed(1)}m 과밀 구간으로 보행 쾌적성을 지키기 위해 제휴 매장 우선 노출과 지도 하이라이트 핀을 제한합니다.`
      };
    }

    const moodHints = {
      healing: {
        badge: '힐링 맞춤 스팟 매칭',
        pinLabel: '동선 찻집·서점',
        title: '동선 내 조용한 독립서점 · 전통 찻집 추천',
        message: `쾌적 간격(${d.toFixed(1)}m)이 확보된 구간입니다. 약 ${interval}m 간격의 로컬 스팟(${spots}곳/100m) 중 사색하기 좋은 정적 공간을 지도 위 핀으로 안내합니다.`
      },
      living: {
        badge: '마실 맞춤 스팟 매칭',
        pinLabel: '동선 베이커리·쉼터',
        title: '유모차·가족 동반 편한 베이커리 · 공원 쉼터',
        message: `${(props.car_control_label || '안심 보행 구간').split('(')[0].trim()}과 완만한 경사(${Number(props.slope_pct || 1).toFixed(1)}%)를 따라 편히 들를 수 있는 동선 스팟을 매칭합니다.`
      },
      culture: {
        badge: '문화·나들이 스팟 매칭',
        pinLabel: '동선 카페·쇼룸',
        title: '초역세권 골목 로스터리 카페 · 인디 쇼룸',
        message: `역 도보 ${Number(props.transit_walk_min || 3).toFixed(1)}분 접근성과 100m당 ${spots}곳의 스팟 밀도를 따라 전시·카페 코스를 자연스럽게 잇습니다.`
      },
      balanced: {
        badge: '무드 맞춤 동선 포인트',
        pinLabel: '동선 추천 스팟',
        title: `${props.dong_name || '동네'} 보행 동선 내 로컬 휴식 포인트`,
        message: `간격 ${d.toFixed(1)}m의 쾌적 구간으로, 약 ${interval}m마다 이어지는 카페·로컬 스팟(${spots}곳/100m) 중 대표 경유 포인트를 지도 위에 표시합니다.`
      }
    };

    return {
      capped: false,
      ...(moodHints[activeMood] || moodHints.balanced)
    };
  }
}

window.__walklistEvents = [];

function trackWalklistEvent(eventName, params = {}) {
  const entry = {
    eventName,
    params,
    timestamp: new Date().toISOString()
  };
  window.__walklistEvents.push(entry);
  if (window.__walklistEvents.length > 100) {
    window.__walklistEvents.shift();
  }

  const timeLabel = new Date().toLocaleTimeString('ko-KR', { hour12: false });
  console.log(
    `%c[WalkList GA4] ${eventName} %c(${timeLabel})`,
    'color: #029E47; font-weight: 700; background: #E6F9EE; padding: 2px 6px; border-radius: 4px;',
    'color: #737373;',
    params
  );

  if (typeof window.gtag === 'function') {
    try {
      window.gtag('event', eventName, params);
    } catch (err) {
      console.warn('gtag dispatch warning:', err);
    }
  }
}

window.WalkListEngine = {
  PRESET_CONFIGS,
  MOOD_ORDER,
  THEME_LABELS,
  GRADE_META,
  DATALAB_BENCHMARK,
  WalkEngine,
  trackWalklistEvent
};
