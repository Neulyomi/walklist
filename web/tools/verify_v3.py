import json
import glob
import os
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WEB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(WEB_ROOT)
REGIONS_DIR = os.path.join(WEB_ROOT, 'data', 'regions')

PRESETS = {
    'balanced': {'env': 0.331, 'pop': 0.306, 'eve': 0.128, 'tra': 0.235},
    'healing':  {'env': 0.250, 'pop': 0.525, 'eve': 0.065, 'tra': 0.160},
    'living':   {'env': 0.567, 'pop': 0.263, 'eve': 0.046, 'tra': 0.124},
    'culture':  {'env': 0.197, 'pop': 0.128, 'eve': 0.263, 'tra': 0.412},
}


def js_round(val: float) -> int:
    return int(val + 0.5)


def evaluate_props(p: dict, w: dict) -> int:
    ws = (
        w['env'] * p['sub_score_env']
        + w['pop'] * p['sub_score_pop']
        + w['eve'] * p['sub_score_eve']
        + w['tra'] * p['sub_score_tra']
    )
    nr = max(0.0, min(1.0, (ws - 0.82) / (0.985 - 0.82)))
    return js_round(40.0 + 55.0 * (nr ** 1.7))


def main():
    # 1. Organized repository structure check (제안서/, web/, history/)
    root_items = set(os.listdir(REPO_ROOT))
    for req in ('web', '제안서', 'history', 'README.md'):
        assert req in root_items, f'Missing expected root item: {req}'

    stragglers = {'index.html', 'assets', 'data', 'tools', 'style.css', 'app.js', 'server.py', 'analysis', 'scripts', 'tests'} & root_items
    assert not stragglers, f'Loose items still in root: {stragglers}'

    assert os.path.isfile(os.path.join(WEB_ROOT, 'index.html')), 'web/index.html missing'
    assert os.path.isfile(os.path.join(REPO_ROOT, '제안서', '박성범_WalkList_제안서.docx')), '제안서 docx missing'
    assert os.path.isfile(os.path.join(REPO_ROOT, '제안서', '기타', '박성범_WalkList_제안서.md')) or os.path.isfile(os.path.join(REPO_ROOT, '제안서', '박성범_WalkList_제안서.md')), '제안서 md missing'
    assert os.path.isdir(os.path.join(REPO_ROOT, '제안서', '기타', 'research')) or os.path.isdir(os.path.join(REPO_ROOT, '제안서', 'research')), '제안서 research missing'

    # 2. Index & 295 features check
    with open(os.path.join(REGIONS_DIR, 'index.json'), encoding='utf-8') as f:
        idx = json.load(f)
    assert idx['total_count'] == 295, f"Expected 295 in index.json, got {idx['total_count']}"

    geojson_files = sorted(glob.glob(os.path.join(REGIONS_DIR, '*.geojson')))
    assert len(geojson_files) == 12, f'Expected 12 region geojson files, got {len(geojson_files)}'

    features = []
    for gf in geojson_files:
        with open(gf, encoding='utf-8') as f:
            features.extend(json.load(f)['features'])
    assert len(features) == 295, f'Expected 295 total features, got {len(features)}'

    # 3. National distribution & benchmark cases check
    grades = {'S': 0, 'A': 0, 'B': 0, 'C': 0, 'D': 0}
    scores = []
    by_name = {}

    for feat in features:
        p = feat['properties']
        sc = evaluate_props(p, PRESETS['balanced'])
        scores.append(sc)
        g = 'S' if sc >= 90 else 'A' if sc >= 80 else 'B' if sc >= 70 else 'C' if sc >= 60 else 'D'
        grades[g] += 1
        by_name[p['street_name']] = {m: evaluate_props(p, w) for m, w in PRESETS.items()}

    mean_score = round(sum(scores) / len(scores), 1)
    assert grades == {'S': 19, 'A': 43, 'B': 88, 'C': 94, 'D': 51}, f'Unexpected grades: {grades}'
    assert mean_score == 70.3, f'Unexpected mean score: {mean_score}'

    expected_cases = {
        '성수동 연무장길': {'balanced': 61, 'healing': 49, 'living': 61, 'culture': 76},
        '남산 둘레길 소나무 힐링숲': {'balanced': 83, 'healing': 90, 'living': 94, 'culture': 69},
        '송도 센트럴파크 해수공원길': {'balanced': 95, 'healing': 95, 'living': 95, 'culture': 88},
        '익선동 한옥마을 골목': {'balanced': 52},
        '광화문광장 보행공원길': {'balanced': 74},
    }
    for name, exp in expected_cases.items():
        assert name in by_name, f'Missing street: {name}'
        for mood, val in exp.items():
            actual = by_name[name][mood]
            assert actual == val, f'{name} [{mood}]: expected {val}, got {actual}'

    print('[PASS] Clean folder structure verified (web/, 제안서/, HISTORY/)')
    print(f'[PASS] Total features: {len(features)} across {len(geojson_files)} regions')
    print(f'[PASS] National distribution: {grades}, mean={mean_score}')
    print('[PASS] All v3 proposal benchmark scores matched 100%')


if __name__ == '__main__':
    main()
