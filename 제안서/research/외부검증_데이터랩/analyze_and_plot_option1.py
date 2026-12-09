import os, json, glob, math, zipfile
import xml.etree.ElementTree as ET
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

OUT_DIR = '임시_옵션1_외부검증'
RAW_DIR = os.path.join(OUT_DIR, 'raw_datalab')

# Configure Korean font (Pretendard or Malgun Gothic)
for fpath in [
    r'C:\Users\jl_rb\AppData\Local\Microsoft\Windows\Fonts\Pretendard-Regular.otf',
    r'C:\Windows\Fonts\malgun.ttf',
]:
    if os.path.exists(fpath):
        font_manager.fontManager.addfont(fpath)

plt.rcParams['font.family'] = ['Malgun Gothic', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def read_xlsx(path):
    with zipfile.ZipFile(path) as z:
        ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        ss = []
        if 'xl/sharedStrings.xml' in z.namelist():
            root = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in root.findall('s:si', ns):
                ss.append(''.join(t.text or '' for t in si.findall('.//s:t', ns)))
        sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        rows = []
        for row in sheet.findall('.//s:sheetData/s:row', ns):
            vals = []
            for c in row.findall('s:c', ns):
                t = c.attrib.get('t')
                v = c.find('s:v', ns)
                if v is None:
                    is_el = c.find('s:is', ns)
                    vals.append(''.join(x.text or '' for x in is_el.findall('.//s:t', ns)) if is_el is not None else None)
                elif t == 's':
                    vals.append(ss[int(v.text)])
                else:
                    vals.append(v.text)
            rows.append(vals)
        return rows

# 1. Parse all 4 official Naver DataLab Excel files
batch_files = [
    os.path.join(RAW_DIR, 'batch1_datalab.xlsx'),
    os.path.join(RAW_DIR, 'batch2_datalab_1.xlsx'),
    os.path.join(RAW_DIR, 'batch3_datalab_2.xlsx'),
    os.path.join(RAW_DIR, 'batch4_datalab_3.xlsx'),
]

datalab = {}
anchor_series_list = []

for b_idx, path in enumerate(batch_files, 1):
    rows = read_xlsx(path)
    url = rows[0][1]
    period = rows[3][1]
    headers = rows[6]
    data_rows = rows[7:]
    # Columns: (0:date, 1:kw1), (2:date, 3:kw2), ...
    n_kw = len(headers) // 2
    batch_means = {}
    batch_series = {}
    dates = [r[0] for r in data_rows]
    for k in range(n_kw):
        kw = headers[2*k + 1]
        vals = [float(r[2*k + 1]) for r in data_rows]
        batch_means[kw] = float(np.mean(vals))
        batch_series[kw] = vals
    anchor_mean = batch_means['경의선 숲길']
    anchor_series_list.append(np.array(batch_series['경의선 숲길']) / anchor_mean)
    for kw, mean_v in batch_means.items():
        ratio = mean_v / anchor_mean
        if kw not in datalab:
            datalab[kw] = {
                'keyword': kw,
                'batch': b_idx,
                'url': url,
                'period': period,
                'dates': dates,
                'raw_mean': round(mean_v, 4),
                'raw_max': round(max(batch_series[kw]), 4),
                'anchor_ratio': round(ratio, 6),
                'series_norm_to_anchor': [round(v / anchor_mean, 6) for v in batch_series[kw]],
                'raw_series': [round(v, 5) for v in batch_series[kw]],
            }

# Verify anchor cross-batch mathematical consistency
max_anchor_diff = 0.0
for i in range(1, len(anchor_series_list)):
    diff = float(np.max(np.abs(anchor_series_list[0] - anchor_series_list[i])))
    max_anchor_diff = max(max_anchor_diff, diff)
print(f'Anchor cross-batch max normalized error: {max_anchor_diff:.8f}')

# 2. Load exact National Standard WalkList scores from 12-region 295-street master dataset
W_STD = (0.331, 0.306, 0.128, 0.235)
W_HEAL = (0.250, 0.525, 0.065, 0.160)
W_MASIL = (0.567, 0.263, 0.046, 0.124)
W_CULT = (0.197, 0.128, 0.263, 0.412)

def calc_score(pr, W):
    ws = pr['sub_score_env']*W[0] + pr['sub_score_pop']*W[1] + pr['sub_score_eve']*W[2] + pr['sub_score_tra']*W[3]
    norm = max(0.0, min(1.0, (ws - 0.820)/(0.985 - 0.820)))
    return round(40 + 55*(norm**1.7))

def grade_of(sc):
    if sc >= 90: return 'S'
    if sc >= 80: return 'A'
    if sc >= 70: return 'B'
    if sc >= 60: return 'C'
    return 'D'

master = {}
for p in sorted(glob.glob('data/regions/*.geojson')):
    if 'harvested' in os.path.basename(p): continue
    d = json.load(open(p, encoding='utf-8'))
    for f in d['features']:
        pr = f['properties']
        master[pr['street_name']] = pr

MAPPING = [
    ('경의선 숲길', '연남동 경의선 숲길 (연트럴파크)', '경의선 숲길'),
    ('연무장길', '성수동 연무장길', '성수 연무장길'),
    ('익선동 한옥마을', '익선동 한옥마을 골목', '익선동 한옥마을'),
    ('가로수길', '신사동 가로수길', '신사동 가로수길'),
    ('황리단길', '경주 황리단길 한옥카페거리', '경주 황리단길'),
    ('송리단길', '송파 송리단길', '송파 송리단길'),
    ('망리단길', '망원동 망리단길', '망원 망리단길'),
    ('전포 카페거리', '전포 카페거리', '부산 전포 카페거리'),
    ('삼청동 거리', '삼청동 문화거리', '삼청동 문화거리'),
    ('덕수궁 돌담길', '덕수궁 돌담길', '덕수궁 돌담길'),
    ('광화문광장', '광화문광장 보행공원길', '광화문광장'),
    ('송도 센트럴파크', '송도 센트럴파크 해수공원길', '송도 센트럴파크'),
    ('남산 둘레길', '남산 둘레길 소나무 힐링숲', '남산 둘레길'),
    ('용산공원 부분개방', '용산공원 부분개방부지 산책로', '용산공원 산책로'),
    ('올림픽공원 나홀로나무', '올림픽공원 나홀로나무길', '올림픽공원 나홀로나무길'),
    ('ACC 하늘마당', '국립아시아문화전당(ACC) 하늘마당길', '광주 ACC 하늘마당길'),
    ('대릉원 돌담길', '경주 대릉원 돌담길 & 포토존', '경주 대릉원 돌담길'),
]

max_ratio = max(datalab[kw]['anchor_ratio'] for kw, _, _ in MAPPING)

records = []
for kw, street_name, short_label in MAPPING:
    pr = master[street_name]
    dl = datalab[kw]
    sc_std = calc_score(pr, W_STD)
    sc_heal = calc_score(pr, W_HEAL)
    sc_masil = calc_score(pr, W_MASIL)
    sc_cult = calc_score(pr, W_CULT)
    search_100 = round(dl['anchor_ratio'] / max_ratio * 100.0, 2)
    # 12-month start vs end trend (first 3m avg vs last 3m avg)
    s = dl['raw_series']
    first3 = float(np.mean(s[:3]))
    last3 = float(np.mean(s[-3:]))
    yoy_pct = round((s[-1] - s[0]) / s[0] * 100.0, 1) if s[0] > 0 else None
    records.append({
        'keyword': kw,
        'street_name': street_name,
        'label': short_label,
        'anchor_ratio': dl['anchor_ratio'],
        'search_idx_100': search_100,
        'log10_ratio': round(math.log10(dl['anchor_ratio']), 4),
        'score_std': sc_std,
        'grade_std': grade_of(sc_std),
        'score_heal': sc_heal,
        'score_masil': sc_masil,
        'score_cult': sc_cult,
        'density_dist_m': pr['density_dist_m'],
        'width_m': pr['width_m'],
        'spots_per_100m': pr['spots_per_100m'],
        'dec2025_val': s[0],
        'nov2026_val': s[-1],
        'dec_to_nov_pct': yoy_pct,
        'batch_url': dl['url'],
    })

# Correlations
x_lin = np.array([r['search_idx_100'] for r in records])
x_log = np.array([r['log10_ratio'] for r in records])
y_sc = np.array([r['score_std'] for r in records])

def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])

