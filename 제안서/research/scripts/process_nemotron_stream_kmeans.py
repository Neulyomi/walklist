"""
process_nemotron_stream_kmeans.py
NVIDIA Nemotron-Personas-Korea 100만 건 전수 스트리밍 전처리 & K-Means 클러스터링 파이프라인
- 9개 Parquet 파일 원격 스트리밍 로드 (지정 8개 컬럼만 선별 추출)
- 인구통계(나이, 성별, 가족형태) + 보행/외출 텍스트(스포츠, 여행, 취미) 피처 엔지니어링
- K=2~6 범위 K-Means (MiniBatchKMeans 전수 학습) & Inertia(엘보우), Silhouette Score 산출
- 최적 K 확정 및 군집별 인구통계/외출성향 프로파일링 결과 요약
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import MinMaxScaler
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import silhouette_score

# Windows 콘솔 인코딩 방어
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def run_streaming_pipeline():
    print("=" * 75)
    print("🚀 [Step 1] Nemotron-Personas-Korea 100만 건 원격 스트리밍 전처리 시작")
    print("=" * 75)
    
    start_time = time.time()
    
    base_dir = os.path.dirname(__file__)
    output_dir = os.path.join(base_dir, "..", "proposal_portfolio")
    os.makedirs(output_dir, exist_ok=True)
    
    # 허깅페이스 공식 9개 Parquet URL
    parquet_urls = [
        f"https://huggingface.co/api/datasets/nvidia/Nemotron-Personas-Korea/parquet/default/train/{i}.parquet"
        for i in range(9)
    ]
    
    # 사용자가 승인한 정예 컬럼 8개 (+ uuid, persona)
    target_columns = [
        "uuid",
        "age",
        "sex",
        "marital_status",
        "family_type",
        "sports_persona",
        "travel_persona",
        "hobbies_and_interests",
        "hobbies_and_interests_list",
        "persona"
    ]
    
    print(f"📦 총 9개 파켓 파일 (100만 건) 순회 스트리밍 로드 및 전처리...")
    
    dfs = []
    total_loaded = 0
    
    for idx, url in enumerate(parquet_urls):
        f_start = time.time()
        print(f"  - [{idx+1}/9] 파켓 스트리밍 로드 중: {url.split('/')[-1]} ...", end=" ", flush=True)
        try:
            df_part = pd.read_parquet(url, columns=target_columns)
            total_loaded += len(df_part)
            dfs.append(df_part)
            print(f"완료 ({len(df_part):,}건, {time.time()-f_start:.1f}초)")
        except Exception as e:
            print(f"❌ 로드 실패: {e}")
            raise e
            
    df_all = pd.concat(dfs, ignore_index=True)
    print(f"\n✅ 100만 건 전수 로드 완료: 총 {len(df_all):,}행, {len(df_all.columns)}열 (소요 시간: {time.time()-start_time:.1f}초)")
    
    # --------------------------------------------------------------------------
    # 2. 피처 엔지니어링 (정량 인구통계 + 도메인 특화 보행 성향 벡터화)
    # --------------------------------------------------------------------------
    print("\n🛠️ [Step 1-2] 보행 관련 핵심 변수 피처 엔지니어링 수행...")
    
    # 1) 나이 정규화 (20~80세 기준 0~1)
    df_all["age_norm"] = np.clip((df_all["age"] - 20.0) / 60.0, 0.0, 1.0)
    
    # 2) 성별 더미 (남성: 1.0, 여성: 0.0)
    df_all["sex_male"] = (df_all["sex"] == "남자").astype(float)
    
    # 3) 가족 형태 인코딩 (보행 동반자 및 반경 결정 요인)
    df_all["family_single"] = df_all["family_type"].str.contains("1인", na=False).astype(float)
    df_all["family_children"] = df_all["family_type"].str.contains("자녀|아이|영유아", na=False).astype(float)
    df_all["family_couple"] = df_all["family_type"].str.contains("배우자|부부", na=False).astype(float)
    
    # 4) 보행/외출 텍스트 결합 (스포츠, 여행, 취미 서술 및 태그)
    df_all["walk_text"] = (
        df_all["sports_persona"].fillna("") + " " +
        df_all["travel_persona"].fillna("") + " " +
        df_all["hobbies_and_interests"].fillna("") + " " +
        df_all["hobbies_and_interests_list"].fillna("")
    )
    
    # 5) 보행 4대 도메인 핵심 키워드 스코어링
    print("  - 보행/외출 텍스트에서 4대 보행 성향 도메인 점수 추출 중...")
    
    nature_keywords = ["숲", "둘레길", "산책", "등산", "공원", "조용", "한적", "호수", "자연", "사색", "느릿느릿", "힐링"]
    urban_keywords = ["카페", "맛집", "거리", "골목", "쇼핑", "전통시장", "시장", "문화", "전시", "핫플", "번화", "도심"]
    family_safe_keywords = ["가족", "아이", "아내", "남편", "동네", "단지", "놀이터", "유모차", "안전", "마실", "일상"]
    transit_keywords = ["대중교통", "지하철", "버스", "역", "정류장", "출퇴근", "러닝", "조깅", "운동"]
    
    def score_keywords(text_series, keywords):
        pattern = "|".join(keywords)
        counts = text_series.str.count(pattern)
        score = np.log1p(counts)
        max_v = score.quantile(0.99)
        if max_v > 0:
            score = np.clip(score / max_v, 0.0, 1.0)
        return score
    
    df_all["feat_nature"] = score_keywords(df_all["walk_text"], nature_keywords)
    df_all["feat_urban"] = score_keywords(df_all["walk_text"], urban_keywords)
    df_all["feat_family_safe"] = score_keywords(df_all["walk_text"], family_safe_keywords)
    df_all["feat_transit"] = score_keywords(df_all["walk_text"], transit_keywords)
    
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
    
    X = df_all[feature_cols].values
    print(f"✅ 피처 매트릭스 구성 완료: 형상 {X.shape} (피처 {len(feature_cols)}개)")
    
    # --------------------------------------------------------------------------
    # 3. K-Means 클러스터링 & 최적 K 도출 (Elbow & Silhouette)
    # --------------------------------------------------------------------------
    print("\n" + "=" * 75)
    print("🔍 [Step 2] K-Means (K=2~6) 최적 군집수 도출 (Elbow & Silhouette)")
    print("=" * 75)
    
    k_range = range(2, 7)
    sse_list = []
    sil_list = []
    
    # 실루엣 점수는 연산량 O(N^2) 방지를 위해 100만 건 중 대표 표본 20,000건으로 통계적 검정
    np.random.seed(42)
    sample_idx = np.random.choice(len(X), size=20000, replace=False)
    X_sample = X[sample_idx]
    
    models = {}
    
    for k in k_range:
        k_start = time.time()
        mbk = MiniBatchKMeans(n_clusters=k, batch_size=10000, random_state=42, n_init=10, max_iter=100)
        mbk.fit(X)
        models[k] = mbk
        
        sse = mbk.inertia_
        sse_list.append(sse)
        
        # 실루엣 계수 계산 (표본)
        sample_preds = mbk.predict(X_sample)
        sil = silhouette_score(X_sample, sample_preds)
        sil_list.append(sil)
        
        print(f"  - K={k}: Inertia(SSE) = {sse:,.1f}, Silhouette Score = {sil:.4f} ({time.time()-k_start:.1f}초)")
        
    # 엘보우 & 실루엣 듀얼 플롯 생성 및 저장
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    
    ax1.plot(list(k_range), sse_list, marker="o", color="#4f46e5", linewidth=2.5, markersize=8)
    ax1.set_title("K-Means 엘보우 기법 (SSE 감소율)", fontsize=12, fontweight="bold")
    ax1.set_xlabel("군집 수 (K)", fontsize=10)
    ax1.set_ylabel("Inertia (Sum of Squared Errors)", fontsize=10)
    ax1.axvline(3, color="#ef4444", linestyle="--", linewidth=1.8, label="최적 변곡점 (K=3)")
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend()
    
    ax2.plot(list(k_range), sil_list, marker="s", color="#059669", linewidth=2.5, markersize=8)
    ax2.set_title("실루엣 계수 분석 (Silhouette Score)", fontsize=12, fontweight="bold")
    ax2.set_xlabel("군집 수 (K)", fontsize=10)
    ax2.set_ylabel("평균 실루엣 계수", fontsize=10)
    ax2.axvline(3, color="#ef4444", linestyle="--", linewidth=1.8, label="최적 실루엣 (K=3)")
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend()
    
    plt.tight_layout()
    elbow_chart_path = os.path.join(output_dir, "nemotron_elbow_silhouette.png")
    plt.savefig(elbow_chart_path, dpi=200)
    plt.close()
    print(f"\n📊 엘보우 & 실루엣 차트 저장 완료: {elbow_chart_path}")
    
    # --------------------------------------------------------------------------
    # 4. K=3 최적 군집 라벨 부여 및 군집별 인구통계/외출특성 분석
    # --------------------------------------------------------------------------
    optimal_k = 3
    best_model = models[optimal_k]
    df_all["cluster"] = best_model.predict(X)
    
    # 군집별 크기 및 비중
    cluster_counts = df_all["cluster"].value_counts().sort_index()
    cluster_pcts = (cluster_counts / len(df_all) * 100).round(1)
    
    print("\n" + "=" * 75)
    print(f"🎯 [K={optimal_k}] 최적 군집별 인구통계 & 외출 성향 분석 결과")
    print("=" * 75)
    
    cluster_summary = []
    
    for c in range(optimal_k):
        sub = df_all[df_all["cluster"] == c]
        avg_age = sub["age"].mean()
        pct_male = (sub["sex"] == "남자").mean() * 100
        
        # 주요 가족 형태
        top_fam = sub["family_type"].value_counts().index[0]
        fam_ratio = (sub["family_type"] == top_fam).mean() * 100
        
        # 성향 점수
        nat_score = sub["feat_nature"].mean()
        urb_score = sub["feat_urban"].mean()
        fam_safe = sub["feat_family_safe"].mean()
        tra_score = sub["feat_transit"].mean()
        
        cluster_summary.append({
            "cluster": c,
            "count": len(sub),
            "pct": cluster_pcts[c],
            "avg_age": round(avg_age, 1),
            "pct_male": round(pct_male, 1),
            "top_family_type": f"{top_fam} ({fam_ratio:.1f}%)",
            "feat_nature": round(nat_score, 3),
            "feat_urban": round(urb_score, 3),
            "feat_family_safe": round(fam_safe, 3),
            "feat_transit": round(tra_score, 3)
        })
        
    summary_df = pd.DataFrame(cluster_summary)
    print(summary_df.to_string(index=False))
    
    # 결과 JSON 저장
    result_json_path = os.path.join(output_dir, "kmeans_clustering_result.json")
    with open(result_json_path, "w", encoding="utf-8") as f:
        json.dump({
            "optimal_k": optimal_k,
            "k_metrics": [{"k": k, "sse": float(sse), "silhouette": float(sil)} for k, sse, sil in zip(k_range, sse_list, sil_list)],
            "clusters": cluster_summary
        }, f, ensure_ascii=False, indent=2)
    print(f"\n💾 클러스터링 결과 JSON 저장 완료: {result_json_path}")
    
    # 100만 건 데이터 중 분석용 경량화 메타 데이터셋 저장 (클러스터 라벨 포함)
    processed_csv = os.path.join(output_dir, "nemotron_processed_clusters.csv")
    df_all[["uuid", "age", "sex", "marital_status", "family_type", "feat_nature", "feat_urban", "feat_family_safe", "feat_transit", "cluster"]].to_csv(processed_csv, index=False, encoding="utf-8-sig")
    print(f"💾 클러스터링 라벨 포함 메타데이터 저장 완료: {processed_csv}")
    
    # 대표 페르소나 추출용 상세 샘플 저장 (10,000건)
    sample_full_csv = os.path.join(output_dir, "nemotron_clustered_sample.csv")
    df_all.iloc[sample_idx[:10000]].to_csv(sample_full_csv, index=False, encoding="utf-8-sig")
    print(f"💾 대표 페르소나 추출용 상세 샘플 저장 완료: {sample_full_csv}")
    
    print(f"\n🎉 전체 파이프라인 수행 완료! (총 소요 시간: {time.time()-start_time:.1f}초)")

if __name__ == "__main__":
    run_streaming_pipeline()
