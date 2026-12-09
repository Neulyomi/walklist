"""
WalkList v2.0 - National Extended Streets Dataset
전국 7대 추가 권역 (총 105개소 신규 데이터셋)
1. 인천광역시 (incheon, 15개소)
2. 대전광역시 (daejeon, 12개소)
3. 광주광역시 (gwangju, 12개소)
4. 강원특별자치도 (gangwon, 18개소)
5. 전라·호남권 (jeolla, 18개소)
6. 경상·영남권 (gyeongsang, 18개소)
7. 충청·세종권 (chungcheong, 12개소)
"""

NATIONAL_STREETS = [
    # ==========================================================================
    # 1. 인천광역시 (incheon, 15개소)
    # ==========================================================================
    {
        "id": "incheon_songdo_central", "province": "인천", "sido_code": "incheon", "sgg": "연수구", "dong": "송도동",
        "street_name": "송도 센트럴파크 해수공원길", "vibe_desc": "국내 최초 해수공원 위 카약과 미래형 마천루가 어우러진 이국적 산책로",
        "theme": "🏙️ 미래도시·해수공원", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.5, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 공원길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 7.5, "raw_event_freq": 0.95, "raw_local_spot": 0.92,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#송도센트럴파크 #해수공원 #마천루야경",
        "events_list": ["송도 불빛축제", "주말 보트 페스티벌"],
        "coords": [[126.6310, 37.3910], [126.6340, 37.3925], [126.6375, 37.3940]]
    },
    {
        "id": "incheon_junggu_gaehang", "province": "인천", "sido_code": "incheon", "sgg": "중구", "dong": "중앙동",
        "street_name": "인천 개항장 근대문화거리", "vibe_desc": "140년 전 일본·청국 조계지 붉은 벽돌 창고와 감성 카페가 늘어선 역사거리",
        "theme": "🏛️ 개항역사·근대", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 0.90, "car_control_label": "보행자우선 역사거리",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 6.0, "raw_event_freq": 0.92, "raw_local_spot": 0.95,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#개항장거리 #제물포구락부 #근대건축",
        "events_list": ["개항장 문화재야행", "골목 흑백사진 축제"],
        "coords": [[126.6190, 37.4735], [126.6215, 37.4742], [126.6240, 37.4750]]
    },
    {
        "id": "incheon_junggu_chinatown", "province": "인천", "sido_code": "incheon", "sgg": "중구", "dong": "선린동",
        "street_name": "차이나타운 & 송월동 동화마을길", "vibe_desc": "화려한 패루와 붉은 등롱, 세계명작 벽화가 이어지는 이색 테마골목",
        "theme": "🏮 이국·벽화", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.85, "car_control_label": "주말 보행전용 특화거리",
        "raw_slope_pct": 2.2, "raw_density_dist_m": 5.2, "raw_event_freq": 0.94, "raw_local_spot": 0.90,
        "cafe_interval_m": 18, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#차이나타운 #송월동동화마을 #화려한벽화",
        "events_list": ["짜장면 축제", "거리 버스킹 페스티벌"],
        "coords": [[126.6170, 37.4755], [126.6195, 37.4765], [126.6220, 37.4772]]
    },
    {
        "id": "incheon_bupyeong_pyeongridan", "province": "인천", "sido_code": "incheon", "sgg": "부평구", "dong": "부평동",
        "street_name": "부평 평리단길 카페골목", "vibe_desc": "부평문화의거리 뒤편 옛 커튼골목을 재생한 인더스트리얼 로스터리 성지",
        "theme": "☕ 감성카페·골목", "category": "local", "is_landmark": False,
        "raw_width_m": 3.2, "raw_car_control": 0.95, "car_control_label": "보행전용 문화골목",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.4, "raw_event_freq": 0.88, "raw_local_spot": 0.96,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#부평평리단길 #로스터리카페 #골목감성",
        "events_list": ["평리단 골목마켓"],
        "coords": [[126.7215, 37.4915], [126.7235, 37.4925], [126.7255, 37.4935]]
    },
    {
        "id": "incheon_namdong_gwolridan", "province": "인천", "sido_code": "incheon", "sgg": "남동구", "dong": "구월동",
        "street_name": "구월동 궐리단길 감성거리", "vibe_desc": "주택을 개조한 감각적인 브런치 카페와 소품샵이 늘어선 인천 핫플레이스",
        "theme": "🎨 브런치·소품샵", "category": "local", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 0.80, "car_control_label": "생활도로 보행우선",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 5.6, "raw_event_freq": 0.86, "raw_local_spot": 0.94,
        "cafe_interval_m": 14, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#궐리단길 #구월동핫플 #주택개조카페",
        "events_list": ["구월 플리마켓"],
        "coords": [[126.7010, 37.4435], [126.7030, 37.4445], [126.7055, 37.4458]]
    },
    {
        "id": "incheon_wolmido_boardwalk", "province": "인천", "sido_code": "incheon", "sgg": "중구", "dong": "북성동",
        "street_name": "월미도 문화의거리 바다산책로", "vibe_desc": "서해 바다 낙조와 유람선 소리, 갈매기가 벗이 되는 해안 목재데크길",
        "theme": "🌊 서해·낙조", "category": "nature", "is_landmark": True,
        "raw_width_m": 7.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 해안거리",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.8, "raw_event_freq": 0.92, "raw_local_spot": 0.86,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#월미도 #바다산책 #서해낙조명소",
        "events_list": ["월미 바다 버스킹", "여름 해변음악회"],
        "coords": [[126.5960, 37.4740], [126.5985, 37.4760], [126.6010, 37.4780]]
    },
    {
        "id": "incheon_seogu_cheongna_canal", "province": "인천", "sido_code": "incheon", "sgg": "서구", "dong": "청라동",
        "street_name": "청라 커넬웨이 수변산책로", "vibe_desc": "도심 한복판을 가로지르는 인공 수로와 테라스 카페를 잇는 쾌적한 물길",
        "theme": "💧 수변·커넬", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "완전 수변 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.2, "raw_event_freq": 0.88, "raw_local_spot": 0.90,
        "cafe_interval_m": 20, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#청라커넬웨이 #수변산책 #테라스카페",
        "events_list": ["청라 호수 페스티벌"],
        "coords": [[126.6505, 37.5300], [126.6535, 37.5315], [126.6570, 37.5330]]
    },
    {
        "id": "incheon_donggu_baedari", "province": "인천", "sido_code": "incheon", "sgg": "동구", "dong": "창영동",
        "street_name": "배다리 헌책방골목", "vibe_desc": "오래된 종이 냄새와 드라마 도깨비의 노란 책방이 반기는 레트로 골목길",
        "theme": "📚 레트로·책방", "category": "heritage", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 0.90, "car_control_label": "보행우선 문화골목",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 7.8, "raw_event_freq": 0.80, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#배다리헌책방 #도깨비촬영지 #레트로골목",
        "events_list": ["배다리 책피움 축제"],
        "coords": [[126.6345, 37.4705], [126.6365, 37.4715], [126.6390, 37.4725]]
    },
    {
        "id": "incheon_soraepogu_deck", "province": "인천", "sido_code": "incheon", "sgg": "남동구", "dong": "논현동",
        "street_name": "소래포구 해오름공원 해안데크길", "vibe_desc": "포구의 활기와 갯벌 생태, 바닷바람을 온전히 느끼는 해변 산책로",
        "theme": "🦀 갯벌·포구", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 해안공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.5, "raw_event_freq": 0.90, "raw_local_spot": 0.84,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#소래포구 #해오름공원 #갯벌산책",
        "events_list": ["소래포구 축제"],
        "coords": [[126.7340, 37.4000], [126.7365, 37.4015], [126.7390, 37.4030]]
    },
    {
        "id": "incheon_yeongjong_seaside", "province": "인천", "sido_code": "incheon", "sgg": "중구", "dong": "중산동",
        "street_name": "영종도 씨사이드파크 해변산책로", "vibe_desc": "인천대교와 송도 마천루를 바다 건너 조망하며 걷는 8km 수변 힐링길",
        "theme": "🚲 바다·조망", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 수변공원",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 8.5, "raw_event_freq": 0.82, "raw_local_spot": 0.80,
        "cafe_interval_m": 45, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#영종씨사이드파크 #인천대교뷰 #바다힐링길",
        "events_list": ["영종 바다마켓"],
        "coords": [[126.5380, 37.4815], [126.5410, 37.4835], [126.5445, 37.4855]]
    },
    {
        "id": "incheon_ganghwa_onsuri", "province": "인천", "sido_code": "incheon", "sgg": "강화군", "dong": "길상면",
        "street_name": "강화 온수리 성공회 성당길", "vibe_desc": "전통 한옥 양식의 100년 성당과 정겨운 시골 돌담이 이어지는 고즈넉한 길",
        "theme": "⛪ 한옥성당·돌담", "category": "heritage", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 0.90, "car_control_label": "시골마을 보행우선길",
        "raw_slope_pct": 0.6, "raw_density_dist_m": 9.5, "raw_event_freq": 0.75, "raw_local_spot": 0.80,
        "cafe_interval_m": 40, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.80,
        "highlight_tag": "#온수리성공회 #강화산책 #한옥성당",
        "events_list": ["강화 역사순례길"],
        "coords": [[126.4930, 37.6070], [126.4955, 37.6085], [126.4980, 37.6100]]
    },
    {
        "id": "incheon_songdo_triple", "province": "인천", "sido_code": "incheon", "sgg": "연수구", "dong": "송도동",
        "street_name": "송도 트리플스트리트 페스티벌 워크", "vibe_desc": "지하와 지상을 잇는 오픈 에어 쇼핑 스트리트와 옥상 정원 테라스길",
        "theme": "🛍️ 쇼핑·페스티벌", "category": "culture", "is_landmark": True,
        "raw_width_m": 8.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 쇼핑몰길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.96, "raw_local_spot": 0.98,
        "cafe_interval_m": 10, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#트리플스트리트 #송도쇼핑 #옥상공원",
        "events_list": ["송도 맥주축제", "스트리트 버스킹 데이"],
        "coords": [[126.6590, 37.3800], [126.6615, 37.3815], [126.6645, 37.3830]]
    },
    {
        "id": "incheon_dongincheon_samchi", "province": "인천", "sido_code": "incheon", "sgg": "중구", "dong": "인현동",
        "street_name": "동인천 삼치골목 & 홍예문길", "vibe_desc": "백년 역사의 석조 홍예문과 서민들의 추억이 깃든 동인천 낭만 골목길",
        "theme": "🏮 노포·홍예문", "category": "local", "is_landmark": False,
        "raw_width_m": 3.4, "raw_car_control": 0.85, "car_control_label": "골목 보행우선로",
        "raw_slope_pct": 1.8, "raw_density_dist_m": 5.5, "raw_event_freq": 0.84, "raw_local_spot": 0.92,
        "cafe_interval_m": 16, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#동인천삼치골목 #홍예문 #레트로노포",
        "events_list": ["동인천 낭만시장 축제"],
        "coords": [[126.6240, 37.4735], [126.6265, 37.4745], [126.6290, 37.4755]]
    },
    {
        "id": "incheon_sinpo_market", "province": "인천", "sido_code": "incheon", "sgg": "중구", "dong": "신포동",
        "street_name": "신포동 문화의거리 & 청년몰길", "vibe_desc": "개항기 최초의 근대 시장 신포시장과 빈티지 바, 패션 골목의 활기",
        "theme": "🍗 미식·청년몰", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.95, "car_control_label": "보행전용 문화의거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.8, "raw_event_freq": 0.94, "raw_local_spot": 0.95,
        "cafe_interval_m": 12, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#신포문화의거리 #신포닭강정 #청년몰",
        "events_list": ["신포 야시장", "맥주 축제"],
        "coords": [[126.6235, 37.4705], [126.6255, 37.4715], [126.6280, 37.4725]]
    },
    {
        "id": "incheon_bupyeong_gulpocheon", "province": "인천", "sido_code": "incheon", "sgg": "부평구", "dong": "삼산동",
        "street_name": "부평 굴포천 생태하천길", "vibe_desc": "도심 속 생태하천을 따라 물억새와 왜가리를 만나는 평화로운 수변길",
        "theme": "🌿 생태하천·물억새", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 하천 보행전용로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.8, "raw_event_freq": 0.80, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#굴포천 #생태하천산책 #물억새길",
        "events_list": ["굴포천 환경사랑 걷기대회"],
        "coords": [[126.7320, 37.5105], [126.7345, 37.5120], [126.7370, 37.5140]]
    },

    # ==========================================================================
    # 2. 대전광역시 (daejeon, 12개소)
    # ==========================================================================
    {
        "id": "daejeon_soje_railway", "province": "대전", "sido_code": "daejeon", "sgg": "동구", "dong": "소제동",
        "street_name": "소제동 철도관사촌 카페거리", "vibe_desc": "1920년대 철도 관사들을 리모델링한 대전 최고의 뉴트로 감성 골목길",
        "theme": "☕ 관사촌·뉴트로", "category": "heritage", "is_landmark": True,
        "raw_width_m": 3.6, "raw_car_control": 0.90, "car_control_label": "보행우선 감성골목",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.8, "raw_event_freq": 0.92, "raw_local_spot": 0.96,
        "cafe_interval_m": 14, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#소제동철도관사 #대전핫플 #뉴트로카페",
        "events_list": ["소제 골목 페스티벌", "철도 문화전"],
        "coords": [[127.4340, 36.3315], [127.4365, 36.3325], [127.4390, 36.3340]]
    },
    {
        "id": "daejeon_expo_river", "province": "대전", "sido_code": "daejeon", "sgg": "유성구", "dong": "도룡동",
        "street_name": "엑스포 수변공원 & 엑스포다리", "vibe_desc": "갑천과 엑스포 과학공원을 잇는 붉은색 아치교와 잔디광장 산책로",
        "theme": "🌉 갑천·엑스포", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.5, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 인도교",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.0, "raw_event_freq": 0.95, "raw_local_spot": 0.90,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#엑스포다리 #갑천야경 #신세계대전",
        "events_list": ["대전 사이언스 페스티벌", "갑천 노을 음악회"],
        "coords": [[127.3860, 36.3735], [127.3885, 36.3750], [127.3915, 36.3768]]
    },
    {
        "id": "daejeon_hanbat_arboretum", "province": "대전", "sido_code": "daejeon", "sgg": "서구", "dong": "만년동",
        "street_name": "한밭수목원 도심 숲길", "vibe_desc": "도심 속 전국 최대 인공수목원, 동원과 서원을 가로지르는 울창한 녹음길",
        "theme": "🌲 숲길·수목원", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 수목원길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 8.0, "raw_event_freq": 0.90, "raw_local_spot": 0.84,
        "cafe_interval_m": 35, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#한밭수목원 #도심숲길 #열대식물원",
        "events_list": ["수목원 장미축제", "주말 숲해설 산책"],
        "coords": [[127.3865, 36.3665], [127.3885, 36.3685], [127.3910, 36.3705]]
    },
    {
        "id": "daejeon_yuseong_hotspring", "province": "대전", "sido_code": "daejeon", "sgg": "유성구", "dong": "봉명동",
        "street_name": "유성온천 테마산책로 & 족욕공원", "vibe_desc": "이팝나무 가로수 아래 천연 온천수로 족욕을 즐기며 걷는 웰빙 테마길",
        "theme": "♨️ 온천·웰빙", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 0.95, "car_control_label": "보행자우선 웰빙거리",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.2, "raw_event_freq": 0.94, "raw_local_spot": 0.92,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#유성온천 #무료족욕공원 #이팝나무길",
        "events_list": ["유성온천 문화축제", "봄꽃 버스킹"],
        "coords": [[127.3430, 36.3545], [127.3455, 36.3560], [127.3480, 36.3575]]
    },
    {
        "id": "daejeon_daeheung_culture", "province": "대전", "sido_code": "daejeon", "sgg": "중구", "dong": "대흥동",
        "street_name": "대흥동 문화예술거리 & 성심당 본점골목", "vibe_desc": "소극장과 화랑, 빵지순례의 성지 성심당이 만드는 활력 넘치는 문화골목",
        "theme": "🥐 성심당·예술", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 0.90, "car_control_label": "보행자우선 상업거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.5, "raw_event_freq": 0.98, "raw_local_spot": 0.98,
        "cafe_interval_m": 10, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#성심당본점 #대흥동예술거리 #빵지순례",
        "events_list": ["대전 빵축제", "대흥동 소극장 페스티벌"],
        "coords": [[127.4255, 36.3265], [127.4275, 36.3278], [127.4300, 36.3290]]
    },
    {
        "id": "daejeon_seonhwa_dan", "province": "대전", "sido_code": "daejeon", "sgg": "중구", "dong": "선화동",
        "street_name": "선화동 선리단길 감성골목", "vibe_desc": "옛 충남도청사 뒤편 오래된 주택들이 감성 와인바와 디저트 카페로 변신한 곳",
        "theme": "🍷 와인·디저트", "category": "local", "is_landmark": False,
        "raw_width_m": 3.4, "raw_car_control": 0.85, "car_control_label": "주택가 보행우선로",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 5.8, "raw_event_freq": 0.86, "raw_local_spot": 0.94,
        "cafe_interval_m": 14, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#선리단길 #선화동카페 #주택개조감성",
        "events_list": ["선화 골목 아트마켓"],
        "coords": [[127.4180, 36.3300], [127.4205, 36.3312], [127.4230, 36.3325]]
    },
    {
        "id": "daejeon_dunsan_rodeo", "province": "대전", "sido_code": "daejeon", "sgg": "서구", "dong": "둔산동",
        "street_name": "둔산동 갤러리아 번화가 보행로", "vibe_desc": "대전 최대 번화가 타임월드 주변의 세련된 플래그십 스토어와 도심 보행로",
        "theme": "🛍️ 도심·트렌드", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 0.90, "car_control_label": "도심 보행자전용도로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.6, "raw_event_freq": 0.95, "raw_local_spot": 0.98,
        "cafe_interval_m": 8, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.98,
        "highlight_tag": "#둔산동갤러리아 #타임월드 #도심쇼핑",
        "events_list": ["둔산 거리 축제"],
        "coords": [[127.3760, 36.3515], [127.3785, 36.3530], [127.3810, 36.3548]]
    },
    {
        "id": "daejeon_kaist_cherry", "province": "대전", "sido_code": "daejeon", "sgg": "유성구", "dong": "구성동",
        "street_name": "카이스트 오리연못 & 벚꽃길", "vibe_desc": "대한민국 과학의 요람 캠퍼스 잔디밭과 거위가 노니는 오리연못 둘레길",
        "theme": "🎓 캠퍼스·벚꽃", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 캠퍼스 보행로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 7.5, "raw_event_freq": 0.88, "raw_local_spot": 0.82,
        "cafe_interval_m": 30, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.85,
        "highlight_tag": "#카이스트오리연못 #카이스트벚꽃 #캠퍼스산책",
        "events_list": ["카이스트 벚꽃 축제"],
        "coords": [[127.3600, 36.3685], [127.3625, 36.3702], [127.3650, 36.3720]]
    },
    {
        "id": "daejeon_bomensan_forest", "province": "대전", "sido_code": "daejeon", "sgg": "중구", "dong": "대사동",
        "street_name": "보문산 청년광장 솔숲길", "vibe_desc": "대전 시민들의 안식처, 피톤치드 가득한 솔숲과 보문산 전망대가 잇는 숲길",
        "theme": "🌲 솔숲·전망", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 숲길",
        "raw_slope_pct": 2.5, "raw_density_dist_m": 9.2, "raw_event_freq": 0.78, "raw_local_spot": 0.80,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#보문산산책 #솔숲피톤치드 #대전전망",
        "events_list": ["보문산 숲속음악회"],
        "coords": [[127.4160, 36.3035], [127.4185, 36.3050], [127.4210, 36.3068]]
    },
    {
        "id": "daejeon_daecheongho_lake", "province": "대전", "sido_code": "daejeon", "sgg": "동구", "dong": "마산동",
        "street_name": "대청호 오백리길 4구간 호반길", "vibe_desc": "슬픈연가 촬영지 물속에 잠긴 버드나무와 잔잔한 대청호를 따라 걷는 비경",
        "theme": "🌊 대청호·수변", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "완전 생태탐방 보행데크",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 9.8, "raw_event_freq": 0.75, "raw_local_spot": 0.78,
        "cafe_interval_m": 50, "raw_transit_walk_min": 8.0, "raw_transit_diversity": 0.72,
        "highlight_tag": "#대청호오백리길 #슬픈연가촬영지 #호반데크길",
        "events_list": ["대청호 마라톤 & 걷기대회"],
        "coords": [[127.4770, 36.3765], [127.4795, 36.3785], [127.4825, 36.3805]]
    },
    {
        "id": "daejeon_gapcheon_trail", "province": "대전", "sido_code": "daejeon", "sgg": "유성구", "dong": "어은동",
        "street_name": "어은동 갑천 수변 잔디밭길", "vibe_desc": "너른 잔디밭과 코스모스가 만발하는 갑천 둔치를 따라 걷는 여유로운 산책로",
        "theme": "🌾 잔디밭·수변", "category": "nature", "is_landmark": False,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 하천 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.5, "raw_event_freq": 0.85, "raw_local_spot": 0.84,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#갑천잔디밭 #어은동산책 #노을피크닉",
        "events_list": ["갑천 봄꽃 축제"],
        "coords": [[127.3730, 36.3605], [127.3755, 36.3620], [127.3780, 36.3640]]
    },
    {
        "id": "daejeon_gungdong_rodeo", "province": "대전", "sido_code": "daejeon", "sgg": "유성구", "dong": "궁동",
        "street_name": "궁동 로데오 낭만 대학로", "vibe_desc": "충남대 정문 앞 젊음과 활기, 가성비 맛집과 보드게임 카페가 모인 대학가",
        "theme": "🎓 젊음·대학로", "category": "local", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 0.85, "car_control_label": "대학가 보행우선로",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 4.8, "raw_event_freq": 0.92, "raw_local_spot": 0.96,
        "cafe_interval_m": 10, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#궁동로데오 #충남대대학가 #가성비맛집",
        "events_list": ["궁동 예술 페스티벌"],
        "coords": [[127.3490, 36.3615], [127.3515, 36.3630], [127.3540, 36.3645]]
    },

    # ==========================================================================
    # 3. 광주광역시 (gwangju, 12개소)
    # ==========================================================================
    {
        "id": "gwangju_dongmyeong_cafe", "province": "광주", "sido_code": "gwangju", "sgg": "동구", "dong": "동명동",
        "street_name": "동명동 동리단길 카페거리", "vibe_desc": "한옥과 옛 주택을 개조한 스페셜티 커피 바와 갤러리가 모인 광주 대표 힙플레이스",
        "theme": "☕ 동리단길·카페", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 0.90, "car_control_label": "보행자우선 카페거리",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.2, "raw_event_freq": 0.95, "raw_local_spot": 0.98,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#동명동카페거리 #동리단길 #광주핫플",
        "events_list": ["동명 커피 페스타", "동리단 골목마켓"],
        "coords": [[126.9220, 35.1465], [126.9245, 35.1480], [126.9270, 35.1495]]
    },
    {
        "id": "gwangju_yangnim_penguin", "province": "광주", "sido_code": "gwangju", "sgg": "남구", "dong": "양림동",
        "street_name": "양림동 펭귄마을 근대역사문화길", "vibe_desc": "정크아트 펭귄 조형물과 100년 선교사 사택이 어우러진 동화 같은 골목길",
        "theme": "🐧 펭귄마을·역사", "category": "heritage", "is_landmark": True,
        "raw_width_m": 3.2, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 예술골목",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.8, "raw_event_freq": 0.92, "raw_local_spot": 0.94,
        "cafe_interval_m": 16, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#양림동펭귄마을 #선교사사택 #정크아트",
        "events_list": ["양림 골목 비엔날레", "골목 버스킹"],
        "coords": [[126.9125, 35.1375], [126.9145, 35.1388], [126.9170, 35.1402]]
    },
    {
        "id": "gwangju_acc_skyground", "province": "광주", "sido_code": "gwangju", "sgg": "동구", "dong": "광산동",
        "street_name": "국립아시아문화전당(ACC) 하늘마당길", "vibe_desc": "도심 속 푸른 잔디 언덕에서 돗자리를 펴고 피크닉과 노을을 즐기는 청춘의 쉼터",
        "theme": "🏛️ ACC·하늘마당", "category": "culture", "is_landmark": True,
        "raw_width_m": 7.5, "raw_car_control": 1.0, "car_control_label": "완전 문화광장 보행길",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 6.0, "raw_event_freq": 0.98, "raw_local_spot": 0.95,
        "cafe_interval_m": 18, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#ACC하늘마당 #국립아시아문화전당 #잔디피크닉",
        "events_list": ["ACC 월드뮤직 페스티벌", "하늘마당 플리마켓"],
        "coords": [[126.9180, 35.1450], [126.9205, 35.1462], [126.9230, 35.1478]]
    },
    {
        "id": "gwangju_chungjang_fashion", "province": "광주", "sido_code": "gwangju", "sgg": "동구", "dong": "충장로1가",
        "street_name": "충장로 패션의거리", "vibe_desc": "광주 전통의 쇼핑 중심지, 차 없는 거리로 지정된 활력 넘치는 보행자 거리",
        "theme": "🛍️ 패션·번화가", "category": "culture", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 차없는거리",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.5, "raw_event_freq": 0.96, "raw_local_spot": 0.98,
        "cafe_interval_m": 10, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#충장로 #차없는거리 #광주쇼핑",
        "events_list": ["광주 추억의 충장축제"],
        "coords": [[126.9140, 35.1470], [126.9165, 35.1482], [126.9190, 35.1495]]
    },
    {
        "id": "gwangju_river_cherry", "province": "광주", "sido_code": "gwangju", "sgg": "서구", "dong": "양동",
        "street_name": "광주천 벚꽃 수변산책로", "vibe_desc": "광주 도심을 가로지르는 하천변을 따라 봄이면 벚꽃 터널이 만개하는 힐링길",
        "theme": "🌸 벚꽃·광주천", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 하천 보행전용로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.2, "raw_event_freq": 0.88, "raw_local_spot": 0.84,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#광주천벚꽃 #수변산책 #도심하천길",
        "events_list": ["광주천 봄꽃 걷기대회"],
        "coords": [[126.9060, 35.1505], [126.9085, 35.1520], [126.9110, 35.1538]]
    },
    {
        "id": "gwangju_jungoe_biennale", "province": "광주", "sido_code": "gwangju", "sgg": "북구", "dong": "운암동",
        "street_name": "중외공원 문화예술벨트 비엔날레길", "vibe_desc": "광주시립미술관과 비엔날레 전시관, 울창한 소나무 숲이 이어지는 예술 산책로",
        "theme": "🎨 비엔날레·예술숲", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행전용길",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 8.0, "raw_event_freq": 0.94, "raw_local_spot": 0.88,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#광주비엔날레 #중외공원 #시립미술관길",
        "events_list": ["광주비엔날레", "야외 조각전"],
        "coords": [[126.8810, 35.1805], [126.8835, 35.1822], [126.8860, 35.1840]]
    },
    {
        "id": "gwangju_songjeong_1913", "province": "광주", "sido_code": "gwangju", "sgg": "광산구", "dong": "송정동",
        "street_name": "1913송정역시장 레트로 골목", "vibe_desc": "100년 역사의 전통시장을 청년 상인들과 협업해 감성 야시장으로 되살린 명소",
        "theme": "🏮 전통시장·청년몰", "category": "local", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 0.95, "car_control_label": "보행자우선 특화시장",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.96, "raw_local_spot": 0.96,
        "cafe_interval_m": 12, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#1913송정역시장 #광주송정역맛집 #레트로야시장",
        "events_list": ["송정역 달빛 야시장"],
        "coords": [[126.7895, 35.1360], [126.7915, 35.1372], [126.7940, 35.1385]]
    },
    {
        "id": "gwangju_mudeung_jeungsim", "province": "광주", "sido_code": "gwangju", "sgg": "동구", "dong": "운림동",
        "street_name": "무등산 증심사 계곡 숲길", "vibe_desc": "맑은 계곡물 소리와 피톤치드 편백숲이 반기는 국립공원 초입 힐링 산책로",
        "theme": "⛰️ 무등산·계곡", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 국립공원 탐방로",
        "raw_slope_pct": 2.8, "raw_density_dist_m": 9.2, "raw_event_freq": 0.80, "raw_local_spot": 0.85,
        "cafe_interval_m": 25, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.85,
        "highlight_tag": "#무등산국립공원 #증심사계곡 #피톤치드산책",
        "events_list": ["무등산 단풍 걷기대회"],
        "coords": [[126.9510, 35.1305], [126.9535, 35.1325], [126.9565, 35.1345]]
    },
    {
        "id": "gwangju_pureun_railpark", "province": "광주", "sido_code": "gwangju", "sgg": "남구", "dong": "백운동",
        "street_name": "푸른길공원 폐선부지 도심철도숲", "vibe_desc": "옛 경전선 철길 7.9km를 시민의 힘으로 도심 선형 숲길로 탈바꿈시킨 성공작",
        "theme": "🚂 철도숲·선형공원", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 숲길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 7.0, "raw_event_freq": 0.88, "raw_local_spot": 0.90,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#푸른길공원 #폐선부지숲길 #도심산책로",
        "events_list": ["푸른길 달빛 걷기"],
        "coords": [[126.9160, 35.1305], [126.9185, 35.1325], [126.9210, 35.1345]]
    },
    {
        "id": "gwangju_cheomdan_acreta", "province": "광주", "sido_code": "gwangju", "sgg": "광산구", "dong": "월계동",
        "street_name": "첨단 아크레타 문화거리", "vibe_desc": "감각적인 복합문화공간 아크레타와 트렌디한 다이닝 펍들이 모인 첨단지구 핫플",
        "theme": "🍹 펍·트렌드", "category": "culture", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 0.85, "car_control_label": "상업지구 보행우선로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.94, "raw_local_spot": 0.96,
        "cafe_interval_m": 10, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#첨단아크레타 #첨단시리단길 #광주야경핫플",
        "events_list": ["아크레타 루프탑 버스킹"],
        "coords": [[126.8460, 35.2145], [126.8485, 35.2162], [126.8510, 35.2180]]
    },
    {
        "id": "gwangju_sangmu_518park", "province": "광주", "sido_code": "gwangju", "sgg": "서구", "dong": "상무동",
        "street_name": "상무지구 5·18기념공원 평화숲길", "vibe_desc": "도심 마천루 속 평화의 상징과 고즈넉한 대숲, 연못을 품은 도심 휴식처",
        "theme": "🕊️ 평화·대숲", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 7.8, "raw_event_freq": 0.88, "raw_local_spot": 0.86,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#518기념공원 #상무지구산책 #대나무숲연못",
        "events_list": ["평화음악회"],
        "coords": [[126.8500, 35.1565], [126.8525, 35.1582], [126.8550, 35.1600]]
    },
    {
        "id": "gwangju_sajik_tower", "province": "광주", "sido_code": "gwangju", "sgg": "남구", "dong": "사동",
        "street_name": "사직공원 전망타워 숲길", "vibe_desc": "광주 시내 전경과 무등산을 한눈에 조망하는 울창한 숲과 미디어아트길",
        "theme": "🗼 전망타워·야경", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행전용길",
        "raw_slope_pct": 2.2, "raw_density_dist_m": 8.5, "raw_event_freq": 0.86, "raw_local_spot": 0.82,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#사직공원전망타워 #광주시내야경 #숲길산책",
        "events_list": ["사직공원 미디어아트전"],
        "coords": [[126.9090, 35.1405], [126.9115, 35.1422], [126.9140, 35.1440]]
    },

    # ==========================================================================
    # 4. 강원특별자치도 (gangwon, 18개소)
    # ==========================================================================
    {
        "id": "gangwon_gangeung_anmok", "province": "강원", "sido_code": "gangwon", "sgg": "강릉시", "dong": "견소동",
        "street_name": "강릉 안목해변 커피거리", "vibe_desc": "파도 소리를 들으며 대한민국 커피 1번지의 향긋한 원두 향을 만끽하는 해변길",
        "theme": "☕ 바다·커피거리", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 0.90, "car_control_label": "보행자우선 해변거리",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.2, "raw_event_freq": 0.98, "raw_local_spot": 0.98,
        "cafe_interval_m": 8, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#안목해변 #강릉커피거리 #오션뷰카페",
        "events_list": ["강릉 커피축제", "안목 해변 버스킹 페스티벌"],
        "coords": [[128.9450, 37.7705], [128.9475, 37.7725], [128.9500, 37.7745]]
    },
    {
        "id": "gangwon_gangneung_chodang", "province": "강원", "sido_code": "gangwon", "sgg": "강릉시", "dong": "초당동",
        "street_name": "초당 순두부마을 해송숲길", "vibe_desc": "백년 수령 해송 군락지 피톤치드와 순두부 젤라또를 즐기는 고즈넉한 솔밭길",
        "theme": "🌲 해송숲·순두부", "category": "local", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.95, "car_control_label": "솔숲 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 7.5, "raw_event_freq": 0.92, "raw_local_spot": 0.95,
        "cafe_interval_m": 15, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.85,
        "highlight_tag": "#초당순두부마을 #강릉해송숲 #순두부젤라또",
        "events_list": ["허균·허난설헌 문화제"],
        "coords": [[128.9160, 37.7895], [128.9185, 37.7915], [128.9210, 37.7935]]
    },
    {
        "id": "gangwon_gangneung_gyeongpo", "province": "강원", "sido_code": "gangwon", "sgg": "강릉시", "dong": "저동",
        "street_name": "경포호수 벚꽃·가시연습지 둘레길", "vibe_desc": "호수 둘레 4.3km를 따라 봄 벚꽃과 연꽃, 자전거와 조각상이 어우러진 낭만길",
        "theme": "🌸 경포호·수변둘레길", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 호수둘레길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 8.0, "raw_event_freq": 0.95, "raw_local_spot": 0.88,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.86,
        "highlight_tag": "#경포호수 #경포벚꽃 #가시연습지",
        "events_list": ["경포 벚꽃축제", "호수 달빛 걷기"],
        "coords": [[128.9030, 37.7965], [128.9055, 37.7985], [128.9085, 37.8005]]
    },
    {
        "id": "gangwon_gangneung_myeongju", "province": "강원", "sido_code": "gangwon", "sgg": "강릉시", "dong": "명주동",
        "street_name": "명주동 레트로 감성골목", "vibe_desc": "적산가옥과 옛 방앗간을 고친 독립서점, 햇살 드리운 골목정원이 예쁜 동네",
        "theme": "📚 레트로·정원", "category": "local", "is_landmark": False,
        "raw_width_m": 3.4, "raw_car_control": 0.90, "car_control_label": "골목 보행우선길",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 6.0, "raw_event_freq": 0.88, "raw_local_spot": 0.94,
        "cafe_interval_m": 16, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#명주동골목 #독립서점투어 #레트로정원",
        "events_list": ["명주 프리마켓"],
        "coords": [[128.8900, 37.7495], [128.8925, 37.7512], [128.8950, 37.7530]]
    },
    {
        "id": "gangwon_chuncheon_uiam", "province": "강원", "sido_code": "gangwon", "sgg": "춘천시", "dong": "칠전동",
        "street_name": "춘천 의암호 물레길 스카이워크", "vibe_desc": "호수 위 투명 유리 바닥을 걷는 아찔함과 삼악산 케이블카 뷰가 펼쳐지는 데크길",
        "theme": "💧 호수·스카이워크", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 수변 보행데크",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 8.5, "raw_event_freq": 0.92, "raw_local_spot": 0.84,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#의암호스카이워크 #물레길데크 #삼악산호수뷰",
        "events_list": ["의암호 물빛 페스티벌"],
        "coords": [[127.6990, 37.8665], [127.7015, 37.8685], [127.7040, 37.8705]]
    },
    {
        "id": "gangwon_chuncheon_gongjicheon", "province": "강원", "sido_code": "gangwon", "sgg": "춘천시", "dong": "근화동",
        "street_name": "공지천 유원지 조각공원길", "vibe_desc": "수양버들이 드리운 공지천과 잔디밭 조각 작품, 에티오피아 한국전 참전기념관길",
        "theme": "🎨 조각공원·수변", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.2, "raw_event_freq": 0.90, "raw_local_spot": 0.88,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#공지천조각공원 #이디오피아벳 #춘천산책",
        "events_list": ["춘천 마임축제", "호수 버스킹"],
        "coords": [[127.7100, 37.8705], [127.7125, 37.8725], [127.7150, 37.8745]]
    },
    {
        "id": "gangwon_chuncheon_myeongdong", "province": "강원", "sido_code": "gangwon", "sgg": "춘천시", "dong": "조양동",
        "street_name": "춘천 명동 닭갈비골목 & 브라운5번가", "vibe_desc": "겨울연가 촬영지 가로수길과 고소한 닭갈비 냄새가 진동하는 춘천 대표 번화가",
        "theme": "🍗 닭갈비·번화가", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 차없는거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.6, "raw_event_freq": 0.95, "raw_local_spot": 0.96,
        "cafe_interval_m": 10, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#춘천명동 #닭갈비골목 #브라운5번가",
        "events_list": ["춘천 막국수·닭갈비 축제"],
        "coords": [[127.7260, 37.8795], [127.7285, 37.8812], [127.7310, 37.8830]]
    },
    {
        "id": "gangwon_sokcho_yeongrang", "province": "강원", "sido_code": "gangwon", "sgg": "속초시", "dong": "영랑동",
        "street_name": "속초 영랑호수 벚꽃 수변길 & 영랑호수길", "vibe_desc": "설악산 울산바위를 수면에 담아내는 영랑호 부교를 건너며 걷는 환상적인 수변길",
        "theme": "⛰️ 설악산뷰·호수", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 수변둘레길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 8.0, "raw_event_freq": 0.92, "raw_local_spot": 0.85,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.85,
        "highlight_tag": "#영랑호수윗길 #설악산울산바위뷰 #속초호수산책",
        "events_list": ["영랑호 벚꽃 축제", "호숫길 걷기대회"],
        "coords": [[128.5810, 38.2155], [128.5835, 38.2172], [128.5865, 38.2190]]
    },
    {
        "id": "gangwon_sokcho_abai", "province": "강원", "sido_code": "gangwon", "sgg": "속초시", "dong": "청호동",
        "street_name": "속초 아바이마을 갯배선착장 & 바다방파제", "vibe_desc": "손으로 끄는 갯배를 타고 건너 실향민의 애환과 오징어순대를 맛보는 정겨운 포구길",
        "theme": "🚢 갯배·포구골목", "category": "local", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 0.90, "car_control_label": "보행자우선 포구마을",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.2, "raw_event_freq": 0.92, "raw_local_spot": 0.92,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#아바이마을 #갯배체험 #오징어순대",
        "events_list": ["실향민 문화축제"],
        "coords": [[128.5900, 38.2025], [128.5925, 38.2045], [128.5950, 38.2065]]
    },
    {
        "id": "gangwon_sokcho_yeonggeum", "province": "강원", "sido_code": "gangwon", "sgg": "속초시", "dong": "동명동",
        "street_name": "속초 영금정 해상정자 바위길", "vibe_desc": "거문고 소리 같은 파도를 발아래 두고 해돋이 정자로 뻗은 구름다리 산책로",
        "theme": "🌅 일출·해상정자", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 해상데크",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 6.8, "raw_event_freq": 0.94, "raw_local_spot": 0.88,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#영금정 #동명항일출 #해상정자",
        "events_list": ["속초 해맞이 축제"],
        "coords": [[128.5960, 38.2105], [128.5985, 38.2125], [128.6010, 38.2145]]
    },
    {
        "id": "gangwon_yangyang_yangridan", "province": "강원", "sido_code": "gangwon", "sgg": "양양군", "dong": "현남면",
        "street_name": "양양 양리단길 (인구해변 서핑스트리트)", "vibe_desc": "전국 서퍼들이 모여드는 힙한 펍과 타코집, 야자수 감성의 이국적 비치로드",
        "theme": "🏄 서핑·비치로드", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.85, "car_control_label": "해변 보행우선로",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.4, "raw_event_freq": 0.96, "raw_local_spot": 0.96,
        "cafe_interval_m": 12, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#양양양리단길 #인구해변 #서핑성지",
        "events_list": ["양양 서핑 페스티벌", "비치 클럽 파티"],
        "coords": [[128.7590, 37.9695], [128.7615, 37.9715], [128.7640, 37.9735]]
    },
    {
        "id": "gangwon_yangyang_surfy", "province": "강원", "sido_code": "gangwon", "sgg": "양양군", "dong": "현북면",
        "street_name": "양양 서피비치 해변 데크로드", "vibe_desc": "이국적인 짚 파라솔과 빈백, 동해 백사장을 맨발로 거니는 낭만 서핑 비치",
        "theme": "🏖️ 이국비치·선셋", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 백사장 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.0, "raw_event_freq": 0.95, "raw_local_spot": 0.90,
        "cafe_interval_m": 25, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.75,
        "highlight_tag": "#서피비치 #양양하조대 #이국적해변",
        "events_list": ["선셋 서핑 파티"],
        "coords": [[128.7160, 38.0265], [128.7185, 38.0285], [128.7215, 38.0305]]
    },
    {
        "id": "gangwon_pyeongchang_woljeong", "province": "강원", "sido_code": "gangwon", "sgg": "평창군", "dong": "진부면",
        "street_name": "평창 월정사 천년 전나무숲길", "vibe_desc": "오대산 자락 800m 흙길을 따라 수령 500년 전나무 1,800그루가 뿜는 청정 숲길",
        "theme": "🌲 전나무숲·치유", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 자연 흙길 보행로",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 9.0, "raw_event_freq": 0.85, "raw_local_spot": 0.80,
        "cafe_interval_m": 40, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#월정사전나무숲길 #오대산치유 #맨발걷기",
        "events_list": ["오대산 문화축전"],
        "coords": [[128.5900, 37.7295], [128.5925, 37.7315], [128.5950, 37.7335]]
    },
    {
        "id": "gangwon_wonju_museumsan", "province": "강원", "sido_code": "gangwon", "sgg": "원주시", "dong": "지정면",
        "street_name": "원주 뮤지엄산 자작나무 예술숲길", "vibe_desc": "안도 타다오의 노출 콘크리트 건축과 자작나무 숲, 워터가든이 조화를 이루는 곳",
        "theme": "🏛️ 건축·자작나무", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 미술관 보행로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 8.5, "raw_event_freq": 0.94, "raw_local_spot": 0.88,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#뮤지엄산 #안도타다오 #자작나무숲길",
        "events_list": ["뮤지엄산 야외 전시"],
        "coords": [[127.8200, 37.4025], [127.8225, 37.4045], [127.8250, 37.4065]]
    },
    {
        "id": "gangwon_jeongseon_auraji", "province": "강원", "sido_code": "gangwon", "sgg": "정선군", "dong": "여량면",
        "street_name": "정선 아우라지 돌다리 강변길", "vibe_desc": "두 갈래 물길이 어우러지는 아리랑의 발원지, 징검다리와 초승달 다리가 있는 정취",
        "theme": "🌾 아리랑·돌다리", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "완전 강변 보행길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 9.5, "raw_event_freq": 0.82, "raw_local_spot": 0.80,
        "cafe_interval_m": 45, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.75,
        "highlight_tag": "#정선아우라지 #초승달다리 #아리랑발원지",
        "events_list": ["정선 아리랑제"],
        "coords": [[128.7130, 37.5465], [128.7155, 37.5485], [128.7180, 37.5505]]
    },
    {
        "id": "gangwon_samcheok_deokbong", "province": "강원", "sido_code": "gangwon", "sgg": "삼척시", "dong": "근덕면",
        "street_name": "삼척 덕봉산 해안생태탐방로", "vibe_desc": "맹방해변 외나무다리를 건너 대나무 숲길과 기암괴석 둘레를 도는 비경 산책로",
        "theme": "🌊 외나무다리·해안길", "category": "nature", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "완전 해안 생태데크",
        "raw_slope_pct": 1.5, "raw_density_dist_m": 9.2, "raw_event_freq": 0.80, "raw_local_spot": 0.78,
        "cafe_interval_m": 40, "raw_transit_walk_min": 7.0, "raw_transit_diversity": 0.76,
        "highlight_tag": "#덕봉산탐방로 #맹방외나무다리 #대나무해안길",
        "events_list": ["맹방 유채꽃 축제"],
        "coords": [[129.2130, 37.3895], [129.2155, 37.3915], [129.2185, 37.3935]]
    },
    {
        "id": "gangwon_goseong_hwajinpo", "province": "강원", "sido_code": "gangwon", "sgg": "고성군", "dong": "거진읍",
        "street_name": "고성 화진포 호수 소나무숲길", "vibe_desc": "동해 최대 자연호수와 김일성·이승만 별장이 숨어있는 울창한 해송 힐링로드",
        "theme": "🌲 화진포·역사별장", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 호수 산책로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 9.6, "raw_event_freq": 0.78, "raw_local_spot": 0.78,
        "cafe_interval_m": 45, "raw_transit_walk_min": 8.0, "raw_transit_diversity": 0.72,
        "highlight_tag": "#화진포호수 #김일성별장 #해송숲둘레길",
        "events_list": ["화진포 해맞이 축제"],
        "coords": [[128.4330, 38.4695], [128.4355, 38.4715], [128.4380, 38.4735]]
    },
    {
        "id": "gangwon_taebaek_geomryongso", "province": "강원", "sido_code": "gangwon", "sgg": "태백시", "dong": "창죽동",
        "street_name": "태백 검룡소 한강발원지 원시숲길", "vibe_desc": "514km 한강이 시작되는 서늘한 이끼 계곡과 원시림 사이를 걷는 청정 숲길",
        "theme": "💧 한강발원·원시림", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "완전 숲속 흙길",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 9.8, "raw_event_freq": 0.75, "raw_local_spot": 0.75,
        "cafe_interval_m": 50, "raw_transit_walk_min": 8.5, "raw_transit_diversity": 0.70,
        "highlight_tag": "#검룡소 #한강발원지 #원시이끼숲",
        "events_list": ["태백 한강·낙동강 발원지 축제"],
        "coords": [[128.9260, 37.2265], [128.9285, 37.2285], [128.9310, 37.2305]]
    },

    # ==========================================================================
    # 5. 전라·호남권 (jeolla, 18개소)
    # ==========================================================================
    {
        "id": "jeolla_jeonju_hanok", "province": "전라", "sido_code": "jeolla", "sgg": "전주시", "dong": "풍남동",
        "street_name": "전주 한옥마을 경기전 돌담길", "vibe_desc": "700채 한옥 처마 곡선과 태조 이성계의 어진을 모신 경기전의 고즈넉한 돌담",
        "theme": "🏛️ 한옥·경기전", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 전통마을길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.98, "raw_local_spot": 0.98,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#전주한옥마을 #경기전돌담길 #전통한옥체험",
        "events_list": ["전주 한지문화축제", "전주문화재야행"],
        "coords": [[127.1480, 35.8135], [127.1505, 35.8152], [127.1530, 35.8170]]
    },
    {
        "id": "jeolla_jeonju_gaekridan", "province": "전라", "sido_code": "jeolla", "sgg": "전주시", "dong": "고사동",
        "street_name": "전주 객사 객리단길", "vibe_desc": "전주 객사 옆 구도심을 젊은 셰프들의 퓨전 다이닝과 트렌디한 카페로 채운 거리",
        "theme": "🍽️ 객리단길·다이닝", "category": "local", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 0.88, "car_control_label": "보행자우선 맛집골목",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.2, "raw_event_freq": 0.94, "raw_local_spot": 0.98,
        "cafe_interval_m": 10, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#전주객리단길 #전주객사 #감성다이닝",
        "events_list": ["전주국제영화제 거리축제"],
        "coords": [[127.1400, 35.8175], [127.1425, 35.8190], [127.1450, 35.8208]]
    },
    {
        "id": "jeolla_jeonju_weridan", "province": "전라", "sido_code": "jeolla", "sgg": "전주시", "dong": "중앙동",
        "street_name": "전주 웨딩거리 웨리단길", "vibe_desc": "옛 웨딩드레스 거리에 감각적인 에스프레소 바와 와인 비스트로가 깃든 골목",
        "theme": "☕ 에스프레소·와인", "category": "local", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 0.90, "car_control_label": "보행우선 감성골목",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.8, "raw_event_freq": 0.88, "raw_local_spot": 0.95,
        "cafe_interval_m": 14, "raw_transit_walk_min": 2.8, "raw_transit_diversity": 0.95,
        "highlight_tag": "#웨리단길 #웨딩거리카페 #전주감성골목",
        "events_list": ["웨리단길 골목마켓"],
        "coords": [[127.1440, 35.8145], [127.1465, 35.8160], [127.1490, 35.8175]]
    },
    {
        "id": "jeolla_jeonju_deokjin", "province": "전라", "sido_code": "jeolla", "sgg": "전주시", "dong": "덕진동",
        "street_name": "전주 덕진공원 연화교 수변산책로", "vibe_desc": "호수를 뒤덮는 거대한 연꽃 군락과 새로 지은 한옥 연화정 도서관을 잇는 목교길",
        "theme": "🪷 연꽃·한옥도서관", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.5, "raw_event_freq": 0.92, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#덕진공원 #연화정도서관 #연꽃호수산책",
        "events_list": ["덕진공원 연꽃축제"],
        "coords": [[127.1190, 35.8465], [127.1215, 35.8485], [127.1240, 35.8502]]
    },
    {
        "id": "jeolla_gunsan_modern", "province": "전라", "sido_code": "jeolla", "sgg": "군산시", "dong": "장미동",
        "street_name": "군산 시간여행마을 근대역사거리", "vibe_desc": "초원사진관, 히로쓰 가옥, 옛 군산세관을 걸으며 타임머신을 타는 1930년대 감성길",
        "theme": "📷 근대역사·초원사진관", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.90, "car_control_label": "보행자우선 역사특화거리",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.6, "raw_event_freq": 0.95, "raw_local_spot": 0.95,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#군산근대역사거리 #초원사진관 #히로쓰가옥",
        "events_list": ["군산 시간여행축제"],
        "coords": [[126.7030, 35.9865], [126.7055, 35.9882], [126.7080, 35.9900]]
    },
    {
        "id": "jeolla_gunsan_railroad", "province": "전라", "sido_code": "jeolla", "sgg": "군산시", "dong": "경암동",
        "street_name": "군산 경암동 철길마을", "vibe_desc": "판잣집 사이를 아슬아슬하게 통과하던 옛 기찻길을 따라 달고나와 교복체험을 즐기는 길",
        "theme": "🚂 철길·추억", "category": "heritage", "is_landmark": True,
        "raw_width_m": 3.5, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 철길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.92, "raw_local_spot": 0.94,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#경암동철길마을 #달고나체험 #옛날교복",
        "events_list": ["철길 레트로 축제"],
        "coords": [[126.7300, 35.9795], [126.7325, 35.9812], [126.7350, 35.9830]]
    },
    {
        "id": "jeolla_iksan_agape", "province": "전라", "sido_code": "jeolla", "sgg": "익산시", "dong": "황등면",
        "street_name": "익산 아가페정원 메타세쿼이아길", "vibe_desc": "하늘 높이 솟은 40m 메타세쿼이아 숲길이 비밀의 정원처럼 펼쳐지는 힐링 명소",
        "theme": "🌲 메타세쿼이아·비밀정원", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "완전 정원 보행로",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 8.5, "raw_event_freq": 0.85, "raw_local_spot": 0.82,
        "cafe_interval_m": 40, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.80,
        "highlight_tag": "#익산아가페정원 #메타세쿼이아길 #비밀의정원",
        "events_list": ["정원 힐링 페스타"],
        "coords": [[126.9260, 36.0105], [126.9285, 36.0125], [126.9310, 36.0145]]
    },
    {
        "id": "jeolla_yeosu_jongpo", "province": "전라", "sido_code": "jeolla", "sgg": "여수시", "dong": "종화동",
        "street_name": "여수 종포 해양공원 & 하멜등대 낭만로드", "vibe_desc": "여수 밤바다 낭만포차와 빨간 하멜등대, 거북선대교 조명이 반짝이는 밤 산책로",
        "theme": "🌉 여수밤바다·하멜등대", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.5, "raw_car_control": 1.0, "car_control_label": "완전 해안공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.5, "raw_event_freq": 0.98, "raw_local_spot": 0.96,
        "cafe_interval_m": 14, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#여수밤바다 #종포해양공원 #하멜등대야경",
        "events_list": ["여수 밤바다 불꽃축제", "해양공원 버스킹"],
        "coords": [[127.7400, 34.7375], [127.7425, 34.7392], [127.7455, 34.7410]]
    },
    {
        "id": "jeolla_yeosu_gosodong", "province": "전라", "sido_code": "jeolla", "sgg": "여수시", "dong": "고소동",
        "street_name": "여수 고소동 천사벽화마을 오션뷰길", "vibe_desc": "돌산대교와 장군도를 굽어보는 언덕배기 벽화골목과 루프탑 오션뷰 카페촌",
        "theme": "🎨 벽화·오션뷰루프탑", "category": "culture", "is_landmark": True,
        "raw_width_m": 3.0, "raw_car_control": 1.0, "car_control_label": "완전 골목 보행전용길",
        "raw_slope_pct": 3.5, "raw_density_dist_m": 6.2, "raw_event_freq": 0.90, "raw_local_spot": 0.96,
        "cafe_interval_m": 12, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#고소동벽화마을 #여수오션뷰카페 #장군도전망",
        "events_list": ["고소동 골목투어"],
        "coords": [[127.7360, 34.7395], [127.7385, 34.7412], [127.7410, 34.7430]]
    },
    {
        "id": "jeolla_yeosu_yeulmaru", "province": "전라", "sido_code": "jeolla", "sgg": "여수시", "dong": "웅천동",
        "street_name": "여수 웅천 예울마루 예술산책로", "vibe_desc": "도미니크 페로가 설계한 지붕 위 잔디밭과 예술의 섬 장도를 잇는 진섬다리길",
        "theme": "🏝️ 예술의섬·장도", "category": "culture", "is_landmark": False,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 예술공원",
        "raw_slope_pct": 1.0, "raw_density_dist_m": 8.0, "raw_event_freq": 0.92, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#예울마루 #장도예술의섬 #웅천마리나뷰",
        "events_list": ["예울마루 야외 페스티벌"],
        "coords": [[127.6690, 34.7505], [127.6715, 34.7525], [127.6745, 34.7545]]
    },
    {
        "id": "jeolla_suncheon_garden", "province": "전라", "sido_code": "jeolla", "sgg": "순천시", "dong": "오천동",
        "street_name": "순천만 국가정원 호수정원길", "vibe_desc": "세계적인 정원 디자이너 찰스 젱스가 빚어낸 봉화언덕과 순천호를 걷는 국가정원길",
        "theme": "🌷 국가정원·호수언덕", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 정원길",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 7.8, "raw_event_freq": 0.98, "raw_local_spot": 0.90,
        "cafe_interval_m": 30, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#순천만국가정원 #봉화언덕 #세계정원투어",
        "events_list": ["순천만 정원박람회"],
        "coords": [[127.5070, 34.9295], [127.5095, 34.9315], [127.5125, 34.9335]]
    },
    {
        "id": "jeolla_suncheon_wetland", "province": "전라", "sido_code": "jeolla", "sgg": "순천시", "dong": "대대동",
        "street_name": "순천만습지 갈대밭 데크산책로", "vibe_desc": "끝없이 펼쳐지는 5.4㎢ 갈대밭 사이 목재 데크와 칠면초 붉은 융단을 걷는 생태길",
        "theme": "🌾 갈대밭·용산전망대", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 생태탐방 보행데크",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 8.5, "raw_event_freq": 0.94, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.84,
        "highlight_tag": "#순천만습지 #순천만갈대밭 #용산전망대일몰",
        "events_list": ["순천만 갈대축제"],
        "coords": [[127.5100, 34.8845], [127.5125, 34.8865], [127.5150, 34.8885]]
    },
    {
        "id": "jeolla_damyang_juknokwon", "province": "전라", "sido_code": "jeolla", "sgg": "담양군", "dong": "담양읍",
        "street_name": "담양 죽녹원 대나무숲길", "vibe_desc": "하늘을 찌를 듯 솟은 31만㎡ 대나무 숲길 사이 청량한 바람과 음이온 산책",
        "theme": "🎋 대나무숲·죽림욕", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 숲속 보행전용길",
        "raw_slope_pct": 1.5, "raw_density_dist_m": 7.5, "raw_event_freq": 0.95, "raw_local_spot": 0.92,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#죽녹원 #담양대나무숲 #죽림욕산책",
        "events_list": ["담양 대나무축제"],
        "coords": [[126.9830, 35.3235], [126.9855, 35.3255], [126.9880, 35.3275]]
    },
    {
        "id": "jeolla_damyang_gwanbang", "province": "전라", "sido_code": "jeolla", "sgg": "담양군", "dong": "객사리",
        "street_name": "담양 관방제림 천연기념물 숲길", "vibe_desc": "영산강 상류 제방을 따라 늘어선 300년 수령 푸조나무와 팽나무 그늘길",
        "theme": "🌳 노거수·관방제림", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 제방숲길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.8, "raw_event_freq": 0.92, "raw_local_spot": 0.90,
        "cafe_interval_m": 18, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#관방제림 #300년고목 #담양국수거리",
        "events_list": ["관방제림 달빛 걷기"],
        "coords": [[126.9860, 35.3195], [126.9885, 35.3212], [126.9910, 35.3230]]
    },
    {
        "id": "jeolla_mokpo_modern", "province": "전라", "sido_code": "jeolla", "sgg": "목포시", "dong": "대의동",
        "street_name": "목포 근대역사문화거리 & 적산가옥골목", "vibe_desc": "붉은 벽돌 옛 일본영사관과 호텔 델루나 촬영지, 유달산 자락 근대 골목길",
        "theme": "🏛️ 근대역사·유달산", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 0.90, "car_control_label": "보행자우선 역사골목",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 6.0, "raw_event_freq": 0.90, "raw_local_spot": 0.94,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#목포근대역사관 #호텔델루나촬영지 #유달산골목",
        "events_list": ["목포 문화재 야행"],
        "coords": [[126.3790, 34.7865], [126.3815, 34.7882], [126.3840, 34.7900]]
    },
    {
        "id": "jeolla_mokpo_peace", "province": "전라", "sido_code": "jeolla", "sgg": "목포시", "dong": "상동",
        "street_name": "목포 평화광장 춤추는 바다분수길", "vibe_desc": "영산강 하구 바다를 따라 펼쳐진 수변 광장과 세계 최초 초대형 바다분수 쇼",
        "theme": "⛲ 바다분수·수변광장", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.8, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 광장로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.2, "raw_event_freq": 0.96, "raw_local_spot": 0.92,
        "cafe_interval_m": 16, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#평화광장 #춤추는바다분수 #목포바다야경",
        "events_list": ["목포 항구축제", "바다분수 해상 쇼"],
        "coords": [[126.4260, 34.7905], [126.4285, 34.7925], [126.4310, 34.7945]]
    },
    {
        "id": "jeolla_naju_gomtang", "province": "전라", "sido_code": "jeolla", "sgg": "나주시", "dong": "금계동",
        "street_name": "나주 금성관 돌담길 & 곰탕거리", "vibe_desc": "조선시대 객사 금성관의 장중한 돌담과 100년 전통 나주곰탕 노포가 빚는 맛과 멋",
        "theme": "🍲 금성관·곰탕거리", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 0.88, "car_control_label": "보행우선 전통거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.8, "raw_event_freq": 0.88, "raw_local_spot": 0.92,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#나주금성관 #나주곰탕거리 #전통돌담산책",
        "events_list": ["나주 영산강 축제"],
        "coords": [[126.7160, 35.0315], [126.7185, 35.0332], [126.7210, 35.0350]]
    },
    {
        "id": "jeolla_boseong_greentea", "province": "전라", "sido_code": "jeolla", "sgg": "보성군", "dong": "보성읍",
        "street_name": "보성 대한다원 녹차밭 삼나무길", "vibe_desc": "초록빛 카펫을 깐 듯한 계단식 차밭과 울창한 삼나무 가로수길의 이국적 풍경",
        "theme": "🍵 녹차밭·삼나무", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 차밭 보행전용길",
        "raw_slope_pct": 2.2, "raw_density_dist_m": 8.0, "raw_event_freq": 0.92, "raw_local_spot": 0.85,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.80,
        "highlight_tag": "#대한다원 #보성녹차밭 #삼나무가로수길",
        "events_list": ["보성 다향대축제"],
        "coords": [[127.0790, 34.7135], [127.0815, 34.7155], [127.0845, 34.7175]]
    },

    # ==========================================================================
    # 6. 경상·영남권 (gyeongsang, 18개소)
    # ==========================================================================
    {
        "id": "gyeongsang_gyeongju_hwangridan", "province": "경상", "sido_code": "gyeongsang", "sgg": "경주시", "dong": "황남동",
        "street_name": "경주 황리단길 한옥카페거리", "vibe_desc": "봉긋한 신라 고분군과 낮은 한옥 처마 아래 트렌디한 카페와 십원빵이 가득한 거리",
        "theme": "🏛️ 황리단길·고분뷰", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.90, "car_control_label": "보행자우선 특화거리",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.98, "raw_local_spot": 0.98,
        "cafe_interval_m": 8, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#경주황리단길 #대릉원고분뷰 #십원빵원조",
        "events_list": ["신라문화제", "황리단 골목 축제"],
        "coords": [[129.2080, 35.8365], [129.2105, 35.8382], [129.2130, 35.8400]]
    },
    {
        "id": "gyeongsang_gyeongju_daereungwon", "province": "경상", "sido_code": "gyeongsang", "sgg": "경주시", "dong": "황남동",
        "street_name": "경주 대릉원 돌담길 & 포토존", "vibe_desc": "목련 포토존과 부드러운 능선을 감싼 고즈넉한 돌담길을 따라 걷는 천년의 시간",
        "theme": "🍁 대릉원·목련돌담", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 고분공원 보행길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.8, "raw_event_freq": 0.95, "raw_local_spot": 0.92,
        "cafe_interval_m": 15, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#대릉원돌담길 #목련포토존 #천년고도산책",
        "events_list": ["대릉원 돌담길 벚꽃축제"],
        "coords": [[129.2120, 35.8345], [129.2145, 35.8362], [129.2170, 35.8380]]
    },
    {
        "id": "gyeongsang_gyeongju_donggung", "province": "경상", "sido_code": "gyeongsang", "sgg": "경주시", "dong": "인왕동",
        "street_name": "경주 동궁과 월지 & 첨성대 야경길", "vibe_desc": "물에 반영된 안압지 누각과 신라 밤하늘을 수놓는 첨성대 조명 산책로",
        "theme": "🌙 동궁과월지·첨성대", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "완전 유적지 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.0, "raw_event_freq": 0.98, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#동궁과월지 #첨성대야경 #신라달빛기행",
        "events_list": ["경주 문화재야행"],
        "coords": [[129.2260, 35.8325], [129.2285, 35.8342], [129.2310, 35.8360]]
    },
    {
        "id": "gyeongsang_gyeongju_bomun", "province": "경상", "sido_code": "gyeongsang", "sgg": "경주시", "dong": "신평동",
        "street_name": "경주 보문호반길 산책로", "vibe_desc": "호수 둘레 8km를 따라 만개하는 벚꽃 터널과 물너울교를 건너는 리조트 산책로",
        "theme": "🌸 보문호수·벚꽃길", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 호수 보행데크",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 7.5, "raw_event_freq": 0.94, "raw_local_spot": 0.90,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#보문호반길 #보문관광단지 #보문벚꽃길",
        "events_list": ["경주 벚꽃마라톤 & 걷기"],
        "coords": [[129.2760, 35.8505], [129.2785, 35.8525], [129.2815, 35.8545]]
    },
    {
        "id": "gyeongsang_pohang_yeongildae", "province": "경상", "sido_code": "gyeongsang", "sgg": "포항시", "dong": "두호동",
        "street_name": "포항 영일대 해상누각 & 스페이스워크길", "vibe_desc": "바다 위 전통 해상누각과 롤러코스터처럼 하늘을 걷는 환호공원 스페이스워크",
        "theme": "🎢 스페이스워크·누각", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 해안 보행전용길",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 5.8, "raw_event_freq": 0.96, "raw_local_spot": 0.95,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#영일대해수욕장 #스페이스워크 #영일대해상누각",
        "events_list": ["포항 국제불빛축제"],
        "coords": [[129.3800, 36.0565], [129.3825, 36.0585], [129.3855, 36.0605]]
    },
    {
        "id": "gyeongsang_pohang_guryongpo", "province": "경상", "sido_code": "gyeongsang", "sgg": "포항시", "dong": "구룡포읍",
        "street_name": "포항 구룡포 근대문화역사거리", "vibe_desc": "드라마 동백꽃 필 무렵의 동백서점과 일본인 가옥 거리 계단에서 내려다보는 항구",
        "theme": "🌺 동백꽃·일본인가옥", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 0.95, "car_control_label": "보행자우선 역사골목",
        "raw_slope_pct": 2.0, "raw_density_dist_m": 5.2, "raw_event_freq": 0.92, "raw_local_spot": 0.92,
        "cafe_interval_m": 14, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#구룡포근대문화역사거리 #동백꽃필무렵 #까멜리아",
        "events_list": ["구룡포 과메기 축제"],
        "coords": [[129.5560, 35.9895], [129.5585, 35.9915], [129.5610, 35.9935]]
    },
    {
        "id": "gyeongsang_andong_hahoe", "province": "경상", "sido_code": "gyeongsang", "sgg": "안동시", "dong": "풍천면",
        "street_name": "안동 하회마을 만송정 솔숲 & 부용대", "vibe_desc": "낙동강이 S자로 감싸도는 유네스코 세계유산 마을의 고택과 백사장을 걷는 길",
        "theme": "🏛️ 하회마을·만송정", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 전통마을 보행길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 8.0, "raw_event_freq": 0.94, "raw_local_spot": 0.85,
        "cafe_interval_m": 35, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.80,
        "highlight_tag": "#안동하회마을 #만송정솔숲 #부용대낙동강",
        "events_list": ["안동 국제탈춤페스티벌", "선유줄불놀이"],
        "coords": [[128.5160, 36.5375], [128.5185, 36.5392], [128.5210, 36.5410]]
    },
    {
        "id": "gyeongsang_andong_wolyeong", "province": "경상", "sido_code": "gyeongsang", "sgg": "안동시", "dong": "상아동",
        "street_name": "안동 월영교 목책인도교 & 야경길", "vibe_desc": "국내 최장 목책 인도교(387m), 먼저 떠난 남편을 그리는 미투리 사랑의 달빛길",
        "theme": "🌉 월영교·달빛목책교", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 인도교",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.5, "raw_event_freq": 0.92, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.85,
        "highlight_tag": "#월영교 #문보트체험 #안동달빛야경",
        "events_list": ["월영야행"],
        "coords": [[128.7590, 36.5765], [128.7615, 36.5785], [128.7640, 36.5805]]
    },
    {
        "id": "gyeongsang_mungyeong_saejae", "province": "경상", "sido_code": "gyeongsang", "sgg": "문경시", "dong": "문경읍",
        "street_name": "문경새재 1관문 황톳길", "vibe_desc": "과거 보러 가던 선비들의 애환이 담긴 백두대간 조령 관문, 맨발로 걷는 명품 황톳길",
        "theme": "👣 맨발황톳길·조령관문", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 흙길",
        "raw_slope_pct": 1.0, "raw_density_dist_m": 8.8, "raw_event_freq": 0.88, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.82,
        "highlight_tag": "#문경새재 #맨발황톳길 #조령제1관문",
        "events_list": ["문경새재 맨발 페스티벌", "문경 찻사발축제"],
        "coords": [[128.0810, 36.7605], [128.0835, 36.7625], [128.0860, 36.7645]]
    },
    {
        "id": "gyeongsang_tongyeong_dongpirang", "province": "경상", "sido_code": "gyeongsang", "sgg": "통영시", "dong": "동호동",
        "street_name": "통영 동피랑 벽화마을 골목길", "vibe_desc": "강구안 항구가 한눈에 내려다보이는 알록달록 언덕 벽화와 천사날개 포토존",
        "theme": "🎨 벽화·강구안항구뷰", "category": "culture", "is_landmark": True,
        "raw_width_m": 3.0, "raw_car_control": 1.0, "car_control_label": "완전 골목 보행전용길",
        "raw_slope_pct": 3.8, "raw_density_dist_m": 5.0, "raw_event_freq": 0.95, "raw_local_spot": 0.95,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#동피랑벽화마을 #통영강구안 #언덕벽화골목",
        "events_list": ["통영 벽화 비엔날레"],
        "coords": [[128.4260, 34.8435], [128.4285, 34.8452], [128.4310, 34.8470]]
    },
    {
        "id": "gyeongsang_tongyeong_seopirang", "province": "경상", "sido_code": "gyeongsang", "sgg": "통영시", "dong": "명정동",
        "street_name": "통영 서피랑 99계단 & 피아노계단길", "vibe_desc": "박경리 문학의 배경이자 밟으면 소리 나는 피아노 계단과 서포루 전망대",
        "theme": "🎹 피아노계단·서포루", "category": "local", "is_landmark": False,
        "raw_width_m": 3.2, "raw_car_control": 1.0, "car_control_label": "완전 계단 보행전용길",
        "raw_slope_pct": 4.2, "raw_density_dist_m": 6.8, "raw_event_freq": 0.88, "raw_local_spot": 0.90,
        "cafe_interval_m": 18, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#서피랑99계단 #음악계단 #서포루전망대",
        "events_list": ["서피랑 골목음악회"],
        "coords": [[128.4160, 34.8405], [128.4185, 34.8422], [128.4210, 34.8440]]
    },
    {
        "id": "gyeongsang_tongyeong_leesoonsin", "province": "경상", "sido_code": "gyeongsang", "sgg": "통영시", "dong": "멘데마을",
        "street_name": "통영 이순신공원 해안절벽산책로", "vibe_desc": "한산도 앞바다를 호령하는 충무공 동상과 메타세쿼이아 해안 절벽 산책로",
        "theme": "⚔️ 한산대첩·해안절벽", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행전용길",
        "raw_slope_pct": 1.0, "raw_density_dist_m": 7.5, "raw_event_freq": 0.92, "raw_local_spot": 0.84,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#이순신공원 #한산대첩바다뷰 #통영해안산책",
        "events_list": ["통영 한산대첩축제"],
        "coords": [[128.4430, 34.8395], [128.4455, 34.8415], [128.4485, 34.8435]]
    },
    {
        "id": "gyeongsang_geoje_windhill", "province": "경상", "sido_code": "gyeongsang", "sgg": "거제시", "dong": "남부면",
        "street_name": "거제 바람의언덕 해안풍차데크길", "vibe_desc": "이국적인 네덜란드 풍차와 남해의 에메랄드빛 바다가 파노라마로 펼쳐지는 언덕길",
        "theme": "🌬️ 풍차언덕·남해바다", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "완전 해안 보행데크",
        "raw_slope_pct": 2.2, "raw_density_dist_m": 6.8, "raw_event_freq": 0.94, "raw_local_spot": 0.88,
        "cafe_interval_m": 20, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#바람의언덕 #거제도풍차 #남해에메랄드뷰",
        "events_list": ["바람의언덕 버스킹"],
        "coords": [[128.6700, 34.7595], [128.6725, 34.7615], [128.6750, 34.7635]]
    },
    {
        "id": "gyeongsang_jinju_chokseok", "province": "경상", "sido_code": "gyeongsang", "sgg": "진주시", "dong": "본성동",
        "street_name": "진주 진주성 촉석루 & 남강변 수변길", "vibe_desc": "논개의 의기가 서린 남강 의암바위와 천년 고성 진주성곽을 걷는 역사길",
        "theme": "🏯 진주성·촉석루", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 고성 보행전용길",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 7.0, "raw_event_freq": 0.98, "raw_local_spot": 0.92,
        "cafe_interval_m": 18, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#진주성 #촉석루 #진주남강유등축제",
        "events_list": ["진주 남강유등축제", "개천예술제"],
        "coords": [[128.0790, 35.1865], [128.0815, 35.1882], [128.0840, 35.1900]]
    },
    {
        "id": "gyeongsang_namhae_german", "province": "경상", "sido_code": "gyeongsang", "sgg": "남해군", "dong": "삼동면",
        "street_name": "남해 독일마을 주황지붕길", "vibe_desc": "파독 광부와 간호사들이 정착한 붉은 기와 독일식 주택과 시원한 수제맥주 골목",
        "theme": "🍺 독일마을·남해바다", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 0.88, "car_control_label": "보행우선 테마마을",
        "raw_slope_pct": 2.5, "raw_density_dist_m": 6.2, "raw_event_freq": 0.95, "raw_local_spot": 0.95,
        "cafe_interval_m": 15, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#남해독일마을 #독일맥주소시지 #남해오션뷰",
        "events_list": ["남해 독일마을 맥주축제"],
        "coords": [[128.0390, 34.7705], [128.0415, 34.7725], [128.0440, 34.7745]]
    },
    {
        "id": "gyeongsang_ulsan_taehwa", "province": "경상", "sido_code": "gyeongsang", "sgg": "울산시", "dong": "태화동",
        "street_name": "울산 태화강 국가정원 십리대숲길", "vibe_desc": "태화강변 4km를 뒤덮는 대나무 숲길, 밤이면 은하수 조명이 쏟아지는 도심 오아시스",
        "theme": "🎋 십리대숲·은하수길", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 국가정원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.5, "raw_event_freq": 0.96, "raw_local_spot": 0.92,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#태화강국가정원 #십리대숲은하수길 #대나무터널",
        "events_list": ["태화강 봄꽃축제", "은하수길 야간탐방"],
        "coords": [[129.2960, 35.5475], [129.2985, 35.5492], [129.3015, 35.5510]]
    },
    {
        "id": "gyeongsang_ulsan_daewangam", "province": "경상", "sido_code": "gyeongsang", "sgg": "울산시", "dong": "일산동",
        "street_name": "울산 대왕암공원 해송숲 & 출렁다리", "vibe_desc": "1만 5천 그루 해송 숲길과 동해 기암괴석 바다 위를 가로지르는 303m 출렁다리",
        "theme": "🌉 대왕암·출렁다리", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 해안공원 보행로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 7.0, "raw_event_freq": 0.94, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#대왕암공원 #대왕암출렁다리 #울산해송숲",
        "events_list": ["대왕암 달빛 걷기"],
        "coords": [[129.4360, 35.4905], [129.4385, 35.4925], [129.4410, 35.4945]]
    },
    {
        "id": "gyeongsang_cheongdo_provence", "province": "경상", "sido_code": "gyeongsang", "sgg": "청도군", "dong": "화양읍",
        "street_name": "청도 프로방스 빛축제 포토로드", "vibe_desc": "프랑스 남부 프로방스 마을을 모티브로 수천만 개 LED 조명이 수놓는 동화길",
        "theme": "💡 빛축제·프로방스", "category": "culture", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 테마공원 보행로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 6.8, "raw_event_freq": 0.90, "raw_local_spot": 0.88,
        "cafe_interval_m": 20, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.80,
        "highlight_tag": "#청도프로방스 #빛축제포토존 #야간산책",
        "events_list": ["청도 프로방스 빛축제"],
        "coords": [[128.7190, 35.6865], [128.7215, 35.6885], [128.7240, 35.6905]]
    },

    # ==========================================================================
    # 7. 충청·세종권 (chungcheong, 12개소)
    # ==========================================================================
    {
        "id": "chungcheong_sejong_lake", "province": "충청", "sido_code": "chungcheong", "sgg": "세종시", "dong": "연기면",
        "street_name": "세종 호수공원 & 국립세종수목원 산책로", "vibe_desc": "축구장 62배 크기의 국내 최대 인공호수와 은빛 모래사장, 세호교를 걷는 수변길",
        "theme": "🌊 세종호수공원·세호교", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.5, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.5, "raw_event_freq": 0.95, "raw_local_spot": 0.92,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#세종호수공원 #세호교 #국립세종수목원",
        "events_list": ["세종 축제", "호수공원 수상레저 페스티벌"],
        "coords": [[127.2930, 36.4965], [127.2955, 36.4982], [127.2985, 36.5005]]
    },
    {
        "id": "chungcheong_sejong_eungdari", "province": "충청", "sido_code": "chungcheong", "sgg": "세종시", "dong": "보람동",
        "street_name": "세종 금강보행교(이응다리) 원형복층교", "vibe_desc": "금강 위를 동그랗게 잇는 국내 최장 1,446m 원형 복층 보행교와 야경 분수",
        "theme": "🌉 이응다리·금강야경", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 특화교량",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.5, "raw_event_freq": 0.94, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#이응다리 #금강보행교 #세종야경랜드마크",
        "events_list": ["금강 달빛 걷기", "이응다리 버스킹"],
        "coords": [[127.2860, 36.4895], [127.2885, 36.4915], [127.2910, 36.4935]]
    },
    {
        "id": "chungcheong_gongju_jemincheon", "province": "충청", "sido_code": "chungcheong", "sgg": "공주시", "dong": "중학동",
        "street_name": "공주 제민천 생태하천 하숙마을길", "vibe_desc": "공주 원도심을 관통하는 맑은 실개천을 따라 옛 하숙집과 북카페가 깃든 골목",
        "theme": "🌿 제민천·하숙마을", "category": "local", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 0.90, "car_control_label": "하천변 보행우선로",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 6.0, "raw_event_freq": 0.90, "raw_local_spot": 0.94,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#제민천 #공주하숙마을 #원도심북카페",
        "events_list": ["제민천 골목 축제"],
        "coords": [[127.1190, 36.4505], [127.1215, 36.4522], [127.1240, 36.4540]]
    },
    {
        "id": "chungcheong_gongju_gongsan", "province": "충청", "sido_code": "chungcheong", "sgg": "공주시", "dong": "금성동",
        "street_name": "공주 공산성 금서루 성곽둘레길", "vibe_desc": "유네스코 백제역사유적지구, 금강을 굽어보며 성곽 위를 걷는 장쾌한 파노라마",
        "theme": "🏯 공산성·백제성곽", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 성곽 보행로",
        "raw_slope_pct": 2.5, "raw_density_dist_m": 7.5, "raw_event_freq": 0.96, "raw_local_spot": 0.90,
        "cafe_interval_m": 18, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#공산성 #백제역사유적지구 #금강전망성곽",
        "events_list": ["백제문화제", "공산성 수문병 교대의식"],
        "coords": [[127.1260, 36.4595], [127.1285, 36.4612], [127.1310, 36.4630]]
    },
    {
        "id": "chungcheong_buyeo_busosan", "province": "충청", "sido_code": "chungcheong", "sgg": "부여군", "dong": "부여읍",
        "street_name": "부여 부소산성 낙화암 백마강길", "vibe_desc": "삼천궁녀의 전설이 깃든 낙화암 바위 절벽과 백마강 황포돛배를 굽어보는 소나무 숲길",
        "theme": "⛵ 낙화암·백마강", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "완전 산성 숲길",
        "raw_slope_pct": 2.0, "raw_density_dist_m": 8.0, "raw_event_freq": 0.92, "raw_local_spot": 0.85,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.86,
        "highlight_tag": "#부소산성 #낙화암 #백마강유람선",
        "events_list": ["부여 서동연꽃축제"],
        "coords": [[126.9130, 36.2865], [126.9155, 36.2882], [126.9180, 36.2900]]
    },
    {
        "id": "chungcheong_buyeo_gungnamji", "province": "충청", "sido_code": "chungcheong", "sgg": "부여군", "dong": "부여읍",
        "street_name": "부여 궁남지 포룡정 연꽃호수길", "vibe_desc": "백제 무왕이 만든 한국 최초의 인공 연못, 목교를 건너 포룡정으로 향하는 낭만길",
        "theme": "🪷 궁남지·포룡정", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.0, "raw_event_freq": 0.96, "raw_local_spot": 0.88,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#궁남지 #한국최초인공연못 #포룡정야경",
        "events_list": ["부여 궁남지 연꽃축제"],
        "coords": [[126.9100, 36.2675], [126.9125, 36.2692], [126.9150, 36.2710]]
    },
    {
        "id": "chungcheong_cheongju_suamgol", "province": "충청", "sido_code": "chungcheong", "sgg": "청주시", "dong": "수동",
        "street_name": "청주 수암골 벽화마을 감성전망길", "vibe_desc": "우암산 자락 달동네를 따뜻한 벽화와 청주 시내가 내려다보이는 루프탑 카페촌으로",
        "theme": "🎨 수암골·청주시내뷰", "category": "culture", "is_landmark": True,
        "raw_width_m": 3.6, "raw_car_control": 0.90, "car_control_label": "보행우선 벽화마을",
        "raw_slope_pct": 3.2, "raw_density_dist_m": 5.5, "raw_event_freq": 0.90, "raw_local_spot": 0.95,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#수암골벽화마을 #제빵왕김탁구 #청주시내야경",
        "events_list": ["수암골 골목축제"],
        "coords": [[127.4960, 36.6435], [127.4985, 36.6452], [127.5010, 36.6470]]
    },
    {
        "id": "chungcheong_cheongju_sangdang", "province": "충청", "sido_code": "chungcheong", "sgg": "청주시", "dong": "산성동",
        "street_name": "청주 상당산성 성곽둘레길", "vibe_desc": "조선시대 석축 산성을 따라 잔디 언덕과 남문(진동문)을 걷는 상쾌한 트레킹 코스",
        "theme": "⛰️ 상당산성·성곽길", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 성곽 보행로",
        "raw_slope_pct": 2.0, "raw_density_dist_m": 8.2, "raw_event_freq": 0.88, "raw_local_spot": 0.82,
        "cafe_interval_m": 30, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.85,
        "highlight_tag": "#상당산성 #청주트레킹 #남문진동문",
        "events_list": ["상당산성 달빛 산책"],
        "coords": [[127.5430, 36.6565], [127.5455, 36.6585], [127.5480, 36.6605]]
    },
    {
        "id": "chungcheong_chungju_tangeum", "province": "충청", "sido_code": "chungcheong", "sgg": "충주시", "dong": "칠금동",
        "street_name": "충주 탄금대 솔숲 & 열두대길", "vibe_desc": "우륵이 가야금을 타던 남한강 기암절벽과 신립 장군의 충혼이 서린 울창한 소나무 숲",
        "theme": "🌲 탄금대·남한강절벽", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 공원 숲길",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 8.5, "raw_event_freq": 0.85, "raw_local_spot": 0.80,
        "cafe_interval_m": 35, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#충주탄금대 #열두대남한강 #우륵가야금",
        "events_list": ["우륵문화제"],
        "coords": [[127.8960, 36.9935], [127.8985, 36.9955], [127.9015, 36.9975]]
    },
    {
        "id": "chungcheong_danyang_jando", "province": "충청", "sido_code": "chungcheong", "sgg": "단양군", "dong": "단양읍",
        "street_name": "단양 잔도길 남한강 절벽데크", "vibe_desc": "남한강 암벽을 따라 공중에 매달린 1.2km 잔도 위에서 유유히 강물을 바라보는 스릴",
        "theme": "🧗 암벽데크·단양잔도", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "완전 공중데크 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 7.8, "raw_event_freq": 0.92, "raw_local_spot": 0.82,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#단양느림보강물길 #단양잔도길 #남한강절벽데크",
        "events_list": ["단양 잔도 걷기대회"],
        "coords": [[128.3490, 36.9765], [128.3515, 36.9785], [128.3545, 36.9805]]
    },
    {
        "id": "chungcheong_asan_bluecrystal", "province": "충청", "sido_code": "chungcheong", "sgg": "아산시", "dong": "탕정면",
        "street_name": "아산 지중해마을 블루크리스탈빌리지", "vibe_desc": "산토리니 하얀 벽과 파란 돔, 파르테논 신전 양식이 어우러진 이국적 테마거리",
        "theme": "🏛️ 산토리니·이국거리", "category": "culture", "is_landmark": False,
        "raw_width_m": 4.8, "raw_car_control": 0.90, "car_control_label": "보행자우선 테마거리",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.8, "raw_event_freq": 0.90, "raw_local_spot": 0.95,
        "cafe_interval_m": 12, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#아산지중해마을 #산토리니감성 #이국적골목",
        "events_list": ["지중해마을 버스킹 페스타"],
        "coords": [[127.0630, 36.7995], [127.0655, 36.8015], [127.0680, 36.8035]]
    },
    {
        "id": "chungcheong_seosan_haemi", "province": "충청", "sido_code": "chungcheong", "sgg": "서산시", "dong": "해미면",
        "street_name": "서산 해미읍성 성곽 잔디밭길", "vibe_desc": "조선시대 원형을 보존한 평지 읍성, 드넓은 잔디밭과 회화나무 아래 연날리기 좋은 길",
        "theme": "🪁 해미읍성·잔디광장", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "완전 읍성 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 7.5, "raw_event_freq": 0.94, "raw_local_spot": 0.88,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#서산해미읍성 #조선평지성곽 #회화나무호야나무",
        "events_list": ["서산해미읍성 축제"],
        "coords": [[126.4830, 36.7105], [126.4855, 36.7125], [126.4880, 36.7145]]
    }
]
