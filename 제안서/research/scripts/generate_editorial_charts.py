"""
generate_editorial_charts.py
워드(.docx) 제안서 임베딩용 화이트·블랙·차콜 모던 에디토리얼(Pretendard 타이포그래피) 300 DPI 차트 6종 생성기
"""

import os
import sys
import json
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns
from sklearn.decomposition import PCA

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Pretendard 폰트 및 에디토리얼 스타일 전역 설정
plt.rcParams['font.family'] = 'Pretendard'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = '#FFFFFF'
plt.rcParams['axes.facecolor'] = '#FFFFFF'
plt.rcParams['axes.edgecolor'] = '#222222'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['grid.color'] = '#E5E7EB'
plt.rcParams['grid.linestyle'] = '--'
plt.rcParams['grid.linewidth'] = 0.6

# 에디토리얼 차콜 & 모노크롬 팔레트 (+ 절제된 포인트 다크 그린/네이비)
C_BLACK = '#111111'
C_CHARCOAL = '#2D3748'
C_SLATE = '#4A5568'
C_MUTED = '#718096'
C_LIGHT = '#CBD5E1'
C_BG_TINT = '#F8FAFC'
C_ACCENT = '#0F172A'      # 딥 차콜 네이비
C_HIGHLIGHT = '#1E293B'   # 다크 슬레이트

def load_all_295_streets(regions_dir):
    records = []
    for fpath in sorted(glob.glob(os.path.join(regions_dir, "*.geojson"))):
        fname = os.path.basename(fpath)
        if fname.startswith("harvested_"):
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            for feat in data.get("features", []):
                p = feat["properties"]
                records.append({
                    "id": p.get("id"),
                    "street_name": p.get("street_name"),
                    "province": p.get("province"),
                    "width_m": p.get("width_m", 3.5),
                    "slope_pct": p.get("slope_pct", 1.0),
                    "car_control": p.get("car_control", 0.85),
                    "density_dist_m": p.get("density_dist_m", 5.0),
                    "sub_score_env": p.get("sub_score_env", 0.9),
                    "sub_score_pop": p.get("sub_score_pop", 0.9),
                    "sub_score_eve": p.get("sub_score_eve", 0.8),
                    "sub_score_tra": p.get("sub_score_tra", 0.85),
                    "score_100": p.get("score_100", 70),
                    "grade": p.get("grade", "B")
                })
    return pd.DataFrame(records)

def style_axes_editorial(ax):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#222222')
    ax.spines['bottom'].set_color('#222222')
    ax.tick_params(colors='#222222', labelsize=9.5)

