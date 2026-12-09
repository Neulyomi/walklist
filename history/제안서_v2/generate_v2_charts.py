"""
generate_v2_charts.py (Round 3 Final Editorial Polish)
네이버 지도 PM 기획서 v2 및 모던 매거진 스타일 Word(.docx) 임베딩용
고해상도(300 DPI) 에디토리얼 차트 7종 생성 스크립트
- 검수 피드백 전수 반영:
  1. load_streets_df() 실측 가중합/스트레칭 직접 계산으로 FIG 6 좌우 100% 일치
  2. FIG 1 상단 pad=38 제목-범례 분리 & 북적북적 텍스트 (2.35, 0.42) 이동
  3. FIG 2 제목 간결화 & pad_inches=0.2로 우측 잘림 방지
  4. FIG 4 ylim(0.0, 0.85)로 범례-막대라벨 겹침 방지
  5. FIG 7 pad=42 제목-범례 분리, (dx, dy) 튜플 오프셋으로 문화 76점 4개 거리 분리, 남산 콜아웃 100.5 이동
"""

import os
import sys
import json
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.colors as mcolors
import seaborn as sns

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# ---------------------------------------------------------------------------
# 전역 에디토리얼 디자인 시스템 (Typography & Palette)
# ---------------------------------------------------------------------------
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = '#FFFFFF'
plt.rcParams['axes.facecolor'] = '#FFFFFF'
plt.rcParams['axes.edgecolor'] = '#CBD5E1'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['grid.color'] = '#F1F5F9'
plt.rcParams['grid.linestyle'] = '--'
plt.rcParams['grid.linewidth'] = 0.7

COLOR_INK = '#111827'        # 딥 잉크 블랙
COLOR_BODY = '#374151'       # 본문 차콜 그레이
COLOR_MUTED = '#6B7280'      # 보조 슬레이트 그레이
COLOR_LIGHT = '#9CA3AF'      # 연한 그레이
COLOR_BG_CARD = '#F8FAFC'    # 웜 화이트 배경

COLOR_NAVER = '#00B862'      # 네이버 에메랄드 그린
COLOR_ROYAL = '#2563EB'      # 로얄 블루
COLOR_AMBER = '#D97706'      # 앰버 오렌지
COLOR_ROSE = '#E11D48'       # 로즈 레드
COLOR_SLATE = '#475569'      # 다크 슬레이트

# 웹사이트 정합 5단계 등급 팔레트
GRADE_COLORS = {
    'S': '#2563EB',  # 블루
    'A': '#00B862',  # 에메랄드
    'B': '#86EFAC',  # 소프트 연초록 (테두리 #22C55E)
    'C': '#64748B',  # 슬레이트 그레이
    'D': '#94A3B8'   # 라이트 슬레이트
}

def style_axes(ax, title=None, xlabel=None, ylabel=None, title_pad=14):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#94A3B8')
    ax.spines['bottom'].set_color('#94A3B8')
    ax.tick_params(colors=COLOR_MUTED, labelsize=9.5, width=0.8)
    if title:
        ax.set_title(title, fontsize=12.5, fontweight='bold', color=COLOR_INK, loc='left', pad=title_pad)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=10, fontweight='semibold', color=COLOR_BODY, labelpad=8)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=10, fontweight='semibold', color=COLOR_BODY, labelpad=8)

