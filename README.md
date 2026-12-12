# CUFIC WTS

**청소년을 위한 라운드제 모의투자 게임.** 학생은 차트·재무제표·시황·힌트를 읽고 조별로 투자합니다. 관리자가 가상 시장의 거래를 열고 다음 해로 넘기면, 판단의 결과가 손익과 순위로 나타납니다.

![학생 PC 화면. 종목 목록, 장중 가격 차트, 주문 패널을 한 화면에서 확인한다.](docs/screenshots/student-desktop.png)

학생 PC 화면 · 이 브랜치의 앱을 예시 데이터로 실행한 모습입니다. [모바일·관리자 화면 보기](#모바일과-관리자-화면)

## 주가는 어떻게 만들어지나요?

**한 라운드에는 252개의 가격이 있습니다.** 주가 생성기는 시작가에서 하루씩 가격을 계산하고 마지막 값을 연말 종가로 저장합니다. 엑셀이나 화면에서 종가를 정하면, 브라운 브리지가 시작과 끝을 유지하며 그 사이의 시세를 만듭니다.

### 1. 주가 생성기 · 하루 가격 갱신

현재 가격을 $S_t$, 연 단위의 하루를 $\Delta t=1/252$라고 하면, 호가 반올림 전 다음 가격은 다음과 같습니다.

```math
\begin{aligned}
S_{t+1}^{\mathrm{raw}}
&= S_t\exp\!\left[
   \left(\mu_t-\tfrac12\sigma_t^2-\lambda\kappa\right)\Delta t
   +\sigma_t\sqrt{\Delta t}\,Z_t+J_t
   \right],\\
N_t&\sim\operatorname{Poisson}(\lambda\Delta t),\\
J_t&=N_t\mu_J+\sqrt{N_t}\,\sigma_J Z_J,\qquad
\kappa=\exp\!\left(\mu_J+\tfrac12\sigma_J^2\right)-1.
\end{aligned}
```

- $\mu_t$는 가격 이동의 방향을 정하는 연율 드리프트입니다. 금리·실업률·물가·GDP·소비심리의 직전 대비 변화와 기준 대비 편차를 반영하고, 환율·유가는 종목별 민감도로 반영합니다.
- $\sigma_t$는 연율 변동성입니다. 엔진은 $h_t=\omega+\alpha r_{t-1}^2+\beta h_{t-1}$로 일별 분산을 갱신하고, $\sqrt{252h_t}$를 계산한 뒤 상한과 위기 조건을 적용합니다. $r_{t-1}$에는 직전 실제 로그수익률을 제한한 값을 씁니다.
- $Z_t$는 종목 간 상관을 반영한 정규 충격입니다. $\lambda$는 연 단위 점프 빈도입니다. $N_t$번의 독립 정규 점프를 합하면 평균은 $N_t\mu_J$, 분산은 $N_t\sigma_J^2$가 되므로 표준편차에 $\sqrt{N_t}$가 붙습니다.

**짧은 유도.** 표준정규 $Z$의 밀도에 $e^{az}$를 곱하면 지수는 $az-z^2/2=-(z-a)^2/2+a^2/2$가 됩니다. 이동한 정규 밀도의 적분은 1이므로 $\mathbb{E}[e^{aZ}]=e^{a^2/2}$입니다. 연속 충격이 평균에 곱하는 $e^{\sigma_t^2\Delta t/2}$는 가격식의 $-\sigma_t^2/2$ 항이 상쇄합니다.

점프 한 번의 평균 배율은 $1+\kappa$입니다. $m=\lambda\Delta t$라 두고 포아송 확률로 가중합하면 $\mathbb{E}[(1+\kappa)^{N_t}]=e^{-m}\sum_{n=0}^{\infty}[m(1+\kappa)]^n/n!=e^{m\kappa}$입니다. 이 효과는 $-\lambda\kappa$ 항이 상쇄합니다. 두 충격이 독립이므로 반올림 전 평균 배율에는 드리프트만 남습니다.

```math
\mathbb{E}\!\left[S_{t+1}^{\mathrm{raw}}/S_t \mid \mathcal{F}_t\right]
= e^{\mu_t\Delta t}
```

$\mathcal{F}_t$는 해당 스텝의 $\mu_t,\sigma_t$를 포함해 현재까지 알려진 정보입니다. 예를 들어 주가가 10,000원이고 연율 드리프트가 5%라면, 반올림 전 다음 가격의 평균은 $10{,}000e^{0.05/252}\approx 10{,}001.98$원입니다. 게임 가격은 구간별 호가 단위로 반올림하고 100원 하한을 적용하므로 최종 출력의 평균은 달라질 수 있습니다. [엔진 코드](src/admin/priceSim.js) · [수학 검토 및 알려진 한계](docs/PRICE_MATH_REVIEW.md)

### 2. 엑셀·수동 입력 · 종가를 고정하는 브라운 브리지

양의 시작가 $P_0$와 지정한 종가 $P_{251}$ 사이를 로그 가격으로 잇고, 누적 정규 충격 $W_k$에서 종점으로 향하는 추세를 뺍니다. $u=k/251$, $W_0=0$이고 $\sigma_B$는 장중 흔들림의 크기를 조절합니다.

```math
P_k=\exp\!\left[(1-u)\log P_0+u\log P_{251}
                 +\sigma_B(W_k-uW_{251})\right],
\qquad k=0,\ldots,251.
```

**양 끝이 고정되는 이유.** 첫 점에서는 $W_0-0=0$, 마지막 점에서는 $W_{251}-W_{251}=0$입니다. 따라서 흔들림은 중간에만 남고 시작가와 지정 종가는 그대로입니다. SQL 구현은 가격을 원 단위로 반올림하고 양 끝값을 명시적으로 넣습니다. [브리지 SQL](supabase/migrations/20260831000045_dual_track_price_paths.sql)

## 모바일과 관리자 화면

<p>
  <img src="docs/screenshots/student-mobile.png" width="200" alt="학생 모바일 종목 상세와 매수·매도 버튼">
  <img src="docs/screenshots/admin-simulator.png" width="580" alt="관리자 주가 생성기에서 예시 시나리오를 실행한 결과">
</p>

학생 모바일의 종목 상세와 관리자 주가 생성기에서 시나리오를 계산한 결과입니다. 두 화면 모두 예시 데이터로 캡처했습니다.

## 수업에서 쓰는 흐름

1. **관리자**가 데이터셋을 고르고 참가 방식과 거래 시간을 설정합니다. 학생은 조 코드, 닉네임과 PIN, 또는 관리자가 시작 전에 켠 QR 간편 입장으로 들어옵니다.
2. **학생**이 차트·재무·시황을 비교하고 거래 시간 안에 주문합니다. 장중 체결 모드에서는 타이머 진행률로 정한 0~251번 스텝의 시세로 체결하며, 종가 단일가 모드에서는 해당 연도 종가로 체결합니다.
3. **관리자**가 거래 시간을 일시정지·재개하거나 다음 연도로 넘어갑니다. 연도가 넘어가면 보유 종목이 재평가되고 순위가 갱신됩니다. 2라운드부터 힌트는 하위 조 우선으로 배분됩니다.
4. 마지막에는 최종 연도 가격으로 정산하고 결과를 확인합니다. 옵션·예금 탭은 강사가 수업 진도에 맞춰 켜거나 숨길 수 있습니다.

## 로컬에서 실행하기

```bash
git clone --branch chore/code-check-2026-11-17 https://github.com/pepsigajoha/cufic-wts.git
cd cufic-wts
npm ci
cp .env.example .env
npm run dev
```

PowerShell에서는 복사 단계에 `Copy-Item .env.example .env`를 쓰면 됩니다.

| 열 화면 | 로컬 주소 |
| --- | --- |
| 학생 입장 | http://localhost:5173/ |
| 관리자 로그인 | http://localhost:5173/?admin=1 |
| 학생·관리자 미리보기 | http://localhost:5173/mobile-preview.html |

미리보기는 예시 데이터를 사용합니다. 실제 게임은 `.env`에 연결할 Supabase의 `VITE_SUPABASE_URL`과 `VITE_SUPABASE_ANON_KEY`를 설정해야 합니다. 새 DB에는 [마이그레이션](supabase/migrations)을 순서대로 적용하고 관리자 비밀번호는 DB의 `private.set_admin_secret`으로 설정합니다. 관리자 인증, 주문 체결, 거래 마감 판단은 서버에서 처리합니다. [환경 변수 예시](.env.example) · [운영 가이드](docs/OPERATIONS.md)

```bash
node scripts/verify-price-math.mjs  # 독립 기준식 대조 및 현재 모델의 한계 재현
npm test                         # 웹앱 테스트
npm run build                    # Vercel 등에 배포할 dist/ 생성
```

## 코드와 문서

React 18과 Vite가 학생·관리자 화면을 그립니다. Supabase의 PostgreSQL RPC가 주문·정산을 처리하고, Realtime 신호로 브라우저가 새 상태를 가져옵니다. 웹앱과 별도로 Manim으로 만든 복리·지수함수 수업 영상 소스도 포함돼 있습니다.

| 찾는 내용 | 문서·파일 |
| --- | --- |
| 강사 운영 | [관리자 매뉴얼](docs/MANUAL_ADMIN.md) · [당일 운영 순서](docs/OPERATIONS.md) |
| 게임 규칙과 화면 | [게임 규칙](docs/GAME_RULES.md) · [화면별 기능](docs/SCREENS.md) |
| 교보재와 데이터셋 | [콘텐츠 제작](docs/MANUAL_CONTENT.md) · [데이터 형식](docs/DATA_GUIDE.md) |
| 가격 계산과 차트 | [주가 엔진](src/admin/priceSim.js) · [수학 검토](docs/PRICE_MATH_REVIEW.md) · [차트 계산](src/chart.js) |
| 개발 현황 | [프로젝트 현황](docs/STATUS.md) · [설계 결정](docs/DECISIONS.md) · [저장소 구조와 규칙](CLAUDE.md) |
| 수학 영상 | [Chapter 01~03 영상 제작 소스](math_animation/README.md) |
