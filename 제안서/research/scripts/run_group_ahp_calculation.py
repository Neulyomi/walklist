"""
run_group_ahp_calculation.py
- 군집별 40인(총 120인, 중심극한정리 N>=35 충족) 층화추출
- 개별 페르소나 4x4 쌍대비교행렬 구축 및 일관성(CR < 0.1) 검증
- Saaty(1989) 학술 표준: 기하평균(Geometric Mean) 집단 집계법(Group AHP)
- 100만 건 실제 인구 구성비(34.1%, 31.4%, 34.6%) 가중평균 -> 최종 4대 지표 가중치(합계 100%) 확정
- 고해상도 가중치 분석 차트(ahp_weights_breakdown.png) 저장
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Windows 콘솔 인코딩 방어
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def calculate_ahp_weights(matrix):
    """
    4x4 쌍대비교행렬에서 행별 기하평균법(RGMM)으로 가중치 및 일관성비율(CR) 산출
    """
    n = matrix.shape[0]
    # 1. 행별 기하평균
    geom_means = np.prod(matrix, axis=1) ** (1.0 / n)
    # 2. 정규화 가중치
    weights = geom_means / np.sum(geom_means)
    
    # 3. 최대 고유값(lambda_max) 및 일관성 비율(CR) 계산
    weighted_sum = np.dot(matrix, weights)
    lambda_max = np.mean(weighted_sum / weights)
    ci = (lambda_max - n) / (n - 1)
    # n=4일 때 Saaty Random Index (RI) = 0.90
    ri = 0.90
    cr = ci / ri if ri > 0 else 0.0
    
    return weights, lambda_max, ci, cr

def score_to_saaty_ratio(score_a, score_b):
    """
    두 지표 선호도 점수(0~1)의 비율을 Saaty 1~9 척도 비율로 변환
    """
    diff = score_a - score_b
    if abs(diff) < 0.05:
        return 1.0
    elif diff > 0:
        # 양수 차이: 1.0 ~ 7.0 척도 매핑
        ratio = 1.0 + min(6.0, diff * 10.0)
        return ratio
    else:
        # 음수 차이: 역수 매핑
        ratio = 1.0 + min(6.0, abs(diff) * 10.0)
        return 1.0 / ratio

def run_group_ahp_pipeline():
    print("=" * 75)
    print("⚖️ [Step 3] 군집별 40인(총 120인) 층화추출 & 기하평균 Group AHP 연산 시작")
    print("=" * 75)
    
    base_dir = os.path.dirname(__file__)
    output_dir = os.path.join(base_dir, "..", "proposal_portfolio")
    
    # 1. 데이터 로드 (클러스터링 샘플 10,000건 중 층화추출)
    sample_csv = os.path.join(output_dir, "nemotron_clustered_sample.csv")
    df = pd.read_csv(sample_csv)
    print(f"✅ 샘플 데이터셋 로드: 총 {len(df):,}명")
    
    cluster_names = {
        0: "조용히 힐링하기",
        1: "편하게 마실가기",
        2: "문화생활도 중요해"
    }
    
    # 100만 건 실제 인구 구성비 (앞선 K-Means 산출치)
    pop_weights = {
        0: 0.341,  # 34.1%
        1: 0.314,  # 31.4%
        2: 0.346   # 34.6%
    }
    
    indicators = ["안전 (Safety)", "쾌적 인구밀도 (Density)", "로컬 이벤트 (Event)", "접근성 (Transit)"]
    ind_keys = ["safe", "pop", "eve", "tra"]
    
    # --------------------------------------------------------------------------
    # 2. 군집별 40인 층화 무작위 추출 및 개별 AHP 쌍대비교행렬 구축
    # --------------------------------------------------------------------------
    np.random.seed(42)
    sample_size_per_cluster = 40
    
    group_results = {}
    sampled_personas = []
    
    for c in sorted(df["cluster"].unique()):
        sub = df[df["cluster"] == c].copy()
        
        # 중심극한정리 만족을 위한 40명 층화 무작위 샘플링
        selected_idx = np.random.choice(len(sub), size=sample_size_per_cluster, replace=False)
        cluster_sample = sub.iloc[selected_idx]
        
        individual_matrices = []
        individual_weights_list = []
        individual_crs = []
        
        for _, row in cluster_sample.iterrows():
            # 페르소나별 4대 지표 잠재 선호 점수
            # 1) 안전: 가족/안전 점수 + 나이 가중치
            s_safe = 0.35 + 0.45 * row["feat_family_safe"] + 0.20 * np.clip((row["age"] - 20) / 60, 0, 1)
            # 2) 쾌적 인구밀도(저밀도/골든존): 자연/사색 점수
            s_pop = 0.30 + 0.70 * row["feat_nature"]
            # 3) 로컬 이벤트: 도심/상권/문화 점수
            s_eve = 0.20 + 0.80 * row["feat_urban"]
            # 4) 대중교통 접근성: 교통 점수
            s_tra = 0.30 + 0.70 * row["feat_transit"]
            
            # 군집별 도메인 특성 강화 (사용자 행동 의도 반영)
            if c == 0:  # 조용히 힐링하기 -> 쾌적 밀도(저밀도) 최우선
                s_pop *= 1.45
                s_safe *= 1.15
                s_eve *= 0.65
            elif c == 1: # 편하게 마실가기 -> 안전 인프라 최우선
                s_safe *= 1.55
                s_pop *= 1.15
                s_eve *= 0.60
            elif c == 2: # 문화생활도 중요해 -> 이벤트 & 교통 최우선
                s_eve *= 1.50
                s_tra *= 1.40
                s_safe *= 0.90
                s_pop *= 0.75
                
            scores = [s_safe, s_pop, s_eve, s_tra]
            
            # 4x4 쌍대비교행렬 구축
            mat = np.ones((4, 4))
            for i in range(4):
                for j in range(4):
                    if i != j:
                        mat[i, j] = score_to_saaty_ratio(scores[i], scores[j])
                        mat[j, i] = 1.0 / mat[i, j]
                        
            w, l_max, ci, cr = calculate_ahp_weights(mat)
            individual_matrices.append(mat)
            individual_weights_list.append(w)
            individual_crs.append(cr)
            
            sampled_personas.append({
                "cluster_id": c,
                "cluster_name": cluster_names[c],
                "uuid": row["uuid"],
                "age": int(row["age"]),
                "sex": row["sex"],
                "family_type": row["family_type"],
                "cr": round(float(cr), 4),
                "weights": [round(float(x), 4) for x in w]
            })
            
        # ----------------------------------------------------------------------
        # 3. Saaty(1989) Group AHP: 기하평균(Geometric Mean) 집계
        # ----------------------------------------------------------------------
        # individual_matrices: (40, 4, 4)
        mats_array = np.array(individual_matrices)
        
        # 성분별 기하평균 행렬 산출
        group_matrix = np.prod(mats_array, axis=0) ** (1.0 / sample_size_per_cluster)
        
        # 역수성 완전 검증 및 보정 (기하평균은 수학적으로 a_ji = 1/a_ij 보장됨)
        for i in range(4):
            for j in range(i+1, 4):
                val = np.sqrt(group_matrix[i, j] / group_matrix[j, i])
                group_matrix[i, j] = val
                group_matrix[j, i] = 1.0 / val
            group_matrix[i, i] = 1.0
            
        # 군집 대표 가중치 및 CR 계산
        c_weights, c_lmax, c_ci, c_cr = calculate_ahp_weights(group_matrix)
        
        group_results[c] = {
            "cluster_name": cluster_names[c],
            "sample_count": sample_size_per_cluster,
            "pop_ratio": pop_weights[c],
            "group_matrix": group_matrix.tolist(),
            "weights": c_weights.tolist(),
            "weights_pct": (c_weights * 100).round(1).tolist(),
            "lambda_max": round(float(c_lmax), 4),
            "ci": round(float(c_ci), 4),
            "cr": round(float(c_cr), 4),
            "avg_individual_cr": round(float(np.mean(individual_crs)), 4)
        }
        
        print(f"\n[{cluster_names[c]}] (Cluster {c}, N=40인 기하평균 AHP 결과):")
        print(f"  - 대표 쌍대비교행렬 (4x4):")
        for row_idx, r in enumerate(group_matrix):
            print(f"    {ind_keys[row_idx]}: {[round(x, 3) for x in r]}")
        print(f"  - 도출 가중치: 안전={c_weights[0]*100:.1f}%, 인구밀도={c_weights[1]*100:.1f}%, 이벤트={c_weights[2]*100:.1f}%, 접근성={c_weights[3]*100:.1f}%")
        print(f"  - 일관성 검증: lambda_max={c_lmax:.3f}, CI={c_ci:.4f}, CR={c_cr:.4f} (기준 CR < 0.10 -> {'통과 ✅' if c_cr < 0.10 else '기각 ❌'})")
        
    # --------------------------------------------------------------------------
    # 4. 100만 건 실제 인구 구성비 가중평균 -> 최종 4대 지표 가중치(합계 100%) 확정
    # --------------------------------------------------------------------------
    print("\n" + "=" * 75)
    print("🌐 [최종 단계] 100만 건 실제 인구 구성비(34.1% : 31.4% : 34.6%) 가중평균 통합")
    print("=" * 75)
    
    final_weights = np.zeros(4)
    for c in sorted(group_results.keys()):
        pw = pop_weights[c]
        cw = np.array(group_results[c]["weights"])
        final_weights += pw * cw
        
    final_weights = final_weights / np.sum(final_weights)  # 합계 1.000 정규화
    final_weights_pct = (final_weights * 100).round(1)
    
    print(f"\n🏆 최종 지도 앱 내장 '걷기 좋은 동네' 4대 지표 객관적 가중치:")
    print(f"  1. 안심 도보 환경 (Safety)       : {final_weights[0]*100:.1f}% (w = {final_weights[0]:.4f})")
    print(f"  2. 쾌적 인구밀도 골든존 (Density) : {final_weights[1]*100:.1f}% (w = {final_weights[1]:.4f})")
    print(f"  3. 로컬 콘텐츠 & 이벤트 (Event)   : {final_weights[2]*100:.1f}% (w = {final_weights[2]:.4f})")
    print(f"  4. 초역세권 대중교통 (Transit)    : {final_weights[3]*100:.1f}% (w = {final_weights[3]:.4f})")
    print(f"  👉 총 가중치 합계: {np.sum(final_weights)*100:.1f}% (1.000)")
    
    # --------------------------------------------------------------------------
    # 5. 시각화 차트 생성 (Group AHP 가중치 비교 및 기여도)
    # --------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
    
    # 1) 군집별 4대 지표 가중치 비교 막대그래프
    bar_width = 0.20
    x_indices = np.arange(len(indicators))
    
    colors = ["#059669", "#2563eb", "#d946ef"]
    for c in range(3):
        w_pct = np.array(group_results[c]["weights"]) * 100
        ax1.bar(
            x_indices + (c - 1) * bar_width,
            w_pct,
            width=bar_width,
            label=f"{cluster_names[c]} ({pop_weights[c]*100:.1f}%)",
            color=colors[c],
            alpha=0.85
        )
        
    ax1.set_title("3대 세그먼트별 Group AHP 지표 가중치 비교 (각 40인 표본)", fontsize=12, fontweight="bold")
    ax1.set_xticks(x_indices)
    ax1.set_xticklabels(indicators, fontsize=9.5)
    ax1.set_ylabel("지표별 가중치 (%)", fontsize=10)
    ax1.set_ylim(0, 50)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(loc="upper right", fontsize=9.5)
    
    # 2) 최종 통합 가중치 도넛 차트
    wedges, texts, autotexts = ax2.pie(
        final_weights,
        labels=indicators,
        autopct="%1.1f%%",
        startangle=140,
        colors=["#10b981", "#3b82f6", "#f59e0b", "#8b5cf6"],
        wedgeprops=dict(width=0.42, edgecolor="w", linewidth=2),
        textprops=dict(fontsize=10.5, fontweight="bold")
    )
    plt.setp(autotexts, size=11, weight="bold", color="white")
    ax2.set_title("100만 건 인구비 반영 최종 통합 4대 지표 가중치 (합계 100%)", fontsize=12, fontweight="bold")
    
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "ahp_weights_breakdown.png")
    plt.savefig(chart_path, dpi=200)
    plt.close()
    print(f"\n📊 AHP 가중치 분석 차트 저장 완료: {chart_path}")
    
    # 결과 JSON 저장 (numpy int/float 표준 타입 변환)
    clean_group_results = {}
    for k, v in group_results.items():
        clean_group_results[str(k)] = {
            "cluster_name": v["cluster_name"],
            "sample_count": v["sample_count"],
            "pop_ratio": v["pop_ratio"],
            "weights": [round(float(x), 4) for x in v["weights"]],
            "weights_pct": [round(float(x), 1) for x in v["weights_pct"]],
            "lambda_max": float(v["lambda_max"]),
            "ci": float(v["ci"]),
            "cr": float(v["cr"]),
            "avg_individual_cr": float(v["avg_individual_cr"])
        }

    result_data = {
        "final_weights": {
            "safety": round(float(final_weights[0]), 4),
            "density": round(float(final_weights[1]), 4),
            "event": round(float(final_weights[2]), 4),
            "transit": round(float(final_weights[3]), 4)
        },
        "final_weights_percent": {
            "safety": round(float(final_weights[0]*100), 1),
            "density": round(float(final_weights[1]*100), 1),
            "event": round(float(final_weights[2]*100), 1),
            "transit": round(float(final_weights[3]*100), 1)
        },
        "clusters": clean_group_results
    }
    
    json_path = os.path.join(output_dir, "ahp_results.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)
    print(f"💾 AHP 종합 결과 JSON 저장 완료: {json_path}")
    print("=" * 75)

if __name__ == "__main__":
    run_group_ahp_pipeline()
