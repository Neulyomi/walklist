"""
WalkList v2.0 - Batch Data Builder
서울·대구·부산·경기·제주 등 전국 5대 핵심 권역 총 95개소 보행 권역에 대한
시/도 단위 공간 분할(Sharding) GeoJSON 및 요약 인덱스 자동 빌드 스크립트
"""

import json
import os
import sys

# Windows cp949 콘솔 이모지/한글 인코딩 호환
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# scripts 디렉터리 경로 등록
sys.path.insert(0, os.path.dirname(__file__))
from etl_pipeline import PublicDataSpatialEngine, haversine_distance_m
from extended_streets import ADDITIONAL_STREETS
from national_streets import NATIONAL_STREETS

# ==============================================================================
# 전국 5대 시/도 95개소 후보 거리 기본 데이터셋
# ==============================================================================

BASE_STREETS = [
    # ==========================================================================
    # 1. 서울특별시 (25개소)
    # ==========================================================================
    {
        "id": "seoul_seongsu_yeonmu", "province": "서울", "sido_code": "seoul", "sgg": "성동구", "dong": "성수동",
        "street_name": "성수동 연무장길", "vibe_desc": "붉은 벽돌 팩토리와 팝업스토어가 만드는 역동적인 트렌드 보행로",
        "theme": "🎨 팝업·문화", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 0.85, "car_control_label": "보행자우선도로 (시속 20km 제한)",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 4.8, "raw_event_freq": 0.98, "raw_local_spot": 0.96,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#성수연무장길 #팝업성지 #트렌드스트리트",
        "events_list": ["성수 디자인 페스티벌", "주말 글로벌 브랜드 팝업 마켓", "골목 버스킹"],
        "coords": [[127.0535, 37.5422], [127.0560, 37.5435], [127.0588, 37.5448]]
    },
    {
        "id": "seoul_ikseon_hanok", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "익선동",
        "street_name": "익선동 한옥마을 골목", "vibe_desc": "100년 한옥 골목 사이 감각적인 티하우스와 플라워 카페",
        "theme": "🏛️ 전통·한옥", "category": "heritage", "is_landmark": True,
        "raw_width_m": 2.8, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 골목",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.6, "raw_event_freq": 0.92, "raw_local_spot": 0.95,
        "cafe_interval_m": 12, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.98,
        "highlight_tag": "#익선동한옥 #고즈넉골목 #전통찻집",
        "events_list": ["익선 한옥 야행", "전통 공예 체험 워크숍"],
        "coords": [[126.9882, 37.5742], [126.9895, 37.5738], [126.9908, 37.5732]]
    },
    {
        "id": "seoul_deoksu_stonewall", "province": "서울", "sido_code": "seoul", "sgg": "중구", "dong": "정동",
        "street_name": "덕수궁 돌담길", "vibe_desc": "고궁 돌담과 플라타너스가 드리운 한국 대표 낭만 보행길",
        "theme": "🍁 낭만·역사", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "차 없는 낭만 보행전용거리",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 5.0, "raw_event_freq": 0.90, "raw_local_spot": 0.88,
        "cafe_interval_m": 28, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#덕수궁돌담길 #고궁산책 #낭만도보",
        "events_list": ["정동야행 축제", "돌담길 수문장 교대의식", "야외 아트 벤치전"],
        "coords": [[126.9745, 37.5658], [126.9732, 37.5670], [126.9720, 37.5682]]
    },
    {
        "id": "seoul_yeonnam_gyeongui", "province": "서울", "sido_code": "seoul", "sgg": "마포구", "dong": "연남동",
        "street_name": "연남동 경의선 숲길 (연트럴파크)", "vibe_desc": "철길을 품은 도심 선형공원 잔디밭과 감성 피크닉 거리",
        "theme": "🌿 공원·피크닉", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.2, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.94, "raw_local_spot": 0.92,
        "cafe_interval_m": 18, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#연트럴파크 #경의선숲길 #피크닉스팟",
        "events_list": ["연남 숲길 피크닉 데이", "잔디밭 어쿠스틱 버스킹"],
        "coords": [[126.9240, 37.5615], [126.9220, 37.5638], [126.9200, 37.5662]]
    },
    {
        "id": "seoul_mangwon_mangridan", "province": "서울", "sido_code": "seoul", "sgg": "마포구", "dong": "망원동",
        "street_name": "망원동 망리단길", "vibe_desc": "망원시장 활기와 아기자기한 독립서점, 디저트 숍의 조화",
        "theme": "☕ 로컬·디저트", "category": "local", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 0.85, "car_control_label": "보행자 안심 골목",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.9, "raw_event_freq": 0.86, "raw_local_spot": 0.94,
        "cafe_interval_m": 16, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#망리단길 #망원시장 #골목카페투어",
        "events_list": ["망원 로컬 북마켓", "골목 디저트 페스타"],
        "coords": [[126.9045, 37.5555], [126.9062, 37.5568], [126.9080, 37.5580]]
    },
    {
        "id": "seoul_samcheong_street", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "삼청동",
        "street_name": "삼청동 문화거리", "vibe_desc": "북악산 자락과 현대 미술관, 갤러리가 이어지는 고풍스러운 예술길",
        "theme": "🎨 갤러리·예술", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.85, "car_control_label": "보행자우선 관광거리",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 5.2, "raw_event_freq": 0.88, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#삼청동 #국립현대미술관 #갤러리산책",
        "events_list": ["삼청 갤러리 투어", "북촌 오픈스튜디오 워크숍"],
        "coords": [[126.9818, 37.5805], [126.9822, 37.5835], [126.9825, 37.5868]]
    },
    {
        "id": "seoul_seochon_sejong", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "통인동",
        "street_name": "서촌 세종마을 음식문화거리", "vibe_desc": "경복궁 서쪽 마을 옛 골목과 정겨운 통인시장 기름떡볶이의 향취",
        "theme": "🍲 미식·역사", "category": "local", "is_landmark": False,
        "raw_width_m": 3.4, "raw_car_control": 0.90, "car_control_label": "보행자 안심거리",
        "raw_slope_pct": 0.6, "raw_density_dist_m": 4.8, "raw_event_freq": 0.84, "raw_local_spot": 0.91,
        "cafe_interval_m": 18, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#서촌세종마을 #통인시장 #골목식도락",
        "events_list": ["서촌 엽전도시락 골목투어"],
        "coords": [[126.9708, 37.5772], [126.9715, 37.5788], [126.9722, 37.5802]]
    },
    {
        "id": "seoul_songpa_songridan", "province": "서울", "sido_code": "seoul", "sgg": "송파구", "dong": "송파동",
        "street_name": "송파 송리단길", "vibe_desc": "석촌호수 산책과 이색 브런치, 베이커리가 집결된 로컬 핫플",
        "theme": "☕ 브런치·호수", "category": "local", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 0.80, "car_control_label": "생활 보행우선 골목",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.87, "raw_local_spot": 0.94,
        "cafe_interval_m": 14, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#송리단길 #석촌호수맛집 #디저트로드",
        "events_list": ["송파 베이커리 팝업 스트리트"],
        "coords": [[127.1085, 37.5098], [127.1102, 37.5108], [127.1120, 37.5118]]
    },
    {
        "id": "seoul_mullae_creative", "province": "서울", "sido_code": "seoul", "sgg": "영등포구", "dong": "문래동",
        "street_name": "문래창작촌 철공소 골목", "vibe_desc": "철공소 기계음과 청년 예술가 공방이 공존하는 인더스트리얼 로드",
        "theme": "⚙️ 러스틱·예술", "category": "culture", "is_landmark": False,
        "raw_width_m": 3.2, "raw_car_control": 0.85, "car_control_label": "창작촌 보행골목",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.3, "raw_event_freq": 0.89, "raw_local_spot": 0.90,
        "cafe_interval_m": 20, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#문래창작촌 #철공소골목 #뉴트로감성",
        "events_list": ["문래 올래 아트페어", "철공단지 오픈스튜디오"],
        "coords": [[126.8975, 37.5145], [126.8992, 37.5158], [126.9010, 37.5170]]
    },
    {
        "id": "seoul_seongbuk_history", "province": "서울", "sido_code": "seoul", "sgg": "성북구", "dong": "성북동",
        "street_name": "성북동 역사문화산책로", "vibe_desc": "수연산방, 간송미술관, 길상사로 이어지는 도심 속 문학 산책",
        "theme": "🌲 숲·사색", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 0.85, "car_control_label": "역사문화거리 서행",
        "raw_slope_pct": 2.8, "raw_density_dist_m": 6.2, "raw_event_freq": 0.82, "raw_local_spot": 0.84,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.80,
        "highlight_tag": "#성북동 #수연산방 #길상사사색길",
        "events_list": ["성북동 훈민정음 문화제"],
        "coords": [[126.9975, 37.5925], [126.9990, 37.5950], [127.0005, 37.5980]]
    },
    {
        "id": "seoul_jungdong_gil", "province": "서울", "sido_code": "seoul", "sgg": "중구", "dong": "정동",
        "street_name": "정동 근대역사거리", "vibe_desc": "중명전과 구 러시아공사관, 정동극장이 늘어선 고풍스러운 근대 역사로",
        "theme": "🏛️ 근대·역사", "category": "heritage", "is_landmark": False,
        "raw_width_m": 5.0, "raw_car_control": 0.90, "car_control_label": "역사 보행우선도로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.1, "raw_event_freq": 0.89, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#정동길 #중명전 #근대문화유산",
        "events_list": ["정동 문화축제 & 극장 버스킹"],
        "coords": [[126.9712, 37.5665], [126.9698, 37.5680], [126.9682, 37.5695]]
    },
    {
        "id": "seoul_apgujeong_rodeo", "province": "서울", "sido_code": "seoul", "sgg": "강남구", "dong": "압구정동",
        "street_name": "압구정 로데오거리", "vibe_desc": "패션 플래그십 스토어와 프리미엄 다이닝이 빛나는 트렌디 쇼핑로드",
        "theme": "🛍️ 패션·트렌드", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.6, "raw_car_control": 0.80, "car_control_label": "보행자우선 쇼핑거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.7, "raw_event_freq": 0.92, "raw_local_spot": 0.95,
        "cafe_interval_m": 16, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#압구정로데오 #패션스트리트 #도산공원산책",
        "events_list": ["도산 패션 위크 팝업"],
        "coords": [[127.0375, 37.5265], [127.0395, 37.5255], [127.0415, 37.5245]]
    },
    {
        "id": "seoul_hannam_cafe", "province": "서울", "sido_code": "seoul", "sgg": "용산구", "dong": "한남동",
        "street_name": "한남동 카페거리 (리움미술관길)", "vibe_desc": "대사관촌 사이 미술관과 하이엔드 카페가 빚어내는 이국적 여유",
        "theme": "🎨 아트·카페", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 0.85, "car_control_label": "문화예술 보행로",
        "raw_slope_pct": 1.8, "raw_density_dist_m": 5.1, "raw_event_freq": 0.91, "raw_local_spot": 0.95,
        "cafe_interval_m": 18, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#한남동카페거리 #리움미술관 #이국적산책",
        "events_list": ["한남 아트 나이트마켓"],
        "coords": [[127.0015, 37.5375], [127.0035, 37.5365], [127.0055, 37.5355]]
    },
    {
        "id": "seoul_sinsa_garosu", "province": "서울", "sido_code": "seoul", "sgg": "강남구", "dong": "신사동",
        "street_name": "신사동 가로수길", "vibe_desc": "은행나무 가로수 아래 펼쳐진 글로벌 브랜드와 감각적인 스트리트",
        "theme": "🍂 가로수·쇼핑", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 0.80, "car_control_label": "가로수 상권 보행로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 4.6, "raw_event_freq": 0.90, "raw_local_spot": 0.93,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#신사가로수길 #은행나무거리 #도심쇼핑",
        "events_list": ["가로수길 가을 은행잎 축제"],
        "coords": [[127.0215, 37.5185], [127.0225, 37.5210], [127.0235, 37.5235]]
    },
    {
        "id": "seoul_euljiro_hipjiro", "province": "서울", "sido_code": "seoul", "sgg": "중구", "dong": "을지로3가",
        "street_name": "을지로 힙지로 골목길", "vibe_desc": "조명·인쇄 골목 사이 숨은 LP바와 와인바가 주는 반전 매력",
        "theme": "📻 뉴트로·골목", "category": "local", "is_landmark": True,
        "raw_width_m": 3.0, "raw_car_control": 0.85, "car_control_label": "을지로 생활골목",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.6, "raw_event_freq": 0.88, "raw_local_spot": 0.95,
        "cafe_interval_m": 12, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#힙지로 #을지로골목 #뉴트로바",
        "events_list": ["을지로 라이트 페스티벌"],
        "coords": [[126.9915, 37.5665], [126.9930, 37.5660], [126.9945, 37.5655]]
    },
    {
        "id": "seoul_buam_jahamun", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "부암동",
        "street_name": "부암동 자하문 언덕길", "vibe_desc": "인왕산 성곽과 미술관, 아담한 동네 베이커리가 있는 조용한 쉼터",
        "theme": "🌲 성곽·힐링", "category": "nature", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 0.85, "car_control_label": "언덕마을 보행로",
        "raw_slope_pct": 4.5, "raw_density_dist_m": 6.8, "raw_event_freq": 0.76, "raw_local_spot": 0.85,
        "cafe_interval_m": 38, "raw_transit_walk_min": 7.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#부암동자하문 #윤동주문학관 #성곽길산책",
        "events_list": ["부암동 숲길 걷기 행사"],
        "coords": [[126.9635, 37.5925], [126.9650, 37.5940], [126.9665, 37.5955]]
    },
    {
        "id": "seoul_gwanghwamun_plaza", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "세종로",
        "street_name": "광화문광장 보행공원길", "vibe_desc": "세종대왕 동상과 수화분수, 북악산이 한눈에 보이는 대한민국 대표 광장",
        "theme": "🏛️ 광장·역사", "category": "heritage", "is_landmark": True,
        "raw_width_m": 8.5, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 도심광장",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.98, "raw_local_spot": 0.86,
        "cafe_interval_m": 30, "raw_transit_walk_min": 1.5, "raw_transit_diversity": 0.99,
        "highlight_tag": "#광화문광장 #도심공원 #세종문화회관",
        "events_list": ["서울 빛초롱 축제", "광화문 야외 도서관 '책읽는 서울광장'"],
        "coords": [[126.9768, 37.5715], [126.9768, 37.5745], [126.9768, 37.5775]]
    },
    {
        "id": "seoul_yangjae_stream", "province": "서울", "sido_code": "seoul", "sgg": "서초구", "dong": "양재동",
        "street_name": "양재천 메타세쿼이아길", "vibe_desc": "울창한 메타세쿼이아 숲과 맑은 하천이 흐르는 강남권 최고의 녹색 쉼터",
        "theme": "🌊 수변·자연", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "하천 수변 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.2, "raw_event_freq": 0.88, "raw_local_spot": 0.87,
        "cafe_interval_m": 32, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#양재천 #메타세쿼이아길 #수변산책",
        "events_list": ["양재천 벚꽃 등불축제"],
        "coords": [[127.0425, 37.4785], [127.0455, 37.4800], [127.0485, 37.4815]]
    },
    {
        "id": "seoul_seorae_french", "province": "서울", "sido_code": "seoul", "sgg": "서초구", "dong": "반포동",
        "street_name": "서래마을 카페거리", "vibe_desc": "프랑스인 마을의 정취와 정통 크루아상, 와인 비스트로가 있는 이국적 골목",
        "theme": "🥐 이국·카페", "category": "local", "is_landmark": False,
        "raw_width_m": 4.0, "raw_car_control": 0.85, "car_control_label": "서래마을 보행우선로",
        "raw_slope_pct": 1.4, "raw_density_dist_m": 5.2, "raw_event_freq": 0.84, "raw_local_spot": 0.94,
        "cafe_interval_m": 20, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#서래마을 #프랑스마을 #몽마르뜨공원연결",
        "events_list": ["서래마을 한불 음악축제"],
        "coords": [[126.9985, 37.4985], [127.0000, 37.5005], [127.0015, 37.5025]]
    },
    {
        "id": "seoul_bukchon_gyedong", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "계동",
        "street_name": "북촌 계동길", "vibe_desc": "오랜 목욕탕과 흑백사진관, 한옥 공방이 지키는 따스한 아날로그 골목",
        "theme": "🏛️ 한옥·공방", "category": "heritage", "is_landmark": True,
        "raw_width_m": 3.5, "raw_car_control": 0.90, "car_control_label": "북촌 보행자우선골목",
        "raw_slope_pct": 1.5, "raw_density_dist_m": 5.0, "raw_event_freq": 0.86, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#북촌한옥마을 #계동길 #아날로그감성",
        "events_list": ["북촌 공방 오픈 투어"],
        "coords": [[126.9865, 37.5795], [126.9870, 37.5825], [126.9875, 37.5855]]
    },
    {
        "id": "seoul_cheonggye_stream", "province": "서울", "sido_code": "seoul", "sgg": "중구", "dong": "태평로",
        "street_name": "청계천 도심 수변산책로", "vibe_desc": "도심 빌딩숲 아래 맑은 물소리와 왜가리가 노니는 청량한 힐링 코스",
        "theme": "🌊 수변·빌딩숲", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 하천길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.95, "raw_local_spot": 0.90,
        "cafe_interval_m": 24, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#청계천 #도심속하천 #물소리산책",
        "events_list": ["청계천 등불축제", "청계천 야경 버스킹"],
        "coords": [[126.9785, 37.5690], [126.9830, 37.5690], [126.9875, 37.5690]]
    },
    {
        "id": "seoul_mapo_haneul_meta", "province": "서울", "sido_code": "seoul", "sgg": "마포구", "dong": "상암동",
        "street_name": "월드컵공원 메타세쿼이아길", "vibe_desc": "하늘공원 능선 아래 쭉 뻗은 웅장한 가로수 터널과 흙길의 평온함",
        "theme": "🌲 숲·힐링", "category": "nature", "is_landmark": False,
        "raw_width_m": 5.8, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 6.5, "raw_event_freq": 0.86, "raw_local_spot": 0.75,
        "cafe_interval_m": 45, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.85,
        "highlight_tag": "#하늘공원 #메타세쿼이아숲 #흙길러닝",
        "events_list": ["서울 억새축제 연계 행사"],
        "coords": [[126.8850, 37.5680], [126.8885, 37.5670], [126.8920, 37.5660]]
    },
    {
        "id": "seoul_haebangchon_sinheung", "province": "서울", "sido_code": "seoul", "sgg": "용산구", "dong": "용산동2가",
        "street_name": "해방촌 신흥시장길", "vibe_desc": "남산 아래 계단식 골목과 루프탑 뷰, 힙한 신흥시장 아케이드",
        "theme": "🌆 루프탑·골목", "category": "local", "is_landmark": True,
        "raw_width_m": 3.2, "raw_car_control": 0.85, "car_control_label": "언덕골목 보행로",
        "raw_slope_pct": 5.2, "raw_density_dist_m": 5.1, "raw_event_freq": 0.88, "raw_local_spot": 0.94,
        "cafe_interval_m": 16, "raw_transit_walk_min": 7.5, "raw_transit_diversity": 0.78,
        "highlight_tag": "#해방촌 #신흥시장 #남산노을뷰",
        "events_list": ["신흥시장 아티스트 마켓"],
        "coords": [[126.9860, 37.5440], [126.9875, 37.5455], [126.9890, 37.5470]]
    },
    {
        "id": "seoul_jamsil_seokchon", "province": "서울", "sido_code": "seoul", "sgg": "송파구", "dong": "잠실동",
        "street_name": "잠실 석촌호수 수변산책로", "vibe_desc": "롯데월드타워를 비추는 호수 둘레길과 봄 벚꽃 터널의 장관",
        "theme": "🌊 호수·벚꽃", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 호수공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.96, "raw_local_spot": 0.92,
        "cafe_interval_m": 20, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.98,
        "highlight_tag": "#석촌호수 #호수산책 #롯데월드타워뷰",
        "events_list": ["석촌호수 벚꽃축제", "호수 루미나리에 페스티벌"],
        "coords": [[127.1005, 37.5115], [127.1040, 37.5105], [127.1075, 37.5100]]
    },
    {
        "id": "seoul_gyeongridan_namsan", "province": "서울", "sido_code": "seoul", "sgg": "용산구", "dong": "이태원동",
        "street_name": "경리단길 언덕 산책로", "vibe_desc": "남산 숲길로 이어지는 다국적 레스토랑과 감성 펍이 밀집한 뷰 맛집 골목",
        "theme": "🍷 다국적·골목", "category": "local", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 0.85, "car_control_label": "이면도로 보행우선",
        "raw_slope_pct": 3.8, "raw_density_dist_m": 5.3, "raw_event_freq": 0.85, "raw_local_spot": 0.91,
        "cafe_interval_m": 20, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.84,
        "highlight_tag": "#경리단길 #이태원산책 #남산둘레길연결",
        "events_list": ["경리단 와인 & 푸드 위크"],
        "coords": [[126.9925, 37.5385], [126.9935, 37.5410], [126.9945, 37.5435]]
    },

    # ==========================================================================
    # 2. 대구광역시 (20개소)
    # ==========================================================================
    {
        "id": "daegu_suseong_lake", "province": "대구", "sido_code": "daegu", "sgg": "수성구", "dong": "두산동",
        "street_name": "수성못 수변산책로", "vibe_desc": "탁 트인 호수와 버드나무 길을 걷는 대구 대표 힐링 코스",
        "theme": "🌊 수변·자연", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.8, "raw_car_control": 1.0, "car_control_label": "수변공원 완전 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.95, "raw_local_spot": 0.93,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#수성못 #호수전망산책로 #수변데크로드",
        "events_list": ["수성못 야간 음악분수 버스킹", "수변 시민 플리마켓", "호수 낭만 산책제"],
        "coords": [[128.6140, 35.8265], [128.6175, 35.8280], [128.6210, 35.8300]]
    },
    {
        "id": "daegu_suseong_beomeo", "province": "대구", "sido_code": "daegu", "sgg": "수성구", "dong": "범어동",
        "street_name": "범어천 생태산책로", "vibe_desc": "도심 속 흐르는 맑은 하천과 징검다리 숲길",
        "theme": "🌿 하천·도심", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 0.95, "car_control_label": "하천변 보행전용길",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 4.9, "raw_event_freq": 0.85, "raw_local_spot": 0.88,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#범어천 #도심속생태하천 #징검다리산책",
        "events_list": ["범어 숲 산책 버스킹"],
        "coords": [[128.6250, 35.8580], [128.6270, 35.8560], [128.6290, 35.8540]]
    },
    {
        "id": "daegu_suseong_manchon", "province": "대구", "sido_code": "daegu", "sgg": "수성구", "dong": "만촌동",
        "street_name": "형봉산 둘레 숲길", "vibe_desc": "완만한 흙길과 피톤치드가 가득한 숲속 힐링로",
        "theme": "🌲 숲·힐링", "category": "nature", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "숲속 보행전용로",
        "raw_slope_pct": 2.1, "raw_density_dist_m": 5.5, "raw_event_freq": 0.75, "raw_local_spot": 0.78,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.85,
        "highlight_tag": "#만촌숲길 #피톤치드산책 #흙길워킹",
        "events_list": ["형봉산 숲 해설 투어"],
        "coords": [[128.6480, 35.8520], [128.6500, 35.8540], [128.6520, 35.8560]]
    },
    {
        "id": "daegu_suseong_museum", "province": "대구", "sido_code": "daegu", "sgg": "수성구", "dong": "황금동",
        "street_name": "국립대구박물관 정원산책로", "vibe_desc": "유물 야외 전시장과 고목이 어우러진 조용한 공원길",
        "theme": "🏛️ 역사·정원", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "박물관 공원 보행전용로",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 5.1, "raw_event_freq": 0.80, "raw_local_spot": 0.82,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#국립대구박물관 #정원산책 #고즈넉한쉼터",
        "events_list": ["박물관 주말 야외 문화축제"],
        "coords": [[128.6360, 35.8450], [128.6385, 35.8465], [128.6410, 35.8480]]
    },
    {
        "id": "daegu_jung_bongsan", "province": "대구", "sido_code": "daegu", "sgg": "중구", "dong": "봉산동",
        "street_name": "봉산문화거리", "vibe_desc": "화랑과 갤러리가 밀집된 고즈넉한 예술 골목",
        "theme": "🎨 갤러리·문화", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.90, "car_control_label": "보행자 우선도로 (차량 서행)",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.2, "raw_event_freq": 0.95, "raw_local_spot": 0.95,
        "cafe_interval_m": 24, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#봉산문화회관 #갤러리골목 #조용한예술산책",
        "events_list": ["봉산미술제 & 갤러리 골목 투어", "로컬 아티스트 공방 마켓"],
        "coords": [[128.5975, 35.8648], [128.5995, 35.8638], [128.6015, 35.8628]]
    },
    {
        "id": "daegu_jung_daebong", "province": "대구", "sido_code": "daegu", "sgg": "중구", "dong": "대봉동",
        "street_name": "김광석 다시그리기길", "vibe_desc": "신천 수변과 통기타 선율이 흐르는 벽화길",
        "theme": "🎸 음악·문화", "category": "culture", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "음악문화 보행전용길",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 5.1, "raw_event_freq": 0.95, "raw_local_spot": 0.94,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#김광석길 #벽화거리산책 #통기타선율",
        "events_list": ["거리 어쿠스틱 콘서트", "김광석 나의 노래 다시부르기"],
        "coords": [[128.6050, 35.8590], [128.6065, 35.8610], [128.6080, 35.8630]]
    },
    {
        "id": "daegu_jung_dongseong", "province": "대구", "sido_code": "daegu", "sgg": "중구", "dong": "동성로2가",
        "street_name": "동성로 야외 문화거리", "vibe_desc": "대구 심장부의 활기찬 대규모 보행자 전용 쇼핑거리",
        "theme": "🛍️ 번화가·쇼핑", "category": "culture", "is_landmark": True,
        "raw_width_m": 7.5, "raw_car_control": 1.0, "car_control_label": "완전 보행자 전용거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.5, "raw_event_freq": 0.96, "raw_local_spot": 0.96,
        "cafe_interval_m": 12, "raw_transit_walk_min": 1.5, "raw_transit_diversity": 0.99,
        "highlight_tag": "#동성로 #보행전용광장 #도심버스킹",
        "events_list": ["동성로 축제", "야외 스트리트 댄스 배틀"],
        "coords": [[128.5950, 35.8685], [128.5965, 35.8705], [128.5980, 35.8725]]
    },
    {
        "id": "daegu_jung_jongro", "province": "대구", "sido_code": "daegu", "sgg": "중구", "dong": "종로1가",
        "street_name": "종로 근대골목길", "vibe_desc": "대구 근대골목투어 코스와 오랜 한옥 맛집이 공존하는 길",
        "theme": "🏛️ 근대·역사", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.0, "raw_car_control": 0.85, "car_control_label": "역사문화 보행우선로",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.8, "raw_event_freq": 0.88, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.98,
        "highlight_tag": "#대구종로 #근대골목투어 #한옥골목",
        "events_list": ["대구 야행 근대골목 투어"],
        "coords": [[128.5910, 35.8690], [128.5925, 35.8705], [128.5940, 35.8720]]
    },
    {
        "id": "daegu_jung_samdeok", "province": "대구", "sido_code": "daegu", "sgg": "중구", "dong": "삼덕동",
        "street_name": "삼덕동 카페골목", "vibe_desc": "담장 허물기 발상지이자 개성 있는 독립 로스터리가 모인 골목",
        "theme": "☕ 감성·카페", "category": "local", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 0.85, "car_control_label": "주택가 보행우선로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.0, "raw_event_freq": 0.87, "raw_local_spot": 0.94,
        "cafe_interval_m": 16, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#삼덕동카페골목 #담장허물기 #로스터리투어",
        "events_list": ["삼덕 골목마켓"],
        "coords": [[128.6040, 35.8655], [128.6060, 35.8665], [128.6080, 35.8675]]
    },
    {
        "id": "daegu_nam_apsan_cafe", "province": "대구", "sido_code": "daegu", "sgg": "남구", "dong": "대명동",
        "street_name": "대명동 앞산 카페거리", "vibe_desc": "앞산 숲세권 전망과 주택 개조 대형 베이커리 카페의 정취",
        "theme": "☕ 카페·숲세권", "category": "local", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.85, "car_control_label": "앞산 보행친화거리",
        "raw_slope_pct": 1.6, "raw_density_dist_m": 5.1, "raw_event_freq": 0.86, "raw_local_spot": 0.95,
        "cafe_interval_m": 20, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#앞산카페거리 #앞산빨래터공원 #루프탑전망",
        "events_list": ["앞산 벚꽃 축제", "앞산 로컬 커피 페어"],
        "coords": [[128.5800, 35.8320], [128.5830, 35.8335], [128.5860, 35.8350]]
    },
    {
        "id": "daegu_nam_anjirang", "province": "대구", "sido_code": "daegu", "sgg": "남구", "dong": "대명동",
        "street_name": "안지랑 먹거리 산책로", "vibe_desc": "전국 유일의 특화 먹거리 골목과 활력 넘치는 보행거리",
        "theme": "🍲 미식·특화", "category": "local", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 0.85, "car_control_label": "안지랑 보행우선거리",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 4.8, "raw_event_freq": 0.89, "raw_local_spot": 0.90,
        "cafe_interval_m": 25, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#안지랑골목 #대구명물 #야간미식산책",
        "events_list": ["안지랑 곱창골목 페스티벌"],
        "coords": [[128.5720, 35.8375], [128.5745, 35.8390], [128.5770, 35.8405]]
    },
    {
        "id": "daegu_buk_unamji", "province": "대구", "sido_code": "daegu", "sgg": "북구", "dong": "구암동",
        "street_name": "칠곡 운암지 수변공원길", "vibe_desc": "함지산 기슭 운암지의 인공폭포와 짚라인 숲이 어우러진 수변로",
        "theme": "🌊 수변·호수", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 수변공원 보행전용로",
        "raw_slope_pct": 0.6, "raw_density_dist_m": 5.4, "raw_event_freq": 0.80, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#운암지 #수변공원 #칠곡힐링명소",
        "events_list": ["운암지 달빛 걷기대회"],
        "coords": [[128.5630, 35.9400], [128.5655, 35.9415], [128.5680, 35.9430]]
    },
    {
        "id": "daegu_buk_palgeo", "province": "대구", "sido_code": "daegu", "sgg": "북구", "dong": "동천동",
        "street_name": "팔거천 힐링산책로", "vibe_desc": "대구 3호선 지상철을 바라보며 걷는 시원한 생태하천길",
        "theme": "🌿 하천·지상철", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "하천 보행전용산책로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.1, "raw_event_freq": 0.82, "raw_local_spot": 0.85,
        "cafe_interval_m": 25, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#팔거천 #대구3호선뷰 #생태하천산책",
        "events_list": ["팔거천 힐링 걷기 한마당"],
        "coords": [[128.5520, 35.9320], [128.5540, 35.9350], [128.5560, 35.9380]]
    },
    {
        "id": "daegu_dalseong_hansil", "province": "대구", "sido_code": "daegu", "sgg": "달성군", "dong": "화원읍",
        "street_name": "남평문씨본리세거지 옛골목", "vibe_desc": "흙담과 고택이 만들어내는 조선 후기 정취의 힐링 돌담길",
        "theme": "🏛️ 고택·돌담", "category": "heritage", "is_landmark": True,
        "raw_width_m": 3.6, "raw_car_control": 1.0, "car_control_label": "마을 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 6.8, "raw_event_freq": 0.72, "raw_local_spot": 0.76,
        "cafe_interval_m": 40, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.80,
        "highlight_tag": "#남평문씨세거지 #인흥마을 #목화밭돌담길",
        "events_list": ["세거지 고택 달빛음악회"],
        "coords": [[128.4980, 35.7950], [128.5005, 35.7965], [128.5030, 35.7980]]
    },
    {
        "id": "daegu_dalseong_samunjin", "province": "대구", "sido_code": "daegu", "sgg": "달성군", "dong": "화원읍",
        "street_name": "사문진 주막촌 낙동강 생태길", "vibe_desc": "한국 최초 피아노 유입지와 낙동강 노을이 어우러진 나루터 산책로",
        "theme": "🌊 강변·역사", "category": "heritage", "is_landmark": False,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "생태공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.0, "raw_event_freq": 0.85, "raw_local_spot": 0.80,
        "cafe_interval_m": 35, "raw_transit_walk_min": 7.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#사문진주막촌 #낙동강노을 #피아노나루터",
        "events_list": ["달성 100대 피아노 콘서트"],
        "coords": [[128.4680, 35.8020], [128.4710, 35.8040], [128.4740, 35.8060]]
    },
    {
        "id": "daegu_dong_dongchon", "province": "대구", "sido_code": "daegu", "sgg": "동구", "dong": "효목동",
        "street_name": "동촌유원지 벚꽃산책길", "vibe_desc": "금호강변을 따라 피어나는 벚꽃과 오리배가 있는 대구의 오랜 휴식처",
        "theme": "🌊 강변·벚꽃", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "강변공원 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.90, "raw_local_spot": 0.89,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#동촌유원지 #금호강변 #벚꽃피크닉",
        "events_list": ["동촌 벚꽃 버스킹 축제"],
        "coords": [[128.6480, 35.8820], [128.6515, 35.8835], [128.6550, 35.8850]]
    },
    {
        "id": "daegu_dong_ayang", "province": "대구", "sido_code": "daegu", "sgg": "동구", "dong": "지저동",
        "street_name": "아양기찻길 보행로", "vibe_desc": "폐철교를 재생하여 만든 금호강 위 공중 전망 보행교",
        "theme": "🌉 폐철교·전망", "category": "culture", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "공중 보행전용교",
        "raw_slope_pct": 0.0, "raw_density_dist_m": 5.1, "raw_event_freq": 0.88, "raw_local_spot": 0.86,
        "cafe_interval_m": 28, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#아양기찻길 #금호강전망 #리사이클링명소",
        "events_list": ["아양 야간 미디어아트전"],
        "coords": [[128.6360, 35.8910], [128.6385, 35.8920], [128.6410, 35.8930]]
    },
    {
        "id": "daegu_seo_ihyeon", "province": "대구", "sido_code": "daegu", "sgg": "서구", "dong": "이현동",
        "street_name": "서구 이현공원 바람소리길", "vibe_desc": "생태연못과 잔디광장이 펼쳐진 서대구의 숨은 보석 같은 공원길",
        "theme": "🌲 공원·힐링", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.6, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 5.8, "raw_event_freq": 0.78, "raw_local_spot": 0.78,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.84,
        "highlight_tag": "#이현공원 #서대구힐링숲 #바람소리길",
        "events_list": ["이현 숲속 작은 음악회"],
        "coords": [[128.5380, 35.8750], [128.5410, 35.8765], [128.5440, 35.8780]]
    },
    {
        "id": "daegu_buk_chimsan", "province": "대구", "sido_code": "daegu", "sgg": "북구", "dong": "침산동",
        "street_name": "침산정 사색의 산책로", "vibe_desc": "침산정에 올라 신천과 금호강이 만나는 대구 도심 전경을 조망하는 길",
        "theme": "🌲 전망·사색", "category": "nature", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 1.0, "raw_slope_pct": 3.2,
        "car_control_label": "공원 계단 및 능선 보행로",
        "raw_density_dist_m": 6.2, "raw_event_freq": 0.74, "raw_local_spot": 0.80,
        "cafe_interval_m": 32, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#침산정 #대구야경명소 #도심전망숲길",
        "events_list": ["침산정 달빛 산책"],
        "coords": [[128.5860, 35.8920], [128.5885, 35.8940], [128.5910, 35.8960]]
    },
    {
        "id": "daegu_buk_goseong", "province": "대구", "sido_code": "daegu", "sgg": "북구", "dong": "고성동",
        "street_name": "고성동 벚꽃거리", "vibe_desc": "DGB대구은행파크 축구장 옆 벚꽃터널과 로컬 맛집이 즐비한 길",
        "theme": "⚽ 스포츠·벚꽃", "category": "local", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 0.85, "car_control_label": "보행우선거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.9, "raw_event_freq": 0.89, "raw_local_spot": 0.91,
        "cafe_interval_m": 18, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#고성동벚꽃길 #대팍산책 #축구와로컬",
        "events_list": ["대팍 매치데이 푸드 페스티벌"],
        "coords": [[128.5820, 35.8810], [128.5845, 35.8825], [128.5870, 35.8840]]
    },

    # ==========================================================================
    # 3. 부산광역시 (20개소)
    # ==========================================================================
    {
        "id": "busan_suyeong_gwangan", "province": "부산", "sido_code": "busan", "sgg": "수영구", "dong": "광안동",
        "street_name": "광안리 해변보행로", "vibe_desc": "광안대교 오션뷰와 주말 차 없는 문화의 거리가 펼쳐지는 활기찬 해변",
        "theme": "🌊 해변·야경", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.5, "raw_car_control": 0.95, "car_control_label": "주말 차 없는 거리 & 광안리 보행데크",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.98, "raw_local_spot": 0.96,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#광안리 #광안대교야경 #차없는거리",
        "events_list": ["광안리 M 드론라이트쇼", "해변 버스킹 페스티벌"],
        "coords": [[129.1175, 35.1525], [129.1205, 35.1538], [129.1235, 35.1550]]
    },
    {
        "id": "busan_haeundae_gunamro", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "우동",
        "street_name": "해운대 구남로 문화광장", "vibe_desc": "해운대역에서 백사장으로 이어지는 드넓은 보행전용 문화광장",
        "theme": "🏖️ 광장·축제", "category": "culture", "is_landmark": True,
        "raw_width_m": 8.0, "raw_car_control": 1.0, "car_control_label": "완전 보행자 전용 광장거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.6, "raw_event_freq": 0.97, "raw_local_spot": 0.95,
        "cafe_interval_m": 14, "raw_transit_walk_min": 1.5, "raw_transit_diversity": 0.98,
        "highlight_tag": "#구남로 #해운대광장 #모래축제광장",
        "events_list": ["해운대 모래축제 거리행진", "구남로 분수 버스킹"],
        "coords": [[129.1585, 35.1610], [129.1595, 35.1595], [129.1605, 35.1580]]
    },
    {
        "id": "busan_busanjin_jeonpo", "province": "부산", "sido_code": "busan", "sgg": "부산진구", "dong": "전포동",
        "street_name": "전포 카페거리", "vibe_desc": "공구상가 골목에서 글로벌 감성 카페와 소품샵 성지로 거듭난 길",
        "theme": "☕ 카페·소품", "category": "local", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 0.85, "car_control_label": "전포 보행우선 골목",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 4.7, "raw_event_freq": 0.94, "raw_local_spot": 0.98,
        "cafe_interval_m": 10, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#전포카페거리 #뉴욕타임스추천 #골목투어",
        "events_list": ["전포 커피 페스티벌", "플리마켓 골목전"],
        "coords": [[129.0645, 35.1545], [129.0665, 35.1558], [129.0685, 35.1570]]
    },
    {
        "id": "busan_yeongdo_huinnyeoul", "province": "부산", "sido_code": "busan", "sgg": "영도구", "dong": "영선동",
        "street_name": "흰여울문화마을 해안산책로", "vibe_desc": "절벽 위 하얀 집들과 남항 앞바다의 묘박지가 펼쳐지는 한국의 산토리니",
        "theme": "🌊 절벽·바다", "category": "nature", "is_landmark": True,
        "raw_width_m": 2.6, "raw_car_control": 1.0, "car_control_label": "절벽 보행전용 골목 & 데크",
        "raw_slope_pct": 3.5, "raw_density_dist_m": 5.2, "raw_event_freq": 0.89, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#흰여울문화마을 #절벽산책로 #영도바다뷰",
        "events_list": ["흰여울 골목 아트 페어"],
        "coords": [[129.0435, 35.0780], [129.0460, 35.0765], [129.0485, 35.0750]]
    },
    {
        "id": "busan_haeundae_dongbaek", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "우동",
        "street_name": "동백섬 해안둘레길", "vibe_desc": "울창한 동백나무 숲과 누리마루 APEC하우스, 바다 바위산책로",
        "theme": "🌲 동백숲·해안", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 해안공원 보행전용로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.2, "raw_event_freq": 0.88, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#동백섬 #누리마루 #해운대해안둘레길",
        "events_list": ["동백섬 달맞이 걷기"],
        "coords": [[129.1515, 35.1545], [129.1530, 35.1525], [129.1545, 35.1505]]
    },
    {
        "id": "busan_haeundae_cheongsapo", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "중동",
        "street_name": "청사포 다릿돌전망대 해안길", "vibe_desc": "해변열차 철길과 쌍둥이 등대, 스카이라인을 걷는 낭만 어촌로",
        "theme": "🚂 해변열차·바다", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "블루라인파크 보행데크",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 5.3, "raw_event_freq": 0.87, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#청사포 #다릿돌전망대 #블루라인파크",
        "events_list": ["청사포 등대 문화제"],
        "coords": [[129.1915, 35.1610], [129.1940, 35.1625], [129.1965, 35.1640]]
    },
    {
        "id": "busan_yeonje_oncheoncheon", "province": "부산", "sido_code": "busan", "sgg": "연제구", "dong": "연산동",
        "street_name": "온천천 시민공원 벚꽃길", "vibe_desc": "하천 양옆으로 피어나는 벚꽃터널과 온천천 카페거리의 조화",
        "theme": "🌸 하천·벚꽃", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "하천 수변 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.91, "raw_local_spot": 0.90,
        "cafe_interval_m": 20, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#온천천 #벚꽃산책 #온천천카페거리",
        "events_list": ["온천천 벚꽃 축제"],
        "coords": [[129.0820, 35.1950], [129.0850, 35.1970], [129.0880, 35.1990]]
    },
    {
        "id": "busan_yeongdo_kangkang", "province": "부산", "sido_code": "busan", "sgg": "영도구", "dong": "대평동",
        "street_name": "영도 깡깡이예술마을", "vibe_desc": "선박 수리 조선소의 망치 소리와 거리 미술이 융합된 문화 재생 골목",
        "theme": "⚓ 조선소·예술", "category": "culture", "is_landmark": False,
        "raw_width_m": 3.4, "raw_car_control": 0.85, "car_control_label": "예술마을 보행로",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.5, "raw_event_freq": 0.82, "raw_local_spot": 0.84,
        "cafe_interval_m": 35, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#깡깡이마을 #조선소재생 #영도문화마을",
        "events_list": ["깡깡이 유람선 & 예술골목 투어"],
        "coords": [[129.0340, 35.0930], [129.0360, 35.0945], [129.0380, 35.0960]]
    },
    {
        "id": "busan_jung_gwangbok", "province": "부산", "sido_code": "busan", "sgg": "중구", "dong": "광복동",
        "street_name": "남포동 광복로 패션거리", "vibe_desc": "용두산공원 에스컬레이터와 크리스마스트리 축제가 열리는 부산 원도심의 중심",
        "theme": "🛍️ 원도심·쇼핑", "category": "culture", "is_landmark": True,
        "raw_width_m": 6.8, "raw_car_control": 0.90, "car_control_label": "광복로 보행우선거리",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 4.6, "raw_event_freq": 0.95, "raw_local_spot": 0.94,
        "cafe_interval_m": 15, "raw_transit_walk_min": 1.5, "raw_transit_diversity": 0.98,
        "highlight_tag": "#광복로 #남포동패션거리 #용두산공원",
        "events_list": ["부산 크리스마스트리 문화축제"],
        "coords": [[129.0285, 35.0995], [129.0310, 35.0990], [129.0335, 35.0985]]
    },
    {
        "id": "busan_jung_jagalchi", "province": "부산", "sido_code": "busan", "sgg": "중구", "dong": "남포동",
        "street_name": "자갈치 해안수변로", "vibe_desc": "싱싱한 해산물 시장과 영도대교 도개 행사를 한눈에 보는 수변 데크",
        "theme": "🐟 시장·항구", "category": "local", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "수변 친수 보행데크",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.92, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#자갈치시장 #영도대교도개 #항구수변길",
        "events_list": ["부산 자갈치 축제"],
        "coords": [[129.0340, 35.0965], [129.0365, 35.0955], [129.0390, 35.0945]]
    },
    {
        "id": "busan_seo_songdo_cloud", "province": "부산", "sido_code": "busan", "sgg": "서구", "dong": "암남동",
        "street_name": "송도 구름산책로", "vibe_desc": "바다 위를 걷는 해상 스카이워크와 해상케이블카를 조망하는 바닷길",
        "theme": "🌉 스카이워크·바다", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "해상 보행전용교량",
        "raw_slope_pct": 0.0, "raw_density_dist_m": 5.1, "raw_event_freq": 0.89, "raw_local_spot": 0.86,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#송도구름산책로 #송도해수욕장 #해상스카이워크",
        "events_list": ["송도 바다마라톤 & 달빛걷기"],
        "coords": [[129.0205, 35.0760], [129.0225, 35.0750], [129.0245, 35.0740]]
    },
    {
        "id": "busan_saha_gamcheon", "province": "부산", "sido_code": "busan", "sgg": "사하구", "dong": "감천동",
        "street_name": "감천문화마을 골목길", "vibe_desc": "계단식 파스텔톤 집들과 골목 조형물이 어우러진 동화 같은 마을길",
        "theme": "🎨 계단·마을", "category": "culture", "is_landmark": True,
        "raw_width_m": 2.5, "raw_car_control": 1.0, "car_control_label": "마을 보행전용 골목",
        "raw_slope_pct": 5.8, "raw_density_dist_m": 5.1, "raw_event_freq": 0.94, "raw_local_spot": 0.90,
        "cafe_interval_m": 18, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.82,
        "highlight_tag": "#감천문화마을 #어린왕자포토존 #파스텔골목",
        "events_list": ["감천문화마을 골목축제"],
        "coords": [[129.0080, 35.0970], [129.0100, 35.0980], [129.0120, 35.0990]]
    },
    {
        "id": "busan_saha_dadaepo", "province": "부산", "sido_code": "busan", "sgg": "사하구", "dong": "다대동",
        "street_name": "다대포 고우니 생태길", "vibe_desc": "광활한 백사장과 갈대밭 사이 목재 데크로드를 따라 걷는 환상적인 일몰길",
        "theme": "🌅 일몰·습지", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "습지 보행전용데크",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.6, "raw_event_freq": 0.90, "raw_local_spot": 0.80,
        "cafe_interval_m": 35, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#다대포 #고우니생태길 #꿈의낙조분수",
        "events_list": ["다대포 일몰 음악회"],
        "coords": [[128.9660, 35.0480], [128.9685, 35.0495], [128.9710, 35.0510]]
    },
    {
        "id": "busan_suyeong_millak", "province": "부산", "sido_code": "busan", "sgg": "수영구", "dong": "민락동",
        "street_name": "민락수변공원길 (밀락더마켓)", "vibe_desc": "광안대교 측면 뷰와 복합문화공간 밀락더마켓이 결합된 해안 문화거리",
        "theme": "🏙️ 복합문화·바다", "category": "culture", "is_landmark": False,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "수변공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.92, "raw_local_spot": 0.93,
        "cafe_interval_m": 18, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#민락수변공원 #밀락더마켓 #광안대교측면뷰",
        "events_list": ["밀락 로컬 마켓 페스티벌"],
        "coords": [[129.1285, 35.1550], [129.1310, 35.1565], [129.1335, 35.1580]]
    },
    {
        "id": "busan_donggu_anchang", "province": "부산", "sido_code": "busan", "sgg": "동구", "dong": "범일동",
        "street_name": "범일동 안창마을 예술길", "vibe_desc": "산복도로 능선 위 벽화와 호랭이마을의 정취가 있는 힐링 산책로",
        "theme": "🎨 산복도로·벽화", "category": "local", "is_landmark": False,
        "raw_width_m": 3.0, "raw_car_control": 0.85, "car_control_label": "마을 보행길",
        "raw_slope_pct": 4.2, "raw_density_dist_m": 5.8, "raw_event_freq": 0.75, "raw_local_spot": 0.78,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.80,
        "highlight_tag": "#안창마을 #호랭이마을 #산복도로전망",
        "events_list": ["안창 벽화마을 투어"],
        "coords": [[129.0490, 35.1480], [129.0510, 35.1495], [129.0530, 35.1510]]
    },
    {
        "id": "busan_suyeong_mangmi", "province": "부산", "sido_code": "busan", "sgg": "수영구", "dong": "망미동",
        "street_name": "수영 망미골목 (망미단길)", "vibe_desc": "F1963 복합문화공간과 주택가 독립서점, 감성 공방이 모인 골목",
        "theme": "📚 독립서점·골목", "category": "culture", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 0.85, "car_control_label": "주택가 보행우선로",
        "raw_slope_pct": 0.6, "raw_density_dist_m": 5.1, "raw_event_freq": 0.86, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#망미단길 #F1963 #독립서점골목",
        "events_list": ["망미 골목 북토크 & 마켓"],
        "coords": [[129.1120, 35.1760], [129.1145, 35.1775], [129.1170, 35.1790]]
    },
    {
        "id": "busan_buk_hwamyeong", "province": "부산", "sido_code": "busan", "sgg": "북구", "dong": "화명동",
        "street_name": "화명생태공원 연꽃산책로", "vibe_desc": "낙동강변 넓은 습지와 튤립·연꽃단지, 수생식물이 어우러진 평화로운 길",
        "theme": "🌿 습지·자연", "category": "nature", "is_landmark": False,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 생태공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.8, "raw_event_freq": 0.82, "raw_local_spot": 0.80,
        "cafe_interval_m": 40, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#화명생태공원 #낙동강습지 #연꽃산책",
        "events_list": ["화명 가을 억새 축제"],
        "coords": [[129.0060, 35.2280], [129.0085, 35.2305], [129.0110, 35.2330]]
    },
    {
        "id": "busan_sasang_samrak", "province": "부산", "sido_code": "busan", "sgg": "사상구", "dong": "삼락동",
        "street_name": "삼락생태공원 벚꽃터널길", "vibe_desc": "전국 최장 벚꽃 터널과 메타세쿼이아 숲길이 이어지는 낙동강변 명소",
        "theme": "🌸 벚꽃·강변", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "낙동제방 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.2, "raw_event_freq": 0.94, "raw_local_spot": 0.83,
        "cafe_interval_m": 35, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#삼락생태공원 #벚꽃터널 #낙동제방길",
        "events_list": ["삼락 벚꽃축제", "부산 락페스티벌 연계길"],
        "coords": [[128.9810, 35.1660], [128.9835, 35.1690], [128.9860, 35.1720]]
    },
    {
        "id": "busan_gijang_orangdae", "province": "부산", "sido_code": "busan", "sgg": "기장군", "dong": "기장읍",
        "street_name": "기장 오랑대 해안산책로", "vibe_desc": "기암절벽과 거친 파도가 부딪히는 동해안 절경의 해안 산책길",
        "theme": "🌊 해안절벽·파도", "category": "nature", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "해안 보행데크",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 6.5, "raw_event_freq": 0.78, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.80,
        "highlight_tag": "#오랑대 #기장해안길 #일출명소",
        "events_list": ["오랑대 일출 걷기"],
        "coords": [[129.2280, 35.1950], [129.2305, 35.1970], [129.2330, 35.1990]]
    },
    {
        "id": "busan_gijang_ananti", "province": "부산", "sido_code": "busan", "sgg": "기장군", "dong": "기장읍",
        "street_name": "기장 아난티 해안산책길", "vibe_desc": "이국적인 리조트 건축과 바다 바위가 어우러진 럭셔리 힐링 산책로",
        "theme": "🏖️ 리조트·바다", "category": "local", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "수변 보행전용길",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.4, "raw_event_freq": 0.86, "raw_local_spot": 0.92,
        "cafe_interval_m": 25, "raw_transit_walk_min": 7.0, "raw_transit_diversity": 0.76,
        "highlight_tag": "#아난티코브 #기장해안데크 #오션뷰산책",
        "events_list": ["이터널저니 북토크"],
        "coords": [[129.2220, 35.1870], [129.2245, 35.1890], [129.2270, 35.1910]]
    },

    # ==========================================================================
    # 4. 경기도 (20개소)
    # ==========================================================================
    {
        "id": "gyeonggi_suwon_haengridan", "province": "경기", "sido_code": "gyeonggi", "sgg": "수원시 팔달구", "dong": "행궁동",
        "street_name": "수원 화성행궁 행리단길", "vibe_desc": "세계문화유산 수원화성 성곽과 한옥 카페, 감성 공방의 조화",
        "theme": "🏛️ 성곽·한옥", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 0.90, "car_control_label": "보행자 안심거리",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 4.9, "raw_event_freq": 0.94, "raw_local_spot": 0.95,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#행리단길 #수원화성 #화성행궁야간개장",
        "events_list": ["수원문화재 야행", "행궁동 골목마켓"],
        "coords": [[127.0135, 37.2840], [127.0155, 37.2855], [127.0175, 37.2870]]
    },
    {
        "id": "gyeonggi_seongnam_baekhyeon", "province": "경기", "sido_code": "gyeonggi", "sgg": "성남시 분당구", "dong": "백현동",
        "street_name": "판교 백현동 카페거리", "vibe_desc": "유럽풍 단독주택과 테라스 카페, 셀렉샵이 자아내는 여유로운 분위기",
        "theme": "☕ 테라스·유럽풍", "category": "local", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.85, "car_control_label": "주택가 보행친화거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.1, "raw_event_freq": 0.88, "raw_local_spot": 0.93,
        "cafe_interval_m": 18, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#백현동카페거리 #판교테라스 #유럽풍거리",
        "events_list": ["백현 플리마켓"],
        "coords": [[127.1080, 37.3875], [127.1105, 37.3890], [127.1130, 37.3905]]
    },
    {
        "id": "gyeonggi_seongnam_yuldong", "province": "경기", "sido_code": "gyeonggi", "sgg": "성남시 분당구", "dong": "율동",
        "street_name": "분당 율동공원 호수산책로", "vibe_desc": "번지점프대와 대형 호수, 갈대밭을 따라 걷는 분당 대표 힐링 코스",
        "theme": "🌊 호수·공원", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.6, "raw_car_control": 1.0, "car_control_label": "완전 호수공원 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.2, "raw_event_freq": 0.85, "raw_local_spot": 0.84,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#율동공원 #분당호수산책 #갈대밭둘레길",
        "events_list": ["율동 숲속 힐링음악회"],
        "coords": [[127.1480, 37.3780], [127.1510, 37.3795], [127.1540, 37.3810]]
    },
    {
        "id": "gyeonggi_goyang_bamridan", "province": "경기", "sido_code": "gyeonggi", "sgg": "고양시 일산동구", "dong": "정발산동",
        "street_name": "일산 밤리단길", "vibe_desc": "정발산 기슭 단독주택 골목에 숨겨진 프렌치 비스트로와 감성 앤틱샵",
        "theme": "🍷 앤틱·골목", "category": "local", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 0.85, "car_control_label": "단독주택 보행우선로",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 5.0, "raw_event_freq": 0.87, "raw_local_spot": 0.94,
        "cafe_interval_m": 16, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#밤리단길 #정발산동맛집 #앤틱공방골목",
        "events_list": ["밤리단길 앤틱 마켓"],
        "coords": [[126.7820, 37.6680], [126.7845, 37.6695], [126.7870, 37.6710]]
    },
    {
        "id": "gyeonggi_goyang_lake_park", "province": "경기", "sido_code": "gyeonggi", "sgg": "고양시 일산동구", "dong": "장항동",
        "street_name": "일산 호수공원 메타세쿼이아길", "vibe_desc": "동양 최대 인공호수 수변과 메타세쿼이아가 선사하는 광활한 도심 쉼터",
        "theme": "🌊 호수·메타숲", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.5, "raw_car_control": 1.0, "car_control_label": "완전 호수공원 보행전용로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.95, "raw_local_spot": 0.86,
        "cafe_interval_m": 30, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#일산호수공원 #고양국제꽃박람회 #메타세쿼이아",
        "events_list": ["고양국제꽃박람회", "호수공원 야외 버스킹"],
        "coords": [[126.7640, 37.6550], [126.7675, 37.6575], [126.7710, 37.6600]]
    },
    {
        "id": "gyeonggi_paju_heyri", "province": "경기", "sido_code": "gyeonggi", "sgg": "파주시", "dong": "탄현면",
        "street_name": "파주 헤이리예술마을 산책로", "vibe_desc": "건축가들의 개성 넘치는 뮤지엄과 자연 지형을 살린 예술 산책길",
        "theme": "🎨 건축·예술", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.95, "car_control_label": "예술마을 보행전용구간 다수",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 5.4, "raw_event_freq": 0.92, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.80,
        "highlight_tag": "#헤이리예술마을 #건축투어 #파주갤러리",
        "events_list": ["헤이리 판 아트 페스티벌"],
        "coords": [[126.7010, 37.7880], [126.7035, 37.7900], [126.7060, 37.7920]]
    },
    {
        "id": "gyeonggi_paju_book_city", "province": "경기", "sido_code": "gyeonggi", "sgg": "파주시", "dong": "문발동",
        "street_name": "파주출판도시 지혜의숲길", "vibe_desc": "책 향기 가득한 지혜의숲과 갈대 샛강을 끼고 걷는 인문학적 산책",
        "theme": "📚 책·갈대", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 0.90, "car_control_label": "출판단지 보행친화길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.3, "raw_event_freq": 0.90, "raw_local_spot": 0.88,
        "cafe_interval_m": 28, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.85,
        "highlight_tag": "#파주출판도시 #지혜의숲 #인문학산책",
        "events_list": ["파주 북소리 축제"],
        "coords": [[126.6850, 37.7050], [126.6880, 37.7075], [126.6910, 37.7100]]
    },
    {
        "id": "gyeonggi_suwon_gwanggyo_lake", "province": "경기", "sido_code": "gyeonggi", "sgg": "수원시 영통구", "dong": "하동",
        "street_name": "광교호수공원 어반레비", "vibe_desc": "원천호수 위를 걷는 도시적 감성의 수변 데크로드와 환상적인 야경",
        "theme": "🌃 수변·야경", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.2, "raw_car_control": 1.0, "car_control_label": "완전 수변 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.93, "raw_local_spot": 0.91,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#광교호수공원 #어반레비 #호수야경명소",
        "events_list": ["광교 호수 재즈 페스타"],
        "coords": [[127.0620, 37.2820], [127.0655, 37.2835], [127.0690, 37.2850]]
    },
    {
        "id": "gyeonggi_hwaseong_dongtan_lake", "province": "경기", "sido_code": "gyeonggi", "sgg": "화성시", "dong": "송동",
        "street_name": "동탄호수공원 루나로드", "vibe_desc": "루나분수쇼와 산척저수지 둘레를 잇는 친환경 수변 보행로",
        "theme": "🌊 분수·호수", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.4, "raw_car_control": 1.0, "car_control_label": "호수공원 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.91, "raw_local_spot": 0.89,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#동탄호수공원 #루나쇼 #수변산책",
        "events_list": ["동탄 루나쇼 페스티벌"],
        "coords": [[127.0980, 37.1680], [127.1010, 37.1695], [127.1040, 37.1710]]
    },
    {
        "id": "gyeonggi_gwacheon_grand_park", "province": "경기", "sido_code": "gyeonggi", "sgg": "과천시", "dong": "막계동",
        "street_name": "과천 서울대공원 둘레길", "vibe_desc": "청계산 기슭 숲과 저수지를 아우르는 수도권 최대 자연휴식로",
        "theme": "🌲 숲·호수", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 1.5, "raw_density_dist_m": 5.6, "raw_event_freq": 0.92, "raw_local_spot": 0.80,
        "cafe_interval_m": 40, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#서울대공원둘레길 #청계산자락 #숲길워킹",
        "events_list": ["서울대공원 벚꽃축제"],
        "coords": [[127.0180, 37.4320], [127.0215, 37.4340], [127.0250, 37.4360]]
    },
    {
        "id": "gyeonggi_yangpyeong_dumulmeori", "province": "경기", "sido_code": "gyeonggi", "sgg": "양평군", "dong": "양서면",
        "street_name": "양평 두물머리 물래길", "vibe_desc": "남한강과 북한강이 만나는 유려한 강물과 느티나무, 연꽃 정원의 정취",
        "theme": "🌊 두물머리·강변", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "생태 강변 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.8, "raw_event_freq": 0.88, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.78,
        "highlight_tag": "#두물머리 #양평물래길 #느티나무일출",
        "events_list": ["세미원 연꽃문화제"],
        "coords": [[127.3140, 37.5320], [127.3170, 37.5335], [127.3200, 37.5350]]
    },
    {
        "id": "gyeonggi_gapyeong_jarasum", "province": "경기", "sido_code": "gyeonggi", "sgg": "가평군", "dong": "가평읍",
        "street_name": "가평 자라섬 남도꽃길", "vibe_desc": "북한강 위 섬을 수놓는 사계절 꽃 테마정원과 재즈 페스티벌의 성지",
        "theme": "🌸 섬·꽃길", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 섬 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.7, "raw_event_freq": 0.90, "raw_local_spot": 0.78,
        "cafe_interval_m": 40, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.82,
        "highlight_tag": "#자라섬 #자라섬재즈페스티벌 #남도꽃정원",
        "events_list": ["자라섬 국제재즈페스티벌", "자라섬 남도 꽃축제"],
        "coords": [[127.5210, 37.8200], [127.5240, 37.8215], [127.5270, 37.8230]]
    },
    {
        "id": "gyeonggi_anyang_pyeongchon", "province": "경기", "sido_code": "gyeonggi", "sgg": "안양시 동안구", "dong": "평촌동",
        "street_name": "평촌 중앙공원길", "vibe_desc": "도심 속 조각공원과 시원한 분수, 은행나무 터널이 펼쳐진 안양의 심장부",
        "theme": "🌲 조각·공원", "category": "culture", "is_landmark": False,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.88, "raw_local_spot": 0.88,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#평촌중앙공원 #안양조각공원 #도심보행광장",
        "events_list": ["안양 시민축제"],
        "coords": [[126.9550, 37.3890], [126.9580, 37.3905], [126.9610, 37.3920]]
    },
    {
        "id": "gyeonggi_goyang_seoorung", "province": "경기", "sido_code": "gyeonggi", "sgg": "고양시 덕양구", "dong": "용두동",
        "street_name": "고양 서오릉 숲길", "vibe_desc": "유네스코 세계유산 왕릉과 소나무 숲길이 전하는 깊은 고요와 역사",
        "theme": "🌲 왕릉·솔숲", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "역사 유적 보행전용로",
        "raw_slope_pct": 1.8, "raw_density_dist_m": 6.8, "raw_event_freq": 0.78, "raw_local_spot": 0.80,
        "cafe_interval_m": 45, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.84,
        "highlight_tag": "#서오릉 #세계문화유산 #조선왕릉솔숲",
        "events_list": ["서오릉 왕릉음악회"],
        "coords": [[126.8960, 37.6250], [126.8985, 37.6275], [126.9010, 37.6300]]
    },
    {
        "id": "gyeonggi_bucheon_sangdong_lake", "province": "경기", "sido_code": "gyeonggi", "sgg": "부천시 원미구", "dong": "상동",
        "street_name": "부천 상동호수공원길", "vibe_desc": "호수 둘레길과 양귀비·메밀꽃밭, 수변 데크가 어우러진 부천의 오아시스",
        "theme": "🌸 호수·꽃밭", "category": "nature", "is_landmark": False,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.89, "raw_local_spot": 0.89,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#상동호수공원 #부천호수산책 #계절꽃단지",
        "events_list": ["부천 판타스틱 영화제 야외상영"],
        "coords": [[126.7490, 37.5050], [126.7515, 37.5065], [126.7540, 37.5080]]
    },
    {
        "id": "gyeonggi_yongin_bojeong_cafe", "province": "경기", "sido_code": "gyeonggi", "sgg": "용인시 기흥구", "dong": "보정동",
        "street_name": "용인 보정동 카페거리", "vibe_desc": "단풍나무 가로수와 아치형 조명 아래 펼쳐지는 로맨틱한 보행자거리",
        "theme": "☕ 단풍·카페", "category": "local", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 0.95, "car_control_label": "보행자 전용 문화거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.8, "raw_event_freq": 0.91, "raw_local_spot": 0.95,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#보정동카페거리 #죽전카페거리 #할로윈빛거리",
        "events_list": ["보정동 할로윈 축제", "가을 플리마켓"],
        "coords": [[127.1120, 37.3210], [127.1140, 37.3225], [127.1160, 37.3240]]
    },
    {
        "id": "gyeonggi_hanam_misa_lake", "province": "경기", "sido_code": "gyeonggi", "sgg": "하남시", "dong": "망월동",
        "street_name": "하남 미사호수공원길", "vibe_desc": "도심 속 인공호수와 음악분수, 감성 펍이 둘러싼 신도시 대표 수변길",
        "theme": "🌊 분수·수변", "category": "nature", "is_landmark": False,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "수변공원 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.88, "raw_local_spot": 0.91,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.93,
        "highlight_tag": "#미사호수공원 #하남수변산책 #미사강변",
        "events_list": ["미사 호수 버스킹"],
        "coords": [[127.1890, 37.5620], [127.1915, 37.5635], [127.1940, 37.5650]]
    },
    {
        "id": "gyeonggi_namyangju_dasan", "province": "경기", "sido_code": "gyeonggi", "sgg": "남양주시", "dong": "조안면",
        "street_name": "남양주 다산생태공원길", "vibe_desc": "정약용 유적지와 팔당호가 품은 연꽃습지, 고즈넉한 흙길 산책로",
        "theme": "🏛️ 실학·팔당호", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 생태공원 보행길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 6.2, "raw_event_freq": 0.84, "raw_local_spot": 0.80,
        "cafe_interval_m": 35, "raw_transit_walk_min": 7.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#다산생태공원 #정약용유적지 #팔당호산책",
        "events_list": ["남양주 다산문화제"],
        "coords": [[127.2780, 37.5250], [127.2810, 37.5265], [127.2840, 37.5280]]
    },
    {
        "id": "gyeonggi_siheung_gaetgol", "province": "경기", "sido_code": "gyeonggi", "sgg": "시흥시", "dong": "장곡동",
        "street_name": "시흥 갯골생태공원 벚꽃길", "vibe_desc": "옛 염전 부지와 흔들전망대, 소금창고가 있는 내만갯골 생태탐방로",
        "theme": "🌾 갯골·염전", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 생태공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.8, "raw_event_freq": 0.88, "raw_local_spot": 0.78,
        "cafe_interval_m": 40, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.80,
        "highlight_tag": "#시흥갯골생태공원 #흔들전망대 #소금창고둘레길",
        "events_list": ["시흥 갯골축제"],
        "coords": [[126.7720, 37.3880], [126.7750, 37.3900], [126.7780, 37.3920]]
    },
    {
        "id": "gyeonggi_uijeongbu_buyong", "province": "경기", "sido_code": "gyeonggi", "sgg": "의정부시", "dong": "신곡동",
        "street_name": "의정부 부용천 산책로", "vibe_desc": "의정부 경전철을 따라 흐르는 맑은 수변과 조팝나무 꽃길",
        "theme": "🌿 하천·경전철", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "하천 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.1, "raw_event_freq": 0.80, "raw_local_spot": 0.84,
        "cafe_interval_m": 25, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#부용천 #의정부경전철뷰 #수변산책로",
        "events_list": ["부용천 봄꽃 걷기대회"],
        "coords": [[127.0650, 37.7420], [127.0680, 37.7440], [127.0710, 37.7460]]
    },

    # ==========================================================================
    # 5. 제주특별자치도 (10개소)
    # ==========================================================================
    {
        "id": "jeju_aewol_handam", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "애월읍",
        "street_name": "애월 한담해안산책로", "vibe_desc": "에메랄드빛 바다와 검은 현무암 바위가 빚어내는 환상적인 해변길",
        "theme": "🌊 현무암·오션", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "완전 해안 보행전용길",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 5.2, "raw_event_freq": 0.92, "raw_local_spot": 0.96,
        "cafe_interval_m": 18, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.84,
        "highlight_tag": "#한담해안산책로 #애월카페거리 #현무암바다길",
        "events_list": ["한담 노을 버스킹"],
        "coords": [[126.3090, 33.4610], [126.3115, 33.4625], [126.3140, 33.4640]]
    },
    {
        "id": "jeju_jongdal_hydrangea", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "구좌읍",
        "street_name": "종달리 수국마을 돌담길", "vibe_desc": "돌담 너머 만발하는 파스텔톤 수국과 아기자기한 독립서점이 있는 마을길",
        "theme": "🌸 수국·돌담", "category": "local", "is_landmark": True,
        "raw_width_m": 3.4, "raw_car_control": 0.85, "car_control_label": "마을 보행우선로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 6.0, "raw_event_freq": 0.84, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#종달리 #수국길 #제주돌담마을",
        "events_list": ["종달리 수국 축제", "골목 북스테이"],
        "coords": [[126.9010, 33.4950], [126.9035, 33.4965], [126.9060, 33.4980]]
    },
    {
        "id": "jeju_seogwipo_leejungseop", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "서귀동",
        "street_name": "서귀포 이중섭 문화거리", "vibe_desc": "화가 이중섭의 거주지와 미술관, 주말 예술 벼룩시장이 열리는 문화의 거리",
        "theme": "🎨 미술·문화", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.95, "car_control_label": "이중섭 문화거리 보행우선로",
        "raw_slope_pct": 1.8, "raw_density_dist_m": 5.0, "raw_event_freq": 0.94, "raw_local_spot": 0.94,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#이중섭거리 #이중섭미술관 #서귀포예술마켓",
        "events_list": ["이중섭 예술제", "서귀포 작가의 산책길 투어"],
        "coords": [[126.5630, 33.2470], [126.5650, 33.2485], [126.5670, 33.2500]]
    },
    {
        "id": "jeju_saryeoni_forest", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "조천읍",
        "street_name": "사려니숲길 삼나무산책로", "vibe_desc": "안개 낀 삼나무 숲길과 화산송이 흙길이 주는 신비로운 피톤치드 힐링",
        "theme": "🌲 삼나무·원시림", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 숲속 보행전용길",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 7.5, "raw_event_freq": 0.82, "raw_local_spot": 0.70,
        "cafe_interval_m": 50, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#사려니숲길 #삼나무피톤치드 #화산송이길",
        "events_list": ["사려니 에코힐링 체험행사"],
        "coords": [[126.6380, 33.4020], [126.6415, 33.4045], [126.6450, 33.4070]]
    },
    {
        "id": "jeju_bijarim_forest", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "구좌읍",
        "street_name": "비자림 천년의 숲길", "vibe_desc": "500~800년 수령의 거대한 비자나무 군락지가 뿜어내는 태고의 숨결",
        "theme": "🌲 비자나무·치유", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "천연기념물 보행전용길",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 7.0, "raw_event_freq": 0.80, "raw_local_spot": 0.72,
        "cafe_interval_m": 45, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.78,
        "highlight_tag": "#비자림 #천년비자나무 #치유의숲",
        "events_list": ["비자림 숲 힐링 워킹"],
        "coords": [[126.8310, 33.4880], [126.8335, 33.4905], [126.8360, 33.4930]]
    },
    {
        "id": "jeju_gasiri_noksan", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "표선면",
        "street_name": "가시리 녹산로 유채꽃길", "vibe_desc": "벚꽃과 샛노란 유채꽃이 10km에 걸쳐 동시에 피어나는 한국의 아름다운 길",
        "theme": "🌸 유채꽃·벚꽃", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.90, "car_control_label": "봄철 꽃길 보행우선로",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 6.2, "raw_event_freq": 0.92, "raw_local_spot": 0.80,
        "cafe_interval_m": 35, "raw_transit_walk_min": 7.0, "raw_transit_diversity": 0.76,
        "highlight_tag": "#녹산로 #유채꽃축제 #봄꽃드라이브산책",
        "events_list": ["제주 유채꽃 축제"],
        "coords": [[126.7450, 33.4120], [126.7480, 33.4140], [126.7510, 33.4160]]
    },
    {
        "id": "jeju_hyeopjae_geumneung", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "한림읍",
        "street_name": "협재-금능 바당길", "vibe_desc": "비양도를 마주보는 백사장과 야자수 숲 사이를 맨발로 걷는 해변길",
        "theme": "🏖️ 비양도·백사장", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "해변 야자수 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.1, "raw_event_freq": 0.90, "raw_local_spot": 0.92,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#협재해수욕장 #금능해변 #비양도뷰",
        "events_list": ["협재 바다 노을 페스티벌"],
        "coords": [[126.2380, 33.3920], [126.2355, 33.3895], [126.2330, 33.3870]]
    },
    {
        "id": "jeju_seogwipo_chilsimri", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "서홍동",
        "street_name": "서귀포 칠십리시공원 산책로", "vibe_desc": "천지연폭포 절벽 상단에서 한라산과 서귀포항을 동시에 조망하는 시비 산책길",
        "theme": "🏞️ 폭포조망·시공원", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.6, "raw_density_dist_m": 6.0, "raw_event_freq": 0.82, "raw_local_spot": 0.84,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#칠십리시공원 #천지연폭포전망 #서귀포산책",
        "events_list": ["칠십리 시낭송 한마당"],
        "coords": [[126.5560, 33.2440], [126.5585, 33.2455], [126.5610, 33.2470]]
    },
    {
        "id": "jeju_hangyeong_windmill", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "한경면",
        "street_name": "신창 풍차해안 보행길", "vibe_desc": "바다 위 거대한 풍력발전기와 해상 인도교(생태체험장)를 걷는 이국적 명소",
        "theme": "💨 풍차·일몰", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "해상 인도교 보행전용길",
        "raw_slope_pct": 0.0, "raw_density_dist_m": 5.6, "raw_event_freq": 0.84, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.78,
        "highlight_tag": "#신창풍차해안도로 #해상인도교 #제주일몰명소",
        "events_list": ["신창 바람과 노을 걷기"],
        "coords": [[126.1680, 33.3420], [126.1710, 33.3440], [126.1740, 33.3460]]
    },
    {
        "id": "jeju_jocheon_seoubong", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "조천읍",
        "street_name": "함덕 서우봉 둘레길", "vibe_desc": "함덕 에메랄드빛 해변과 오름 위 야생화 꽃밭, 방목된 흑염소가 있는 길",
        "theme": "🏔️ 오름·에메랄드바다", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.6, "raw_car_control": 1.0, "car_control_label": "오름 능선 보행전용로",
        "raw_slope_pct": 2.8, "raw_density_dist_m": 5.8, "raw_event_freq": 0.89, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#함덕해수욕장 #서우봉둘레길 #오름산책",
        "events_list": ["함덕 서우봉 일출제"],
        "coords": [[126.6710, 33.5420], [126.6735, 33.5445], [126.6760, 33.5470]]
    }
]

