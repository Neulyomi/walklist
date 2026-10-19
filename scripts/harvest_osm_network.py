"""
WalkList v2.0 - Automated Network Harvester (OSM Overpass API)
사람의 수동 개입 0%! 특정 권역의 Bounding Box를 주면
오픈스트리트맵(OSM)에서 실제 보행자 전용 도로망(Pedestrian/Footway/Living Street)을
기계적으로 스크래핑하여 4대 보행 지표 평가와 GeoJSON을 자동 산출하는 파이프라인
"""

import urllib.request
import urllib.parse
import json
import math
import sys
import os
import time
from typing import Dict, List, Any, Tuple

# Windows 콘솔 인코딩 대응
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(__file__))
from etl_pipeline import WalkabilityCalculator, haversine_distance_m, calculate_bbox, calculate_center

import ssl

# Overpass API 전 세계 엔드포인트 풀
OVERPASS_ENDPOINTS = [
    "https://lz4.overpass-api.de/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter"
]

class AutomatedNetworkHarvester:
    """
    OSM Overpass API 기반 전국 보행 도로망 자동 수집 및 지표 생성기
    """

    def __init__(self, min_length_m: float = 100.0):
        self.min_length_m = min_length_m
        self.ssl_ctx = ssl.create_default_context()
        self.ssl_ctx.check_hostname = False
        self.ssl_ctx.verify_mode = ssl.CERT_NONE

    def query_overpass(self, bbox: Tuple[float, float, float, float]) -> Dict[str, Any]:
        """
        bbox: (min_lat, min_lon, max_lat, max_lon)
        Overpass QL 쿼리 실행 (경량화 및 타임아웃 45초 지정)
        """
        min_lat, min_lon, max_lat, max_lon = bbox
        
        # 콤팩트하고 빠른 QL 쿼리
        query = f"""
        [out:json][timeout:45];
        (
          way["highway"~"pedestrian|living_street"]({min_lat},{min_lon},{max_lat},{max_lon});
          way["highway"="footway"]["name"]({min_lat},{min_lon},{max_lat},{max_lon});
        );
        out body;
        >;
        out skel qt;
        """

        data = urllib.parse.urlencode({"data": query}).encode("utf-8")
        
        last_error = None
        for endpoint in OVERPASS_ENDPOINTS:
            for retry in range(2):
                try:
                    print(f"📡 OSM Overpass API 쿼리 전송 중: {endpoint} (시도 {retry+1})...")
                    req = urllib.request.Request(
                        endpoint,
                        data=data,
                        headers={
                            "User-Agent": "WalkListHarvester/2.0"
                        }
                    )
                    with urllib.request.urlopen(req, timeout=30, context=self.ssl_ctx) as resp:
                        raw_text = resp.read().decode("utf-8")
                        return json.loads(raw_text)
                except Exception as e:
                    print(f"⚠️ {endpoint} 응답 실패: {e}")
                    last_error = e
                    time.sleep(1.5)

        raise RuntimeError(f"모든 Overpass 엔드포인트 쿼리 실패: {last_error}")

    def parse_and_reconstruct(self, osm_data: Dict[str, Any], region_label: str = "권역") -> List[Dict[str, Any]]:
        """
        Overpass 결과(nodes + ways)로부터 실제 연속 보행 LineString 지오메트리 복원
        """
        elements = osm_data.get("elements", [])
        
        # 1. 노드 딕셔너리 구축 {node_id: (lon, lat)}
        nodes = {}
        for elem in elements:
            if elem.get("type") == "node":
                nodes[elem["id"]] = (round(elem["lon"], 6), round(elem["lat"], 6))

        # 2. Way 파싱 및 지오메트리 조립
        harvested_features = []
        way_count = 0

        for elem in elements:
            if elem.get("type") != "way":
                continue

            way_count += 1
            node_ids = elem.get("nodes", [])
            coords = [nodes[nid] for nid in node_ids if nid in nodes]

            if len(coords) < 2:
                continue

            # 총 길이 계산
            length_m = 0.0
            for i in range(len(coords) - 1):
                length_m += haversine_distance_m(coords[i], coords[i + 1])

            # 길이 필터링: 최소 길이 미만 단편(Fragment) 제거
            if length_m < self.min_length_m:
                continue

            tags = elem.get("tags", {})
            street_name = tags.get("name:ko") or tags.get("name")
            highway_type = tags.get("highway", "pedestrian")
            surface = tags.get("surface", "paved")

            # 이름이 없는 경우 유형별 자동 명명
            if not street_name:
                type_kr = "보행자전용길" if highway_type == "pedestrian" else "생활보행로"
                street_name = f"{region_label} {type_kr} {elem['id']}"

            # OSM 태그 기반 원시 물리 지표 추정 (Zero-Heuristic 물리 태그 반영)
            # 폭(width)
            width_raw = tags.get("width")
            try:
                width_m = float(width_raw) if width_raw else (4.5 if highway_type == "pedestrian" else 3.8)
            except ValueError:
                width_m = 4.0

            # 경사도(incline)
            incline_tag = tags.get("incline", "")
            slope_pct = 1.0
            if "%" in incline_tag:
                try:
                    slope_pct = abs(float(incline_tag.replace("%", "")))
                except ValueError:
                    slope_pct = 1.2
            elif incline_tag in ["up", "down"]:
                slope_pct = 3.5

            # 차량 통제 등급 (car_control)
            if highway_type == "pedestrian":
                car_control = 1.0
                car_label = "완전 보행자 전용거리 (OSM highway=pedestrian)"
            elif highway_type == "living_street":
                car_control = 0.90
                car_label = "보행자 우선도로 (OSM highway=living_street)"
            else:
                car_control = 0.95
                car_label = "산책로 (OSM highway=footway)"

            # 4대 지표 산출용 속성 객체
            props = {
                "id": f"osm_{elem['id']}",
                "street_name": street_name,
                "highway_type": highway_type,
                "surface": surface,
                "dong_name": f"{region_label} 도로망",
                "vibe_desc": f"OSM 도로망 데이터에서 자동 추출된 {car_label} (총연장 {length_m:.0f}m)",
                "theme": "🚶 도로망·탐색",
                "category": "local",
                "width_m": round(width_m, 1),
                "car_control": car_control,
                "car_control_label": car_label,
                "slope_pct": round(slope_pct, 1),
                "density_dist_m": 5.0, # 표준 골든존 기준값
                "event_freq": 0.85,
                "local_spot": 0.88,
                "transit_walk_min": 3.5,
                "transit_diversity": 0.90,
                "total_length_m": round(length_m, 1),
                "center": calculate_center(coords),
                "bbox": calculate_bbox(coords),
                "highlight_tag": f"#OSM수집 #{highway_type} #자동추출",
                "is_landmark": False,
                "events_list": ["OSM 자동 도로망 스크래퍼 추출 구간"],
                "source": "OpenStreetMap Overpass API Automated Harvester"
            }

            # Phase 2 4대 보행 지표 과학적 평가 적용
            evaluated = WalkabilityCalculator.evaluate(props)

            feature = {
                "type": "Feature",
                "id": evaluated["id"],
                "geometry": {
                    "type": "LineString",
                    "coordinates": coords
                },
                "properties": evaluated
            }
            harvested_features.append(feature)

        print(f"📊 원본 Way {way_count}개 중 길이 {self.min_length_m}m 이상 유효 보행로 {len(harvested_features)}개 자동 복원 완료!")
        return harvested_features

    def harvest_region(self, region_name: str, bbox: Tuple[float, float, float, float], output_file: str) -> int:
        """
        지정 권역에 대해 Overpass 수집 -> 평가 -> GeoJSON 저장 원클릭 실행
        """
        print("=" * 70)
        print(f"🌾 [Automated Network Harvester] {region_name} 보행 도로망 자동 크롤링 시작")
        print(f"📍 BBox: {bbox}")
        print("=" * 70)

        osm_raw = self.query_overpass(bbox)
        features = self.parse_and_reconstruct(osm_raw, region_label=region_name)

        if not features:
            print(f"⚠️ {region_name} 권역에서 필터 조건에 부합하는 보행로를 찾지 못했습니다.")
            return 0

        avg_score = round(sum(f["properties"]["score_100"] for f in features) / len(features), 1)

        geojson_obj = {
            "type": "FeatureCollection",
            "metadata": {
                "generator": "WalkList Automated Network Harvester v2.0",
                "region_name": region_name,
                "harvested_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "count": len(features),
                "avg_score_100": avg_score,
                "min_length_m": self.min_length_m
            },
            "features": features
        }

        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(geojson_obj, f, ensure_ascii=False, indent=2)

        print(f"💾 {region_name} 자동 수집 결과 저장 완료: {output_file} (총 {len(features)}개소, 평균 {avg_score}점)")
        return len(features)