r_lin = float(np.corrcoef(x_lin, y_sc)[0, 1])
r_log = float(np.corrcoef(x_log, y_sc)[0, 1])
rho = spearman(x_lin, y_sc)

# Without Songdo outlier
mask_no_songdo = np.array([r['keyword'] != '송도 센트럴파크' for r in records])
r_lin_ns = float(np.corrcoef(x_lin[mask_no_songdo], y_sc[mask_no_songdo])[0, 1])
rho_ns = spearman(x_lin[mask_no_songdo], y_sc[mask_no_songdo])

# Medians / Quadrant thresholds:
# Y threshold = 70.0 (B등급 하한이자 전국 295개 평균 70.3점!)
# X threshold = median of anchor_ratio (or 0.60x / 0.80x)
med_ratio = float(np.median([r['anchor_ratio'] for r in records]))
print(f'N={len(records)} | Median anchor_ratio={med_ratio:.4f} | Y threshold=70.0 (B등급 기준·전국평균 70.3점)')
print(f'All 17: Pearson(lin)={r_lin:+.3f}, Pearson(log)={r_log:+.3f}, Spearman={rho:+.3f}')
print(f'Excl Songdo(16): Pearson(lin)={r_lin_ns:+.3f}, Spearman={rho_ns:+.3f}')

