# CUFIC 수학 애니메이션

첨부된 `C:/Users/jungj/OneDrive/바탕 화면/priceSim.js`를 읽기 전용 수학 기준으로 삼는 [Manim Community Edition](https://docs.manim.community/en/stable/) 교육 영상 프로젝트입니다. **현재 Chapter 01–03을 구현**했습니다. Chapter 04–15는 [`docs/course_outline.md`](docs/course_outline.md)에 설계되어 있습니다.

## 구조

```text
math_animation/
  docs/                       학습 지도·전체 구성·스타일·Chapter 01 장면 설계와 스토리보드
  components/                 공통 색·텍스트·가격 막대·수식 표시
  scenes/chapter01/           독립 장면 5개 + 이어진 영상 1개
  scenes/chapter02/           본편 독립 장면 5개 + 별도 보너스 1개 + 이어진 영상 1개
  scenes/chapter03/           독립 장면 7개 + 이어진 영상 1개
  assets/                     후속 음성·이미지 자산 위치
  pyproject.toml              ManimCE 버전 고정
  manim.cfg                   배경·화질·출력 설정
```

## 설치

ManimCE **0.21.0**, Python **3.12 이상**을 사용합니다. 프로젝트 루트 `math_animation/`에서 실행하세요. Windows PowerShell 예시:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install manim==0.21.0
.\.venv\Scripts\python.exe -m manim --version
```

macOS/Linux에서는 `.venv/bin/python`을 사용합니다. Manim 설치 중 플랫폼 의존성 문제가 나면 [공식 설치 안내](https://docs.manim.community/en/stable/installation.html)를 확인하세요. Chapter 01은 `Text`를 사용하므로 LaTeX 설치가 필요 없습니다. 한글 폰트는 Windows `Malgun Gothic` 기준이며 다른 OS에서는 `components/theme.py`의 `FONT`를 설치된 한글 폰트로 바꾸세요.

## 렌더링

```powershell
# 저화질 빠른 preview: 전체 Chapter 01
.\.venv\Scripts\python.exe -m manim -ql scenes/chapter01/price_multiplication.py Chapter01Full

# 독립 장면 하나만
.\.venv\Scripts\python.exe -m manim -ql scenes/chapter01/price_multiplication.py Scene03NewBase

# 최종 고화질 1080p (manim.cfg 기본값)
.\.venv\Scripts\python.exe -m manim -qh scenes/chapter01/price_multiplication.py Chapter01Full

# Chapter 02: 검은 배경, 복리 곡선
.\.venv\Scripts\python.exe -m manim -ql scenes/chapter02/compound_curve.py Chapter02Full
.\.venv\Scripts\python.exe -m manim -ql scenes/chapter02/compound_curve.py Scene03TwoPaths
.\.venv\Scripts\python.exe -m manim -qh scenes/chapter02/compound_curve.py Chapter02Full

# Chapter 02의 별도 보너스: 10% 하락 후 10% 반등
.\.venv\Scripts\python.exe -m manim -ql scenes/chapter02/compound_curve.py BonusLossRecovery

# Chapter 03: 더 잘게 나눠 적용한 결과가 e에 접근
.\.venv\Scripts\python.exe -m manim -ql scenes/chapter03/natural_e.py Chapter03Full
.\.venv\Scripts\python.exe -m manim -ql scenes/chapter03/natural_e.py Scene03ShrinkingGains
.\.venv\Scripts\python.exe -m manim -qh scenes/chapter03/natural_e.py Chapter03Full
```

Chapter 01 개별 클래스: `Scene01StartingPrice`, `Scene02FirstRise`, `Scene03NewBase`, `Scene04RepeatedMultiplication`, `Scene05Generalization`. Chapter 02 본편 개별 클래스: `Scene01InheritedPrice`, `Scene02DifferentGain`, `Scene03TwoPaths`, `Scene04MultiplierPattern`, `Scene05BridgeQuestion`. `BonusLossRecovery`는 별도 영상입니다. Chapter 03 개별 클래스: `Scene01InheritedQuestion`, `Scene02MoreIntervals`, `Scene03ShrinkingGains`, `Scene04NameE`, `Scene05WhatIsX`, `Scene06ExponentPattern`, `Scene07ExpNotation`. 각 Chapter의 연속 영상과 개별 장면은 해당 소스 파일명 아래 `media/videos/`에 저장됩니다. 프로토타입에는 음성 파일이 없습니다. 장면 계획은 [`docs/chapter01_storyboard.md`](docs/chapter01_storyboard.md), [`docs/chapter02_scenes.md`](docs/chapter02_scenes.md), [`docs/chapter03_scenes.md`](docs/chapter03_scenes.md)에 있고 수정 전후 구조는 [`docs/chapter02_03_revision.md`](docs/chapter02_03_revision.md)에 있습니다.

## 교육·수학 경계

Chapter 01–02의 `10%` 반복은 **복리 입문용 고정 수익률 예시**입니다. Chapter 02는 Chapter 01의 마지막 11,000원 막대에서 출발해 고정 `+1,000원`과 현재 가격의 `+10%`를 비교합니다. 막대는 같은 0원 기준 좌표로 이동한 뒤 꼭대기에 점을 남기고 사라집니다. 가로·세로 실선 격자 위에서 점을 이어 두 경로를 비교합니다. 끝에서는 같은 **명목 연 100%**를 한 번/두 번 적용한 20,000/22,500원을 보여 주고 Chapter 03의 질문을 남깁니다. Chapter 03은 추가 증가량을 실제 값에 비례한 막대로 보여 준 뒤 `e`를 소개합니다. 이어 연 50%의 숫자 예제에서 `x`를 정의하고 `x=0.5,1,2`를 비교합니다. 첨부 엔진은 매일의 기대수익률·정규 충격·점프·변동성이 바뀌므로 이 고정 비율 예시를 엔진의 실제 수익률로 취급하지 않습니다. 정확한 코드 대응과 표준 모델과의 차이는 [`docs/math_dependency_map.md`](docs/math_dependency_map.md)에 기록했습니다.

수식은 한꺼번에 띄우지 않습니다. Chapter 01은 가격 막대를 10등분하고 그중 한 칸을 `TransformFromCopy`로 새 막대 위에 붙인 후 숫자와 수식을 보여줍니다. **완성된 11,000원 막대가 직접 다음 기준 자리로 이동**하고, 그 전체를 다시 10등분합니다. 장면 설계는 [`docs/scenes.md`](docs/scenes.md), 녹음 대본은 [`docs/chapter01_storyboard.md`](docs/chapter01_storyboard.md)에 있습니다. 후속 장에서 LaTeX 수식이 필요하면 `TransformMatchingTex`를 사용하되, 먼저 시청자가 기호를 숫자·그림으로 이해하도록 설계합니다.

## 확인

```powershell
.\.venv\Scripts\python.exe -m compileall -q components scenes
.\.venv\Scripts\python.exe -m tests.test_compounding_values
.\.venv\Scripts\python.exe -c "import manim; from scenes.chapter02.compound_curve import Chapter02Full; from scenes.chapter03.natural_e import Chapter03Full; print(manim.__version__)"
```

2026-10-06 재검증: Python 문법 검사·ManimCE import 성공, `Chapter01Full`과 독립 장면 5개 모두 저화질 렌더 성공. 전체 영상은 약 51.9초(854×480, 15fps)입니다. 마지막에 검은 배경의 11,000원 막대를 남겨 다음 장 첫 프레임과 맞췄습니다. 고화질 렌더와 내레이션 녹음은 아직 수행하지 않았습니다. `priceSim.js` 원본은 수정하지 않았습니다.

2026-10-06 Chapter 02 재검증: 본편 약 65.7초, 본편 독립 장면 5개와 보너스 영상을 저화질로 렌더했다. 막대 몸통이 n=2 자리의 좁은 막대로 이동한 후 꼭대기 점이 나타나고 막대만 사라지는 과정을 프레임에서 확인했다. 좌표평면은 0~15,000원 고정 축과 실선 격자를 사용한다.

2026-10-06 Chapter 03 재검증: Python 문법·ManimCE import, 배율 숫자 검사 및 본편·독립 장면 7개 저화질 렌더 성공. 본편 약 95.5초(854×480, 15fps). 1·2·4·12·365·10,000회 결과, 실제 계산값에 비례한 추가 증가량, 0~3배 축과 x별 0~8배 축, 숫자→e→x→eˣ→exp 순서를 대표 프레임에서 확인했다. Chapter 02 마지막 프레임과 Chapter 03 첫 프레임의 평균 픽셀 차이는 약 0.12/255이다. 실제 내레이션 녹음과 고화질 최종 렌더는 아직 수행하지 않았다.
