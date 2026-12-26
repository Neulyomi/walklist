/**
 * WalkList v3 - Core Walkability Engine, Mood Presets,
 * Naver Walking Deep-Link & DataLab Benchmark
 */

const PRESET_CONFIGS = {
  balanced: {
    id: 'balanced',
    label: '전체 추천',
    shortLabel: '전체 추천',
    icon: 'compass',
    weights: { env: 0.331, pop: 0.306, eve: 0.128, tra: 0.235 },
    summary: '도보 환경 33.1% · 인구밀도 30.6% · 대중교통 접근성 23.5% · 로컬 콘텐츠 12.8%'
  },
  healing: {
    id: 'healing',
    label: '조용히 힐링하기',
    shortLabel: '조용히 힐링',
    icon: 'trees',
    weights: { env: 0.250, pop: 0.525, eve: 0.065, tra: 0.160 },
    summary: '인구밀도 52.5% · 도보 환경 25.0% · 대중교통 접근성 16.0% · 로컬 콘텐츠 6.5%'
  },
  living: {
    id: 'living',
    label: '편하게 마실가기',
    shortLabel: '편하게 마실',
    icon: 'footprints',
    weights: { env: 0.567, pop: 0.263, eve: 0.046, tra: 0.124 },
    summary: '도보 환경 56.7% · 인구밀도 26.3% · 대중교통 접근성 12.4% · 로컬 콘텐츠 4.6%'
  },
  culture: {
    id: 'culture',
    label: '문화생활도 중요해',
    shortLabel: '문화·놀거리',
    icon: 'coffee',
    weights: { env: 0.197, pop: 0.128, eve: 0.263, tra: 0.412 },
    summary: '대중교통 접근성 41.2% · 로컬 콘텐츠 26.3% · 도보 환경 19.7% · 인구밀도 12.8%'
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
  B: { grade: 'B', label: '일상 추천 산책길', color: '#B45309', softBg: '#FEF3C7', mapFill: '#F59E0B', mapStroke: '#D97706' },
  C: { grade: 'C', label: '테마·상권 특화', color: '#4B5563', softBg: '#F3F4F6', mapFill: '#94A3B8', mapStroke: '#64748B' },
  D: { grade: 'D', label: '혼잡·보행 주의', color: '#6B7280', softBg: '#F3F4F6', mapFill: '#94A3B8', mapStroke: '#475569' }
};

// 네이버 데이터랩 서울 대표 12개 거리 대조 데이터 전수 (2025.12~2026.11 실측, 부록 C 동기화)
const DATALAB_BENCHMARK = [
  {
    id: 'seoul_songpa_songridan',
    region: 'seoul',
    searchRank: '1위',
    searchIndex: 40.8,
    featured: true,
    verdict: '인기 높지만 혼잡',
    verdictTone: 'warn',
    note: '서울 검색 1위 핫플이지만 차가 함께 다니는 좁은 길(3.8m)과 인파(4.9m) 때문에 걷기 피로가 커요'
  },
  {
    id: 'seoul_gwanghwamun_plaza',
    region: 'seoul',
    searchRank: '2위',
    searchIndex: 37.8,
    featured: false,
    verdict: '인지도·쾌적성 균형',
    verdictTone: 'good',
    note: '검색 2위 도심 명소이면서 폭 8.5m 넓은 보행광장 덕분에 마실·문화 타입 모두 81점 A등급이에요'
  },
  {
    id: 'seoul_sinsa_garosu',
    region: 'seoul',
    searchRank: '3위',
    searchIndex: 36.5,
    featured: true,
    verdict: '인지도·체감 차이',
    verdictTone: 'warn',
    note: '검색량은 상위권이지만 여유 간격(4.6m) 부족과 상권 혼잡으로 실제 거리 점수는 D등급이에요'
  },
  {
    id: 'seoul_ikseon_hanok',
    region: 'seoul',
    searchRank: '4위',
    searchIndex: 34.8,
    featured: true,
    verdict: '좁은 골목 혼잡',
    verdictTone: 'warn',
    note: '카페와 교통은 최상급이지만 보도 폭 2.8m·간격 4.6m로 붐벼 조용한 산책은 쉽게 지쳐요'
  },
  {
    id: 'seoul_yeonnam_gyeongui',
    region: 'seoul',
    searchRank: '5위',
    searchIndex: 28.4,
    featured: false,
    verdict: '검증된 도심 숲길',
    verdictTone: 'good',
    note: '데이터랩 기준점(1.00배) 거리로 넓은 보행전용 녹지(6.2m)와 골목 상권이 균형을 이뤄요'
  },
  {
    id: 'seoul_deoksu_stonewall',
    region: 'seoul',
    searchRank: '6위',
    searchIndex: 22.8,
    featured: false,
    verdict: '고궁 보행 명소',
    verdictTone: 'good',
    note: '차량 통제 시간대와 5.5m 돌담길 보도가 어우러져 편하게 마실가기(80점 A)에 잘 맞아요'
  },
  {
    id: 'seoul_songpa_olympic',
    region: 'seoul',
    searchRank: '7위',
    searchIndex: 17.5,
    featured: false,
    verdict: '쾌적 공원 상위권',
    verdictTone: 'good',
    note: '넓은 산책로(6.0m)와 여유 간격(5.4m)을 갖춰 전체 추천 84점 A·마실 91점 S등급을 기록했어요'
  },
  {
    id: 'seoul_junggu_namsan_pine',
    region: 'seoul',
    searchRank: '8위',
    searchIndex: 16.0,
    featured: true,
    verdict: '숨은 S급 2관왕',
    verdictTone: 'good',
    note: '검색량은 상위 핫플의 절반 이하이지만 힐링 90점(S)·마실 94점(S)으로 서울 유일 2관왕에 올랐어요'
  },
  {
    id: 'seoul_mangwon_mangridan',
    region: 'seoul',
    searchRank: '9위',
    searchIndex: 10.2,
    featured: false,
    verdict: '생활상권 보행 혼잡',
    verdictTone: 'warn',
    note: '가게 밀도는 높지만 차도와 맞닿은 3.6m 골목에 인파(4.9m)가 몰려 거리 점수는 D등급이에요'
  },
  {
    id: 'seoul_seongsu_yeonmu',
    region: 'seoul',
    searchRank: '10위',
    searchIndex: 6.8,
    featured: true,
    verdict: '문화 +27점 반등',
    verdictTone: 'blue',
    note: '조용히 힐링(49점 D)에선 붐벼 밀리지만 문화생활 타입으로 바꾸면 76점 B로 +27점 뛰어올라요'
  },
  {
    id: 'seoul_samcheong_street',
    region: 'seoul',
    searchRank: '11위',
    searchIndex: 1.6,
    featured: false,
    verdict: '역 접근성·동선 약점',
    verdictTone: 'warn',
    note: '분위기는 차분하지만 지하철 접근성과 경사·보행 폭 한계로 전체 추천 58점 D등급에 머물러요'
  },
  {
    id: 'seoul_yongsan_park',
    region: 'seoul',
    searchRank: '12위',
    searchIndex: 0.6,
    featured: true,
    verdict: '숨은 명품 산책길',
    verdictTone: 'good',
    note: '검색 순위는 가장 낮지만 넓은 보행전용 공원길(5.0m) 덕분에 전체 추천 83점 A등급이에요'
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
        desc: '어깨가 스칠 만큼 붐비는 활기찬 구간',
        isOvercrowdedCap: true
      };
    }
    if (d < 6.5) {
      return {
        d: Number(d.toFixed(1)),
        label: '도란도란',
        text: `도란도란 ${d.toFixed(1)}m`,
        tag: 'vibrant',
        desc: '도심의 생동감과 걸음의 여유가 함께 느껴지는 구간',
        isOvercrowdedCap: false
      };
    }
    if (d < 8.5) {
      return {
        d: Number(d.toFixed(1)),
        label: '오순도순',
        text: `오순도순 ${d.toFixed(1)}m`,
        tag: 'optimal',
        desc: '시야가 트이고 걷기 가장 쾌적한 구간',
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

    // 4개 항목이 현재 산책 타입 총점(score100)에 실제로 기여한 점수(소수 1자리, 합계 === score100)
    const keys = ['env', 'pop', 'eve', 'tra'];
    const subs = { env: subEnv, pop: subPop, eve: subEve, tra: subTra };
    const exactContrib = {};
    const tenths = {};
    keys.forEach((k) => {
      const val = weightedSum > 0 ? score100 * ((w[k] * subs[k]) / weightedSum) : 0;
      exactContrib[k] = val;
      tenths[k] = Math.floor(val * 10);
    });
    const rem = score100 * 10 - keys.reduce((acc, k) => acc + tenths[k], 0);
    const byFrac = [...keys].sort((a, b) => (exactContrib[b] * 10 - tenths[b]) - (exactContrib[a] * 10 - tenths[a]));
    for (let i = 0; i < rem; i += 1) {
      tenths[byFrac[i % keys.length]] += 1;
    }
    const contributions = {};
    keys.forEach((k) => {
      contributions[k] = Number((tenths[k] / 10).toFixed(1));
    });

    return {
      score100,
      scorePrecise: Number(rawScore.toFixed(1)),
      grade: gradeMeta.grade,
      gradeLabel: gradeMeta.label,
      gradeMeta,
      weights: w,
      subScores: { env: subEnv, pop: subPop, eve: subEve, tra: subTra },
      contributions,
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
        badge: '활기찬 혼잡 구간',
        pinLabel: null,
        title: '사람이 많이 붐비는 활기찬 상권',
        message: `평균 여유 간격 ${d.toFixed(1)}m로 사람이 많이 모이는 거리예요. 조용한 산책보다는 볼거리·놀거리 나들이에 어울려요.`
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
        badge: '산책 타입 맞춤 동선 포인트',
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