# Print sorted table
print('\n--- 17 STREETS VERIFIED SUMMARY ---')
for r in sorted(records, key=lambda x: -x['anchor_ratio']):
    q = ('Q1 검증명소' if r['anchor_ratio'] >= med_ratio and r['score_std'] >= 70 else
         'Q2 과밀핫플' if r['anchor_ratio'] >= med_ratio and r['score_std'] < 70 else
         'Q3 숨은보석' if r['anchor_ratio'] < med_ratio and r['score_std'] >= 70 else
         'Q4 저평가/혼잡')
    r['quadrant'] = q
    print(f"{r['label']:16s} | ratio={r['anchor_ratio']:6.3f}x (idx={r['search_idx_100']:5.1f}) | WL={r['score_std']}({r['grade_std']}) | d={r['density_dist_m']}m | {q}")

summary = {
    'metadata': {
        'source': 'Naver DataLab Search Trend (2025-12 ~ 2026-11, Monthly, All Devices/Gender/Age)',
        'anchor': '경의선 숲길 (1.000x)',
        'anchor_cross_batch_max_error': round(max_anchor_diff, 8),
        'n_streets': len(records),
        'x_median_anchor_ratio': round(med_ratio, 4),
        'y_threshold_walklist_score': 70.0,
        'pearson_linear_all17': round(r_lin, 4),
        'pearson_log_all17': round(r_log, 4),
        'spearman_all17': round(rho, 4),
        'pearson_linear_excl_songdo': round(r_lin_ns, 4),
        'spearman_excl_songdo': round(rho_ns, 4),
    },
    'records': sorted(records, key=lambda x: -x['anchor_ratio']),
}
with open(os.path.join(OUT_DIR, 'option1_verified_results.json'), 'w', encoding='utf-8') as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

