/**
 * WalkList v3 - Naver Map V5 Warm-Tone Korean-First Style Adapter
 * - 영문 이중 표기 제거(한국어 단독 라벨)
 * - 원시 OSM 도로 실드(48;50, 61;30 등) 제거로 도심 시인성 극대화
 * - 스타일 호스팅 폰트 스택 자동 추출로 글리프 404 완전 제거
 */

(function () {
  const STYLE_URLS = {
    standard: 'https://tiles.openfreemap.org/styles/bright',
    light: 'https://tiles.openfreemap.org/styles/positron',
    fallback: 'https://basemaps.cartocdn.com/gl/voyager-gl-style/style.json'
  };

  const KOREAN_TEXT_FIELD = [
    'coalesce',
    ['get', 'name:ko'],
    ['get', 'name:nonlatin'],
    ['get', 'name'],
    ['get', 'name:latin']
  ];

  const NOISE_LAYER_SUBSTRINGS = [
    'building-3d',
    'highway-shield',
    'road_shield'
  ];

  function detectPrimaryFont(styleJson) {
    if (!styleJson?.layers) return ['Noto Sans Regular'];
    for (const layer of styleJson.layers) {
      const tf = layer.layout?.['text-font'];
      if (Array.isArray(tf) && tf.length > 0 && typeof tf[0] === 'string') {
        return [tf[0]];
      }
    }
    return ['Noto Sans Regular'];
  }

  function patchKoreanLabelsAndWarmPalette(styleJson, mode) {
    if (!styleJson || !Array.isArray(styleJson.layers)) return styleJson;
    const style = JSON.parse(JSON.stringify(styleJson));
    const isWarm = mode !== 'light';

    style.layers = style.layers
      .filter((layer) => {
        const id = (layer.id || '').toLowerCase();
        return !NOISE_LAYER_SUBSTRINGS.some((sub) => id.includes(sub));
      })
      .map((layer) => {
        const id = (layer.id || '').toLowerCase();
        layer.paint = layer.paint || {};
        layer.layout = layer.layout || {};

        // 1. 모든 지명/POI/도로 라벨을 한국어 단독 표기로 정규화
        if (layer.type === 'symbol' && layer.layout['text-field'] !== undefined) {
          const tfStr = JSON.stringify(layer.layout['text-field']);
          const isRef = tfStr.includes('"ref"');
          if (!isRef) {
            layer.layout['text-field'] = KOREAN_TEXT_FIELD;
          }
          layer.paint['text-halo-color'] = '#FFFFFF';
          layer.paint['text-halo-width'] = 1.8;

          // 지명 톤을 차분하게 정리해 WalkList 레이어와 위계 분리
          if (id.includes('place') || id.includes('city') || id.includes('town')) {
            layer.paint['text-color'] = '#3D444D';
          } else if (id.includes('road') || id.includes('highway') || id.includes('street')) {
            layer.paint['text-color'] = '#6B7280';
          }
        }

        if (!isWarm) {
          if (id === 'background') layer.paint['background-color'] = '#F8F9FA';
          if (id.includes('water') && layer.type === 'fill') layer.paint['fill-color'] = '#CBE3FA';
          if ((id.includes('park') || id.includes('grass') || id.includes('wood')) && layer.type === 'fill') {
            layer.paint['fill-color'] = '#E4F1DB';
          }
          return layer;
        }

        // 2. 네이버 지도 V5 웜톤 베이스맵 컬러 패치
        if (id === 'background' && layer.type === 'background') {
          layer.paint['background-color'] = '#F6F5F2';
        } else if ((id.includes('landuse-residential') || id.includes('landuse_residential') || id.includes('landuse-suburb')) && layer.type === 'fill') {
          layer.paint['fill-color'] = '#F3F1EC';
        } else if ((id.includes('landuse-commercial') || id.includes('landuse-school') || id.includes('landuse-hospital')) && layer.type === 'fill') {
          layer.paint['fill-color'] = '#EFECE6';
        } else if ((id.includes('park') || id.includes('wood') || id.includes('grass') || id.includes('forest')) && layer.type === 'fill') {
          layer.paint['fill-color'] = '#DAEED0';
        } else if (id === 'water' || (id.startsWith('water') && layer.type === 'fill')) {
          layer.paint['fill-color'] = id.includes('shadow') ? '#A3CFF8' : '#B5DBFC';
        } else if (id.includes('waterway') && layer.type === 'line') {
          layer.paint['line-color'] = '#B5DBFC';
        } else if (id.includes('building') && layer.type === 'fill') {
          layer.paint['fill-color'] = '#ECE9E3';
          layer.paint['fill-outline-color'] = '#E2DFD8';
        } else if (layer.type === 'line' && !id.includes('boundary') && !id.includes('rail')) {
          const isCasing = id.includes('casing') || id.includes('case');
          if (isCasing) {
            if (id.includes('motorway') || id.includes('trunk') || id.includes('primary')) {
              layer.paint['line-color'] = '#E8C57B';
            } else {
              layer.paint['line-color'] = '#E5E2DA';
            }
          } else if (id.includes('motorway') || id.includes('highway_motorway')) {
            layer.paint['line-color'] = '#FAD887';
          } else if (id.includes('trunk') || id.includes('primary')) {
            layer.paint['line-color'] = '#FDEEB0';
          } else if (id.includes('secondary') || id.includes('tertiary')) {
            layer.paint['line-color'] = '#FEF8DE';
          } else if (id.includes('minor') || id.includes('service') || id.includes('street') || id.includes('road')) {
            layer.paint['line-color'] = '#FFFFFF';
          }
        }

        return layer;
      });

    return style;
  }

  async function fetchJsonWithTimeout(url, timeoutMs = 3800) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const res = await fetch(url, { signal: controller.signal });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } finally {
      clearTimeout(timer);
    }
  }

  async function fetchNaverTonedStyle(mode = 'standard') {
    const primaryUrl = mode === 'light' ? STYLE_URLS.light : STYLE_URLS.standard;
    try {
      const rawStyle = await fetchJsonWithTimeout(primaryUrl, 3800);
      const fontStack = detectPrimaryFont(rawStyle);
      return {
        style: patchKoreanLabelsAndWarmPalette(rawStyle, mode),
        fontStack,
        source: mode === 'light' ? 'openfreemap_positron_ko' : 'openfreemap_warm_ko'
      };
    } catch (err) {
      console.warn('OpenFreeMap 스타일 로드 실패, Carto Voyager 폴백 전환:', err.message);
      try {
        const fbStyle = await fetchJsonWithTimeout(STYLE_URLS.fallback, 4000);
        const fontStack = detectPrimaryFont(fbStyle);
        return {
          style: patchKoreanLabelsAndWarmPalette(fbStyle, mode),
          fontStack,
          source: 'carto_voyager_ko_fallback'
        };
      } catch (fbErr) {
        console.warn('폴백 스타일 로드 실패:', fbErr.message);
        return {
          style: primaryUrl,
          fontStack: ['Noto Sans Regular'],
          source: 'direct_url_fallback'
        };
      }
    }
  }

  window.WalkMapStyle = {
    fetchNaverTonedStyle,
    patchKoreanLabelsAndWarmPalette
  };
})();
