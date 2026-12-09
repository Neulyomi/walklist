# -*- coding: utf-8 -*-
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

readme_path = r"c:\Users\jl_rb\Documents\antigravity\Projects\walklist\제안서_v2\README.md"
with open(readme_path, "r", encoding="utf-8") as f:
    text = f.read()

subheaders_map = [
    ("### 1. 플랫폼의 역설과 11분 체류 병목", "### 1. 3,000만 MAU와 11분 체류 병목"),
    ("### 2. 가로 맥락의 부재와 면(Polygon) 탐색 단위", "### 2. 가로 맥락과 300~800m 생활권 가로망"),
    ("### 3. 핵심 제품 가설", "### 3. 탐색 체류·전환·상권 3대 제품 가설"),
    ("### 1. 도로 길이 왜곡을 잡는 100m당 상점 선밀도 정규화", "### 1. 100m당 상점 선밀도 정규화"),
    ("### 2. 4대 보행 지표와 6~12m 골든존 보행 바이브", "### 2. 4대 보행 지표와 6~12m 골든존 모델"),
    ("### 3. 지표 간 상관관계 실증", "### 3. 지표 간 상관관계와 상권·여유도 상충 검증"),
    ("### 1. 100만 페르소나 3대 산책 군집 도출", "### 1. 100만 페르소나 3대 산책 군집 도출"),
    ("### 2. 집단 계층화 분석(Group AHP)과 국민 표준 가중치", "### 2. 집단 계층화 분석(Group AHP)과 국민 표준 가중치"),
    ("### 3. 전국 295개 거리 5단계 등급 피라미드", "### 3. 전국 295개 거리 5단계 등급화 (평균 70.3점)"),
    ("### 4. 무드 전환 다이내믹 스윙 실증", "### 4. 무드 전환 다이내믹 스윙과 성수동 +27점 실증"),
    ("### 1. 뷰포트 TOP 5 압축 노출과 우측 엄지 동선 일원화", "### 1. 뷰포트 TOP 5 압축 노출과 우측 엄지 동선 일원화"),
    ("### 2. 소비자 행동 4단계 완결형 탐색·이동 퍼널", "### 2. 소비자 행동 4단계 완결형 탐색·이동 퍼널"),
    ("### 1. 웹 프로토타입 동기화 6대 GA4 이벤트 택소노미", "### 1. 6대 GA4 이벤트 택소노미 (`app.js` 동기화)"),
    ("### 2. 3단계 서비스 출시 로드맵", "### 2. 3단계 서비스 출시 로드맵 (수도권 → 전국 → 생태계)"),
    ("### 1. 합성 페르소나 한계와 온라인 베이지안 가중치 보정", "### 1. 합성 페르소나 한계와 온라인 베이지안 가중치 보정"),
    ("### 2. 네이버 플랫폼 생태계 3대 연계 모델", "### 2. 네이버 플랫폼 생태계 3대 연계 모델"),
    ("### 3. 6단계 완결형 플랫폼 락인 루프와 초기 런칭 프로모션", "### 3. 6단계 완결형 플랫폼 락인 루프와 2대 런칭 프로모션"),
    ("### 1. 엔드투엔드 기획 및 실증 성과 요약", "### 1. 엔드투엔드 기획 및 실증 성과 요약"),
    ("### 2. 결언: 일상의 걸음을 설계하는 로컬 라이프스타일 플랫폼", "### 2. 결언: 일상의 걸음을 설계하는 로컬 라이프스타일 플랫폼"),
]

captions_map = [
    ("![그림 1. 보행자 간 평균 간격 대비 만족도 곡선 및 주요 거리 실측 매핑](assets/fig1_golden_zone_gaussian.png)", "![그림 1. 보행 간격 만족도 곡선 및 주요 거리 실측 매핑](assets/fig1_golden_zone_gaussian.png)"),
    ("![그림 2. 전국 295개 거리 4대 보행 지표 간 실측 상관계수 히트맵](assets/fig2_subscore_correlation.png)", "![그림 2. 4대 보행 지표 실측 상관계수 히트맵](assets/fig2_subscore_correlation.png)"),
    ("![그림 3. NVIDIA 한국인 100만 페르소나 엘보우 기법 및 실루엣 계수 검증](assets/fig3_nemotron_elbow_silhouette.png)", "![그림 3. 100만 페르소나 엘보우 곡선 및 실루엣 계수 검증](assets/fig3_nemotron_elbow_silhouette.png)"),
    ("![그림 4. 100만 페르소나 3대 군집별 라이프스타일 잠재 선호 벡터 프로파일](assets/fig4_persona_clusters_profile.png)", "![그림 4. 3대 군집 잠재 선호 벡터 프로파일](assets/fig4_persona_clusters_profile.png)"),
    ("![그림 5. 100만 페르소나 3대 군집 집단 AHP 산출 가중치 배분 구조](assets/fig5_group_ahp_weights.png)", "![그림 5. 3대 군집 집단 AHP 가중치 배분 구조](assets/fig5_group_ahp_weights.png)"),
    ("![그림 6. 전국 295개 거리 종합 점수 분포 및 5단계 등급 피라미드](assets/fig6_score_tier_distribution.png)", "![그림 6. 종합 점수 분포 및 5단계 등급 피라미드](assets/fig6_score_tier_distribution.png)"),
    ("![그림 7. 보행 무드 전환에 따른 주요 거리별 점수 및 등급 다이내믹 스윙 케이스](assets/fig7_preset_rank_shift_case.png)", "![그림 7. 보행 무드 전환에 따른 거리별 다이내믹 스윙 케이스](assets/fig7_preset_rank_shift_case.png)"),
]

for old, new in subheaders_map:
    if old in text:
        text = text.replace(old, new)
        print(f"[README 소제목 치환] {old} -> {new}")

for old, new in captions_map:
    if old in text:
        text = text.replace(old, new)
        print(f"[README 캡션 치환] {old} -> {new}")

with open(readme_path, "w", encoding="utf-8") as f:
    f.write(text)

print("\n제안서_v2/README.md 업데이트 완료!")