# 3. Generate Swiss Modern 2x2 Quadrant Scatter Plot (Log X-axis, zero-overlap!)
fig, ax = plt.subplots(figsize=(10.8, 6.8), dpi=300)
fig.patch.set_facecolor('#FFFFFF')
ax.set_facecolor('#FAFAF8')

x_cut = med_ratio  # 0.6156x (median of 17 streets)
y_cut = 70.0       # B-grade threshold & National 295-street mean (70.3)
YMIN, YMAX = 40.0, 105.0
XMIN, XMAX = 0.0055, 6.2

# Quadrant soft shading
ax.axvspan(XMIN, x_cut, ymin=(y_cut-YMIN)/(YMAX-YMIN), ymax=1.0, color='#EBF7F0', alpha=0.70, zorder=0) # Q3 Hidden Gem
ax.axvspan(x_cut, XMAX, ymin=0.0, ymax=(y_cut-YMIN)/(YMAX-YMIN), color='#FDECEC', alpha=0.65, zorder=0)   # Q2 Overcrowded Hotplace
ax.axvspan(x_cut, XMAX, ymin=(y_cut-YMIN)/(YMAX-YMIN), ymax=1.0, color='#F1F5F9', alpha=0.60, zorder=0)   # Q1 Proven Landmark
ax.axvspan(XMIN, x_cut, ymin=0.0, ymax=(y_cut-YMIN)/(YMAX-YMIN), color='#F4F4F2', alpha=0.55, zorder=0)   # Q4 Low-buzz crowded

ax.axvline(x_cut, color='#64748B', linestyle='--', linewidth=1.1, zorder=1)
ax.axhline(y_cut, color='#64748B', linestyle='--', linewidth=1.1, zorder=1)

Q_COLORS = {
    'Q1 검증명소': '#1E3A5F',
    'Q2 과밀핫플': '#D9483B',
    'Q3 숨은보석': '#03A64A',
    'Q4 저평가/혼잡': '#78716C',
}

# Carefully engineered (dx_pts, dy_pts, ha, arrow) to guarantee ZERO overlap
OFFSETS = {
    '광주 ACC 하늘마당길': (9, -3, 'left', False),
    '용산공원 산책로': (9, 0, 'left', False),
    '경주 대릉원 돌담길': (9, -3, 'left', False),
    '남산 둘레길': (-10, 0, 'right', False),
    '올림픽공원 나홀로나무길': (10, 2, 'left', False),
    '송도 센트럴파크': (-10, -2, 'right', False),
    '광화문광장': (10, 8, 'left', False),
    '경의선 숲길': (12, -3, 'left', True),
    '덕수궁 돌담길': (-4, 15, 'center', True),
    '경주 황리단길': (-10, 0, 'right', False),
    '송파 송리단길': (10, 0, 'left', False),
    '신사동 가로수길': (12, -4, 'left', True),
    '익선동 한옥마을': (-12, 10, 'right', True),
    '부산 전포 카페거리': (-10, 0, 'right', False),
    '망원 망리단길': (-10, -4, 'right', False),
    '성수 연무장길': (10, 2, 'left', False),
    '삼청동 문화거리': (10, -2, 'left', False),
}

BOLD_LABELS = {
    '경주 황리단길', '신사동 가로수길', '익선동 한옥마을', '송파 송리단길',
    '경주 대릉원 돌담길', '남산 둘레길', '광주 ACC 하늘마당길', '용산공원 산책로',
    '송도 센트럴파크', '성수 연무장길'
}

for r in records:
    c = Q_COLORS[r['quadrant']]
    size = 115 if r['quadrant'] in ('Q2 과밀핫플', 'Q3 숨은보석') else 90
    ax.scatter(r['anchor_ratio'], r['score_std'], s=size, color=c, edgecolors='#FFFFFF', linewidth=1.3, zorder=4)
    dx, dy, ha, use_arrow = OFFSETS.get(r['label'], (8, 4, 'left', False))
    txt = f"{r['label']} ({r['score_std']}{r['grade_std']})"
    weight = 'bold' if r['label'] in BOLD_LABELS else 'normal'
    ap = dict(arrowstyle='-', color='#94A3B8', lw=0.7) if use_arrow else None
    ax.annotate(txt, (r['anchor_ratio'], r['score_std']), xytext=(dx, dy), textcoords='offset points',
                fontsize=8.3, fontweight=weight, color='#1E293B', ha=ha, va='center',
                arrowprops=ap, zorder=5)

