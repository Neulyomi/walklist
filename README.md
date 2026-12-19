# 걷기 좋은 동네 (WalkList v3)

> **네이버 지도 V5 서비스 기획 제안서(v3) · 정량 리서치 · 모바일·PC 웹 프로토타입**  
> 점(개별 매장 핀)의 목적성 길찾기를 넘어, 면(생활권 산책 구역) 단위의 일상 탐색과 보행환경 지수화를 설계·구현한 프로젝트입니다.

## 폴더 구조 (`제안서/` 최상위 기준)
```text
Projects/Walklist/
├── 제안서/                                      # 최상위 기준 문서 및 전체 리서치
│   ├── 네이버지도_걷기좋은동네_PM기획제안서_v3.docx
│   ├── walklist_pm_proposal_v3.md
│   ├── build_magazine_docx_v3.py
│   ├── assets/                                 # 에디토리얼 차트 7종 (fig1~fig7)
│   └── research/                               # 정량 분석 · 파이프라인 · 외부 검증 전체
│       ├── analysis/                           # 가우시안·군집 분석 노트북 및 차트
│       ├── scripts/                            # 295개소 공간 샤딩·AHP·페르소나 스크립트
│       ├── tests/                              # 보행 지수 계산 단위 테스트
│       ├── proposal_portfolio/                 # 100만 페르소나 군집·AHP 결과물
│       └── 외부검증_데이터랩/                   # 네이버 데이터랩 검색어트렌드 대조 검증
├── web/                                        # 모바일·PC 웹 프로토타입 전체
│   ├── index.html
│   ├── .env.example                            # 네이버 지역검색 API(선택 연동) 설정 예시
│   ├── assets/                                 # css/app.css, js/engine.js, map-style.js, app.js
│   ├── data/regions/                           # 전국 12개 권역 295개 산책길 GeoJSON
│   └── tools/                                  # server.py, verify_v3.py, start_walklist.bat
└── history/                                    # v2 구버전 제안서·웹·임시 작업 아카이브
```

## 로컬 실행 및 검증
```bash
python web/tools/verify_v3.py
python web/tools/server.py 8090
```
브라우저에서 `http://localhost:8090` 접속 (Windows에서는 `web/tools/start_walklist.bat` 더블클릭으로도 실행 가능).