def load_streets_df(regions_dir):
    records = []
    for fpath in sorted(glob.glob(os.path.join(regions_dir, "*.geojson"))):
        fname = os.path.basename(fpath)
        if fname.startswith("harvested_"):
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            for feat in data.get("features", []):
                p = feat["properties"]
                env = float(p.get("sub_score_env", 0.9))
                pop = float(p.get("sub_score_pop", 0.9))
                eve = float(p.get("sub_score_eve", 0.8))
                tra = float(p.get("sub_score_tra", 0.85))

                # 기본 국민 표준 가중치로 score_100 및 grade 직접 동기화 계산
                ws = 0.331 * env + 0.306 * pop + 0.128 * eve + 0.235 * tra
                norm_ratio = max(0.0, min(1.0, (ws - 0.82) / (0.985 - 0.82)))
                calc_score = int(round(40.0 + 55.0 * (norm_ratio ** 1.7)))

                if calc_score >= 90:
                    calc_grade = 'S'
                elif calc_score >= 80:
                    calc_grade = 'A'
                elif calc_score >= 70:
                    calc_grade = 'B'
                elif calc_score >= 60:
                    calc_grade = 'C'
                else:
                    calc_grade = 'D'

                records.append({
                    "id": p.get("id"),
                    "street_name": p.get("street_name"),
                    "province": p.get("province"),
                    "dong": p.get("dong"),
                    "width_m": p.get("width_m", 3.5),
                    "slope_pct": p.get("slope_pct", 1.0),
                    "car_control": p.get("car_control", 0.85),
                    "density_dist_m": p.get("density_dist_m", 5.0),
                    "sub_score_env": env,
                    "sub_score_pop": pop,
                    "sub_score_eve": eve,
                    "sub_score_tra": tra,
                    "score_100": calc_score,
                    "grade": calc_grade
                })
    return pd.DataFrame(records)

# ---------------------------------------------------------------------------
# FIG 1. 6~12m 골든존 가우시안 곡선 & 실측 3대 랜드마크 마커
# ---------------------------------------------------------------------------
def generate_fig1(df_streets, out_dir):
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    style_axes(ax,
               title="FIG 1. 보행자 간 평균 이격거리(d) 대비 비대칭 가우시안 만족도 함수 및 실측 거리 분포",
               xlabel="보행자 간 평균 이격거리 d (미터, m)",
               ylabel="쾌적 인구밀도 점수 (Sub_pop)",
               title_pad=38)

    d_vals = np.linspace(1.5, 16.0, 500)
    y_vals = []
    for d in d_vals:
        if 6.0 <= d <= 12.0:
            y_vals.append(1.0)
        elif d < 6.0:
            y_vals.append(np.exp(-((d - 6.0) ** 2) / (2.0 * (1.8 ** 2))))
        else:
            raw_decay = np.exp(-((d - 12.0) ** 2) / (2.0 * (6.0 ** 2)))
            y_vals.append(max(0.60, raw_decay))

    # 골든존 플래토 하이라이트
    ax.axvspan(6.0, 12.0, color='#ECFDF5', alpha=0.9, label='골든존 플래토 (6.0m ≤ d ≤ 12.0m, 만점 1.0)')
    ax.axvline(6.0, color=COLOR_NAVER, linestyle='--', linewidth=1.2, alpha=0.8)
    ax.axvline(12.0, color=COLOR_NAVER, linestyle='--', linewidth=1.2, alpha=0.8)

    # 이론 곡선
    ax.plot(d_vals, y_vals, color=COLOR_INK, linewidth=2.5, label='사다리꼴 플래토 비대칭 가우시안 모델 곡선', zorder=4)

    # 295개 거리 실측 산점도
    ax.scatter(df_streets["density_dist_m"], df_streets["sub_score_pop"],
               color='#94A3B8', alpha=0.45, s=36, edgecolors='#475569', linewidths=0.5,
               label=f'전국 295개 거리 실측 분포 ({len(df_streets)}개소)', zorder=5)

    # 3대 핵심 랜드마크 실측 마커 강조
    landmarks = [
        ("성수동 연무장길", 4.8, 0.801, "성수동 연무장길 (d=4.8m)\n'북적북적' 과밀 피로 감점 (0.801)", COLOR_ROSE, (-1.5, -0.22)),
        ("남산 둘레길 소나무숲", 5.8, 0.994, "남산 둘레길 (d=5.8m)\n'도란도란' 도심 활력 최적 (0.994)", COLOR_ROYAL, (-1.8, 0.08)),
        ("송도 센트럴파크", 7.5, 1.000, "송도 센트럴파크 (d=7.5m)\n'오순도순' 골든존 만점 (1.000)", COLOR_NAVER, (1.2, 0.08))
    ]

    for name, dx, dy, label_txt, color, (ox, oy) in landmarks:
        ax.scatter([dx], [dy], color=color, s=120, edgecolors='#FFFFFF', linewidths=2.0, zorder=7)
        ax.annotate(label_txt, xy=(dx, dy), xytext=(dx + ox, dy + oy),
                    fontsize=8.5, fontweight='bold', color=COLOR_INK,
                    bbox=dict(boxstyle='round,pad=0.35', fc='#FFFFFF', ec=color, lw=1.2, alpha=0.95),
                    arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0.15', color=color, lw=1.2),
                    zorder=8)

    # 4대 바이브 영역 텍스트 (곡선 및 x=6.0 경계선과 겹치지 않도록 좌표 최적화)
    ax.text(2.35, 0.42, "「북적북적」\n(d < 5.0m)\n과밀 감점 구간", ha='center', fontsize=8.5, color=COLOR_MUTED, fontweight='semibold')
    ax.text(4.65, 0.18, "「도란도란」\n(5.0 ≤ d < 6.5m)\n도심 적정 활력", ha='center', fontsize=8.5, color=COLOR_MUTED, fontweight='semibold')
    ax.text(8.4, 0.18, "「오순도순」\n(6.5 ≤ d < 8.5m)\n골든존 쾌적 보폭", ha='center', fontsize=8.5, color=COLOR_NAVER, fontweight='bold')
    ax.text(14.2, 0.18, "「설렁설렁」\n(d ≥ 8.5m)\n한적 사색 (하한 0.60)", ha='center', fontsize=8.5, color=COLOR_MUTED, fontweight='semibold')

    ax.set_xlim(1.5, 16.0)
    ax.set_ylim(0.10, 1.18)
    ax.grid(True, alpha=0.6)

    # 범례 상단 바깥 분리 (제목 pad=38과 완벽한 간격 분리)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, 1.02), ncol=3,
              frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1', fontsize=8.5)

    out_path = os.path.join(out_dir, "fig1_golden_zone_gaussian.png")
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ FIG 1 저장 완료: {out_path}")