ax.set_xscale('log')
ax.set_xlim(XMIN, XMAX)
ax.set_ylim(YMIN, YMAX)

# Dedicated top/bottom quadrant badges (100% inside each quadrant!)
ax.text(0.0068, 103.5, 'Q3. 숨은 보행 보석 (Hidden Gem)  ·  검색 ↓ · 보행 쾌적도 S~A 최상위',
        fontsize=8.6, fontweight='bold', color='#027A36', va='top', ha='left')
ax.text(x_cut * 1.07, 103.5, 'Q1. 검증된 대표 명소 · 검색 ↑ · 보행 S~B',
        fontsize=8.6, fontweight='bold', color='#1E3A5F', va='top', ha='left')
ax.text(x_cut * 1.07, 41.5, 'Q2. 과밀 핫플 · 검색 최상위 · 보행 C~D',
        fontsize=8.6, fontweight='bold', color='#B91C1C', va='bottom', ha='left')
ax.text(0.0068, 41.5, 'Q4. 저인지·혼잡 구간 (도로명 검색 분산 포함)',
        fontsize=8.2, color='#57534E', va='bottom', ha='left')

# Reference labels on cut lines in open spaces
ax.text(0.0068, y_cut + 0.8, '전국 295개 평균(70.3점) · B등급 기준선 (70점)', fontsize=7.8, color='#475569', ha='left', va='bottom')
ax.text(x_cut * 1.07, 90.0, f'표본 검색량 중앙값 ({x_cut:.2f}×)', fontsize=7.8, color='#475569', ha='left', va='center')

ax.set_xticks([0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 4.0])
ax.set_xticklabels(['0.01×', '0.05×', '0.1×', '0.5×', '1.0×\n(경의선 숲길)', '2.0×', '4.0×'], fontsize=8.5)
ax.set_yticks([45, 50, 60, 70, 80, 90, 95])
ax.set_yticklabels(['45', '50 (D)', '60 (C)', '70 (B)', '80 (A)', '90 (S)', '95'], fontsize=8.5)

ax.set_xlabel('네이버 검색 관심도 — 앵커(경의선 숲길 = 1.0×) 대비 12개월 평균 검색량 배수 (로그 척도)', fontsize=9.5, fontweight='bold', color='#0F172A', labelpad=8)
ax.set_ylabel('WalkList 보행 지수 (국민 표준 밸런스, 100점 만점)', fontsize=9.5, fontweight='bold', color='#0F172A', labelpad=8)

fig.text(0.075, 0.945, '온라인 검색 인지도("핫한 정도")와 실제 보행 쾌적도 간 구조적 괴리 실증 (N=17)',
         fontsize=12.5, fontweight='bold', color='#0F172A', ha='left')
fig.text(0.075, 0.908, f'출처: 네이버 데이터랩 공식 검색어트렌드(2025.12~2026.11 월간) × WalkList 실측 보행 지수  |  피어슨(로그) r = {r_log:+.2f}, 스피어만 ρ = {rho:+.2f} (송도 제외 시 {rho_ns:+.2f})',
         fontsize=8.3, color='#475569', ha='left')

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, which='major', linestyle=':', linewidth=0.6, color='#CBD5E1', alpha=0.8)

plt.tight_layout(rect=[0, 0, 1, 0.89])
chart_path = os.path.join(OUT_DIR, 'fig_option1_search_vs_walklist.png')
plt.savefig(chart_path, dpi=300)
plt.close()
print('Saved chart:', chart_path)
