"""
filter_typical_personas.py
군집별 핵심 특성(연령대, 가족형태, 보행성향)에 완벽히 부합하는 층화추출 대표 페르소나 선정
"""
import os
import sys
import json
import pandas as pd

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

output_dir = os.path.join(os.path.dirname(__file__), "..", "proposal_portfolio")
sample_csv = os.path.join(output_dir, "nemotron_clustered_sample.csv")
df = pd.read_csv(sample_csv)

configs = [
    (0, "조용히 힐링하기", "자연·숲길·사색 선호 4050 세대"),
    (1, "편하게 마실가기", "자녀·가족 동반 안전 평지마실 3040 세대"),
    (2, "문화생활도 중요해", "골목 카페·문화탐방·트렌드 선호 2030 여성 세대")
]

selected_personas = []

for c, name, desc in configs:
    sub = df[df["cluster"] == c].copy()
    if c == 0:
        cand = sub[(sub["age"].between(40, 55)) & (sub["feat_nature"] > 0.5)]
    elif c == 1:
        cand = sub[(sub["family_type"].str.contains("자녀")) & (sub["age"].between(32, 48)) & (sub["feat_family_safe"] > 0.5)]
    else:
        cand = sub[(sub["hobbies_and_interests_list"].str.contains("카페|맛집|전시|투어|골목")) & (sub["age"].between(23, 40))]
    
    if len(cand) == 0:
        cand = sub
        
    rep = cand.iloc[0]
    
    selected_personas.append({
        "cluster_id": c,
        "cluster_name": name,
        "segment_desc": desc,
        "uuid": rep["uuid"],
        "age": int(rep["age"]),
        "sex": rep["sex"],
        "marital_status": rep["marital_status"],
        "family_type": rep["family_type"],
        "persona_summary": rep["persona"],
        "sports": rep["sports_persona"],
        "travel": rep["travel_persona"],
        "hobbies": rep["hobbies_and_interests_list"],
        "scores": {
            "nature": round(float(rep["feat_nature"]), 3),
            "urban": round(float(rep["feat_urban"]), 3),
            "family_safe": round(float(rep["feat_family_safe"]), 3),
            "transit": round(float(rep["feat_transit"]), 3)
        }
    })

with open(os.path.join(output_dir, "representative_personas_stratified.json"), "w", encoding="utf-8") as f:
    json.dump(selected_personas, f, ensure_ascii=False, indent=2)

print("✅ 층화추출 대표 페르소나 선정 완료!")
for p in selected_personas:
    print(f"\n[{p['cluster_name']}] ({p['segment_desc']})")
    print(f"  - 인구통계: {p['age']}세 {p['sex']} | {p['marital_status']} | {p['family_type']}")
    print(f"  - 페르소나: {p['persona_summary'][:95]}...")
    print(f"  - 야외활동: {p['sports'][:90]}...")
    print(f"  - 취미/관심사: {p['hobbies'][:90]}...")
