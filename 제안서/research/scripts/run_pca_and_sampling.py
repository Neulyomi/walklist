"""
run_pca_and_sampling.py
- K-Means(K=3) 군집 결과 기반 PCA 2차원 차원축소 및 산점도(Scatter Plot) 시각화
  (군집 0: 조용히 힐링하기, 군집 1: 편하게 마실가기, 군집 2: 문화생활도 중요해)
- 군집별 층화추출(Stratified Sampling)을 통한 대표 페르소나 표본 추출 및 프로파일링
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA

# Windows 콘솔 인코딩 방어
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def run_pca_and_persona_sampling():
    print("=" * 75)
    print("🎨 [Step 2] PCA 2D 주성분분석 산점도 생성 & 군집별 층화추출 페르소나 도출")
    print("=" * 75)
    
    base_dir = os.path.dirname(__file__)
    output_dir = os.path.join(base_dir, "..", "proposal_portfolio")
    
    # 1. 클러스터링 상세 샘플 로드 (원문 텍스트 포함)
    sample_csv = os.path.join(output_dir, "nemotron_clustered_sample.csv")
    if not os.path.exists(sample_csv):
        print(f"❌ 파일이 존재하지 않습니다: {sample_csv}")
        return
        
    df = pd.read_csv(sample_csv)
    print(f"✅ 샘플 데이터 로드 완료: 총 {len(df):,}명 (컬럼 {len(df.columns)}개)")
    
    # 군집 라벨 명칭 매핑 (사용자 지정)
    cluster_names = {
        0: "조용히 힐링하기",
        1: "편하게 마실가기",
        2: "문화생활도 중요해"
    }
    df["cluster_name"] = df["cluster"].map(cluster_names)
    
    # 피처 매트릭스 구성
    df["age_norm"] = np.clip((df["age"] - 20.0) / 60.0, 0.0, 1.0)
    df["sex_male"] = (df["sex"] == "남자").astype(float)
    df["family_single"] = df["family_type"].str.contains("1인", na=False).astype(float)
    df["family_children"] = df["family_type"].str.contains("자녀|아이|영유아", na=False).astype(float)
    df["family_couple"] = df["family_type"].str.contains("배우자|부부", na=False).astype(float)
    
    feature_cols = [
        "age_norm",
        "sex_male",
        "family_single",
        "family_children",
        "family_couple",
        "feat_nature",
        "feat_urban",
        "feat_family_safe",
        "feat_transit"
    ]
    
    X = df[feature_cols].values
    
    # --------------------------------------------------------------------------
    # 2. PCA 주성분분석 (2차원 축소)
    # --------------------------------------------------------------------------
    print("\n🔍 PCA (n_components=2) 차원 축소 수행 중...")
    pca = PCA(n_components=2, random_state=42)
    X_pca = pca.fit_transform(X)
    
    df["pca_1"] = X_pca[:, 0]
    df["pca_2"] = X_pca[:, 1]
    
    evr = pca.explained_variance_ratio_
    print(f"  - PC1 설명 분산 비율: {evr[0]*100:.2f}%")
    print(f"  - PC2 설명 분산 비율: {evr[1]*100:.2f}%")
    print(f"  - 2개 주성분 누적 설명 분산: {sum(evr)*100:.2f}%")
    
    # 군집별 중심점(Centroid) PCA 좌표
    centroids_pca = df.groupby("cluster")[["pca_1", "pca_2"]].mean()
    
    # --------------------------------------------------------------------------
    # 3. 고해상도 PCA 2D 산점도 시각화
    # --------------------------------------------------------------------------
    plt.figure(figsize=(11, 7.5))
    
    colors = {
        0: "#059669",  # 조용히 힐링하기: 에메랄드 그린
        1: "#2563eb",  # 편하게 마실가기: 로열 블루
        2: "#d946ef"   # 문화생활도 중요해: 푸시아 핑크
    }
    
    for c in sorted(df["cluster"].unique()):
        sub = df[df["cluster"] == c]
        plt.scatter(
            sub["pca_1"],
            sub["pca_2"],
            color=colors[c],
            alpha=0.45,
            s=35,
            edgecolors="none",
            label=f"Cluster {c}: {cluster_names[c]} (N={len(sub):,}명)"
        )
        
    # 중심점 표시
    for c in sorted(df["cluster"].unique()):
        cx = centroids_pca.loc[c, "pca_1"]
        cy = centroids_pca.loc[c, "pca_2"]
        plt.scatter(cx, cy, color="#1e1e24", s=220, marker="X", zorder=5, edgecolors="#ffffff", linewidths=2.5)
        plt.annotate(
            f"★ {cluster_names[c]} 중심점",
            (cx, cy),
            textcoords="offset points",
            xytext=(10, 10),
            fontsize=11,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#ffffff", ec=colors[c], lw=1.8, alpha=0.95)
        )
        
    plt.title("NVIDIA Nemotron 100만 사용자 보행 성향 3대 군집 PCA 2D 산점도", fontsize=14, fontweight="bold", pad=15)
    plt.xlabel(f"제1주성분 (PC1, 설명분산 {evr[0]*100:.1f}% - 성별 및 라이프스타일 축)", fontsize=11)
    plt.ylabel(f"제2주성분 (PC2, 설명분산 {evr[1]*100:.1f}% - 가족동반/안심마실 vs 단독자연 축)", fontsize=11)
    plt.grid(True, linestyle=":", alpha=0.5)
    plt.legend(loc="upper right", fontsize=10.5, framealpha=0.95)
    plt.tight_layout()
    
    pca_img_path = os.path.join(output_dir, "nemotron_cluster_pca.png")
    plt.savefig(pca_img_path, dpi=200)
    plt.close()
    print(f"📊 PCA 2D 산점도 차트 저장 완료: {pca_img_path}")
    
    # --------------------------------------------------------------------------
    # 4. 군집별 층화추출(Stratified Sampling) 대표 페르소나 도출
    # --------------------------------------------------------------------------
    print("\n" + "=" * 75)
    print("👥 군집별 층화추출(Stratified Sampling) 대표 페르소나 카드 도출")
    print("=" * 75)
    
    persona_cards = []
    
    for c in sorted(df["cluster"].unique()):
        sub = df[df["cluster"] == c].copy()
        
        # 중심점과의 유클리드 거리 계산
        cx = centroids_pca.loc[c, "pca_1"]
        cy = centroids_pca.loc[c, "pca_2"]
        sub["dist_to_center"] = np.sqrt((sub["pca_1"] - cx)**2 + (sub["pca_2"] - cy)**2)
        
        # 중심점에 가장 가까우면서 구체적 텍스트를 가진 대표 페르소나 3인 층화추출
        representative_personas = sub.sort_values("dist_to_center").head(3)
        
        rep = representative_personas.iloc[0]
        
        card = {
            "cluster_id": int(c),
            "cluster_name": cluster_names[c],
            "uuid": rep["uuid"],
            "age": int(rep["age"]),
            "sex": rep["sex"],
            "marital_status": rep["marital_status"],
            "family_type": rep["family_type"],
            "sports": rep["sports_persona"],
            "travel": rep["travel_persona"],
            "hobbies_list": rep["hobbies_and_interests_list"],
            "persona_summary": rep["persona"],
            "scores": {
                "nature": round(float(rep["feat_nature"]), 3),
                "urban": round(float(rep["feat_urban"]), 3),
                "family_safe": round(float(rep["feat_family_safe"]), 3),
                "transit": round(float(rep["feat_transit"]), 3)
            }
        }
        persona_cards.append(card)
        
        print(f"\n[{cluster_names[c]}] 대표 페르소나 (Cluster {c}):")
        print(f"  - 인구통계: {rep['age']}세 {rep['sex']} | {rep['marital_status']} | {rep['family_type']}")
        print(f"  - 대표 요약: {rep['persona'][:100]}...")
        print(f"  - 야외 활동: {rep['sports_persona'][:90]}...")
        print(f"  - 취미 태그: {rep['hobbies_and_interests_list'][:90]}...")
        print(f"  - 4대 성향 점수: 자연={card['scores']['nature']}, 도심={card['scores']['urban']}, 가족안전={card['scores']['family_safe']}, 대중교통={card['scores']['transit']}")
        
    cards_json_path = os.path.join(output_dir, "representative_personas.json")
    with open(cards_json_path, "w", encoding="utf-8") as f:
        json.dump(persona_cards, f, ensure_ascii=False, indent=2)
    print(f"\n💾 대표 페르소나 카드 JSON 저장 완료: {cards_json_path}")
    print("=" * 75)

if __name__ == "__main__":
    run_pca_and_persona_sampling()