# ---------------------------------------------------------------------------
# FIG 2. 전국 295개 거리 4대 보행 지표 실측 상관관계 히트맵 (우측 잘림 방지)
# ---------------------------------------------------------------------------
def generate_fig2(df_streets, out_dir):
    cols = ["sub_score_env", "sub_score_pop", "sub_score_eve", "sub_score_tra"]
    labels = ["안심 도보환경\n(Safety)", "쾌적 인구밀도\n(Density)", "로컬 콘텐츠\n(Event)", "초역세권 교통\n(Transit)"]
    corr = df_streets[cols].corr(method="pearson")

    fig, ax = plt.subplots(figsize=(7.8, 6.2))
    cmap = mcolors.LinearSegmentedColormap.from_list(
        "corr_diverging",
        ["#1E3A8A", "#3B82F6", "#F8FAFC", "#34D399", "#059669"],
        N=256
    )

    sns.heatmap(
        corr,
        annot=True,
        fmt=".3f",
        cmap=cmap,
        vmin=-0.8,
        vmax=1.0,
        center=0.0,
        linewidths=1.5,
        linecolor="#FFFFFF",
        xticklabels=labels,
        yticklabels=labels,
        annot_kws={"size": 11, "weight": "bold", "color": COLOR_INK},
        cbar_kws={"label": "피어슨 상관계수 (r)", "shrink": 0.8},
        ax=ax
    )

    style_axes(ax, title="FIG 2. 전국 295개 거리 4대 보행 지표 실측 상관관계 히트맵")
    plt.xticks(fontsize=9.5, fontweight='semibold', color=COLOR_INK, rotation=0)
    plt.yticks(fontsize=9.5, fontweight='semibold', color=COLOR_INK, rotation=0)

    out_path = os.path.join(out_dir, "fig2_subscore_correlation.png")
    plt.savefig(out_path, dpi=300, bbox_inches='tight', pad_inches=0.2)
    plt.close()
    print(f"✅ FIG 2 저장 완료: {out_path}")

