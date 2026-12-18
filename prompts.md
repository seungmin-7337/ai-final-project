# AI 활용 기록
## 1. (1)기간비교
- **언제**: feat 첫 번째
- **보낸 프롬프트**:
    날짜를 주별·월별로 묶어 평균·합계·기록 수 등 비교표 출력하는 함수를 작성해줘
    원래 함수는 건들지 마
- **받은 답**: 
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

- **내가 바꾼 것**: 주별_월별_비교표_출력하기(남김, 설정)을 더함
- **왜**: 코드는 추가되었지만 코드를 실행시키는 코드가 추가되지 않았기 때문에

## 2. (5)그래프 한장
- **언제**: feat 두 번째
- **보낸 프롬프트**:
    합계 딕셔너리를 받아 막대그래프를 png로 저장하는 함수 하나를 써 줘
    기존에 있던 함수는 건들지 마
- **받은 답**: 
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
- **내가 바꾼 것**: 막대그래프_저장하기(합계딕셔너리, 저장경로="합계.png", 제목="분류별 합계")추가
- **왜**: feat 1번쨰와 마찬가지로 실행을 시키는 코드가 존재하지 않았기 떄문에

## 3. (5)그래프 한장-2
- **언제**: feat 두 번째(오류)
- **보낸 프롬프트**:
    막대그래프가 터미널창에 뜨거나 png파일로 저장되질 않는데 png파일로 저장되지 않는 원인과 원인을 고칠 해결방안을 제시해줘
- **받은 답**: 
    결과 = 묶기(남김)
    저장경로 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "합계.png")
    막대그래프_저장하기(결과["합계"], 저장경로=저장경로, 제목="분류별 합계")
- **내가 바꾼 것**: 없음
- **왜**: 없음