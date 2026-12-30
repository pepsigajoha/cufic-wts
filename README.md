# CUFIC WTS

**청소년이 조별로 기업을 분석하고 투자 결과를 비교하는 모의투자 게임입니다.** 학생은 차트·재무제표·뉴스를 보고 매매를 결정합니다. 강사가 다음 라운드를 열면 새 연도의 주가로 보유 종목을 다시 평가하고 순위를 갱신합니다.

[학생 입장](https://cufic-wts-mobile.vercel.app/) · [관리자 로그인](https://cufic-wts-mobile.vercel.app/?admin=1) · [프로젝트 코드](https://github.com/pepsigajoha/cufic-wts/tree/chore/code-check-2026-11-17) · [주가 공식](#주가-생성에-쓰는-공식) · [로컬 실행](#로컬에서-실행하기)

![3라운드인 2022년의 틱 차트를 보는 학생 PC 화면](docs/screenshots/student-desktop.png)

관리자 **주가 생성기**에서 시드 42와 기본 거시 설정으로 생성한 가격입니다. 같은 경로를 학생 화면에 적용해 **3라운드(2022년) 장 마감 후, 백만전자의 틱 252개**를 펼쳤습니다. 마지막 틱이 그해 종가인 **14,550원**입니다. [모바일과 관리자 화면](#모바일과-관리자-화면)

## 주가 생성에 쓰는 공식

한 라운드는 가상 1년입니다. 틱 차트에서는 그해의 252개 가격을 시간순으로 볼 수 있습니다. 거래 중에는 현재 틱까지 공개되고, 장이 닫히면 마지막 틱까지 보입니다.

**주가 생성기**는 시작가에서 하루씩 계산하고 마지막 값을 그해 종가로 삼습니다. **엑셀·수동 입력**은 종가를 먼저 정하고, 브라운 브리지로 그 사이의 시세를 채웁니다. 아래에 두 계산과 현재 틱을 고르는 식을 모았습니다.

### 1. 주가 생성기

**거시 지표 → 기본 방향.** 지표 $x_j$는 실업률·GDP 성장률·금리·물가·소비심리·환율·유가입니다. 직전과의 차이 $D_j$는 새 변화의 영향을, 평소와의 차이 $G_j$는 현재 수준의 영향을 나타냅니다. $s_j$는 지표마다 단위를 맞추는 값입니다.

```math
D_j=\frac{x_j-x_{j,\mathrm{prev}}}{s_j},
\qquad G_j=\frac{x_j-x_{j,\mathrm{base}}}{s_j}
```

```math
\begin{aligned}
C &= \sum_{j\in A}(w_j^{S}D_j+0.7w_j^{G}G_j),\\
F_j &= w_j^{S}D_j+w_j^{G}G_j,\\
b_i &= m_i(\mu_0+C)+\beta_{i,f}F_f+\beta_{i,o}F_o,\\
\mu_i &= \min(0.6,\max(-0.6,b_i)).
\end{aligned}
```

$A$는 환율과 유가를 뺀 다섯 지표입니다. $F_f,F_o$는 환율과 유가의 효과이고, $\beta_{i,f},\beta_{i,o}$는 종목별 민감도입니다. 기본 연율 드리프트 $\mu_0$는 5%이며, 종목별 계수 $m_i$는 0.5~1.5에서 뽑습니다. ±0.6 제한은 가격 변동 폭이 아니라 드리프트에 적용됩니다.

<details>
<summary>기준값과 기본 가중치</summary>

| 지표 | 기준값 | 단위 조정 | 변화 가중치 | 수준 가중치 |
| --- | ---: | ---: | ---: | ---: |
| 실업률 | 3 | 1 | −0.10 | −0.15 |
| GDP 성장률 | 3 | 1 | 0.25 | 0.25 |
| 금리 | 2 | 1 | −0.20 | −0.20 |
| 물가 | 2 | 1 | −0.15 | −0.15 |
| 소비심리 | 50 | 10 | 0.10 | 0.10 |
| 환율 | 1,300 | 100 | 0.15 | 0.10 |
| 유가 | 75 | 10 | 0.15 | 0.10 |

</details>

**직전 수익률 → 변동성.** 종목 하나를 기준으로 쓰면, 일별 분산 $h_t$는 직전 분산과 로그수익률 $r_{t-1}$에 따라 달라집니다. 수익률은 반올림한 가격을 써서 계산합니다.

```math
\begin{aligned}
g_{t-1}&=\log\max(S_t/S_{t-1},\,0.0001),\\
r_{t-1}&=\min(0.5,\max(-0.5,g_{t-1})).
\end{aligned}
```

변동성은 연율로 환산합니다. 기본 설정에서 실업률이 5 또는 물가가 8을 넘으면 위기 규칙을 적용합니다.

```math
\begin{aligned}
h_0 &= \frac{\omega}{1-\alpha-\beta},\\
h_t &= \omega+\alpha r_{t-1}^2+\beta h_{t-1},\\
\sigma_t^\ast &= \min(\sqrt{252h_t},\,2).
\end{aligned}
```

평소에는 $\sigma_t=\sigma_t^\ast$, 위기 조건에서는 $\sigma_t=\min(1.3\sigma_t^\ast,\,1.2)$입니다. 기본 계수는 $\omega=0.00001$, $\alpha=0.1$, $\beta=0.85$이고, 초기 수익률은 0입니다. $\alpha+\beta$가 1 이상이면 코드가 $\beta$를 $0.99-\alpha$로 바꿔 계산합니다.

**종목 간 상관과 급등락.** 독립 표준정규 난수 벡터 $U_t$에 상관행렬 $R$의 Cholesky 인수 $L$을 곱합니다. $R$의 대각은 1, 나머지는 기본 0.4입니다. 하루는 $\Delta t=1/252$년이고, 점프 횟수 $N_t$는 평균 $m=\lambda\Delta t$의 포아송 분포를 따릅니다. 기본 점프 빈도 $\lambda$는 연 2회입니다. 한 번의 로그 점프는 평균 $\mu_J=-0.05$, 표준편차 $\sigma_J=0.1$이며, $Z_J$는 점프 크기에 쓰는 독립 표준정규 난수입니다.

```math
\begin{aligned}
R&=LL^{\mathsf{T}},\qquad Z_t=LU_t,\\
\Pr(N_t=n)&=e^{-m}m^n/n!,\\
J_t&=N_t\mu_J+\sqrt{N_t}\,\sigma_J Z_J,\\
\kappa&=e^{\mu_J+\sigma_J^2/2}-1.
\end{aligned}
```

**다음 가격.** 종목 하나를 기준으로 보정한 방향 $d_t$, 일상적인 흔들림 $v_t$, 점프 $J_t$를 더한 뒤 지수로 바꿉니다. 호가 단위 $q$로 반올림한 가격이 다음 날 계산에 들어갑니다.

```math
\begin{aligned}
d_t&=(\mu_t-\sigma_t^2/2-\lambda\kappa)\Delta t,\\
v_t&=\sigma_t\sqrt{\Delta t}\,Z_t,\\
S_{t+1}^{\mathrm{raw}}&=S_t e^{d_t+v_t+J_t},\\
n_q&=\lfloor S_{t+1}^{\mathrm{raw}}/q+0.5\rfloor,\\
S_{t+1}&=\max(100,\,q\,n_q).
\end{aligned}
```

호가 단위는 반올림 전 가격이 1천·5천·1만·5만·10만·50만원 이상인 구간에서 각각 5·10·50·100·500·1,000원입니다. 1천원 미만에서는 1원입니다. [엔진 코드](src/admin/priceSim.js) · [상세 수학 검토](docs/PRICE_MATH_REVIEW.md)

### 2. 시작가와 종가를 고정하는 브라운 브리지

양의 시작가 $P_0$와 정해 둔 종가 $P_{251}$ 사이에 장중 시세를 채웁니다. $k$는 0~251번 시점, $u$는 그해 진행 비율입니다. $W_k$는 매 시점의 독립 표준정규 충격을 더한 값이며, $\sigma_B$는 흔들림의 크기입니다. SQL 기본값은 0.0045입니다.

```math
\begin{aligned}
u&=k/251,\qquad W_0=0,\\
W_k&=W_{k-1}+\varepsilon_k,\\
B_k&=W_k-uW_{251},\\
\log P_k&=(1-u)\log P_0+u\log P_{251}\\
        &\quad+\sigma_B B_k.
\end{aligned}
```

SQL은 지수를 취해 가격으로 되돌린 뒤 원 단위로 반올림하고 양 끝값을 직접 넣습니다. [브리지 SQL](supabase/migrations/20260831000045_dual_track_price_paths.sql)

### 3. 타이머로 현재 틱 찾기

시작 시각 $T_0$, 마감 시각 $T_1$, 현재 시각 $T$로 0~251번 틱을 고릅니다. 일시정지 중에는 $T$에 정지 시각을 씁니다.

```math
\begin{aligned}
u &= (T-T_0)/(T_1-T_0),\\
k &= \min(251,\max(0,\lfloor 252u\rfloor)).
\end{aligned}
```

대기 또는 잠금 상태에서는 인덱스가 마지막 점을 가리킵니다. 장중 체결 모드가 열려 있으면 가격 경로의 $k$번째 값을 씁니다. 종가 단일가 모드에서는 그해 종가로 체결합니다. [틱 인덱스 코드](src/chart.js) · [체결가 SQL](supabase/migrations/20260908000050_flat_pricing.sql)

### 간단한 증명

1. **왜 변동성을 보정할까요?** 표준정규 밀도에 $e^{az}$를 곱한 뒤 지수를 완전제곱으로 정리하면 $az-z^2/2=-(z-a)^2/2+a^2/2$입니다. 이동한 밀도의 적분은 1이라 평균 배율은 $e^{a^2/2}$입니다. $a=\sigma_t\sqrt{\Delta t}$를 넣으면 가격식의 $-\sigma_t^2\Delta t/2$가 이 배율을 상쇄합니다.
2. **왜 점프를 보정할까요?** 점프 한 번의 평균 배율은 $1+\kappa$입니다. 독립인 점프가 $n$번이면 평균 배율은 $(1+\kappa)^n$입니다. 포아송 확률을 곱해 더하면 지수급수로 정리되어 $e^{\lambda\kappa\Delta t}$가 됩니다. 가격식의 $-\lambda\kappa\Delta t$가 이를 상쇄합니다.
3. **왜 종목 간 상관이 생길까요?** 독립 표준정규 벡터의 공분산은 단위행렬 $I$입니다. $L$을 곱한 뒤의 공분산은 $LIL^{\mathsf{T}}=R$이 됩니다. 이 상관은 정규 충격에 적용됩니다.
4. **왜 브리지의 종가가 고정될까요?** 첫 점은 $u=0$이고 $W_0=0$이라 $B_0=0$입니다. 마지막은 $u=1$이라 $B_{251}=W_{251}-W_{251}=0$입니다. 따라서 첫 점과 마지막 점에서는 로그 가격이 각각 $\log P_0$, $\log P_{251}$가 됩니다.

두 가격 보정항을 적용하면 계산 전 정보 $\mathcal{F}_t$를 기준으로 아래 등식이 성립합니다. 예를 들어 오늘 가격이 10,000원이고 연율 드리프트가 5%라면, 다음 가격의 **반올림 전 평균**은 약 10,001.98원입니다. 호가 반올림과 100원 하한을 적용하면 결과의 평균은 달라질 수 있습니다.

```math
\mathbb{E}\!\left[S_{t+1}^{\mathrm{raw}}/S_t \mid \mathcal{F}_t\right]
= e^{\mu_t\Delta t}
```
## 모바일과 관리자 화면

<p>
  <img src="docs/screenshots/student-mobile.png" width="200" alt="3라운드 틱 차트와 매수·매도 버튼이 보이는 학생 모바일 화면">
  <img src="docs/screenshots/admin-simulator.png" width="580" alt="3라운드 관리자 주가 생성기의 연도별 종가 미리보기">
</p>

왼쪽은 모바일에서 같은 252개 틱을 펼친 화면입니다. 오른쪽은 관리자 주가 생성기의 연도별 종가 미리보기입니다. 캡처는 로컬에서 생성·적용했고, 운영 DB에는 쓰지 않았습니다.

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