# ---------------------------------------------------------------------------
# FIG 3. Nemotron 100만 건 K-Means 엘보우 & 실루엣 계수 이중 차트
# ---------------------------------------------------------------------------
def generate_fig3(km_path, out_dir):
    with open(km_path, "r", encoding="utf-8") as f:
        km_res = json.load(f)

    k_vals = [m["k"] for m in km_res["k_metrics"]]
    sse_vals = [m["sse"] / 1000.0 for m in km_res["k_metrics"]]
    sil_vals = [m["silhouette"] for m in km_res["k_metrics"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8))
    style_axes(ax1, title="K-Means 관성값(SSE) 엘보우 곡선", xlabel="군집 수 (K)", ylabel="SSE (x 1,000)")
    style_axes(ax2, title="평균 실루엣 계수 (Silhouette Score)", xlabel="군집 수 (K)", ylabel="실루엣 계수 (s)")

    ax1.plot(k_vals, sse_vals, marker='o', color=COLOR_INK, linewidth=2.2, markersize=7.5, label='Inertia (SSE)')
    ax1.axvline(3, color=COLOR_ROYAL, linestyle='--', linewidth=1.5, alpha=0.85, label='최적 엘보우 (K=3)')
    ax1.scatter([3], [sse_vals[1]], color=COLOR_ROYAL, s=120, zorder=6)
    ax1.annotate(f"K=3 최대 변곡점\n(SSE={sse_vals[1]:.1f}k, Δ=-143.6k)",
                 xy=(3, sse_vals[1]), xytext=(3.3, sse_vals[1] + 50),
                 fontsize=8.5, fontweight='bold', color=COLOR_ROYAL,
                 bbox=dict(boxstyle='round,pad=0.35', fc='#FFFFFF', ec=COLOR_ROYAL, lw=1.0),
                 arrowprops=dict(arrowstyle='->', color=COLOR_ROYAL, lw=1.2))
    ax1.set_xticks(k_vals)
    ax1.grid(True, alpha=0.5)
    ax1.legend(loc='upper right', fontsize=8.5)

    bar_colors = [COLOR_MUTED if k != 3 else COLOR_NAVER for k in k_vals]
    bars = ax2.bar(k_vals, sil_vals, color=bar_colors, width=0.52, edgecolor='#FFFFFF', linewidth=1.0)
    ax2.axhline(sil_vals[1], color=COLOR_NAVER, linestyle=':', linewidth=1.2, alpha=0.8)
    for bar, s in zip(bars, sil_vals):
        ax2.text(bar.get_x() + bar.get_width()/2.0, s + 0.007, f"{s:.4f}",
                 ha='center', va='bottom', fontsize=8.5, fontweight='bold', color=COLOR_INK,
                 bbox=dict(boxstyle='round,pad=0.10', fc='#FFFFFF', ec='none', alpha=0.88))
    ax2.set_ylim(0.20, 0.36)
    ax2.grid(True, alpha=0.5, axis='y')

    fig.suptitle("FIG 3. NVIDIA Nemotron 100만 건 K-Means 최적 군집 수(K=3) 도출 검증", fontsize=13, fontweight='bold', color=COLOR_INK, y=1.02)
    out_path = os.path.join(out_dir, "fig3_nemotron_elbow_silhouette.png")
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ FIG 3 저장 완료: {out_path}")