# 총 295개소 전국 마스터 후보군 합성 (기존 190개소 + 전국 7개 권역 105개소 증설)
RAW_STREETS = BASE_STREETS + ADDITIONAL_STREETS + NATIONAL_STREETS

# ==============================================================================
# 시/도 메타데이터 정의 (BBOX, 센터 좌표, 기본 줌 레벨)
# ==============================================================================
REGION_META = {
    "seoul": {
        "code": "seoul",
        "name_ko": "서울특별시",
        "short_name": "서울",
        "center": [126.9780, 37.5665],
        "zoom": 12.5,
        "bbox": [126.734, 37.413, 127.269, 37.715]
    },
    "incheon": {
        "code": "incheon",
        "name_ko": "인천광역시",
        "short_name": "인천",
        "center": [126.6500, 37.4500],
        "zoom": 11.5,
        "bbox": [126.350, 37.300, 126.850, 37.650]
    },
    "gyeonggi": {
        "code": "gyeonggi",
        "name_ko": "경기도",
        "short_name": "경기",
        "center": [127.1000, 37.4000],
        "zoom": 10.5,
        "bbox": [126.350, 36.850, 127.850, 38.300]
    },
    "gangwon": {
        "code": "gangwon",
        "name_ko": "강원특별자치도",
        "short_name": "강원",
        "center": [128.3000, 37.7500],
        "zoom": 9.2,
        "bbox": [127.000, 37.000, 129.400, 38.600]
    },
    "daejeon": {
        "code": "daejeon",
        "name_ko": "대전광역시",
        "short_name": "대전",
        "center": [127.3845, 36.3504],
        "zoom": 12.0,
        "bbox": [127.250, 36.200, 127.550, 36.480]
    },
    "chungcheong": {
        "code": "chungcheong",
        "name_ko": "충청·세종권",
        "short_name": "충청",
        "center": [127.1500, 36.6000],
        "zoom": 9.5,
        "bbox": [126.150, 36.000, 128.200, 37.150]
    },
    "daegu": {
        "code": "daegu",
        "name_ko": "대구광역시",
        "short_name": "대구",
        "center": [128.6014, 35.8714],
        "zoom": 12.5,
        "bbox": [128.350, 35.600, 128.800, 36.050]
    },
    "busan": {
        "code": "busan",
        "name_ko": "부산광역시",
        "short_name": "부산",
        "center": [129.0756, 35.1796],
        "zoom": 12.0,
        "bbox": [128.750, 34.900, 129.350, 35.400]
    },
    "gyeongsang": {
        "code": "gyeongsang",
        "name_ko": "경상·영남권",
        "short_name": "경상",
        "center": [128.8000, 35.8000],
        "zoom": 9.0,
        "bbox": [127.800, 34.600, 129.600, 37.150]
    },
    "gwangju": {
        "code": "gwangju",
        "name_ko": "광주광역시",
        "short_name": "광주",
        "center": [126.8526, 35.1595],
        "zoom": 12.0,
        "bbox": [126.650, 35.050, 127.050, 35.250]
    },
    "jeolla": {
        "code": "jeolla",
        "name_ko": "전라·호남권",
        "short_name": "전라",
        "center": [127.1500, 35.3000],
        "zoom": 9.2,
        "bbox": [125.800, 34.200, 127.900, 36.150]
    },
    "jeju": {
        "code": "jeju",
        "name_ko": "제주특별자치도",
        "short_name": "제주",
        "center": [126.5312, 33.4996],
        "zoom": 11.0,
        "bbox": [126.100, 33.150, 126.980, 33.600]
    }
}


