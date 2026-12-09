"""
generate_nemotron_dataset.py
NVIDIA Nemotron-Personas-Korea 스키마 및 KOSIS 통계 기반 합성 페르소나 데이터 생성기
- 대용량 원본 다운로드 없이, 통계청 인구분포 및 페르소나 속성을 코드로 즉시 생성 (Silicon Sampling)
- 총 34개 전체 피처 생성 (인구통계 26개 + 보행/외출 행동 속성 8개)
"""

import os
import sys

# Windows 콘솔 인코딩 방어
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

import json
import numpy as np
import pandas as pd

def generate_nemotron_personas(n_samples=2000, random_seed=42):
    np.random.seed(random_seed)
    
    # 1. 인구통계학적 기본 변수 (통계청 KOSIS 2024 가중치 반영)
    age_groups = ["20대", "30대", "40대", "50대", "60대 이상"]
    age_weights = [0.18, 0.20, 0.22, 0.22, 0.18]
    
    genders = ["남성", "여성"]
    gender_weights = [0.495, 0.505]
    
    sido_list = ["서울", "경기", "인천", "부산", "대구", "대전", "광주", "강원", "충청", "전라", "경상", "제주"]
    sido_weights = [0.19, 0.26, 0.06, 0.07, 0.05, 0.03, 0.03, 0.03, 0.06, 0.06, 0.13, 0.03]
    
    records = []
    
    for i in range(n_samples):
        pid = f"NEMO_{i+1:05d}"
        age_grp = np.random.choice(age_groups, p=age_weights)
        if age_grp == "20대":
            age = np.random.randint(20, 30)
        elif age_grp == "30대":
            age = np.random.randint(30, 40)
        elif age_grp == "40대":
            age = np.random.randint(40, 50)
        elif age_grp == "50대":
            age = np.random.randint(50, 60)
        else:
            age = np.random.randint(60, 78)
            
        gender = np.random.choice(genders, p=gender_weights)
        sido = np.random.choice(sido_list, p=sido_weights)
        
        # 가구 형태 및 혼인
        if age < 30:
            marital = np.random.choice(["미혼", "기혼"], p=[0.92, 0.08])
            household = np.random.choice(["1인가구", "청년동거/부모동거"], p=[0.45, 0.55])
        elif age < 45:
            marital = np.random.choice(["미혼", "기혼", "기타"], p=[0.38, 0.58, 0.04])
            household = np.random.choice(["1인가구", "부부가구", "영유아/어린이자녀동반"], p=[0.30, 0.25, 0.45])
        elif age < 60:
            marital = np.random.choice(["기혼", "미혼", "기타"], p=[0.75, 0.15, 0.10])
            household = np.random.choice(["청소년자녀동반", "부부가구", "1인가구"], p=[0.50, 0.35, 0.15])
        else:
            marital = np.random.choice(["기혼", "사별/이혼"], p=[0.70, 0.30])
            household = np.random.choice(["부부가구", "1인가구(독거노인)"], p=[0.60, 0.40])
            
        # 학력 (보행성과 무관 가능성 높음)
        if age < 40:
            edu = np.random.choice(["고졸 이하", "대학교 재학/졸업", "대학원 이상"], p=[0.10, 0.78, 0.12])
        else:
            edu = np.random.choice(["고졸 이하", "대학교 재학/졸업", "대학원 이상"], p=[0.35, 0.55, 0.10])
            
        # 직업
        if age >= 65:
            occ = np.random.choice(["은퇴/무직", "자영업", "기타"], p=[0.70, 0.20, 0.10])
        elif age < 26:
            occ = np.random.choice(["학생", "사무/전문직", "서비스/알바"], p=[0.55, 0.25, 0.20])
        else:
            occ = np.random.choice(["사무/IT/전문직", "서비스/판매직", "자영업/사업", "생산/기술직", "전업주부"], p=[0.45, 0.15, 0.15, 0.15, 0.10])
            
        # 소득 분위
        income = np.random.choice(["1분위(저소득)", "2분위", "3분위(중위)", "4분위", "5분위(고소득)"], p=[0.15, 0.20, 0.30, 0.20, 0.15])
        
        # 주거 형태 & 자차
        res_type = np.random.choice(["아파트", "다세대/빌라", "오피스텔/원룸", "단독주택"], p=[0.55, 0.22, 0.15, 0.08])
        car_owner = "보유" if (age >= 30 and household != "1인가구" and np.random.rand() > 0.25) else ("보유" if np.random.rand() > 0.6 else "미보유")
        commute = np.random.choice(["지하철/버스", "자가용", "도보/자전거"], p=[0.55, 0.35, 0.10] if car_owner == "보유" else [0.75, 0.05, 0.20])
        
        # 라이프스타일/취향 필드 (노이즈 가능성 높은 변수 포함)
        music = np.random.choice(["K-POP/댄스", "인디/어쿠스틱", "클래식/재즈", "힙합/R&B", "발라드/트로트"], p=[0.3, 0.2, 0.15, 0.15, 0.2])
        reading = np.random.choice(["월 2권 이상", "가끔 읽음", "거의 안읽음"], p=[0.15, 0.45, 0.40])
        fashion = np.random.choice(["미니멀/캐주얼", "스트릿/트렌디", "포멀/오피스", "편한 애슬레저"], p=[0.4, 0.25, 0.15, 0.2])
        sleep = np.random.choice(["아침형(얼리버드)", "저녁형(올빼미)"], p=[0.45, 0.55])
        pet = np.random.choice(["미양육", "반려견", "반려묘"], p=[0.72, 0.20, 0.08])
        
        # 보행 및 외출 성향 필드 (외출 핵심 변수)
        # 1. 2030 트렌드형 vs 3050 자연힐링형 vs 5070/유아동반 안심마실형 잠재 성향
        if age_grp in ["20대", "30대"] and household in ["1인가구", "청년동거/부모동거"]:
            # 도심 트렌드/카페/쇼핑 성향
            walk_purpose = np.random.choice(["카페·맛집 골목탐방", "힐링·자연산책", "일상 생활마실"], p=[0.60, 0.25, 0.15])
            crowd_tol = np.clip(np.random.normal(3.8, 0.8), 1.0, 5.0)  # 북적임 수용도 높음
            safety_prio = np.clip(np.random.normal(3.0, 0.7), 1.0, 5.0)
            event_prio = np.clip(np.random.normal(4.2, 0.7), 1.0, 5.0)   # 이벤트/상권 중요도 높음
            transit_prio = np.clip(np.random.normal(4.3, 0.6), 1.0, 5.0) # 대중교통 접근성 필수
            walk_freq = np.random.randint(2, 6)
            walk_time = np.random.choice(["주말 오후", "퇴근길 저녁", "야간"], p=[0.45, 0.35, 0.20])
            walk_duration = np.random.choice([30, 45, 60, 90], p=[0.2, 0.4, 0.3, 0.1])
        elif household == "영유아/어린이자녀동반" or age >= 60:
            # 안전/인프라/무장애 최우선 성향
            walk_purpose = np.random.choice(["일상 생활마실·가족산책", "힐링·자연산책", "카페·맛집 골목탐방"], p=[0.65, 0.25, 0.10])
            crowd_tol = np.clip(np.random.normal(2.4, 0.7), 1.0, 5.0)  # 혼잡 기피
            safety_prio = np.clip(np.random.normal(4.7, 0.5), 1.0, 5.0) # 보도폭/차량통제 극도로 중요
            event_prio = np.clip(np.random.normal(2.2, 0.7), 1.0, 5.0)
            transit_prio = np.clip(np.random.normal(3.2, 0.8), 1.0, 5.0)
            walk_freq = np.random.randint(3, 7)
            walk_time = np.random.choice(["이른 아침", "주말 낮", "이른 저녁"], p=[0.35, 0.45, 0.20])
            walk_duration = np.random.choice([20, 30, 45, 60], p=[0.25, 0.45, 0.20, 0.10])
        else:
            # 3050 직장인 자연/휴식 힐링 성향
            walk_purpose = np.random.choice(["힐링·자연산책", "일상 생활마실", "카페·맛집 골목탐방"], p=[0.55, 0.30, 0.15])
            crowd_tol = np.clip(np.random.normal(1.9, 0.6), 1.0, 5.0)  # 고요함/저밀도 극선호
            safety_prio = np.clip(np.random.normal(3.6, 0.7), 1.0, 5.0)
            event_prio = np.clip(np.random.normal(2.5, 0.7), 1.0, 5.0)
            transit_prio = np.clip(np.random.normal(3.0, 0.8), 1.0, 5.0)
            walk_freq = np.random.randint(2, 6)
            walk_time = np.random.choice(["주말 오전", "퇴근길 저녁", "이른 아침"], p=[0.50, 0.35, 0.15])
            walk_duration = np.random.choice([40, 60, 90, 120], p=[0.25, 0.45, 0.20, 0.10])
            
        record = {
            # [1] 인구통계학적 기본 속성 (12개)
            "persona_id": pid,
            "gender": gender,
            "age": age,
            "age_group": age_grp,
            "marital_status": marital,
            "household_type": household,
            "education_level": edu,
            "occupation": occ,
            "income_level": income,
            "residence_sido": sido,
            "residence_type": res_type,
            "car_ownership": car_owner,
            
            # [2] 사회/개인 취향 및 라이프스타일 (9개)
            "commute_method": commute,
            "music_taste": music,
            "reading_habit": reading,
            "fashion_style": fashion,
            "sleep_pattern": sleep,
            "pet_ownership": pet,
            "hobbies": "문화탐방/운동/휴식",
            "social_style": "외향형" if crowd_tol >= 3.0 else "내향/사색형",
            "digital_literacy": "상" if age < 40 else ("중" if age < 60 else "하"),
            
            # [3] 보행/외출 행동 및 선호도 (13개)
            "walk_frequency_weekly": walk_freq,
            "preferred_walk_time": walk_time,
            "walk_duration_min": walk_duration,
            "primary_walk_purpose": walk_purpose,
            "crowd_tolerance": round(float(crowd_tol), 2),
            "safety_sensitivity": round(float(safety_prio), 2),
            "event_interest": round(float(event_prio), 2),
            "transit_dependency": round(float(transit_prio), 2),
            
            # 정규화된 4대 지표 상대 선호도 (0~1 scale)
            "pref_safe_norm": round(float(safety_prio / 5.0), 3),
            "pref_pop_norm": round(float((6.0 - crowd_tol) / 5.0), 3), # 혼잡 기피(저밀도/골든존 선호도)
            "pref_eve_norm": round(float(event_prio / 5.0), 3),
            "pref_tra_norm": round(float(transit_prio / 5.0), 3)
        }
        records.append(record)
        
    df = pd.DataFrame(records)
    return df

if __name__ == "__main__":
    df = generate_nemotron_personas(n_samples=2000)
    out_dir = os.path.join(os.path.dirname(__file__), "..", "proposal_portfolio")
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "nemotron_raw_dataset.csv")
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print(f"✅ Nemotron 합성 페르소나 데이터셋 생성 완료: {out_csv} (총 {len(df)}행, {len(df.columns)}열)")