# ---------------------------------------------------------------------------
# FIG 4. 3대 보행 클러스터 선호 프로파일 (범례 겹침 방지 ylim 확장)
# ---------------------------------------------------------------------------
def generate_fig4(km_path, out_dir):
    with open(km_path, "r", encoding="utf-8") as f:
        km_res = json.load(f)

    clusters = km_res["clusters"]
    feats = ["자연·사색 선호", "도심 상권 선호", "가족·안전 선호", "대중교통 선호"]
    v0 = [clusters[0]["feat_nature"], clusters[0]["feat_urban"], clusters[0]["feat_family_safe"], clusters[0]["feat_transit"]]
    v1 = [clusters[1]["feat_nature"], clusters[1]["feat_urban"], clusters[1]["feat_family_safe"], clusters[1]["feat_transit"]]
    v2 = [clusters[2]["feat_nature"], clusters[2]["feat_urban"], clusters[2]["feat_family_safe"], clusters[2]["feat_transit"]]

    x = np.arange(len(feats))
    width = 0.25

    fig, ax = plt.subplots(figsize=(10.0, 5.2))
    style_axes(ax,
               title="FIG 4. 100만 페르소나 3대 군집별 라이프스타일 잠재 선호 벡터 프로파일 비교",
               xlabel="보행 및 여가 라이프스타일 도메인 선호 축",
               ylabel="정규화 선호 강도 (0.0 ~ 1.0)")

    r0 = ax.bar(x - width, v0, width, label='Cluster 0 (조용히 힐링하기: 34.1만명, 34.1%)', color=COLOR_ROYAL, edgecolor='#FFFFFF', linewidth=1.0)
    r1 = ax.bar(x, v1, width, label='Cluster 1 (편하게 마실가기: 31.4만명, 31.4%)', color=COLOR_NAVER, edgecolor='#FFFFFF', linewidth=1.0)
    r2 = ax.bar(x + width, v2, width, label='Cluster 2 (문화생활도 중요해: 34.6만명, 34.6%)', color=COLOR_AMBER, edgecolor='#FFFFFF', linewidth=1.0)

    for rects in [r0, r1, r2]:
        for rect in rects:
            h = rect.get_height()
            ax.text(rect.get_x() + rect.get_width()/2.0, h + 0.012, f"{h:.3f}", ha='center', va='bottom', fontsize=8.5, fontweight='bold', color=COLOR_INK)

    ax.set_xticks(x)
    ax.set_xticklabels(feats, fontsize=10, fontweight='semibold')
    ax.set_ylim(0.0, 0.85)  # 상단 공간 확장으로 범례와 막대 라벨 겹침 방지
    ax.grid(True, alpha=0.5, axis='y')
    ax.legend(loc='upper right', frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1', fontsize=8.8)

    out_path = os.path.join(out_dir, "fig4_persona_clusters_profile.png")
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ FIG 4 저장 완료: {out_path}")

# ---------------------------------------------------------------------------
# FIG 5. 4종 프리셋 Group AHP 가중치 누적 가로 막대 차트
# ---------------------------------------------------------------------------
def generate_fig5(ahp_path, out_dir):
    with open(ahp_path, "r", encoding="utf-8") as f:
        ahp_data = json.load(f)

    presets = [
        "전체 추천 (국민 표준 밸런스)\n[CR 검증 완료]",
        "조용히 힐링하기\n(CR = 0.0342 < 0.10)",
        "편하게 마실가기\n(CR = 0.0802 < 0.10)",
        "문화생활도 중요해\n(CR = 0.0050 < 0.10)"
    ]

    w_default = [33.1, 30.6, 12.8, 23.5]
    w_heal = ahp_data["clusters"]["0"]["weights_pct"]   # [25.0, 52.5, 6.5, 16.0]
    w_live = ahp_data["clusters"]["1"]["weights_pct"]   # [56.7, 26.3, 4.6, 12.4]
    w_cult = ahp_data["clusters"]["2"]["weights_pct"]   # [19.7, 12.8, 26.3, 41.2]

    data = np.array([w_default, w_heal, w_live, w_cult])
    presets = presets[::-1]
    data = data[::-1]

    sub_colors = [COLOR_ROYAL, COLOR_NAVER, COLOR_AMBER, COLOR_SLATE]
    sub_names = ["안심 도보환경 (Safety)", "쾌적 인구밀도 (Density)", "로컬 콘텐츠·이벤트 (Event)", "초역세권 대중교통 (Transit)"]

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    style_axes(ax,
               title="FIG 5. 4종 프리셋(전체 추천 + 3대 보행 무드) Group AHP 산출 가중치 배분 구조",
               xlabel="가중치 배분 비율 (%)")

    y_pos = np.arange(len(presets))
    left = np.zeros(len(presets))

    for i in range(4):
        vals = data[:, i]
        bars = ax.barh(y_pos, vals, left=left, height=0.55, color=sub_colors[i], label=sub_names[i], edgecolor='#FFFFFF', linewidth=1.2)
        for bar, val, cum in zip(bars, vals, left):
            cx = cum + val/2.0
            cy = bar.get_y() + bar.get_height()/2.0
            if val >= 7.0:
                ax.text(cx, cy, f"{val:.1f}%", ha='center', va='center', color='#FFFFFF', fontsize=9.0, fontweight='bold')
            else:
                ax.text(cx, cy, f"{val:.1f}%", ha='center', va='center', color='#FFFFFF', fontsize=7.8, fontweight='bold')
        left += vals

    ax.set_yticks(y_pos)
    ax.set_yticklabels(presets, fontsize=9.5, fontweight='semibold', color=COLOR_INK)
    ax.set_xlim(0, 100)
    ax.grid(True, alpha=0.5, axis='x')
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.24), ncol=4, frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1', fontsize=8.5)

    out_path = os.path.join(out_dir, "fig5_group_ahp_weights.png")
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ FIG 5 저장 완료: {out_path}")