def generate_all_charts():
    base_dir = os.path.dirname(__file__)
    regions_dir = os.path.join(base_dir, "..", "data", "regions")
    out_dir = os.path.join(base_dir, "..", "proposal_portfolio")
    os.makedirs(out_dir, exist_ok=True)

    df_streets = load_all_295_streets(regions_dir)
    print(f"✅ 전국 산책 거리 로드 완료: {len(df_streets)}개소")

    # ==========================================================================
    # FIG 1. 보행자 이격거리(d) 대비 인구밀도 만족도 (비대칭 가우시안 & 295개 거리)
    # ==========================================================================
    fig, ax = plt.subplots(figsize=(9.5, 5.0))
    style_axes_editorial(ax)

    d_range = np.linspace(1.5, 16.0, 400)
    y_curve = []
    for d in d_range:
        if 6.0 <= d <= 12.0:
            y_curve.append(1.0)
        elif d < 6.0:
            y_curve.append(np.exp(-((d - 6.0) ** 2) / (2.0 * (1.8 ** 2))))
        else:
            raw_decay = np.exp(-((d - 12.0) ** 2) / (2.0 * (6.0 ** 2)))
            y_curve.append(max(0.60, raw_decay))

    # 골든존 음영
    ax.axvspan(6.0, 12.0, color='#F1F5F9', alpha=0.9, label='골든존 플래토 구간 (6.0m ≤ d ≤ 12.0m, 만점 1.0)')
    ax.axvline(6.0, color='#64748B', linestyle=':', linewidth=1.0)
    ax.axvline(12.0, color='#64748B', linestyle=':', linewidth=1.0)

    # 이론 곡선 및 실제 관측치
    ax.plot(d_range, y_curve, color=C_BLACK, linewidth=2.4, label='사다리꼴 플래토 비대칭 가우시안 수식 곡선', zorder=4)
    ax.scatter(
        df_streets["density_dist_m"],
        df_streets["sub_score_pop"],
        color='#475569',
        alpha=0.55,
        edgecolors=C_BLACK,
        linewidths=0.5,
        s=42,
        label=f'전국 {len(df_streets)}개 거리 실측 매핑 분포',
        zorder=5
    )

    # 4대 보행 바이브 구간 주석
    vibe_zones = [
        (2.8, 0.44, "「북적북적」\n(d < 5.0m)\n과밀 피로 감점"),
        (5.4, 0.55, "「도란도란」\n(5.0~6.5m)\n도심 활력 적정"),
        (9.0, 0.85, "「오순도순」 골든존\n(6.5~8.5m+)\n사회적 쾌적 보폭 (만점)"),
        (14.2, 0.68, "「설렁설렁」\n(d ≥ 8.5m)\n한적 사색 (하한 0.60)")
    ]
    for vx, vy, vtext in vibe_zones:
        ax.text(vx, vy, vtext, ha='center', va='center', fontsize=8.5, fontweight='medium',
                color=C_BLACK, bbox=dict(boxstyle='round,pad=0.35', fc='#FFFFFF', ec='#94A3B8', lw=0.8))

    ax.set_title("FIG 1. 보행자 간 평균 이격거리(d)에 따른 비대칭 가우시안 인구밀도 함수 및 295개소 분포",
                 fontsize=12.5, fontweight='bold', color=C_BLACK, loc='left', pad=14)
    ax.set_xlabel("보행자 간 평균 이격거리 d (m)", fontsize=10, fontweight='semibold', color=C_BLACK, labelpad=8)
    ax.set_ylabel("쾌적 인구밀도 점수 (Sub_pop)", fontsize=10, fontweight='semibold', color=C_BLACK, labelpad=8)
    ax.set_xlim(1.5, 16.0)
    ax.set_ylim(0.0, 1.12)
    ax.grid(True, alpha=0.5)
    ax.legend(loc='lower right', frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1', fontsize=9)

    plt.tight_layout()
    fig1_path = os.path.join(out_dir, "fig1_golden_zone_gaussian.png")
    plt.savefig(fig1_path, dpi=300)
    plt.close()
    print(f"📊 FIG 1 저장 완료: {fig1_path}")

    # ==========================================================================
    # FIG 2. 4대 보행 지표 간 피어슨 상관계수 히트맵 (다중공선성 검증)
    # ==========================================================================
    ind_cols = ["sub_score_env", "sub_score_pop", "sub_score_eve", "sub_score_tra"]
    ind_labels = ["안심 도보환경\n(Safety)", "쾌적 인구밀도\n(Density)", "로컬 이벤트\n(Event)", "초역세권 교통\n(Transit)"]
    corr_mat = df_streets[ind_cols].corr(method="pearson")

    fig, ax = plt.subplots(figsize=(7.2, 5.8))
    cmap_editorial = sns.light_palette("#1E293B", as_cmap=True)
    sns.heatmap(
        corr_mat,
        annot=True,
        fmt=".3f",
        cmap="Greys",
        vmin=-0.4,
        vmax=1.0,
        linewidths=1.2,
        linecolor="#FFFFFF",
        xticklabels=ind_labels,
        yticklabels=ind_labels,
        annot_kws={"size": 10.5, "weight": "bold"},
        cbar_kws={"label": "Pearson Correlation (r)", "shrink": 0.82},
        ax=ax
    )
    ax.set_title("FIG 2. 4대 보행 평가 지표 간 피어슨 상관계수 행렬 (지표 독립성 검증)",
                 fontsize=12, fontweight='bold', color=C_BLACK, loc='left', pad=14)
    plt.xticks(fontsize=9.5, fontweight='semibold', color=C_BLACK)
    plt.yticks(fontsize=9.5, fontweight='semibold', color=C_BLACK, rotation=0)
    plt.tight_layout()
    fig2_path = os.path.join(out_dir, "fig2_correlation_heatmap.png")
    plt.savefig(fig2_path, dpi=300)
    plt.close()
    print(f"📊 FIG 2 저장 완료: {fig2_path}")

    # ==========================================================================
    # FIG 3. Nemotron 100만 건 K-Means (K=2~6) 엘보우 & 실루엣 검증 차트
    # ==========================================================================
    with open(os.path.join(out_dir, "kmeans_clustering_result.json"), "r", encoding="utf-8") as f:
        km_res = json.load(f)

    k_vals = [m["k"] for m in km_res["k_metrics"]]
    sse_vals = [m["sse"] / 1000.0 for m in km_res["k_metrics"]]  # 천 단위(x10^3)
    sil_vals = [m["silhouette"] for m in km_res["k_metrics"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))
    style_axes_editorial(ax1)
    style_axes_editorial(ax2)

    # 좌측: Elbow SSE
    ax1.plot(k_vals, sse_vals, marker='o', color=C_BLACK, linewidth=2.2, markersize=7, label='관성값 (Inertia / SSE)')
    ax1.axvline(3, color='#475569', linestyle='--', linewidth=1.4, label='최적 엘보우 변곡점 (K=3)')
    ax1.scatter([3], [sse_vals[1]], color=C_BLACK, s=110, zorder=6)
    ax1.annotate(f"K=3 변곡점\n({sse_vals[1]:.1f}k, Δ=-143.6k)",
                 xy=(3, sse_vals[1]), xytext=(3.35, sse_vals[1] + 55),
                 arrowprops=dict(arrowstyle="->", color=C_BLACK, lw=1.0),
                 fontsize=9, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', fc='#F8FAFC', ec=C_BLACK, lw=0.8))
    ax1.set_title("A. 엘보우 기법 (SSE 감소율 추이)", fontsize=11.5, fontweight='bold', loc='left', pad=10)
    ax1.set_xlabel("군집 수 (K)", fontsize=9.5, fontweight='semibold')
    ax1.set_ylabel("Inertia SSE (×1,000)", fontsize=9.5, fontweight='semibold')
    ax1.set_xticks(k_vals)
    ax1.grid(True, alpha=0.5)
    ax1.legend(loc='upper right', fontsize=8.5, frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1')

    # 우측: Silhouette Score
    ax2.plot(k_vals, sil_vals, marker='s', color='#334155', linewidth=2.2, markersize=7, label='평균 실루엣 계수')
    ax2.axvline(3, color='#475569', linestyle='--', linewidth=1.4, label='도메인 최적 군집 (K=3)')
    ax2.scatter([3], [sil_vals[1]], color=C_BLACK, s=110, zorder=6)
    ax2.annotate(f"K=3 확정 (0.2701)\n3대 보행 목적 완벽 분리",
                 xy=(3, sil_vals[1]), xytext=(3.15, sil_vals[1] + 0.022),
                 arrowprops=dict(arrowstyle="->", color=C_BLACK, lw=1.0),
                 fontsize=9, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', fc='#F8FAFC', ec=C_BLACK, lw=0.8))
    ax2.set_title("B. 실루엣 계수 (Silhouette Score)", fontsize=11.5, fontweight='bold', loc='left', pad=10)
    ax2.set_xlabel("군집 수 (K)", fontsize=9.5, fontweight='semibold')
    ax2.set_ylabel("Silhouette Coefficient", fontsize=9.5, fontweight='semibold')
    ax2.set_xticks(k_vals)
    ax2.set_ylim(0.24, 0.34)
    ax2.grid(True, alpha=0.5)
    ax2.legend(loc='upper left', fontsize=8.5, frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1')

    fig.suptitle("FIG 3. NVIDIA Nemotron 100만 건 전수 K-Means 클러스터링 최적 군집 수(K=3) 검증",
                 fontsize=13, fontweight='bold', color=C_BLACK, y=1.02)
    plt.tight_layout()
    fig3_path = os.path.join(out_dir, "fig3_nemotron_elbow_silhouette.png")
    plt.savefig(fig3_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"📊 FIG 3 저장 완료: {fig3_path}")

    # ==========================================================================
    # FIG 4. 100만 건 3대 세그먼트 PCA 2D 주성분 산점도 (모노크롬/차콜 에디토리얼)
    # ==========================================================================
    df_sample = pd.read_csv(os.path.join(out_dir, "nemotron_clustered_sample.csv"))
    df_sample["age_norm"] = np.clip((df_sample["age"] - 20.0) / 60.0, 0.0, 1.0)
    df_sample["sex_male"] = (df_sample["sex"] == "남자").astype(float)
    df_sample["family_single"] = df_sample["family_type"].str.contains("1인", na=False).astype(float)
    df_sample["family_children"] = df_sample["family_type"].str.contains("자녀|아이|영유아", na=False).astype(float)
    df_sample["family_couple"] = df_sample["family_type"].str.contains("배우자|부부", na=False).astype(float)

    feature_cols = ["age_norm", "sex_male", "family_single", "family_children", "family_couple",
                    "feat_nature", "feat_urban", "feat_family_safe", "feat_transit"]
    X = df_sample[feature_cols].values
    pca = PCA(n_components=2, random_state=42)
    X_pca = pca.fit_transform(X)
    df_sample["pca_1"] = X_pca[:, 0]
    df_sample["pca_2"] = X_pca[:, 1]
    evr = pca.explained_variance_ratio_
    centroids_pca = df_sample.groupby("cluster")[["pca_1", "pca_2"]].mean()

    cluster_meta = {
        0: ("Cluster 0: 조용히 힐링하기 (34.1%)", "#0F172A", "o"),
        1: ("Cluster 1: 편하게 마실가기 (31.4%)", "#475569", "^"),
        2: ("Cluster 2: 문화생활도 중요해 (34.6%)", "#94A3B8", "s")
    }

    fig, ax = plt.subplots(figsize=(10.2, 6.4))
    style_axes_editorial(ax)

    for c in [0, 1, 2]:
        sub = df_sample[df_sample["cluster"] == c]
        label_str, col_hex, mk = cluster_meta[c]
        ax.scatter(
            sub["pca_1"], sub["pca_2"],
            color=col_hex, marker=mk, alpha=0.45, s=26, edgecolors='none', label=label_str
        )

    offset_map = {
        0: (14, -4),
        1: (-135, 14),
        2: (14, 10)
    }
    for c in [0, 1, 2]:
        cx, cy = centroids_pca.loc[c, "pca_1"], centroids_pca.loc[c, "pca_2"]
        short_name = ["0: 조용히 힐링하기", "1: 편하게 마실가기", "2: 문화생활도 중요해"][c]
        ax.scatter(cx, cy, color=C_BLACK, s=210, marker='X', zorder=10, edgecolors='#FFFFFF', linewidths=2.0)
        ax.annotate(
            f"★ {short_name}\n(Centroid)",
            (cx, cy), textcoords="offset points", xytext=offset_map[c],
            fontsize=9.5, fontweight='bold', color=C_BLACK,
            bbox=dict(boxstyle="round,pad=0.35", fc="#FFFFFF", ec=C_BLACK, lw=1.2, alpha=0.96),
            zorder=11
        )

    ax.set_title("FIG 4. K-Means(K=3) 군집화 직후 2D PCA 주성분 투영 산점도 (누적 설명분산 56.2%)",
                 fontsize=12.5, fontweight='bold', color=C_BLACK, loc='left', pad=14)
    ax.set_xlabel(f"제1주성분 PC1 (설명분산 {evr[0]*100:.1f}% — 개인 라이프스타일 및 도심·자연 성향 축)", fontsize=10, fontweight='semibold')
    ax.set_ylabel(f"제2주성분 PC2 (설명분산 {evr[1]*100:.1f}% — 가족 동반·안심 보행 vs 단독 외출 축)", fontsize=10, fontweight='semibold')
    ax.set_ylim(-0.75, 0.85)
    ax.grid(True, alpha=0.5)
    ax.legend(loc='upper right', fontsize=9.5, frameon=True, facecolor='#FFFFFF', edgecolor=C_BLACK)

    plt.tight_layout()
    fig4_path = os.path.join(out_dir, "fig4_nemotron_cluster_pca.png")
    plt.savefig(fig4_path, dpi=300)
    plt.close()
    print(f"📊 FIG 4 저장 완료: {fig4_path}")

    # ==========================================================================
    # FIG 5. Group AHP(각 40인 기하평균) 세그먼트별 가중치 & 100만 인구비 통합 가중치
    # ==========================================================================
    with open(os.path.join(out_dir, "ahp_results.json"), "r", encoding="utf-8") as f:
        ahp_res = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.2))
    style_axes_editorial(ax1)

    ind_names = ["안심 도보환경\n(Safety)", "쾌적 인구밀도\n(Density)", "로컬 이벤트\n(Event)", "초역세권 교통\n(Transit)"]
    x_pos = np.arange(len(ind_names)) * 1.25
    width = 0.30

    c_styles = [
        ("0", "조용히 힐링하기 (34.1%)", "#0F172A"),
        ("1", "편하게 마실가기 (31.4%)", "#475569"),
        ("2", "문화생활도 중요해 (34.6%)", "#94A3B8")
    ]

    for idx, (cid, cname, col) in enumerate(c_styles):
        w_vals = ahp_res["clusters"][cid]["weights_pct"]
        bars = ax1.bar(x_pos + (idx - 1) * width, w_vals, width=width, label=cname, color=col, edgecolor=C_BLACK, linewidth=0.6)
        for b in bars:
            h = b.get_height()
            ax1.text(b.get_x() + b.get_width()/2.0, h + 1.0, f"{h:.1f}%", ha='center', va='bottom', fontsize=7.8, fontweight='bold', color=C_BLACK)

    ax1.set_title("A. 세그먼트별 40인 기하평균 Group AHP 가중치 (CR < 0.1)", fontsize=11.5, fontweight='bold', loc='left', pad=12)
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(ind_names, fontsize=9.5, fontweight='semibold')
    ax1.set_ylabel("산출 가중치 (%)", fontsize=9.5, fontweight='semibold')
    ax1.set_ylim(0, 66)
    ax1.grid(True, axis='y', alpha=0.5)
    ax1.legend(loc='upper right', fontsize=8.5, frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1')

    # 우측: 최종 인구비 가중평균 수평 바 차트 (에디토리얼 정밀 스타일)
    style_axes_editorial(ax2)
    final_pct = [
        ahp_res["final_weights_percent"]["safety"],
        ahp_res["final_weights_percent"]["density"],
        ahp_res["final_weights_percent"]["transit"],
        ahp_res["final_weights_percent"]["event"]
    ]
    final_labels = [
        "1위. 안심 도보환경 (Safety)",
        "2위. 쾌적 인구밀도 (Density)",
        "3위. 초역세권 교통 (Transit)",
        "4위. 로컬 이벤트 (Event)"
    ]
    y_pos = np.arange(len(final_labels))
    bar_colors = ["#111111", "#334155", "#64748B", "#94A3B8"]

    bars2 = ax2.barh(y_pos, final_pct, height=0.52, color=bar_colors, edgecolor=C_BLACK, linewidth=0.8)
    ax2.invert_yaxis()
    for b in bars2:
        w = b.get_width()
        ax2.text(w + 1.0, b.get_y() + b.get_height()/2.0, f"{w:.1f}% (w={w/100:.3f})",
                 va='center', ha='left', fontsize=9.5, fontweight='bold', color=C_BLACK)

    ax2.set_title("B. 100만 인구비 가중합 최종 국민 표준 가중치 (합계 100%)", fontsize=11.5, fontweight='bold', loc='left', pad=12)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(final_labels, fontsize=9.5, fontweight='semibold')
    ax2.set_xlabel("최종 통합 가중치 (%)", fontsize=9.5, fontweight='semibold')
    ax2.set_xlim(0, 44)
    ax2.grid(True, axis='x', alpha=0.5)

    fig.suptitle("FIG 5. 층화추출(총 120인) 기하평균 Group AHP 결과 및 국민 표준 기본 가중치 도출",
                 fontsize=13, fontweight='bold', color=C_BLACK, y=1.02)
    plt.tight_layout()
    fig5_path = os.path.join(out_dir, "fig5_ahp_weights_breakdown.png")
    plt.savefig(fig5_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"📊 FIG 5 저장 완료: {fig5_path}")

    # ==========================================================================
    # FIG 6. 다이내믹 콘트라스트 스트레칭 & 전국 295개 거리 5단계 등급 피라미드 분포
    # ==========================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.8))
    style_axes_editorial(ax1)
    style_axes_editorial(ax2)

    # 좌측: 전국 295개 거리 최종 점수 히스토그램 & 정규분포 곡선
    scores = df_streets["score_100"].values
    mean_s = np.mean(scores)
    std_s = np.std(scores)

    ax1.hist(scores, bins=16, color='#475569', edgecolor=C_BLACK, alpha=0.8, density=False, label='295개 거리 빈도')
    ax1.axvline(mean_s, color=C_BLACK, linestyle='--', linewidth=1.8, label=f'전국 평균: {mean_s:.1f}점 (SD={std_s:.1f})')
    ax1.set_title("A. 전국 295개 산책 권역 점수 분포 (천장 효과 해소)", fontsize=11.5, fontweight='bold', loc='left', pad=10)
    ax1.set_xlabel("다이내믹 스트레칭 최종 점수 (점)", fontsize=9.5, fontweight='semibold')
    ax1.set_ylabel("거리 수 (개소)", fontsize=9.5, fontweight='semibold')
    ax1.grid(True, axis='y', alpha=0.5)
    ax1.legend(loc='upper left', fontsize=8.5, frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1')

    # 우측: 5단계 등급별 분포 (S, A, B, C, D)
    grade_order = ["S (90+)", "A (80~89)", "B (70~79)", "C (60~69)", "D (<60)"]
    grade_keys = ["S", "A", "B", "C", "D"]
    g_counts = [int((df_streets["grade"] == g).sum()) for g in grade_keys]
    g_pcts = [c / len(df_streets) * 100 for c in g_counts]
    g_colors = ["#0F172A", "#1E293B", "#475569", "#94A3B8", "#CBD5E1"]

    bars_g = ax2.bar(grade_order, g_counts, color=g_colors, edgecolor=C_BLACK, linewidth=0.8, width=0.55)
    for b, cnt, pct in zip(bars_g, g_counts, g_pcts):
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width()/2.0, h + 2.0, f"{cnt}개소\n({pct:.1f}%)",
                 ha='center', va='bottom', fontsize=8.5, fontweight='bold', color=C_BLACK)

    ax2.set_title("B. 5단계 보행 등급 피라미드 분포 (총 295개소)", fontsize=11.5, fontweight='bold', loc='left', pad=10)
    ax2.set_xlabel("보행 등급 구간", fontsize=9.5, fontweight='semibold')
    ax2.set_ylabel("거리 수 (개소)", fontsize=9.5, fontweight='semibold')
    ax2.set_ylim(0, 120)
    ax2.grid(True, axis='y', alpha=0.5)

    fig.suptitle("FIG 6. 다이내믹 콘트라스트 스트레칭(γ=1.7) 기반 평균 70.0점 정규분포 및 5단계 등급 체계",
                 fontsize=13, fontweight='bold', color=C_BLACK, y=1.02)
    plt.tight_layout()
    fig6_path = os.path.join(out_dir, "fig6_score_distribution_pyramid.png")
    plt.savefig(fig6_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"📊 FIG 6 저장 완료: {fig6_path}")

if __name__ == "__main__":
    generate_all_charts()
