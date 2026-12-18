# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import os
from datetime import datetime

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            if "~" in 원값:
                시작, 종료 = (
                    datetime.strptime(시각.strip(), "%H:%M")
                    for 시각 in 원값.split("~")
                )
                분차 = (
                    종료.hour * 60 + 종료.minute
                    - 시작.hour * 60 - 시작.minute
                ) % (24 * 60)
                if 분차 % 60 != 0:
                    raise ValueError("정수 시간이 아님")
                값 = 분차 // 60
            else:
                값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""
    결과 = {"합계": {}, "건수": {}, "최댓값": {}}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과["합계"]:
            결과["합계"][분류] = 0
            결과["건수"][분류] = 0
            결과["최댓값"][분류] = 값
        결과["합계"][분류] = 결과["합계"][분류] + 값
        결과["건수"][분류] = 결과["건수"][분류] + 1
        if 값 > 결과["최댓값"][분류]:
            결과["최댓값"][분류] = 값
    return 결과


def 표_찍기(제목, 표, 단위):
    """분류별 숫자 하나를 큰 값부터 줄 세워 찍는다."""
    print()
    print(제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    결과 = 묶기(남김)

    표_찍기("[분류별 합계]", 결과["합계"], 단위)

    표_찍기("[분류별 건수]", 결과["건수"], "건")

    표_찍기("[분류별 최댓값]", 결과["최댓값"], 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 기간별_집계표(남김, 기간="월"):
    """날짜를 주별 또는 월별로 묶어 합계, 평균, 기록 수를 반환한다."""
    집계 = {}

    for 날짜, 분류, 값 in 남김:
        try:
            날짜값 = datetime.strptime(날짜.strip(), "%Y-%m-%d")
        except (AttributeError, ValueError):
            continue

        if 기간 in ("주", "주별"):
            기간키 = 날짜값.strftime("%Y-W%V")
        else:
            기간키 = 날짜값.strftime("%Y-%m")

        if 기간키 not in 집계:
            집계[기간키] = {"합계": 0, "기록 수": 0}
        집계[기간키]["합계"] += 값
        집계[기간키]["기록 수"] += 1

    표 = {}
    for 기간키 in sorted(집계):
        합계 = 집계[기간키]["합계"]
        기록수 = 집계[기간키]["기록 수"]
        표[기간키] = {
            "합계": 합계,
            "평균": 합계 / 기록수,
            "기록 수": 기록수,
        }
    return 표


def 주별_월별_비교표_출력하기(남김, 설정):
    """원래 분석 함수와 별도로 주별·월별 합계와 평균을 출력한다."""
    단위 = 설정["단위"]

    print("\n[주별 비교표]")
    print("  기간          합계       평균   기록 수")
    주표 = 기간별_집계표(남김, "주")
    if 주표:
        for 기간키, 통계 in 주표.items():
            print("  %-12s %8s %8.1f %7d건" % (
                기간키,
                format(통계["합계"], ","),
                통계["평균"],
                통계["기록 수"],
            ))
    else:
        print("  분석할 주별 행이 없습니다")

    print("\n[월별 비교표]")
    print("  기간          합계       평균   기록 수")
    월표 = 기간별_집계표(남김, "월")
    if 월표:
        for 기간키, 통계 in 월표.items():
            print("  %-12s %8s %8.1f %7d건" % (
                기간키,
                format(통계["합계"], ","),
                통계["평균"],
                통계["기록 수"],
            ))
    else:
        print("  분석할 월별 행이 없습니다")


def 막대그래프_저장하기(합계딕셔너리, 저장경로="합계.png", 제목="분류별 합계"):
    """합계 딕셔너리를 막대그래프 이미지로 저장한다."""
    import matplotlib.pyplot as plt
    import matplotlib.font_manager as font_manager

    한글폰트 = font_manager.FontProperties(fname="C:/Windows/Fonts/malgun.ttf")
    plt.rcParams["font.family"] = 한글폰트.get_name()
    plt.rcParams["axes.unicode_minus"] = False

    if not 합계딕셔너리:
        print("막대그래프를 만들 데이터가 없습니다")
        return 저장경로

    항목 = sorted(합계딕셔너리, key=lambda 이름: -합계딕셔너리[이름])
    값들 = [합계딕셔너리[이름] for 이름 in 항목]

    그림, 축 = plt.subplots(figsize=(8, 5))
    막대 = 축.bar(항목, 값들)
    축.set_title(제목)
    축.set_xlabel("분류")
    축.set_ylabel("합계")
    축.tick_params(axis="x", labelrotation=45)
    축.bar_label(막대)
    그림.tight_layout()
    그림.savefig(저장경로)
    plt.close(그림)

    print("막대그래프 저장: %s" % 저장경로)
    return 저장경로


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    주별_월별_비교표_출력하기(남김, 설정)

    결과 = 묶기(남김)
    저장경로 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "합계.png")
    막대그래프_저장하기(결과["합계"], 저장경로=저장경로, 제목="분류별 합계")

if __name__ == "__main__":
    main()