# ---------------------------------------------------------------------------
# FIG 6. 전국 295개 거리 종합 점수 분포 & 5단계 등급 피라미드 (실측 동기화)
# ---------------------------------------------------------------------------
def generate_fig6(df_streets, out_dir):
    total_cnt = len(df_streets)
    tier_counts = df_streets["grade"].value_counts().to_dict()
    tiers = {t: int(tier_counts.get(t, 0)) for t in ['S', 'A', 'B', 'C', 'D']}
    tiers_pct = {t: round(tiers[t] / total_cnt * 100.0, 1) for t in ['S', 'A', 'B', 'C', 'D']}
    avg_score = float(df_streets["score_100"].mean())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 5.0), gridspec_kw={'width_ratios': [1.3, 1.0], 'wspace': 0.35})

    # 좌측: 5점 단위 고정 구간 bins
    style_axes(ax1, title="전국 295개 거리 종합 점수 분포 (평균 70.3점, γ=1.7 스트레칭)",
               xlabel="종합 보행 점수 (Score 100)", ylabel="거리 개소 수 (개)")

    fixed_bins = np.arange(40, 100, 5)
    n, bins, patches_list = ax1.hist(df_streets["score_100"], bins=fixed_bins, color='#CBD5E1', edgecolor='#FFFFFF', linewidth=1.0)
    for p, b_left in zip(patches_list, bins[:-1]):
        if b_left >= 90:
            p.set_facecolor(GRADE_COLORS['S'])
        elif b_left >= 80:
            p.set_facecolor(GRADE_COLORS['A'])
        elif b_left >= 70:
            p.set_facecolor(GRADE_COLORS['B'])
            p.set_edgecolor('#22C55E')
        elif b_left >= 60:
            p.set_facecolor(GRADE_COLORS['C'])
        else:
            p.set_facecolor(GRADE_COLORS['D'])

    ax1.axvline(avg_score, color=COLOR_ROSE, linestyle='--', linewidth=1.8, label=f'전국 평균 점수: {avg_score:.1f}점')
    ax1.grid(True, alpha=0.5)
    ax1.legend(loc='upper left', fontsize=9.0)

    # 우측: 5단계 등급 피라미드 가로 막대
    style_axes(ax2, title="5단계 등급 피라미드 분포 (전체 추천 기준)", xlabel="보유 개소 수 (개)")

    tier_order = ['D', 'C', 'B', 'A', 'S']
    tier_labels = [
        "D등급 (<60점)",
        "C등급 (60~69점)",
        "B등급 (70~79점)",
        "A등급 (80~89점)",
        "S등급 (90~95점)"
    ]
    counts = [tiers[t] for t in tier_order]
    bar_cols = [GRADE_COLORS[t] for t in tier_order]
    edge_cols = ['#22C55E' if t == 'B' else '#FFFFFF' for t in tier_order]

    bars = ax2.barh(tier_order, counts, color=bar_cols, height=0.55, edgecolor=edge_cols, linewidth=1.2)
    for bar, t, c in zip(bars, tier_order, counts):
        pct = tiers_pct[t]
        ax2.text(bar.get_width() + 2.5, bar.get_y() + bar.get_height()/2.0, f"{c}개소 ({pct:.1f}%)",
                 ha='left', va='center', fontsize=9.0, fontweight='bold', color=COLOR_INK)

    ax2.set_yticks(np.arange(len(tier_order)))
    ax2.set_yticklabels(tier_labels, fontsize=9.5, fontweight='semibold')
    ax2.set_xlim(0, 118)
    ax2.grid(True, alpha=0.5, axis='x')

    fig.suptitle("FIG 6. 전국 295개 거리 종합 점수 분포 및 5단계 등급 피라미드 (실측 엔진 기준)",
                 fontsize=13, fontweight='bold', color=COLOR_INK, y=1.02)
    out_path = os.path.join(out_dir, "fig6_score_tier_distribution.png")
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ FIG 6 저장 완료: {out_path}")