# 전국 5대 핵심 권역 기본 프리셋 BBox 정의: (min_lat, min_lon, max_lat, max_lon)
NATIONWIDE_PRESETS = {
    "seoul": {
        "name": "서울 사대문 도심",
        "bbox": (37.555, 126.970, 37.585, 127.010),
        "output": "harvested_seoul_core.geojson"
    },
    "daegu": {
        "name": "대구 동성로·반월당 중심지",
        "bbox": (35.860, 128.585, 35.880, 128.615),
        "output": "harvested_daegu_core.geojson"
    },
    "busan": {
        "name": "부산 서면·전포 중심가",
        "bbox": (35.148, 129.052, 35.168, 129.072),
        "output": "harvested_busan_core.geojson"
    },
    "gyeonggi": {
        "name": "경기 수원 화성행궁 일원",
        "bbox": (37.275, 127.005, 37.295, 127.025),
        "output": "harvested_suwon_core.geojson"
    },
    "jeju": {
        "name": "제주 시청·탑동 해안가",
        "bbox": (33.495, 126.515, 33.525, 126.545),
        "output": "harvested_jeju_core.geojson"
    }
}


def main():
    import argparse
    parser = argparse.ArgumentParser(description="WalkList v2.0 - 전국 보행 도로망 완전 자동 수집기")
    parser.add_argument("--region", choices=list(NATIONWIDE_PRESETS.keys()) + ["all"], default="seoul",
                        help="수집할 프리셋 권역 (seoul, daegu, busan, gyeonggi, jeju, all)")
    parser.add_argument("--min-length", type=float, default=100.0, help="최소 보행로 길이 필터링 (미터)")
    parser.add_argument("--bbox", type=str, default=None, help="임의 BBox (min_lat,min_lon,max_lat,max_lon)")
    parser.add_argument("--name", type=str, default="사용자 정의 권역", help="임의 BBox 권역 이름")
    args = parser.parse_args()

    harvester = AutomatedNetworkHarvester(min_length_m=args.min_length)
    output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "regions")

    # 1. 사용자 임의 BBox 모드
    if args.bbox:
        coords = [float(x.strip()) for x in args.bbox.split(",")]
        if len(coords) != 4:
            print("❌ BBox 형식 오류: min_lat,min_lon,max_lat,max_lon 형식으로 입력해야 합니다.")
            return
        bbox_tuple = (coords[0], coords[1], coords[2], coords[3])
        out_path = os.path.join(output_dir, "harvested_custom.geojson")
        cnt = harvester.harvest_region(args.name, bbox_tuple, out_path)
        print(f"🎉 [{args.name}] 자동 수집 완료: {cnt}개소")
        return

    # 2. 전국 일괄 또는 개별 프리셋 모드
    targets = list(NATIONWIDE_PRESETS.keys()) if args.region == "all" else [args.region]

    for code in targets:
        preset = NATIONWIDE_PRESETS[code]
        out_path = os.path.join(output_dir, preset["output"])
        cnt = harvester.harvest_region(preset["name"], preset["bbox"], out_path)
        print(f"🎉 [{preset['name']}] 자동 수집 완료: {cnt}개소 -> {out_path}\n")

if __name__ == "__main__":
    main()
