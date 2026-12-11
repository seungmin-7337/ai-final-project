import pytest

import config
import main as main_module
from main import 읽기, 정제


@pytest.fixture
def 설정():
	return config.설정()


def test_정상_행은_그대로_남는다(설정):
	행들 = [{"날짜": "2026-03-04", "구분": "밤잠", "시간": "8"}]

	남김, 버림 = 정제(행들, 설정)

	assert 남김 == [("2026-03-04", "밤잠", 8)]
	assert 버림 == {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}


def test_빈_수치는_버린다(설정):
	행들 = [{"날짜": "2026-03-14", "구분": "낮잠", "시간": ""}]

	남김, 버림 = 정제(행들, 설정)

	assert 남김 == []
	assert 버림["수치가 비어 있음"] == 1


@pytest.mark.parametrize(
	"값, 남는가",
	[("0", True), ("1", True), ("24", True), ("25", False)],
)
def test_경계값_최댓값_24는_유효하다(설정, 값, 남는가):
	행들 = [{"날짜": "2026-04-19", "구분": "낮잠", "시간": 값}]

	남김, 버림 = 정제(행들, 설정)

	assert (len(남김) == 1) == 남는가
	if not 남는가:
		assert 버림["범위 밖"] == 1


def test_없는_파일을_읽으면_예외가_난다(tmp_path):
	없는_경로 = tmp_path / "없는파일.csv"

	with pytest.raises(FileNotFoundError):
		읽기(없는_경로)


def test_csv를_읽어_행_목록으로_반환한다(tmp_path):
	경로 = tmp_path / "기록.csv"
	경로.write_text("날짜,구분,시간\n2026-03-04,밤잠,8\n", encoding="utf-8")

	assert 읽기(경로) == [{"날짜": "2026-03-04", "구분": "밤잠", "시간": "8"}]


def test_자정을_넘는_시간은_정수_시간으로_변환한다(설정):
	행들 = [{"날짜": "2026-03-03", "구분": "낮잠", "시간": "23:30~05:30"}]

	남김, 버림 = 정제(행들, 설정)

	assert 남김 == [("2026-03-03", "낮잠", 6)]
	assert 버림["숫자가 아님"] == 0


@pytest.mark.parametrize("값", ["잘못된 값", "23:30~05:00"])
def test_숫자나_정수_시간이_아니면_버린다(설정, 값):
	행들 = [{"날짜": "2026-03-03", "구분": "낮잠", "시간": 값}]

	남김, 버림 = 정제(행들, 설정)

	assert 남김 == []
	assert 버림["숫자가 아님"] == 1


@pytest.mark.parametrize("값", ["-1", "25"])
def test_최솟값과_최댓값_범위_밖은_버린다(설정, 값):
	행들 = [{"날짜": "2026-03-03", "구분": "낮잠", "시간": 값}]

	남김, 버림 = 정제(행들, 설정)

	assert 남김 == []
	assert 버림["범위 밖"] == 1


def test_수치가_None이면_비어_있음으로_분류한다(설정):
	행들 = [{"날짜": "2026-03-03", "구분": "낮잠", "시간": None}]

	남김, 버림 = 정제(행들, 설정)

	assert 남김 == []
	assert 버림["수치가 비어 있음"] == 1


def test_분석_출력은_분류별_통계와_평균을_표시한다(설정, capsys):
	남김 = [
		("2026-03-01", "밤잠", 7),
		("2026-03-02", "밤잠", 8),
		("2026-03-03", "낮잠", 2),
	]

	main_module.분석하고_출력하기(남김, 설정)
	출력 = capsys.readouterr().out

	assert "[분류별 합계]" in 출력
	assert "밤잠" in 출력
	assert "15 시간" in 출력
	assert "전체 평균: 5.7 시간" in 출력


def test_분석할_행이_없으면_평균_대신_안내한다(설정, capsys):
	main_module.분석하고_출력하기([], 설정)

	assert "전체 평균: 분석할 행이 없습니다" in capsys.readouterr().out


def test_main_실행_결과를_검증한다(tmp_path, monkeypatch, capsys):
	경로 = tmp_path / "수면.csv"
	경로.write_text("날짜,구분,시간\n2026-03-04,밤잠,8\n", encoding="utf-8")
	테스트_설정 = {
		"이름": "테스트",
		"파일": str(경로),
		"날짜열": "날짜",
		"분류열": "구분",
		"수치열": "시간",
		"단위": "시간",
		"최댓값": 24,
	}
	monkeypatch.setattr(config, "설정", lambda: 테스트_설정)

	main_module.main()
	출력 = capsys.readouterr().out

	assert "=== 테스트 분석 ===" in 출력
	assert "읽은 행 수: 1" in 출력
	assert "분석할 행 수: 1" in 출력
	assert "버린 행 수: 0" in 출력
	assert "전체 평균: 8.0 시간" in 출력