# ---------------------------------------------------------------------------
# FIG 7. [신규 킬러 차트] 대표 거리 5곳 무드 전환 다이내믹 스윙 (라벨 겹침 제로화)
# ---------------------------------------------------------------------------
def generate_fig7(out_dir):
    # 5대 대표 거리 케이스 스터디 (정밀 튜플 오프셋)
    cases = [
        {
            "name": "송도 센트럴파크",
            "tag": "전국 1위 웰빙 수변길",
            "scores": [95, 95, 95, 88],
            "grades": ['S', 'S', 'S', 'A'],
            "color": '#2563EB', # 로얄블루
            "xy_offsets": [(0, 11), (0, 11), (0, 11), (0, 11)]
        },
        {
            "name": "남산 둘레길 소나무숲",
            "tag": "도심 힐링 숲길",
            "scores": [83, 90, 94, 69],
            "grades": ['A', 'S', 'S', 'C'],
            "color": '#059669', # 에메랄드 그린
            "xy_offsets": [(0, 11), (0, -16), (0, -16), (0, -16)]  # 힐링 90S 아래, 문화 69C 아래
        },
        {
            "name": "연남동 경의선 숲길",
            "tag": "연트럴파크 선형공원",
            "scores": [73, 62, 80, 79],
            "grades": ['B', 'C', 'A', 'B'],
            "color": '#D97706', # 앰버 오렌지
            "xy_offsets": [(0, 12), (0, 12), (0, 12), (0, 12)]
        },
        {
            "name": "덕수궁 돌담길",
            "tag": "고궁 돌담 산책로",
            "scores": [72, 62, 80, 76],
            "grades": ['B', 'C', 'A', 'B'],
            "color": '#475569', # 슬레이트 그레이
            "xy_offsets": [(0, -16), (0, -16), (0, -16), (16, 7)]   # 문화 76B 우측 상단 배치
        },
        {
            "name": "성수동 연무장길",
            "tag": "트렌드 팝업 골목",
            "scores": [61, 49, 61, 76],
            "grades": ['C', 'D', 'C', 'B'],
            "color": '#E11D48', # 로즈 레드
            "xy_offsets": [(0, -16), (0, -16), (0, -16), (16, -11)]  # 문화 76B 우측 하단 배치
        }
    ]

    preset_names = ["전체 추천\n(Default)", "조용히 힐링하기\n(Healing)", "편하게 마실가기\n(Living)", "문화생활도 중요해\n(Culture)"]
    x = np.arange(len(preset_names))

    fig, ax = plt.subplots(figsize=(11.5, 6.6))
    style_axes(ax,
               title="FIG 7. 보행 목적(무드) 전환에 따른 주요 거리별 점수·등급 다이내믹 스윙 케이스 스터디",
               xlabel="보행 목적 프리셋 (Preset)",
               ylabel="산출 보행 점수 (Score 100)",
               title_pad=64)

    # 등급 배경 밴드
    ax.axhspan(90, 106, color='#EFF6FF', alpha=0.7)
    ax.axhspan(80, 90, color='#ECFDF5', alpha=0.7)
    ax.axhspan(70, 80, color='#F0FDF4', alpha=0.7)
    ax.axhspan(60, 70, color='#F8FAFC', alpha=0.7)
    ax.axhspan(40, 60, color='#EEF2F6', alpha=0.85)

    # 등급 가이드 우측 텍스트
    ax.text(3.52, 96, "S등급 (90~95)", fontsize=8.5, color='#2563EB', fontweight='bold', va='center')
    ax.text(3.52, 85, "A등급 (80~89)", fontsize=8.5, color='#00B862', fontweight='bold', va='center')
    ax.text(3.52, 75, "B등급 (70~79)", fontsize=8.5, color='#22C55E', fontweight='bold', va='center')
    ax.text(3.52, 65, "C등급 (60~69)", fontsize=8.5, color='#64748B', fontweight='bold', va='center')
    ax.text(3.52, 50, "D등급 (<60)", fontsize=8.5, color='#94A3B8', fontweight='bold', va='center')

    for c in cases:
        y = c["scores"]
        col = c["color"]
        ax.plot(x, y, marker='o', markersize=8, linewidth=2.4, color=col, label=f"{c['name']} ({c['tag']})", zorder=6)

        for px, py, g, (dx_pt, dy_pt) in zip(x, y, c["grades"], c["xy_offsets"]):
            ax.scatter([px], [py], s=65, color=col, edgecolors='#FFFFFF', linewidths=1.2, zorder=7)
            va_align = 'bottom' if dy_pt > 0 else ('top' if dy_pt < 0 else 'center')
            ha_align = 'left' if dx_pt > 0 else ('right' if dx_pt < 0 else 'center')
            ax.annotate(f"{py}점({g})", xy=(px, py), xytext=(dx_pt, dy_pt), textcoords='offset points',
                        ha=ha_align, va=va_align, fontsize=8.5, fontweight='bold', color=col,
                        bbox=dict(boxstyle='round,pad=0.2', fc='#FFFFFF', ec=col, lw=0.6, alpha=0.92),
                        zorder=8)

    # 콜아웃 주석 박스 2개
    ax.annotate("성수동 연무장길: 팝업·문화 가중치로 +27점 대역전 (49점 D → 76점 B)",
                xy=(3, 76), xytext=(1.8, 52),
                fontsize=8.5, fontweight='bold', color='#E11D48',
                bbox=dict(boxstyle='round,pad=0.35', fc='#FFFFFF', ec='#E11D48', lw=1.2),
                arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=-0.15', color='#E11D48', lw=1.2), zorder=9)

    ax.annotate("남산 둘레길: 힐링 90점(S, 서울 유일) · 마실 94점(S, 서울 1위)",
                xy=(1.03, 90.2), xytext=(1.55, 101.2), ha='center',
                fontsize=8.5, fontweight='bold', color='#059669',
                bbox=dict(boxstyle='round,pad=0.35', fc='#FFFFFF', ec='#059669', lw=1.2),
                arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=-0.18', color='#059669', lw=1.2), zorder=9)

    ax.set_xticks(x)
    ax.set_xticklabels(preset_names, fontsize=10, fontweight='bold', color=COLOR_INK)
    ax.set_xlim(-0.30, 3.75)
    ax.set_ylim(42, 106)
    ax.grid(True, alpha=0.5)

    ax.legend(loc='lower center', bbox_to_anchor=(0.5, 1.02), ncol=3,
              frameon=True, facecolor='#FFFFFF', edgecolor='#CBD5E1', fontsize=8.8)

    out_path = os.path.join(out_dir, "fig7_preset_rank_shift_case.png")
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✅ FIG 7 저장 완료: {out_path}")

# ---------------------------------------------------------------------------
# 메인 실행부
# ---------------------------------------------------------------------------
def main():
    base_dir = os.path.dirname(__file__)
    regions_dir = os.path.abspath(os.path.join(base_dir, "..", "data", "regions"))
    out_dir = os.path.abspath(os.path.join(base_dir, "assets"))
    os.makedirs(out_dir, exist_ok=True)

    km_path = os.path.abspath(os.path.join(base_dir, "..", "proposal_portfolio", "kmeans_clustering_result.json"))
    ahp_path = os.path.abspath(os.path.join(base_dir, "..", "proposal_portfolio", "ahp_results.json"))

    print(f"📊 [WalkList v2.2 Final Polish] 차트 7종 정밀 재생성 시작...")
    df_streets = load_streets_df(regions_dir)
    print(f"📂 실측 전국 산책 거리 로드 및 점수 동기화 완료: {len(df_streets)}개소")

    generate_fig1(df_streets, out_dir)
    generate_fig2(df_streets, out_dir)
    generate_fig3(km_path, out_dir)
    generate_fig4(km_path, out_dir)
    generate_fig5(ahp_path, out_dir)
    generate_fig6(df_streets, out_dir)
    generate_fig7(out_dir)

    print(f"🎉 모든 차트 7종이 성공적으로 갱신되었습니다: {out_dir}")

if __name__ == "__main__":
    main()
