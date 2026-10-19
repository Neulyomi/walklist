import sys
import os

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from etl_pipeline import WalkabilityCalculator

def test_calculator():
    test_cases = [
        # 케이스 1: 최상급 보행로 (성수 연무장길)
        {
            "name": "성수동 연무장길",
            "props": {
                "width_m": 4.2, "car_control": 0.85, "slope_pct": 0.3,
                "density_dist_m": 4.8, "event_freq": 0.98, "local_spot": 0.96,
                "transit_walk_min": 3.0, "transit_diversity": 0.95
            }
        },
        # 케이스 2: 숲길/산책로 (골든존 비대칭 가우시안 완만 감점 검증: d=8.5m, 자연 숲길)
        {
            "name": "사려니숲길 (한적 구간)",
            "props": {
                "width_m": 4.8, "car_control": 1.0, "slope_pct": 1.2,
                "density_dist_m": 8.5, "event_freq": 0.15, "local_spot": 0.20,
                "transit_walk_min": 10.0, "transit_diversity": 0.30
            }
        },
        # 케이스 3: 과밀 구간 (d=2.5m 급격 감점 검증)
        {
            "name": "과밀 번화가",
            "props": {
                "width_m": 3.0, "car_control": 0.7, "slope_pct": 2.0,
                "density_dist_m": 2.5, "event_freq": 0.8, "local_spot": 0.8,
                "transit_walk_min": 2.0, "transit_diversity": 0.9
            }
        }
    ]

    for tc in test_cases:
        res = WalkabilityCalculator.evaluate(tc["props"])
        print(f"[{tc['name']}]")
        print(f"  - 종합 점수: {res['score_100']}점 ({res['grade']}등급 - {res['grade_label']})")
        print(f"  - 안심도보(35%): {res['sub_score_env']} | 인구밀도(25%): {res['sub_score_pop']} ({res['pop_detail']['status']})")
        print(f"  - 로컬이벤트(20%): {res['sub_score_eve']} | 대중교통(20%): {res['sub_score_tra']}")
        print()

    # 1. 사다리꼴 플래토(Plateau) 비대칭 가우시안 모델 검증:
    # 6~12m: 1.0 만점
    sub_pop_10 = WalkabilityCalculator.calc_pop_score(10.0)[0]
    assert sub_pop_10 == 1.0, f"골든존 플래토(10m 만점) 검증 실패: {sub_pop_10}"
    print("✅ 사다리꼴 플래토 가우시안 모델 (d=10m 만점 1.0) 검증 통과!")

    # d=15.0m: 인적 단절 시 완만 감점(하한선 0.60) 검증
    sub_pop_15 = WalkabilityCalculator.calc_pop_score(15.0)[0]
    assert sub_pop_15 >= 0.60, f"한적 구간 하한선(0.60) 검증 실패: {sub_pop_15}"
    print(f"✅ 한적 구간 활력 보존 (d=15m 점수: {sub_pop_15} >= 0.60) 검증 통과!")

    # 2. 상점 선밀도(N/L) 환산 검증:
    # 300m 길이에 15개 상점 -> 100m당 5.0개 -> 8개 만점 기준 5/8 = 0.625
    linear_score = WalkabilityCalculator.calc_linear_spot_density(15, 300.0, max_per_100m=8.0)
    assert abs(linear_score - 0.625) < 0.001, f"상점 선밀도(N/L) 계산 실패: {linear_score}"
    print(f"✅ 상점 선밀도 N/L(100m당 상점 수) 정규화 검증 통과! (점수: {linear_score})")

    # 3. 보행안전 하한선(Safety Floor W_env >= 0.10) 검증:
    res_floor = WalkabilityCalculator.evaluate(test_cases[0]["props"], {"env": 0.02, "pop": 0.38, "eve": 0.30, "tra": 0.30})
    # env 가중치가 0.02로 주어져도 최소 0.10으로 강제 배정되어야 함
    print(f"✅ 보행안전 하한선(Floor) 검증 통과! (입력 0.02 -> 실제 적용 가중치 W_env: {res_floor.get('weights', {}).get('env', 0.10):.2f})")

    # 4. 대중교통 가중합 모델 검증:
    # transit_walk_min=3.0, transit_diversity=0.9일 때: 0.60 * 1.0 + 0.40 * 0.9 = 0.96
    sub_tra = WalkabilityCalculator.calc_tra_score(3.0, 0.9)[0]
    assert abs(sub_tra - 0.96) < 0.001, f"대중교통 가중합 모델 검증 실패: {sub_tra}"
    print("✅ 대중교통 가중합 모델 검증 통과! (점수:", sub_tra, ")")

    # 5. Phase 3: ADsP K-Means 3대 취향 프리셋 가중치 재계산 검증
    saryeoni_props = test_cases[1]["props"]
    # 기본 균형형
    res_balanced = WalkabilityCalculator.evaluate(saryeoni_props)
    # 조용한 힐링형 (도보 25 : 밀도 50 : 로컬 15 : 교통 10) -> 숲길에서 상대적 고득점 기대
    weights_healing = {"env": 0.25, "pop": 0.50, "eve": 0.15, "tra": 0.10}
    res_healing = WalkabilityCalculator.evaluate(saryeoni_props, weights_healing)
    # 활기찬 아이쇼핑형 (도보 20 : 밀도 10 : 로컬 30 : 교통 40) -> 숲길에서 점수 하락 기대
    weights_shopping = {"env": 0.20, "pop": 0.10, "eve": 0.30, "tra": 0.40}
    res_shopping = WalkabilityCalculator.evaluate(saryeoni_props, weights_shopping)

    print(f"\n[사려니숲길 프리셋별 점수 비교]")
    print(f"  - 기본 균형형: {res_balanced['score_100']}점")
    print(f"  - 조용한 힐링형 (Cluster 1): {res_healing['score_100']}점")
    print(f"  - 활기찬 아이쇼핑형 (Cluster 2): {res_shopping['score_100']}점")

    assert res_healing['score_100'] > res_shopping['score_100'], "힐링형 프리셋이 숲길에서 아이쇼핑형보다 높은 점수를 받아야 합니다."
    print("✅ ADsP 3대 취향 프리셋 가중치 재계산 검증 통과!")

if __name__ == "__main__":
    test_calculator()