def main():
    print("=" * 70)
    print("🚀 [WalkList v2.0] 전국 5대 시/도 보행 권역 ETL & GeoJSON Sharding 빌드 시작")
    print(f"📊 총 입력 후보 거리 표본: {len(RAW_STREETS)}개소 (기존 95개소 대비 2배 증설 완료!)")
    print("=" * 70)

    engine = PublicDataSpatialEngine()
    processed_by_region = {k: [] for k in REGION_META.keys()}

    for item in RAW_STREETS:
        sido_code = item["sido_code"]
        if sido_code not in processed_by_region:
            print(f"⚠️ 알 수 없는 시/도 코드: {sido_code}")
            continue

        # 4대 공공데이터 공간 조인 및 지표 산출
        enriched = engine.simulate_spatial_join(item)

        # 동네 산책 권역 Polygon(면) 생성
        stroll_poly = engine.create_stroll_polygon(item["coords"])
        enriched["line_coords"] = item["coords"]

        # GeoJSON Feature 구조 생성 (면 Polygon 중심)
        feature = {
            "type": "Feature",
            "id": enriched["id"],
            "geometry": stroll_poly if stroll_poly else {
                "type": "LineString",
                "coordinates": item["coords"]
            },
            "properties": enriched
        }
        processed_by_region[sido_code].append(feature)

    output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "regions")
    os.makedirs(output_dir, exist_ok=True)

    index_summary = {
        "version": "2.0.0",
        "total_count": len(RAW_STREETS),
        "target_regions": list(REGION_META.keys()),
        "regions": {}
    }

    # 시/도별 GeoJSON 저장
    for sido_code, features in processed_by_region.items():
        meta = REGION_META[sido_code]
        avg_score = round(sum(f["properties"]["score_100"] for f in features) / len(features), 1) if features else 0
        landmarks = [f["properties"]["street_name"] for f in features if f["properties"].get("is_landmark", False)]

        geojson_obj = {
            "type": "FeatureCollection",
            "metadata": {
                "sido_code": sido_code,
                "name_ko": meta["name_ko"],
                "short_name": meta["short_name"],
                "count": len(features),
                "avg_score_100": avg_score,
                "bbox": meta["bbox"],
                "center": meta["center"],
                "default_zoom": meta["zoom"]
            },
            "features": features
        }

        geojson_file = os.path.join(output_dir, f"{sido_code}.geojson")
        with open(geojson_file, "w", encoding="utf-8") as f:
            json.dump(geojson_obj, f, ensure_ascii=False, indent=2)

        print(f"✅ [{meta['name_ko']}] {len(features)}개소 생성 완료 -> {geojson_file} (평균 {avg_score}점)")

        index_summary["regions"][sido_code] = {
            "name_ko": meta["name_ko"],
            "short_name": meta["short_name"],
            "count": len(features),
            "avg_score_100": avg_score,
            "bbox": meta["bbox"],
            "center": meta["center"],
            "default_zoom": meta["zoom"],
            "geojson_url": f"data/regions/{sido_code}.geojson",
            "landmark_count": len(landmarks),
            "landmarks": landmarks[:3]
        }

    # 전체 요약 index.json 저장
    index_file = os.path.join(output_dir, "index.json")
    with open(index_file, "w", encoding="utf-8") as f:
        json.dump(index_summary, f, ensure_ascii=False, indent=2)

    print(f"🎉 전체 인덱스 파일 생성 완료 -> {index_file}")
    print(f"✨ 총 {len(RAW_STREETS)}개소 공간 분할(Sharding) 및 Phase 2 지표 산출 완료!")

if __name__ == "__main__":
    main()
