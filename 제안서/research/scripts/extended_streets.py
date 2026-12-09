"""
WalkList v2.0 - Extended Streets Dataset
전국 5대 핵심 권역(서울 +25, 대구 +20, 부산 +20, 경기 +20, 제주 +10 = 총 +95개소 추가 증설)
기존 95개소와 결합하여 총 190개소(2배 증설) 고밀도 공간 데이터 구축
"""

ADDITIONAL_STREETS = [
    # ==========================================================================
    # 1. 서울특별시 (추가 25개소 -> 총 50개소)
    # ==========================================================================
    {
        "id": "seoul_jongno_seosunra", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "권농동",
        "street_name": "서순라길 종묘 돌담길", "vibe_desc": "종묘 서쪽 돌담을 따라 펼쳐지는 한옥 주얼리 공방과 감성 펍의 여유",
        "theme": "🏛️ 종묘·돌담", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.95, "car_control_label": "보행자우선 낭만골목",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.92, "raw_local_spot": 0.96,
        "cafe_interval_m": 16, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#서순라길 #종묘돌담 #전통주얼리공방",
        "events_list": ["종묘 서순라 예술제", "순라길 야간 플리마켓"],
        "coords": [[126.9935, 37.5730], [126.9940, 37.5755], [126.9945, 37.5780]]
    },
    {
        "id": "seoul_yongsan_park", "province": "서울", "sido_code": "seoul", "sgg": "용산구", "dong": "서빙고동",
        "street_name": "용산공원 부분개방부지 산책로", "vibe_desc": "미군 장교숙소의 이국적인 붉은 벽돌 주택과 잔디밭을 걷는 역사공원길",
        "theme": "🇺🇸 이국·역사", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행전용길",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.5, "raw_event_freq": 0.88, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#용산공원 #미군기지감성 #붉은벽돌주택",
        "events_list": ["용산공원 사진전", "주말 잔디밭 버스킹"],
        "coords": [[126.9910, 37.5240], [126.9935, 37.5255], [126.9960, 37.5270]]
    },
    {
        "id": "seoul_seodaemun_yeonhui", "province": "서울", "sido_code": "seoul", "sgg": "서대문구", "dong": "연희동",
        "street_name": "연희동 조용한 카페골목", "vibe_desc": "단독주택가 사이 숨겨진 스페셜티 로스터리와 연희문학창작촌의 고즈넉함",
        "theme": "☕ 로컬·문학", "category": "local", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 0.85, "car_control_label": "주택가 보행우선로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.2, "raw_event_freq": 0.84, "raw_local_spot": 0.94,
        "cafe_interval_m": 18, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#연희동카페 #연희문학창작촌 #단독주택골목",
        "events_list": ["연희 골목 마켓"],
        "coords": [[126.9300, 37.5680], [126.9325, 37.5695], [126.9350, 37.5710]]
    },
    {
        "id": "seoul_mapo_hangang", "province": "서울", "sido_code": "seoul", "sgg": "마포구", "dong": "망원동",
        "street_name": "망원 한강공원 수변길", "vibe_desc": "서울함공원과 성산대교 노을을 감상하며 걷는 마포 대표 리버뷰 산책로",
        "theme": "🌊 한강·노을", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.5, "raw_car_control": 1.0, "car_control_label": "완전 한강공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.92, "raw_local_spot": 0.86,
        "cafe_interval_m": 28, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#망원한강공원 #서울함공원 #성산대교노을",
        "events_list": ["한강 노을 페스티벌"],
        "coords": [[126.8960, 37.5540], [126.8990, 37.5555], [126.9020, 37.5570]]
    },
    {
        "id": "seoul_yeouido_mulbit", "province": "서울", "sido_code": "seoul", "sgg": "영등포구", "dong": "여의도동",
        "street_name": "여의도 한강 물빛광장길", "vibe_desc": "도심 마천루와 얕은 분수광장, 한강 바람이 어우러지는 활력의 쉼터",
        "theme": "🏙️ 분수·한강", "category": "nature", "is_landmark": True,
        "raw_width_m": 7.5, "raw_car_control": 1.0, "car_control_label": "완전 보행광장길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.96, "raw_local_spot": 0.88,
        "cafe_interval_m": 22, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#여의도물빛광장 #한강피크닉 #도심뷰산책",
        "events_list": ["서울 밤도깨비 야시장", "한강 썸머 페스티벌"],
        "coords": [[126.9320, 37.5280], [126.9355, 37.5290], [126.9390, 37.5300]]
    },
    {
        "id": "seoul_yongsan_nodeul", "province": "서울", "sido_code": "seoul", "sgg": "용산구", "dong": "이촌동",
        "street_name": "노들섬 둘레 숲길", "vibe_desc": "한강 한가운데 떠 있는 예술섬, 잔디마당과 라이브하우스가 있는 문화산책로",
        "theme": "🎶 섬·복합문화", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 섬 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.3, "raw_event_freq": 0.94, "raw_local_spot": 0.90,
        "cafe_interval_m": 30, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#노들섬 #한강예술섬 #노들스퀘어",
        "events_list": ["노들섬 잔디마당 선셋콘서트", "노들 북마켓"],
        "coords": [[126.9570, 37.5170], [126.9600, 37.5180], [126.9630, 37.5190]]
    },
    {
        "id": "seoul_banpo_rainbow", "province": "서울", "sido_code": "seoul", "sgg": "서초구", "dong": "반포동",
        "street_name": "반포 달빛무지개분수길", "vibe_desc": "잠수교 보행로와 세빛섬, 세계 최장 교량 분수가 쏟아지는 야경 명소",
        "theme": "🌉 분수·야경", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.8, "raw_car_control": 1.0, "car_control_label": "차 없는 잠수교 & 수변보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.98, "raw_local_spot": 0.91,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#달빛무지개분수 #차없는잠수교 #세빛섬야경",
        "events_list": ["차 없는 잠수교 뚜벅이 축제", "한강 달빛 야시장"],
        "coords": [[126.9940, 37.5090], [126.9965, 37.5115], [126.9990, 37.5140]]
    },
    {
        "id": "seoul_songpa_olympic", "province": "서울", "sido_code": "seoul", "sgg": "송파구", "dong": "방이동",
        "street_name": "올림픽공원 나홀로나무길", "vibe_desc": "드넓은 잔디 언덕에 우뚝 솟은 나홀로나무와 몽촌토성 산책로",
        "theme": "🌳 토성·힐링", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.4, "raw_event_freq": 0.92, "raw_local_spot": 0.85,
        "cafe_interval_m": 35, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#올림픽공원 #나홀로나무 #몽촌토성산책",
        "events_list": ["올림픽공원 야외 조각 페스티벌"],
        "coords": [[127.1200, 37.5200], [127.1230, 37.5220], [127.1260, 37.5240]]
    },
    {
        "id": "seoul_seongdong_seoulforest", "province": "서울", "sido_code": "seoul", "sgg": "성동구", "dong": "성수동1가",
        "street_name": "서울숲 바람의 언덕길", "vibe_desc": "울창한 참나무 숲과 사슴 방목장, 은빛 억새가 춤추는 도심 생태숲",
        "theme": "🌲 숲·사슴", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "생태공원 보행전용길",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 5.1, "raw_event_freq": 0.95, "raw_local_spot": 0.93,
        "cafe_interval_m": 18, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#서울숲 #바람의언덕 #사슴방목장",
        "events_list": ["서울숲 숲속 음악회", "가을 단풍 축제"],
        "coords": [[127.0390, 37.5440], [127.0420, 37.5430], [127.0450, 37.5420]]
    },
    {
        "id": "seoul_junggu_namsan_pine", "province": "서울", "sido_code": "seoul", "sgg": "중구", "dong": "회현동",
        "street_name": "남산 둘레길 소나무 힐링숲", "vibe_desc": "백범광장에서 N서울타워 자락으로 이어지는 빽빽한 소나무 피톤치드 흙길",
        "theme": "🌲 솔숲·남산", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "남산 보행전용 순환로",
        "raw_slope_pct": 2.5, "raw_density_dist_m": 5.8, "raw_event_freq": 0.88, "raw_local_spot": 0.85,
        "cafe_interval_m": 35, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#남산둘레길 #소나무힐링숲 #백범광장",
        "events_list": ["남산 100만인 걷기대회"],
        "coords": [[126.9800, 37.5530], [126.9830, 37.5520], [126.9860, 37.5510]]
    },
    {
        "id": "seoul_jongno_naksan", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "이화동",
        "street_name": "낙산공원 한양도성 성곽길", "vibe_desc": "대학로 뒷산 성곽을 따라 혜화문과 동대문으로 이어지는 파노라마 야경길",
        "theme": "🌃 성곽·야경", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "성곽 보행전용길",
        "raw_slope_pct": 3.2, "raw_density_dist_m": 5.1, "raw_event_freq": 0.90, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#낙산공원 #한양도성야경 #이화벽화마을",
        "events_list": ["한양도성 달빛기행"],
        "coords": [[127.0060, 37.5790], [127.0080, 37.5810], [127.0100, 37.5830]]
    },
    {
        "id": "seoul_seongbuk_bukak", "province": "서울", "sido_code": "seoul", "sgg": "성북구", "dong": "성북동",
        "street_name": "북악스카이웨이 보행산책로", "vibe_desc": "서울 도심과 북한산 능선이 한눈에 들어오는 해발 300m 능선길",
        "theme": "🏔️ 능선·전망", "category": "nature", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 0.95, "car_control_label": "스카이웨이 보행데크",
        "raw_slope_pct": 3.6, "raw_density_dist_m": 6.5, "raw_event_freq": 0.80, "raw_local_spot": 0.78,
        "cafe_interval_m": 45, "raw_transit_walk_min": 7.0, "raw_transit_diversity": 0.75,
        "highlight_tag": "#북악스카이웨이 #팔각정전망 #서울도심뷰",
        "events_list": ["북악산 야경 걷기"],
        "coords": [[126.9750, 37.6000], [126.9780, 37.6020], [126.9810, 37.6040]]
    },
    {
        "id": "seoul_gangdong_kangfull", "province": "서울", "sido_code": "seoul", "sgg": "강동구", "dong": "성내동",
        "street_name": "성내동 강풀만화거리", "vibe_desc": "순정만화 웹툰의 명장면이 골목 벽면마다 따뜻하게 채워진 힐링로드",
        "theme": "🎨 웹툰·벽화", "category": "culture", "is_landmark": False,
        "raw_width_m": 3.2, "raw_car_control": 0.85, "car_control_label": "마을 보행우선로",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.85, "raw_local_spot": 0.91,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#강풀만화거리 #웹툰골목 #성내동산책",
        "events_list": ["강동 만화골목 투어"],
        "coords": [[127.1300, 37.5350], [127.1325, 37.5365], [127.1350, 37.5380]]
    },
    {
        "id": "seoul_songpa_baekje", "province": "서울", "sido_code": "seoul", "sgg": "송파구", "dong": "석촌동",
        "street_name": "석촌동 백제고분군 둘레길", "vibe_desc": "도심 한복판에 우뚝 선 웅장한 백제 적석총과 고목이 만드는 역사공원길",
        "theme": "🏛️ 백제·역사", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "고분군 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.2, "raw_event_freq": 0.82, "raw_local_spot": 0.89,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#백제고분군 #석촌동적석총 #고분둘레길",
        "events_list": ["한성백제 문화제 투어"],
        "coords": [[127.1020, 37.5020], [127.1045, 37.5035], [127.1070, 37.5050]]
    },
    {
        "id": "seoul_gangnam_dosan", "province": "서울", "sido_code": "seoul", "sgg": "강남구", "dong": "신사동",
        "street_name": "도산공원 안창호 숲길", "vibe_desc": "압구정 번화가 중심에 자리한 고요한 솔숲과 안창호 선생 기념관",
        "theme": "🌲 숲·사색", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.9, "raw_event_freq": 0.90, "raw_local_spot": 0.96,
        "cafe_interval_m": 14, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#도산공원 #안창호기념관 #도산공원카페거리",
        "events_list": ["도산공원 가을 음악회"],
        "coords": [[127.0350, 37.5240], [127.0375, 37.5245], [127.0400, 37.5250]]
    },
    {
        "id": "seoul_gangnam_serosu", "province": "서울", "sido_code": "seoul", "sgg": "강남구", "dong": "신사동",
        "street_name": "신사동 세로수길 골목", "vibe_desc": "가로수길 이면의 디자이너 편집숍과 프라이빗 와인바가 숨겨진 골목",
        "theme": "🍷 와인·디자이너", "category": "local", "is_landmark": False,
        "raw_width_m": 3.5, "raw_car_control": 0.85, "car_control_label": "보행우선 상권골목",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 4.7, "raw_event_freq": 0.89, "raw_local_spot": 0.95,
        "cafe_interval_m": 12, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.96,
        "highlight_tag": "#세로수길 #신사이면골목 #편집숍로드",
        "events_list": ["신사 디자인 플리마켓"],
        "coords": [[127.0200, 37.5190], [127.0210, 37.5215], [127.0220, 37.5240]]
    },
    {
        "id": "seoul_gwanak_sharosu", "province": "서울", "sido_code": "seoul", "sgg": "관악구", "dong": "봉천동",
        "street_name": "관악 샤로수길", "vibe_desc": "서울대 정문 '샤' 조형물에서 유래한 다국적 이색 음식점과 청년 문화거리",
        "theme": "🍲 다국적·청년", "category": "local", "is_landmark": True,
        "raw_width_m": 3.6, "raw_car_control": 0.85, "car_control_label": "샤로수 보행우선로",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 4.6, "raw_event_freq": 0.91, "raw_local_spot": 0.96,
        "cafe_interval_m": 12, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#샤로수길 #서울대입구 #글로벌미식로드",
        "events_list": ["관악 청년문화축제"],
        "coords": [[126.9530, 37.4780], [126.9560, 37.4790], [126.9590, 37.4800]]
    },
    {
        "id": "seoul_jongno_marronnier", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "동숭동",
        "street_name": "대학로 마로니에 문화거리", "vibe_desc": "붉은 마로니에 고목과 야외공연장, 소극장이 밀집된 젊음의 예술 거리",
        "theme": "🎭 연극·예술", "category": "culture", "is_landmark": True,
        "raw_width_m": 6.5, "raw_car_control": 1.0, "car_control_label": "완전 문화광장 보행길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 4.6, "raw_event_freq": 0.98, "raw_local_spot": 0.95,
        "cafe_interval_m": 14, "raw_transit_walk_min": 1.5, "raw_transit_diversity": 0.99,
        "highlight_tag": "#대학로 #마로니에공원 #소극장거리",
        "events_list": ["대학로 거리공연축제", "마로니에 야외 버스킹 페어"],
        "coords": [[127.0020, 37.5800], [127.0035, 37.5815], [127.0050, 37.5830]]
    },
    {
        "id": "seoul_jongno_donhwamun", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "와룡동",
        "street_name": "창덕궁 돈화문 국악로", "vibe_desc": "창덕궁 정문에서 종로3가로 이어지는 국악당과 한옥 문화체험길",
        "theme": "🏛️ 국악·고궁", "category": "heritage", "is_landmark": False,
        "raw_width_m": 5.0, "raw_car_control": 0.90, "car_control_label": "역사문화 보행우선로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.1, "raw_event_freq": 0.89, "raw_local_spot": 0.89,
        "cafe_interval_m": 22, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#돈화문국악로 #창덕궁 #서울우리소리박물관",
        "events_list": ["돈화문 전통 국악 페스타"],
        "coords": [[126.9900, 37.5750], [126.9910, 37.5775], [126.9920, 37.5800]]
    },
    {
        "id": "seoul_seocho_bangbae", "province": "서울", "sido_code": "seoul", "sgg": "서초구", "dong": "방배동",
        "street_name": "방배동 카페골목", "vibe_desc": "1980년대 카페문화의 발상지이자 정갈한 브런치와 공방이 늘어선 길",
        "theme": "☕ 레트로·카페", "category": "local", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 0.85, "car_control_label": "보행우선거리",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.0, "raw_event_freq": 0.86, "raw_local_spot": 0.93,
        "cafe_interval_m": 16, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#방배카페골목 #클래식골목 #서초산책",
        "events_list": ["방배 카페골목 레트로 페스티벌"],
        "coords": [[126.9880, 37.4920], [126.9890, 37.4945], [126.9900, 37.4970]]
    },
    {
        "id": "seoul_dongjak_boramae", "province": "서울", "sido_code": "seoul", "sgg": "동작구", "dong": "신대방동",
        "street_name": "보라매공원 와우산 둘레길", "vibe_desc": "옛 공군사관학교 부지의 넓은 잔디마당과 와우산 솔숲을 걷는 코스",
        "theme": "🌲 공원·솔숲", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.8, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.6, "raw_density_dist_m": 5.0, "raw_event_freq": 0.91, "raw_local_spot": 0.87,
        "cafe_interval_m": 30, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#보라매공원 #에어파크 #와우산둘레길",
        "events_list": ["보라매 숲속 힐링 걷기"],
        "coords": [[126.9180, 37.4910], [126.9210, 37.4930], [126.9240, 37.4950]]
    },
    {
        "id": "seoul_seongdong_eungbong", "province": "서울", "sido_code": "seoul", "sgg": "성동구", "dong": "응봉동",
        "street_name": "응봉산 개나리 전망길", "vibe_desc": "봄철 노란 개나리가 온 산을 뒤덮고 한강과 서울숲이 내려다보이는 바위산길",
        "theme": "🌸 개나리·한강뷰", "category": "nature", "is_landmark": False,
        "raw_width_m": 3.6, "raw_car_control": 1.0, "car_control_label": "산책 계단 및 능선길",
        "raw_slope_pct": 4.8, "raw_density_dist_m": 5.8, "raw_event_freq": 0.88, "raw_local_spot": 0.80,
        "cafe_interval_m": 35, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#응봉산 #개나리축제 #한강야경파노라마",
        "events_list": ["응봉산 개나리 축제"],
        "coords": [[127.0320, 37.5480], [127.0340, 37.5500], [127.0360, 37.5520]]
    },
    {
        "id": "seoul_jongno_chosobook", "province": "서울", "sido_code": "seoul", "sgg": "종로구", "dong": "옥인동",
        "street_name": "인왕산 더숲 초소책방 숲길", "vibe_desc": "경찰 초소를 리모델링한 숲속 독립서점과 인왕산 자락길의 청량함",
        "theme": "📚 숲속책방·인왕산", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 0.95, "car_control_label": "인왕산 보행전용 데크",
        "raw_slope_pct": 3.4, "raw_density_dist_m": 6.2, "raw_event_freq": 0.88, "raw_local_spot": 0.92,
        "cafe_interval_m": 30, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#더숲초소책방 #인왕산자락길 #숲속북카페",
        "events_list": ["인왕산 숲속 북토크"],
        "coords": [[126.9620, 37.5830], [126.9645, 37.5845], [126.9670, 37.5860]]
    },
    {
        "id": "seoul_nowon_hwarangdae", "province": "서울", "sido_code": "seoul", "sgg": "노원구", "dong": "공릉동",
        "street_name": "경춘선숲길 화랑대 철도공원", "vibe_desc": "폐역이 된 구 화랑대역사와 증기기관차, 빛의 정원이 펼쳐진 선형 철길공원",
        "theme": "🚂 폐철길·야경", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 철길공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.1, "raw_event_freq": 0.92, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#경춘선숲길 #화랑대철도공원 #노원불빛정원",
        "events_list": ["노원 달빛산책 축제"],
        "coords": [[127.0910, 37.6250], [127.0940, 37.6240], [127.0970, 37.6230]]
    },
    {
        "id": "seoul_jungnang_rose", "province": "서울", "sido_code": "seoul", "sgg": "중랑구", "dong": "묵동",
        "street_name": "중랑천 장미터널 둑길", "vibe_desc": "수천만 송이 장미꽃이 수놓는 5km 장미터널과 중랑천 수변 산책로",
        "theme": "🌹 장미·수변", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "둑길 보행전용터널",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.96, "raw_local_spot": 0.87,
        "cafe_interval_m": 24, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#서울장미축제 #중랑천장미터널 #수변둑길",
        "events_list": ["서울장미축제", "장미꽃길 걷기대회"],
        "coords": [[127.0760, 37.6080], [127.0780, 37.6110], [127.0800, 37.6140]]
    },

    # ==========================================================================
    # 2. 대구광역시 (추가 20개소 -> 총 40개소)
    # ==========================================================================
    {
        "id": "daegu_dalseo_duryu", "province": "대구", "sido_code": "daegu", "sgg": "달서구", "dong": "두류동",
        "street_name": "두류공원 두류여울길", "vibe_desc": "성당못과 코오롱 야외음악당의 드넓은 잔디밭이 주는 대구 대표 시민 휴식터",
        "theme": "🌳 공원·피크닉", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.2, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 4.9, "raw_event_freq": 0.96, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#두류공원 #성당못 #야외음악당피크닉",
        "events_list": ["대구 치맥페스티벌", "두류 풍등축제"],
        "coords": [[128.5550, 35.8500], [128.5580, 35.8520], [128.5610, 35.8540]]
    },
    {
        "id": "daegu_dalseo_eworld", "province": "대구", "sido_code": "daegu", "sgg": "달서구", "dong": "두류동",
        "street_name": "이월드 83타워 벚꽃산책길", "vibe_desc": "대구 스카이라인을 조망하는 83타워와 봄철 블라썸 벚꽃길",
        "theme": "🌸 타워·벚꽃", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "테마파크 보행전용로",
        "raw_slope_pct": 2.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.94, "raw_local_spot": 0.91,
        "cafe_interval_m": 20, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#83타워 #이월드벚꽃축제 #대구랜드마크",
        "events_list": ["이월드 블라썸 페스티벌"],
        "coords": [[128.5640, 35.8530], [128.5665, 35.8545], [128.5690, 35.8560]]
    },
    {
        "id": "daegu_jung_dalseong_park", "province": "대구", "sido_code": "daegu", "sgg": "중구", "dong": "달성동",
        "street_name": "달성공원 토성둘레길", "vibe_desc": "삼국시대 축조된 토성벽을 따라 거목들이 그늘을 드리운 도심 역사숲",
        "theme": "🏛️ 토성·역사", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "문화재 보행전용길",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 5.2, "raw_event_freq": 0.85, "raw_local_spot": 0.84,
        "cafe_interval_m": 28, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#달성공원 #달성토성 #도심속고목숲",
        "events_list": ["달성 토성 역사기행"],
        "coords": [[128.5770, 35.8740], [128.5800, 35.8755], [128.5830, 35.8770]]
    },
    {
        "id": "daegu_nam_sincheon_stream", "province": "대구", "sido_code": "daegu", "sgg": "남구", "dong": "이천동",
        "street_name": "신천 둔치 수변생태로", "vibe_desc": "천연기념물 수달이 뛰노는 신천을 따라 시원한 물소리를 듣는 힐링길",
        "theme": "🌊 하천·수달", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "수변 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.90, "raw_local_spot": 0.89,
        "cafe_interval_m": 24, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#신천둔치 #대구수달 #생태하천산책",
        "events_list": ["신천 물빛 축제"],
        "coords": [[128.6010, 35.8500], [128.6025, 35.8535], [128.6040, 35.8570]]
    },
    {
        "id": "daegu_buk_flower_hill", "province": "대구", "sido_code": "daegu", "sgg": "북구", "dong": "산격동",
        "street_name": "북구 꽃보라동산 벚꽃길", "vibe_desc": "신천과 경북대 인근을 잇는 환상적인 벚꽃 터널과 조각공원의 조화",
        "theme": "🌸 벚꽃·조각", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.0, "raw_event_freq": 0.91, "raw_local_spot": 0.88,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#꽃보라동산 #신천벚꽃터널 #경북대산책",
        "events_list": ["꽃보라 벚꽃 음악제"],
        "coords": [[128.6000, 35.8880], [128.6025, 35.8900], [128.6050, 35.8920]]
    },
    {
        "id": "daegu_buk_hajungdo", "province": "대구", "sido_code": "daegu", "sgg": "북구", "dong": "노곡동",
        "street_name": "금호강 하중도 생태꽃단지길", "vibe_desc": "금호강 위 모래섬을 가득 채우는 봄철 유채꽃과 가을 코스모스의 대향연",
        "theme": "🌾 강섬·꽃밭", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "완전 생태섬 보행길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.6, "raw_event_freq": 0.93, "raw_local_spot": 0.78,
        "cafe_interval_m": 40, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.85,
        "highlight_tag": "#금호강하중도 #노곡섬 #코스모스단지",
        "events_list": ["하중도 봄꽃 축제"],
        "coords": [[128.5450, 35.9080], [128.5485, 35.9100], [128.5520, 35.9120]]
    },
    {
        "id": "daegu_dong_bullo_tumuli", "province": "대구", "sido_code": "daegu", "sgg": "동구", "dong": "불로동",
        "street_name": "불로동 고분군 둘레길", "vibe_desc": "완만한 구릉지에 200여 기의 삼국시대 고분이 빚어내는 이국적 노을길",
        "theme": "🏛️ 고분·구릉", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "고분군 보행전용 흙길",
        "raw_slope_pct": 1.4, "raw_density_dist_m": 6.4, "raw_event_freq": 0.82, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#불로동고분군 #삼국시대고분 #노을산책명소",
        "events_list": ["불로고분 달빛 걷기"],
        "coords": [[128.6380, 35.9120], [128.6410, 35.9140], [128.6440, 35.9160]]
    },
    {
        "id": "daegu_dong_gatbawi", "province": "대구", "sido_code": "daegu", "sgg": "동구", "dong": "진인동",
        "street_name": "팔공산 갓바위 솔바람길", "vibe_desc": "천년 소원을 비는 관봉 석조여래좌상과 울창한 솔잎 향기의 돌계단길",
        "theme": "🌲 소원·팔공산", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "국립공원 보행전용 등산로",
        "raw_slope_pct": 5.5, "raw_density_dist_m": 6.0, "raw_event_freq": 0.86, "raw_local_spot": 0.75,
        "cafe_interval_m": 45, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.80,
        "highlight_tag": "#팔공산갓바위 #한가지소원 #팔공산국립공원",
        "events_list": ["팔공산 갓바위 소원축제"],
        "coords": [[128.7250, 35.9750], [128.7280, 35.9775], [128.7310, 35.9800]]
    },
    {
        "id": "daegu_dong_palgong_olleh", "province": "대구", "sido_code": "daegu", "sgg": "동구", "dong": "도학동",
        "street_name": "팔공산 올레길 방짜유기길", "vibe_desc": "전통 방짜유기박물관과 북지장사 솔숲으로 이어지는 고즈넉한 힐링 코스",
        "theme": "🍂 올레·솔숲", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "숲길 보행전용로",
        "raw_slope_pct": 2.0, "raw_density_dist_m": 6.5, "raw_event_freq": 0.78, "raw_local_spot": 0.80,
        "cafe_interval_m": 40, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.80,
        "highlight_tag": "#팔공산올레길 #방짜유기박물관 #북지장사소나무숲",
        "events_list": ["팔공산 올레 걷기대회"],
        "coords": [[128.6920, 35.9780], [128.6950, 35.9800], [128.6980, 35.9820]]
    },
    {
        "id": "daegu_nam_apsan_observatory", "province": "대구", "sido_code": "daegu", "sgg": "남구", "dong": "대명동",
        "street_name": "앞산 해넘이전망대 보행데크", "vibe_desc": "도심 빨래터공원에서 앞산 능선으로 이어지는 무장애 곡선 데크로드",
        "theme": "🌅 해넘이·무장애", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 데크",
        "raw_slope_pct": 2.8, "raw_density_dist_m": 5.2, "raw_event_freq": 0.89, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#앞산해넘이전망대 #무장애나눔길 #노을맛집",
        "events_list": ["앞산 해넘이 축제"],
        "coords": [[128.5750, 35.8340], [128.5775, 35.8355], [128.5800, 35.8370]]
    },
    {
        "id": "daegu_nam_ppallae", "province": "대구", "sido_code": "daegu", "sgg": "남구", "dong": "대명동",
        "street_name": "대명동 빨래터문화공원길", "vibe_desc": "옛 대구 아낙들의 삶터였던 빨래터 복원 공원과 분수광장 산책로",
        "theme": "🏛️ 복원·문화", "category": "heritage", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "문화공원 보행로",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 5.0, "raw_event_freq": 0.86, "raw_local_spot": 0.91,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#앞산빨래터공원 #빨래터축제 #남구힐링스팟",
        "events_list": ["대충수(대구충청수원) 빨래터 문화제"],
        "coords": [[128.5710, 35.8330], [128.5735, 35.8345], [128.5760, 35.8360]]
    },
    {
        "id": "daegu_nam_bongdeok", "province": "대구", "sido_code": "daegu", "sgg": "남구", "dong": "봉덕동",
        "street_name": "봉덕동 맛길 산책로", "vibe_desc": "오랜 전통의 봉덕시장 찹쌀수제비와 미군부대 담벼락 안두거리의 이색 정취",
        "theme": "🍲 시장·골목", "category": "local", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 0.85, "car_control_label": "시장골목 보행우선로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 4.8, "raw_event_freq": 0.87, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#봉덕맛길 #봉덕시장 #대구노포골목",
        "events_list": ["봉덕 골목 야시장"],
        "coords": [[128.5950, 35.8450], [128.5975, 35.8465], [128.6000, 35.8480]]
    },
    {
        "id": "daegu_seo_dalseong_village", "province": "대구", "sido_code": "daegu", "sgg": "서구", "dong": "비산동",
        "street_name": "비산동 달성토성마을 골목정원", "vibe_desc": "주민들이 버려진 화분을 모아 가꾼 50여 개 골목정원이 빛나는 도시재생길",
        "theme": "🌿 골목정원·마을", "category": "local", "is_landmark": True,
        "raw_width_m": 3.0, "raw_car_control": 1.0, "car_control_label": "완전 골목 보행전용길",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.2, "raw_event_freq": 0.89, "raw_local_spot": 0.88,
        "cafe_interval_m": 30, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#달성토성마을 #골목정원축제 #도시재생우수사례",
        "events_list": ["달성토성 골목정원 축제"],
        "coords": [[128.5720, 35.8750], [128.5740, 35.8765], [128.5760, 35.8780]]
    },
    {
        "id": "daegu_suseong_stadium", "province": "대구", "sido_code": "daegu", "sgg": "수성구", "dong": "대흥동",
        "street_name": "대구스타디움 둘레 공원길", "vibe_desc": "대구월드컵경기장 주변 드넓은 조각공원과 암벽등반장, 메타세쿼이아길",
        "theme": "⚽ 스포츠·숲", "category": "nature", "is_landmark": False,
        "raw_width_m": 6.5, "raw_car_control": 1.0, "car_control_label": "체육공원 보행전용길",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 5.5, "raw_event_freq": 0.88, "raw_local_spot": 0.85,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#대구스타디움 #월드컵공원 #체육휴식숲",
        "events_list": ["대구 국제마라톤 축제"],
        "coords": [[128.6850, 35.8280], [128.6885, 35.8300], [128.6920, 35.8320]]
    },
    {
        "id": "daegu_suseong_alphacity", "province": "대구", "sido_code": "daegu", "sgg": "수성구", "dong": "삼덕동",
        "street_name": "수성알파시티 수변생태공원", "vibe_desc": "대구의 실리콘밸리 첨단 ICT 밸리 사이 흐르는 미래형 친수 보행공원",
        "theme": "🏙️ 스마트·수변", "category": "culture", "is_landmark": False,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "수변공원 보행길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.2, "raw_event_freq": 0.84, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#수성알파시티 #스마트생태공원 #첨단밸리산책",
        "events_list": ["수성 미래기술 페어 연계길"],
        "coords": [[128.6780, 35.8420], [128.6810, 35.8435], [128.6840, 35.8450]]
    },
    {
        "id": "daegu_buk_samsung_campus", "province": "대구", "sido_code": "daegu", "sgg": "북구", "dong": "침산동",
        "street_name": "대구삼성창조캠퍼스 붉은벽돌숲", "vibe_desc": "옛 제일모직 공장의 붉은 벽돌과 호암 이병철 생가터를 살린 도심 쉼터",
        "theme": "🧱 벽돌·창조", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "캠퍼스 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.92, "raw_local_spot": 0.95,
        "cafe_interval_m": 15, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#삼성창조캠퍼스 #제일모직옛터 #붉은벽돌산책",
        "events_list": ["캠퍼스 버스킹 페스타", "주말 아트 프리마켓"],
        "coords": [[128.5910, 35.8820], [128.5935, 35.8835], [128.5960, 35.8850]]
    },
    {
        "id": "daegu_dalseo_arboretum", "province": "대구", "sido_code": "daegu", "sgg": "달서구", "dong": "대곡동",
        "street_name": "대구수목원 흙길산책로", "vibe_desc": "쓰레기 매립장을 친환경 생태수목원으로 재생한 아시아 최초의 기적의 숲",
        "theme": "🌲 수목원·재생", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 수목원 보행로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.8, "raw_event_freq": 0.90, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#대구수목원 #생태재생의숲 #가을국화축제",
        "events_list": ["대구수목원 국화전시회"],
        "coords": [[128.5200, 35.8010], [128.5230, 35.8025], [128.5260, 35.8040]]
    },
    {
        "id": "daegu_dalseo_wolkwang", "province": "대구", "sido_code": "daegu", "sgg": "달서구", "dong": "도원동",
        "street_name": "월광수변공원 도원지 데크길", "vibe_desc": "청룡산 자락 도원저수지 위를 걷는 수상 데크로드와 야간 음악분수",
        "theme": "🌊 호수·음악분수", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "수상 보행전용데크",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.1, "raw_event_freq": 0.91, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#월광수변공원 #도원지수상데크 #달빛음악분수",
        "events_list": ["월광 달빛 걷기축제"],
        "coords": [[128.5350, 35.8040], [128.5375, 35.8060], [128.5400, 35.8080]]
    },
    {
        "id": "daegu_dalseong_songhae", "province": "대구", "sido_code": "daegu", "sgg": "달성군", "dong": "옥포읍",
        "street_name": "옥연지 송해공원 백세교 둘레길", "vibe_desc": "국민 MC 송해의 이름을 딴 옥연지 둘레길과 거대한 풍차가 있는 힐링 명소",
        "theme": "🌊 풍차·백세교", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "수변공원 보행데크",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.3, "raw_event_freq": 0.92, "raw_local_spot": 0.86,
        "cafe_interval_m": 28, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.84,
        "highlight_tag": "#송해공원 #옥연지백세교 #풍차둘레길",
        "events_list": ["송해 가요제 & 둘레길 걷기"],
        "coords": [[128.4850, 35.7680], [128.4880, 35.7700], [128.4910, 35.7720]]
    },
    {
        "id": "daegu_jung_daebong_fountain", "province": "대구", "sido_code": "daegu", "sgg": "중구", "dong": "대봉동",
        "street_name": "대봉교 신천 음악분수길", "vibe_desc": "대봉교 아치 아래 신천 분수쇼와 강바람을 맞으며 걷는 도심 수변산책로",
        "theme": "🌉 다리·음악분수", "category": "nature", "is_landmark": False,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "신천 수변보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.90, "raw_local_spot": 0.92,
        "cafe_interval_m": 20, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#대봉교 #신천음악분수 #김광석길연결",
        "events_list": ["대봉 음악분수 버스킹"],
        "coords": [[128.6040, 35.8560], [128.6060, 35.8585], [128.6080, 35.8610]]
    },

    # ==========================================================================
    # 3. 부산광역시 (추가 20개소 -> 총 40개소)
    # ==========================================================================
    {
        "id": "busan_haeundae_mipo", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "중동",
        "street_name": "해운대 미포 철길 데크로드", "vibe_desc": "동해남부선 옛 폐선 부지를 따라 해운대 바다를 끼고 걷는 해안 데크",
        "theme": "🌊 철길·바다", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 해안 보행데크",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.95, "raw_local_spot": 0.94,
        "cafe_interval_m": 16, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#미포철길 #해운대해변열차 #블루라인파크",
        "events_list": ["미포 선셋 버스킹"],
        "coords": [[129.1720, 35.1580], [129.1755, 35.1595], [129.1790, 35.1610]]
    },
    {
        "id": "busan_haeundae_songjeong", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "송정동",
        "street_name": "송정 해변 솔바람길", "vibe_desc": "서퍼들의 성지인 송정 백사장과 죽도공원 송일정 소나무 언덕길",
        "theme": "🏄 서핑·솔숲", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.5, "raw_car_control": 0.95, "car_control_label": "해변 보행로 & 죽도공원데크",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.1, "raw_event_freq": 0.92, "raw_local_spot": 0.93,
        "cafe_interval_m": 18, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#송정해수욕장 #죽도공원 #송일정일출",
        "events_list": ["송정 서핑 페스티벌"],
        "coords": [[129.1980, 35.1780], [129.2010, 35.1800], [129.2040, 35.1820]]
    },
    {
        "id": "busan_haeundae_moontan", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "중동",
        "street_name": "달맞이길 문탠로드", "vibe_desc": "해운대 달맞이언덕 숲길 사이 달빛을 받으며 바다를 조망하는 낭만 산책로",
        "theme": "🌕 달빛·숲길", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "숲속 보행전용 흙길",
        "raw_slope_pct": 2.2, "raw_density_dist_m": 5.6, "raw_event_freq": 0.88, "raw_local_spot": 0.92,
        "cafe_interval_m": 25, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#문탠로드 #달맞이길 #해운대야경산책",
        "events_list": ["달맞이 언덕 달빛 걷기"],
        "coords": [[129.1760, 35.1600], [129.1795, 35.1620], [129.1830, 35.1640]]
    },
    {
        "id": "busan_haeundae_movie_street", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "우동",
        "street_name": "마린시티 영화의 거리 방파제길", "vibe_desc": "광안대교의 웅장한 교각과 마천루, 한국 영화 명장면 타일이 있는 해안길",
        "theme": "🎬 영화·마린시티", "category": "culture", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "해안 보행전용 방파제길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.95, "raw_local_spot": 0.95,
        "cafe_interval_m": 15, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#마린시티 #영화의거리 #광안대교정면뷰",
        "events_list": ["부산국제영화제 야외 상영 투어"],
        "coords": [[129.1410, 35.1540], [129.1440, 35.1555], [129.1470, 35.1570]]
    },
    {
        "id": "busan_suyeong_millak_deck", "province": "부산", "sido_code": "busan", "sgg": "수영구", "dong": "민락동",
        "street_name": "민락항 수변 방파제길", "vibe_desc": "작은 어촌 항구의 정취와 빨간 등대, 광안대교 측면 불빛이 흐르는 길",
        "theme": "⚓ 항구·등대", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "친수 보행데크",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.2, "raw_event_freq": 0.88, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#민락항 #수변방파제 #등대노을산책",
        "events_list": ["민락 어촌 문화장터"],
        "coords": [[129.1320, 35.1530], [129.1345, 35.1545], [129.1370, 35.1560]]
    },
    {
        "id": "busan_haeundae_apec_naru", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "우동",
        "street_name": "센텀 APEC나루공원 수변길", "vibe_desc": "수영강변 잔디밭과 영화의전당, 센텀시티 스카이라인을 조망하는 공원길",
        "theme": "🏙️ 수변·조각공원", "category": "culture", "is_landmark": True,
        "raw_width_m": 6.2, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.94, "raw_local_spot": 0.92,
        "cafe_interval_m": 20, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#APEC나루공원 #수영강변산책 #센텀시티뷰",
        "events_list": ["수영강 카약 축제", "센텀 야외 조각 페스티벌"],
        "coords": [[129.1250, 35.1680], [129.1275, 35.1705], [129.1300, 35.1730]]
    },
    {
        "id": "busan_dongnae_eupseong", "province": "부산", "sido_code": "busan", "sgg": "동래구", "dong": "복천동",
        "street_name": "동래읍성 역사둘레길", "vibe_desc": "복천동 고분군과 동래읍성 북문 성곽길을 걸으며 역사를 되새기는 산책",
        "theme": "🏛️ 읍성·성곽", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "역사유적 보행길",
        "raw_slope_pct": 2.5, "raw_density_dist_m": 5.8, "raw_event_freq": 0.86, "raw_local_spot": 0.84,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#동래읍성 #복천동고분군 #인생문성곽길",
        "events_list": ["동래읍성 역사축제"],
        "coords": [[129.0880, 35.2080], [129.0910, 35.2100], [129.0940, 35.2120]]
    },
    {
        "id": "busan_dongnae_geumgang", "province": "부산", "sido_code": "busan", "sgg": "동래구", "dong": "온천동",
        "street_name": "금강공원 편백숲길", "vibe_desc": "금정산 기슭 울창한 편백나무 숲과 케이블카, 온천장 족욕탕이 이어지는 쉼터",
        "theme": "🌲 편백숲·케이블카", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "자연공원 보행로",
        "raw_slope_pct": 1.8, "raw_density_dist_m": 5.9, "raw_event_freq": 0.82, "raw_local_spot": 0.86,
        "cafe_interval_m": 30, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#금강공원 #금정산케이블카 #동래온천숲",
        "events_list": ["금강공원 숲 해설 프로그램"],
        "coords": [[129.0740, 35.2180], [129.0765, 35.2200], [129.0790, 35.2220]]
    },
    {
        "id": "busan_geumjeong_beomeosa", "province": "부산", "sido_code": "busan", "sgg": "금정구", "dong": "청룡동",
        "street_name": "금정산 범어사 등나무군락 숲길", "vibe_desc": "천년고찰 범어사 일주문 앞 계곡과 천연기념물 등나무 숲이 주는 청정 힐링",
        "theme": "🏛️ 사찰·원시림", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "사찰 보행전용 흙길",
        "raw_slope_pct": 2.2, "raw_density_dist_m": 6.8, "raw_event_freq": 0.84, "raw_local_spot": 0.78,
        "cafe_interval_m": 45, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#범어사 #등나무군락 #금정산피톤치드",
        "events_list": ["범어사 템플문화제"],
        "coords": [[129.0600, 35.2820], [129.0630, 35.2840], [129.0660, 35.2860]]
    },
    {
        "id": "busan_donggu_ibagu", "province": "부산", "sido_code": "busan", "sgg": "동구", "dong": "초량동",
        "street_name": "초량 이바구길 168계단", "vibe_desc": "피란 수도 부산의 애환이 서린 168계단 모노레일과 산복도로의 탁 트인 항구뷰",
        "theme": "🚠 모노레일·부산항", "category": "culture", "is_landmark": True,
        "raw_width_m": 2.8, "raw_car_control": 1.0, "car_control_label": "계단 보행전용길",
        "raw_slope_pct": 6.2, "raw_density_dist_m": 5.1, "raw_event_freq": 0.92, "raw_local_spot": 0.91,
        "cafe_interval_m": 18, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#초량이바구길 #168계단 #부산항전망대",
        "events_list": ["이바구 골목 야행"],
        "coords": [[129.0360, 35.1160], [129.0380, 35.1175], [129.0400, 35.1190]]
    },
    {
        "id": "busan_jung_bosu_books", "province": "부산", "sido_code": "busan", "sgg": "중구", "dong": "보수동",
        "street_name": "보수동 책방골목", "vibe_desc": "한국전쟁 피란민들이 책을 팔며 시작된 국내 최대의 유서 깊은 헌책방 거리",
        "theme": "📚 헌책방·아날로그", "category": "heritage", "is_landmark": True,
        "raw_width_m": 2.6, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 골목",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 4.9, "raw_event_freq": 0.88, "raw_local_spot": 0.94,
        "cafe_interval_m": 14, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#보수동책방골목 #헌책거리 #부산원도심문화",
        "events_list": ["보수동 책방골목 축제"],
        "coords": [[129.0250, 35.1030], [129.0265, 35.1045], [129.0280, 35.1060]]
    },
    {
        "id": "busan_jung_bupyeong_market", "province": "부산", "sido_code": "busan", "sgg": "중구", "dong": "부평동",
        "street_name": "부평 깡통야시장 문화길", "vibe_desc": "전국 최초의 상설 야시장, 세계 각국 길거리 음식과 활기가 넘치는 거리",
        "theme": "🍢 야시장·미식", "category": "local", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "야간 완전 보행거리",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.5, "raw_event_freq": 0.96, "raw_local_spot": 0.95,
        "cafe_interval_m": 10, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.98,
        "highlight_tag": "#부평깡통시장 #부산야시장 #원도심식도락",
        "events_list": ["부평 야시장 푸드 페스티벌"],
        "coords": [[129.0230, 35.1010], [129.0255, 35.1015], [129.0280, 35.1020]]
    },
    {
        "id": "busan_yeongdo_jeolyeong", "province": "부산", "sido_code": "busan", "sgg": "영도구", "dong": "영선동",
        "street_name": "영도 절영해안산책로", "vibe_desc": "파도 소리를 바로 옆에서 들으며 자갈마당과 무지개 계단을 걷는 해안로",
        "theme": "🌊 자갈마당·파도", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "해안 보행전용길",
        "raw_slope_pct": 0.6, "raw_density_dist_m": 5.4, "raw_event_freq": 0.86, "raw_local_spot": 0.85,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#절영해안산책로 #영도바다 #해안터널",
        "events_list": ["절영 해안 걷기 한마당"],
        "coords": [[129.0400, 35.0740], [129.0430, 35.0715], [129.0460, 35.0690]]
    },
    {
        "id": "busan_yeongdo_taejongdae", "province": "부산", "sido_code": "busan", "sgg": "영도구", "dong": "동삼동",
        "street_name": "태종대 유원지 해안순환로", "vibe_desc": "울창한 송림과 깎아지른 기암절벽, 영도등대와 오륙도를 품은 국가명승지",
        "theme": "🌲 기암절벽·등대", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "유원지 보행순환로",
        "raw_slope_pct": 2.4, "raw_density_dist_m": 5.8, "raw_event_freq": 0.90, "raw_local_spot": 0.80,
        "cafe_interval_m": 40, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.86,
        "highlight_tag": "#태종대 #영도등대 #신선바위절벽",
        "events_list": ["태종대 수국축제"],
        "coords": [[129.0820, 35.0530], [129.0855, 35.0515], [129.0890, 35.0500]]
    },
    {
        "id": "busan_seo_amnam_bolle", "province": "부산", "sido_code": "busan", "sgg": "서구", "dong": "암남동",
        "street_name": "암남공원 해안볼레길", "vibe_desc": "송도 해상케이블카 아래 원시 숲길과 두도 전망대로 이어지는 청정 해안로",
        "theme": "🌲 숲길·케이블카", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "해안공원 보행데크",
        "raw_slope_pct": 1.8, "raw_density_dist_m": 6.2, "raw_event_freq": 0.83, "raw_local_spot": 0.82,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.84,
        "highlight_tag": "#암남공원 #해안볼레길 #송도케이블카전망",
        "events_list": ["암남공원 숲길 걷기"],
        "coords": [[129.0180, 35.0640], [129.0205, 35.0620], [129.0230, 35.0600]]
    },
    {
        "id": "busan_saha_molundae", "province": "부산", "sido_code": "busan", "sgg": "사하구", "dong": "다대동",
        "street_name": "몰운대 다대포 솔섬산책로", "vibe_desc": "안개와 구름이 끼면 섬이 보이지 않는다는 낙조 명소의 곰솔 숲길",
        "theme": "🌅 일몰·곰솔숲", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "자연유원지 보행길",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 6.0, "raw_event_freq": 0.85, "raw_local_spot": 0.80,
        "cafe_interval_m": 40, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#몰운대 #다대포일몰 #화손대해안바위",
        "events_list": ["몰운대 노을 걷기대회"],
        "coords": [[128.9620, 35.0420], [128.9645, 35.0400], [128.9670, 35.0380]]
    },
    {
        "id": "busan_haeundae_daecheon", "province": "부산", "sido_code": "busan", "sgg": "해운대구", "dong": "좌동",
        "street_name": "장산 대천공원 옥녀봉 숲길", "vibe_desc": "신도시 배후 장산 호수공원과 시원한 폭포수가 흐르는 주민 힐링로",
        "theme": "💧 폭포·호수", "category": "nature", "is_landmark": False,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 1.0, "raw_density_dist_m": 5.2, "raw_event_freq": 0.86, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.94,
        "highlight_tag": "#대천공원 #장산폭포 #해운대주민힐링숲",
        "events_list": ["장산 숲속 작은 음악회"],
        "coords": [[129.1720, 35.1740], [129.1745, 35.1765], [129.1770, 35.1790]]
    },
    {
        "id": "busan_gangseo_daejeo", "province": "부산", "sido_code": "busan", "sgg": "강서구", "dong": "대저1동",
        "street_name": "대저생태공원 유채꽃단지길", "vibe_desc": "낙동강 하구 드넓은 평야에 끝없이 펼쳐지는 전국 최대 유채꽃 둑길",
        "theme": "🌸 유채꽃·낙동강", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.8, "raw_car_control": 1.0, "car_control_label": "생태공원 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.5, "raw_event_freq": 0.95, "raw_local_spot": 0.79,
        "cafe_interval_m": 45, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#대저생태공원 #부산유채꽃축제 #낙동강둑길",
        "events_list": ["부산 낙동강 유채꽃 축제"],
        "coords": [[128.9720, 35.2100], [128.9750, 35.2130], [128.9780, 35.2160]]
    },
    {
        "id": "busan_gangseo_maekdo", "province": "부산", "sido_code": "busan", "sgg": "강서구", "dong": "대저2동",
        "street_name": "맥도생태공원 갈대숲길", "vibe_desc": "철새도래지와 황금빛 갈대밭 사이 목재 데크를 거니는 평화로운 습지길",
        "theme": "🌾 갈대·철새", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "습지 보행전용데크",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.2, "raw_event_freq": 0.80, "raw_local_spot": 0.75,
        "cafe_interval_m": 50, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#맥도생태공원 #철새도래지 #낙동강갈대숲",
        "events_list": ["맥도 가을 갈대 걷기"],
        "coords": [[128.9550, 35.1620], [128.9580, 35.1650], [128.9610, 35.1680]]
    },
    {
        "id": "busan_gijang_jukseong", "province": "부산", "sido_code": "busan", "sgg": "기장군", "dong": "기장읍",
        "street_name": "기장 죽성드림 해안길", "vibe_desc": "푸른 동해 파도 위에 지어진 중세풍 성당 세트장과 갯바위 산책로",
        "theme": "⛪ 성당·바위바다", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 0.90, "car_control_label": "해안마을 보행우선로",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.8, "raw_event_freq": 0.88, "raw_local_spot": 0.86,
        "cafe_interval_m": 30, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.78,
        "highlight_tag": "#죽성드림성당 #기장해안절경 #포토스팟산책",
        "events_list": ["죽성 바다 미술전"],
        "coords": [[129.2440, 35.2410], [129.2465, 35.2425], [129.2490, 35.2440]]
    },

    # ==========================================================================
    # 4. 경기도 (추가 20개소 -> 총 40개소)
    # ==========================================================================
    {
        "id": "gyeonggi_suwon_gwanggyosan", "province": "경기", "sido_code": "gyeonggi", "sgg": "수원시 장안구", "dong": "하광교동",
        "street_name": "수원 광교저수지 수변숲길", "vibe_desc": "광교산 자락 맑은 저수지와 벚꽃 가로수 목재 데크로드가 이어지는 코스",
        "theme": "🌊 저수지·벚꽃", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "수변 보행전용데크",
        "raw_slope_pct": 0.4, "raw_density_dist_m": 5.2, "raw_event_freq": 0.89, "raw_local_spot": 0.86,
        "cafe_interval_m": 30, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#광교저수지 #광교산둘레길 #수변벚꽃데크",
        "events_list": ["광교산 벚꽃 걷기축제"],
        "coords": [[127.0250, 37.3050], [127.0280, 37.3075], [127.0310, 37.3100]]
    },
    {
        "id": "gyeonggi_suwon_manseok", "province": "경기", "sido_code": "gyeonggi", "sgg": "수원시 장안구", "dong": "송죽동",
        "street_name": "수원 만석공원 만석거 둘레길", "vibe_desc": "조선 정조대왕이 축조한 만석거 저수지와 연꽃, 분수광장이 있는 역사공원",
        "theme": "🏛️ 정조·호수", "category": "heritage", "is_landmark": False,
        "raw_width_m": 5.5, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.89, "raw_local_spot": 0.90,
        "cafe_interval_m": 20, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#만석공원 #만석거 #정조역사산책",
        "events_list": ["만석골 가을 축제"],
        "coords": [[127.0010, 37.3010], [127.0040, 37.3025], [127.0070, 37.3040]]
    },
    {
        "id": "gyeonggi_seongnam_tancheon", "province": "경기", "sido_code": "gyeonggi", "sgg": "성남시 분당구", "dong": "정자동",
        "street_name": "정자동 탄천 수변보행로", "vibe_desc": "정자동 카페골목과 나란히 흐르는 탄천의 버드나무 징검다리 산책로",
        "theme": "🌿 하천·도심", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "하천 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.91, "raw_local_spot": 0.95,
        "cafe_interval_m": 16, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#분당탄천 #정자카페거리 #징검다리산책",
        "events_list": ["탄천 환경문화 페스티벌"],
        "coords": [[127.1080, 37.3620], [127.1105, 37.3650], [127.1130, 37.3680]]
    },
    {
        "id": "gyeonggi_seongnam_jungang", "province": "경기", "sido_code": "gyeonggi", "sgg": "성남시 분당구", "dong": "수내동",
        "street_name": "분당 중앙공원 잔디광장길", "vibe_desc": "경주 안압지를 본뜬 분당호와 수내동 전통 한옥 가옥이 있는 도심 속 오아시스",
        "theme": "🌳 한옥·호수", "category": "heritage", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.0, "raw_event_freq": 0.93, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#분당중앙공원 #분당호 #수내동한옥",
        "events_list": ["파크콘서트", "중앙공원 가을 숲 산책"],
        "coords": [[127.1210, 37.3750], [127.1240, 37.3770], [127.1270, 37.3790]]
    },
    {
        "id": "gyeonggi_anyang_art_park", "province": "경기", "sido_code": "gyeonggi", "sgg": "안양시 만안구", "dong": "석수동",
        "street_name": "안양예술공원 조각예술로", "vibe_desc": "삼성산 계곡을 따라 세계적 건축가들의 공공예술작품 50여 점이 숨은 예술숲",
        "theme": "🎨 야외조각·계곡", "category": "culture", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.90, "car_control_label": "보행친화 예술거리",
        "raw_slope_pct": 1.5, "raw_density_dist_m": 5.3, "raw_event_freq": 0.92, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#안양예술공원 #APAP공공예술 #삼성산계곡숲",
        "events_list": ["안양공공예술프로젝트(APAP) 투어"],
        "coords": [[126.9250, 37.4200], [126.9285, 37.4215], [126.9320, 37.4230]]
    },
    {
        "id": "gyeonggi_bucheon_wonmisan", "province": "경기", "sido_code": "gyeonggi", "sgg": "부천시 원미구", "dong": "춘의동",
        "street_name": "부천 원미산 진달래동산길", "vibe_desc": "봄이면 분홍빛 진달래 4만 그루가 만개하는 수도권 최고의 봄꽃 능선길",
        "theme": "🌸 진달래·숲길", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "숲길 보행전용로",
        "raw_slope_pct": 3.0, "raw_density_dist_m": 5.4, "raw_event_freq": 0.94, "raw_local_spot": 0.85,
        "cafe_interval_m": 35, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.95,
        "highlight_tag": "#원미산진달래축제 #부천봄꽃명소 #분홍빛능선",
        "events_list": ["부천 원미산 진달래축제"],
        "coords": [[126.7950, 37.5020], [126.7980, 37.5040], [126.8010, 37.5060]]
    },
    {
        "id": "gyeonggi_goyang_haengju", "province": "경기", "sido_code": "gyeonggi", "sgg": "고양시 덕양구", "dong": "행주내동",
        "street_name": "고양 행주산성 역사누리길", "vibe_desc": "한강 하류와 방화대교의 붉은 아치를 조망하는 임진왜란 대첩의 역사숲길",
        "theme": "🏛️ 산성·한강전망", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "역사공원 보행전용길",
        "raw_slope_pct": 2.6, "raw_density_dist_m": 5.8, "raw_event_freq": 0.88, "raw_local_spot": 0.84,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.86,
        "highlight_tag": "#행주산성 #행주대첩비 #방화대교노을뷰",
        "events_list": ["행주가 예술이야 야경축제"],
        "coords": [[126.8180, 37.5950], [126.8210, 37.5975], [126.8240, 37.6000]]
    },
    {
        "id": "gyeonggi_goyang_jeongbalsan", "province": "경기", "sido_code": "gyeonggi", "sgg": "고양시 일산동구", "dong": "마두동",
        "street_name": "일산 정발산 공원둘레길", "vibe_desc": "일산 도심 중심부에 우뚝 솟은 정발산의 울창한 솔잎 흙길과 평심루",
        "theme": "🌲 도심숲·흙길", "category": "nature", "is_landmark": False,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 1.8, "raw_density_dist_m": 5.3, "raw_event_freq": 0.85, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.96,
        "highlight_tag": "#정발산공원 #평심루전망 #일산피톤치드",
        "events_list": ["정발산 숲속 힐링 걷기"],
        "coords": [[126.7720, 37.6620], [126.7750, 37.6645], [126.7780, 37.6670]]
    },
    {
        "id": "gyeonggi_yongin_folk_village", "province": "경기", "sido_code": "gyeonggi", "sgg": "용인시 기흥구", "dong": "보라동",
        "street_name": "용인 한국민속촌 옛마을길", "vibe_desc": "초가지붕과 기와집 사이 지전과 나룻배가 떠 있는 조선시대 타임슬립 보행로",
        "theme": "🏛️ 조선·민속촌", "category": "heritage", "is_landmark": True,
        "raw_width_m": 5.0, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 흙길",
        "raw_slope_pct": 0.3, "raw_density_dist_m": 5.1, "raw_event_freq": 0.95, "raw_local_spot": 0.89,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#한국민속촌 #조선살롱 #전통마을체험",
        "events_list": ["웰컴투조선 페스티벌", "민속촌 달빛 야행"],
        "coords": [[127.1180, 37.2560], [127.1210, 37.2580], [127.1240, 37.2600]]
    },
    {
        "id": "gyeonggi_yongin_ever_forest", "province": "경기", "sido_code": "gyeonggi", "sgg": "용인시 처인구", "dong": "포곡읍",
        "street_name": "용인 에버랜드 포레스트캠프길", "vibe_desc": "에버랜드 뒤편 비밀의 은행나무 숲과 잔디밭이 선사하는 프라이빗 힐링로",
        "theme": "🌲 비밀의숲·피크닉", "category": "nature", "is_landmark": False,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "자연휴양림 보행전용길",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 6.2, "raw_event_freq": 0.88, "raw_local_spot": 0.82,
        "cafe_interval_m": 40, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.82,
        "highlight_tag": "#포레스트캠프 #은행나무숲길 #용인자연휴양",
        "events_list": ["포레스트 힐링 요가 클래스"],
        "coords": [[127.2000, 37.2950], [127.2035, 37.2975], [127.2070, 37.3000]]
    },
    {
        "id": "gyeonggi_paju_majang_lake", "province": "경기", "sido_code": "gyeonggi", "sgg": "파주시", "dong": "광탄면",
        "street_name": "파주 마장호수 출렁다리 수변길", "vibe_desc": "아찔한 220m 흔들다리와 호수 둘레 3.3km를 감싸는 목재 수변 데크로드",
        "theme": "🌉 출렁다리·호수", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "완전 수변 보행데크",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.1, "raw_event_freq": 0.94, "raw_local_spot": 0.89,
        "cafe_interval_m": 25, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#마장호수 #마장호수출렁다리 #호수데크로드",
        "events_list": ["마장호수 달빛 걷기"],
        "coords": [[126.9150, 37.8180], [126.9180, 37.8195], [126.9210, 37.8210]]
    },
    {
        "id": "gyeonggi_paju_gamaksan", "province": "경기", "sido_code": "gyeonggi", "sgg": "파주시", "dong": "적성면",
        "street_name": "파주 감악산 출렁다리길", "vibe_desc": "설마리 골짜기를 가로지르는 산악 현수교와 운계폭포의 웅장한 물줄기",
        "theme": "🌉 산악현수교·폭포", "category": "nature", "is_landmark": False,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "산악 보행전용로",
        "raw_slope_pct": 4.2, "raw_density_dist_m": 6.5, "raw_event_freq": 0.84, "raw_local_spot": 0.76,
        "cafe_interval_m": 45, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#감악산출렁다리 #운계폭포 #파주자연경관",
        "events_list": ["감악산 단풍축제"],
        "coords": [[126.9750, 37.9550], [126.9780, 37.9570], [126.9810, 37.9590]]
    },
    {
        "id": "gyeonggi_gimpo_laveniche", "province": "경기", "sido_code": "gyeonggi", "sgg": "김포시", "dong": "장기동",
        "street_name": "김포 라베니체 금빛수로 수변길", "vibe_desc": "문보트가 떠다니는 인공 수로 양옆으로 이국적 상가와 야경이 빛나는 길",
        "theme": "🌃 수로·야경", "category": "culture", "is_landmark": True,
        "raw_width_m": 5.8, "raw_car_control": 1.0, "car_control_label": "완전 수변 보행광장",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.95, "raw_local_spot": 0.95,
        "cafe_interval_m": 14, "raw_transit_walk_min": 2.5, "raw_transit_diversity": 0.94,
        "highlight_tag": "#라베니체 #금빛수로 #문보트야경",
        "events_list": ["김포 도심축제 & 수상불꽃쇼"],
        "coords": [[126.6720, 37.6450], [126.6750, 37.6465], [126.6780, 37.6480]]
    },
    {
        "id": "gyeonggi_siheung_baegot", "province": "경기", "sido_code": "gyeonggi", "sgg": "시흥시", "dong": "정왕동",
        "street_name": "시흥 배곧생명공원 배곧마루길", "vibe_desc": "서해 바다 갯벌과 송도국제도시의 스카이라인을 마주하는 드넓은 언덕길",
        "theme": "🌅 서해바다·일몰", "category": "nature", "is_landmark": True,
        "raw_width_m": 6.0, "raw_car_control": 1.0, "car_control_label": "완전 공원 보행로",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.1, "raw_event_freq": 0.91, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.92,
        "highlight_tag": "#배곧생명공원 #배곧마루 #서해노을명소",
        "events_list": ["배곧 노을 음악회"],
        "coords": [[126.7280, 37.3680], [126.7310, 37.3700], [126.7340, 37.3720]]
    },
    {
        "id": "gyeonggi_ansan_reed_marsh", "province": "경기", "sido_code": "gyeonggi", "sgg": "안산시 상록구", "dong": "사동",
        "street_name": "안산 갈대습지공원 탐방로", "vibe_desc": "시화호 수질 개선을 위해 조성된 국내 최초 대규모 인공습지와 갈대밭",
        "theme": "🌾 습지·철새", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.6, "raw_car_control": 1.0, "car_control_label": "완전 생태탐방로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 6.2, "raw_event_freq": 0.84, "raw_local_spot": 0.78,
        "cafe_interval_m": 45, "raw_transit_walk_min": 5.5, "raw_transit_diversity": 0.82,
        "highlight_tag": "#안산갈대습지 #시화호자연생태 #갈대숲탐방",
        "events_list": ["안산 생태관광 페스티벌"],
        "coords": [[126.8350, 37.2750], [126.8385, 37.2770], [126.8420, 37.2790]]
    },
    {
        "id": "gyeonggi_hwaseong_jebudo", "province": "경기", "sido_code": "gyeonggi", "sgg": "화성시", "dong": "서신면",
        "street_name": "화성 제부도 바닷길 해안데크", "vibe_desc": "하루 두 번 바닷길이 열리는 모세의 기적과 매바위 절벽 해안 데크",
        "theme": "🏖️ 바닷길·매바위", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "해안 보행전용데크",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.4, "raw_event_freq": 0.89, "raw_local_spot": 0.86,
        "cafe_interval_m": 25, "raw_transit_walk_min": 6.0, "raw_transit_diversity": 0.78,
        "highlight_tag": "#제부도 #모세의기적 #제부도워터워크",
        "events_list": ["제부도 바다 축제"],
        "coords": [[126.6180, 37.1620], [126.6210, 37.1645], [126.6240, 37.1670]]
    },
    {
        "id": "gyeonggi_uiwang_baegun_lake", "province": "경기", "sido_code": "gyeonggi", "sgg": "의왕시", "dong": "학의동",
        "street_name": "의왕 백운호수 생태순환데크", "vibe_desc": "바라산과 청계산이 감싸 안은 호수 둘레 3km를 온전히 걷는 수변 명소",
        "theme": "🌊 호수·순환데크", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "수상 보행전용길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.0, "raw_event_freq": 0.90, "raw_local_spot": 0.92,
        "cafe_interval_m": 22, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#백운호수 #생태순환길 #의왕수변맛집",
        "events_list": ["백운호수 물빛 음악회"],
        "coords": [[127.0080, 37.3820], [127.0115, 37.3840], [127.0150, 37.3860]]
    },
    {
        "id": "gyeonggi_namyangju_water_garden", "province": "경기", "sido_code": "gyeonggi", "sgg": "남양주시", "dong": "조안면",
        "street_name": "남양주 물의정원 북한강변길", "vibe_desc": "북한강변 뱃나들이교와 물마음길, 계절마다 피어나는 노랑코스모스의 천국",
        "theme": "🌸 북한강·꽃정원", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "완전 강변 보행로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 5.5, "raw_event_freq": 0.92, "raw_local_spot": 0.85,
        "cafe_interval_m": 30, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.88,
        "highlight_tag": "#물의정원 #북한강물마음길 #양귀비꽃단지",
        "events_list": ["물의정원 봄꽃 페스티벌"],
        "coords": [[127.3100, 37.5580], [127.3135, 37.5600], [127.3170, 37.5620]]
    },
    {
        "id": "gyeonggi_pocheon_bidulginang", "province": "경기", "sido_code": "gyeonggi", "sgg": "포천시", "dong": "영북면",
        "street_name": "포천 비둘기낭 한탄강 주상절리길", "vibe_desc": "에메랄드빛 폭포와 현무암 협곡, 한탄강 유네스코 세계지질공원의 웅장함",
        "theme": "🏞️ 주상절리·폭포", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "지질공원 보행데크",
        "raw_slope_pct": 1.6, "raw_density_dist_m": 6.8, "raw_event_freq": 0.82, "raw_local_spot": 0.76,
        "cafe_interval_m": 45, "raw_transit_walk_min": 6.5, "raw_transit_diversity": 0.76,
        "highlight_tag": "#비둘기낭폭포 #한탄강주상절리 #유네스코지질공원",
        "events_list": ["한탄강 지질트레킹 대행진"],
        "coords": [[127.2050, 38.0820], [127.2080, 38.0845], [127.2110, 38.0870]]
    },
    {
        "id": "gyeonggi_yangpyeong_yongmunsan", "province": "경기", "sido_code": "gyeonggi", "sgg": "양평군", "dong": "용문면",
        "street_name": "양평 용문산 천년은행나무길", "vibe_desc": "1100년 된 동양 최대 은행나무와 시원한 계곡을 따라 걷는 힐링 흙길",
        "theme": "🍂 은행나무·계곡", "category": "heritage", "is_landmark": True,
        "raw_width_m": 4.8, "raw_car_control": 1.0, "car_control_label": "사찰림 보행전용길",
        "raw_slope_pct": 1.5, "raw_density_dist_m": 6.2, "raw_event_freq": 0.88, "raw_local_spot": 0.80,
        "cafe_interval_m": 35, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#용문산은행나무 #천년고찰용문사 #양평계곡숲",
        "events_list": ["양평 용문산 산나물축제"],
        "coords": [[127.5750, 37.5320], [127.5780, 37.5345], [127.5810, 37.5370]]
    },

    # ==========================================================================
    # 5. 제주특별자치도 (추가 10개소 -> 총 20개소)
    # ==========================================================================
    {
        "id": "jeju_seogwipo_olle7", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "호근동",
        "street_name": "서귀포 올레 7코스 돔베낭길", "vibe_desc": "서귀포 푸른 바다와 기암괴석, 해송 숲을 따라 걷는 제주올레 최고의 황금 코스",
        "theme": "🌊 올레길·기암괴석", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.8, "raw_car_control": 1.0, "car_control_label": "완전 해안 보행로",
        "raw_slope_pct": 1.2, "raw_density_dist_m": 5.8, "raw_event_freq": 0.90, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 4.5, "raw_transit_diversity": 0.85,
        "highlight_tag": "#제주올레7코스 #돔베낭골 #서귀포해안절경",
        "events_list": ["제주올레 걷기축제"],
        "coords": [[126.5400, 33.2380], [126.5425, 33.2395], [126.5450, 33.2410]]
    },
    {
        "id": "jeju_seogwipo_oedolgae", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "서홍동",
        "street_name": "서귀포 외돌개 솔바람길", "vibe_desc": "바다 한가운데 홀로 솟은 20m 돌기둥 외돌개와 해송 숲을 감싸는 파도 소리",
        "theme": "🌊 외돌개·해송", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "완전 보행전용 데크",
        "raw_slope_pct": 0.8, "raw_density_dist_m": 5.4, "raw_event_freq": 0.89, "raw_local_spot": 0.85,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.86,
        "highlight_tag": "#외돌개 #서귀포해안데크 #황우지선녀탕연계",
        "events_list": ["외돌개 일몰 힐링 투어"],
        "coords": [[126.5440, 33.2400], [126.5470, 33.2415], [126.5500, 33.2430]]
    },
    {
        "id": "jeju_seogwipo_saekdal", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "색달동",
        "street_name": "중문 색달해변 야자수언덕길", "vibe_desc": "흑·백·적·회색의 네 가지 색 모래와 이국적 야자수가 펼쳐지는 서핑 파라다이스",
        "theme": "🏄 야자수·서핑", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 1.0, "car_control_label": "해변 산책로",
        "raw_slope_pct": 1.8, "raw_density_dist_m": 5.0, "raw_event_freq": 0.94, "raw_local_spot": 0.93,
        "cafe_interval_m": 18, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.90,
        "highlight_tag": "#중문색달해변 #야자수언덕 #중문관광단지",
        "events_list": ["중문 국제서핑대회", "색달 선셋 버스킹"],
        "coords": [[126.4110, 33.2430], [126.4140, 33.2445], [126.4170, 33.2460]]
    },
    {
        "id": "jeju_seogwipo_songaksan", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "대정읍",
        "street_name": "송악산 둘레길 오션뷰", "vibe_desc": "가파도와 마라도, 산방산이 파노라마로 펼쳐지는 붉은 화산송이 둘레길",
        "theme": "🌋 화산송이·오션뷰", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.0, "raw_car_control": 1.0, "car_control_label": "송악산 보행전용길",
        "raw_slope_pct": 1.5, "raw_density_dist_m": 5.6, "raw_event_freq": 0.91, "raw_local_spot": 0.88,
        "cafe_interval_m": 25, "raw_transit_walk_min": 5.0, "raw_transit_diversity": 0.82,
        "highlight_tag": "#송악산둘레길 #가파도마라도뷰 #화산송이산책",
        "events_list": ["송악산 바람축제"],
        "coords": [[126.2900, 33.1980], [126.2930, 33.1995], [126.2960, 33.2010]]
    },
    {
        "id": "jeju_seogwipo_yongmeori", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "안덕면",
        "street_name": "용머리해안 사암절벽길", "vibe_desc": "수천만 년 동안 파도와 바람이 깎아 만든 웅장한 사암층 해안 절벽길",
        "theme": "🏞️ 사암절벽·태고", "category": "nature", "is_landmark": True,
        "raw_width_m": 3.6, "raw_car_control": 1.0, "car_control_label": "해안 보행전용 암벽로",
        "raw_slope_pct": 0.5, "raw_density_dist_m": 5.3, "raw_event_freq": 0.89, "raw_local_spot": 0.86,
        "cafe_interval_m": 30, "raw_transit_walk_min": 4.0, "raw_transit_diversity": 0.84,
        "highlight_tag": "#용머리해안 #제주그랜드캐니언 #사암층절경",
        "events_list": ["산방산·용머리 해안 문화제"],
        "coords": [[126.3120, 33.2320], [126.3145, 33.2335], [126.3170, 33.2350]]
    },
    {
        "id": "jeju_seogwipo_sanbangsan", "province": "제주", "sido_code": "jeju", "sgg": "서귀포시", "dong": "안덕면",
        "street_name": "산방산 유채꽃길", "vibe_desc": "거대한 종 모양의 화산암 산방산 아래 노란 유채꽃 물결이 일렁이는 길",
        "theme": "🌸 유채꽃·산방산", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.90, "car_control_label": "보행우선 꽃길",
        "raw_slope_pct": 0.6, "raw_density_dist_m": 5.1, "raw_event_freq": 0.93, "raw_local_spot": 0.90,
        "cafe_interval_m": 22, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.86,
        "highlight_tag": "#산방산유채꽃 #형제섬뷰 #봄제주필수산책",
        "events_list": ["산방산 봄맞이 축제"],
        "coords": [[126.3150, 33.2360], [126.3180, 33.2380], [126.3210, 33.2400]]
    },
    {
        "id": "jeju_jeju_topdong", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "삼도2동",
        "street_name": "제주시 탑동광장 해안방파제길", "vibe_desc": "제주항 바다와 아라리오뮤지엄이 맞닿은 제주시민들의 활기찬 야외 광장",
        "theme": "🏙️ 방파제·예술", "category": "culture", "is_landmark": True,
        "raw_width_m": 7.0, "raw_car_control": 1.0, "car_control_label": "완전 해안광장 보행길",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.8, "raw_event_freq": 0.94, "raw_local_spot": 0.94,
        "cafe_interval_m": 15, "raw_transit_walk_min": 2.0, "raw_transit_diversity": 0.95,
        "highlight_tag": "#탑동광장 #아라리오뮤지엄 #제주밤바다산책",
        "events_list": ["탑동 해변 공연 페스티벌"],
        "coords": [[126.5230, 33.5180], [126.5265, 33.5190], [126.5300, 33.5200]]
    },
    {
        "id": "jeju_jeju_sarabong", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "건입동",
        "street_name": "사라봉 산지등대 낙조길", "vibe_desc": "제주 10경 중 하나인 '사봉낙조'와 푸른 바다를 비추는 산지등대 산책로",
        "theme": "🌅 일몰·등대", "category": "nature", "is_landmark": True,
        "raw_width_m": 4.2, "raw_car_control": 1.0, "car_control_label": "완전 오름 보행로",
        "raw_slope_pct": 2.5, "raw_density_dist_m": 5.6, "raw_event_freq": 0.88, "raw_local_spot": 0.84,
        "cafe_interval_m": 30, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.90,
        "highlight_tag": "#사라봉 #사봉낙조 #산지등대",
        "events_list": ["사라봉 달빛 걷기"],
        "coords": [[126.5450, 33.5220], [126.5480, 33.5240], [126.5510, 33.5260]]
    },
    {
        "id": "jeju_jeju_dodu_rainbow", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "도두일동",
        "street_name": "도두동 무지개해안도로", "vibe_desc": "알록달록 무지개 방호벽을 따라 걸으며 제주공항 비행기 이착륙을 보는 명소",
        "theme": "🌈 무지개·바다", "category": "local", "is_landmark": True,
        "raw_width_m": 4.5, "raw_car_control": 0.90, "car_control_label": "해안 보행우선로",
        "raw_slope_pct": 0.1, "raw_density_dist_m": 4.9, "raw_event_freq": 0.92, "raw_local_spot": 0.94,
        "cafe_interval_m": 16, "raw_transit_walk_min": 3.0, "raw_transit_diversity": 0.92,
        "highlight_tag": "#도두동무지개해안도로 #도두봉키세스존 #비행기샷",
        "events_list": ["도두 오래물 축제"],
        "coords": [[126.4680, 33.5080], [126.4715, 33.5095], [126.4750, 33.5110]]
    },
    {
        "id": "jeju_jeju_hallim_park", "province": "제주", "sido_code": "jeju", "sgg": "제주시", "dong": "한림읍",
        "street_name": "한림공원 야자수길", "vibe_desc": "하늘 높이 솟은 워싱턴 야자수 가로수와 협재굴·쌍용굴의 신비가 깃든 공원길",
        "theme": "🌴 야자수·동굴", "category": "nature", "is_landmark": True,
        "raw_width_m": 5.2, "raw_car_control": 1.0, "car_control_label": "식물공원 보행전용길",
        "raw_slope_pct": 0.2, "raw_density_dist_m": 5.2, "raw_event_freq": 0.91, "raw_local_spot": 0.89,
        "cafe_interval_m": 25, "raw_transit_walk_min": 3.5, "raw_transit_diversity": 0.88,
        "highlight_tag": "#한림공원 #야자수로드 #협재인근명소",
        "events_list": ["한림공원 튤립·국화 축제"],
        "coords": [[126.2400, 33.3880], [126.2425, 33.3900], [126.2450, 33.3920]]
    }
]
