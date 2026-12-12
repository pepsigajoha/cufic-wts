# CUFIC WTS

**시황을 읽고, 조별로 투자하고, 다음 해에 결과를 확인하는 모의투자 게임입니다.** 학생은 차트·재무제표·뉴스를 보고 매매를 결정합니다. 강사가 거래를 열고 연도를 넘기면 각 조의 손익과 순위가 바뀝니다.

![학생 PC 화면. 종목 목록, 장중 가격 차트, 주문 패널을 한 화면에서 확인한다.](docs/screenshots/student-desktop.png)

예시 데이터로 실행한 학생 PC 화면입니다. [모바일과 관리자 화면](#모바일과-관리자-화면)도 볼 수 있습니다.

## 주가는 어떻게 만들어지나요?

게임에서 한 라운드는 1년이고, 가격은 252개 시점으로 나뉩니다. 주가 생성기를 쓰면 하루씩 계산한 마지막 가격이 그해 종가가 됩니다. 엑셀에 종가를 미리 정해 둔 경우에는 시작가와 종가를 고정하고 그 사이의 시세를 채웁니다.

### 1. 주가 생성기로 하루 가격 계산하기

오늘 가격 $S_t$에 하루 동안의 가격 배율을 곱합니다. 하루는 연 단위로 $\Delta t=1/252$입니다.

```math
\begin{aligned}
S_{t+1}^{\mathrm{raw}} &= S_t e^{d_t+v_t+J_t},\\
d_t &= (\mu_t-\sigma_t^2/2-\lambda\kappa)\Delta t,\\
v_t &= \sigma_t\sqrt{\Delta t}\,Z_t.
\end{aligned}
```

- **기본 방향** $\mu_t$는 금리·실업률·물가·GDP·소비심리가 얼마나 변했는지, 평소 수준과 얼마나 다른지를 반영합니다. 환율과 유가의 영향은 종목별 민감도로 계산합니다.
- **일상적인 흔들림** $v_t$에는 종목 간 상관을 반영한 정규 충격 $Z_t$가 들어갑니다. 변동성 $\sigma_t$는 직전 로그수익률과 분산을 바탕으로 GARCH 방식으로 갱신하고 연율로 환산합니다.
- **급등락** $J_t$에는 그날 발생한 점프를 더합니다. 점프 횟수 $N_t$는 평균이 $\lambda\Delta t$인 포아송 분포를 따릅니다. $\lambda$는 연간 평균 점프 횟수입니다.

```math
\begin{aligned}
J_t &= N_t\mu_J + \sqrt{N_t}\,\sigma_J Z_J,\\
\kappa &= e^{\mu_J+\sigma_J^2/2}-1.
\end{aligned}
```

#### 왜 평균을 보정할까요?

평균이 0인 정규 충격도 지수를 취하면 평균 가격 배율을 높입니다. 표준정규 $Z$에 대해 지수 $az-z^2/2$를 완전제곱으로 정리하면 $-(z-a)^2/2+a^2/2$가 됩니다. 이동한 정규 밀도의 적분은 1이므로 평균 배율은 $e^{a^2/2}$입니다. 가격식의 $-\sigma_t^2/2$가 이 효과를 지웁니다.

점프 한 번의 평균 가격 배율은 $1+\kappa$입니다. 독립인 점프가 $n$번이면 평균 배율은 $(1+\kappa)^n$입니다. 이 값을 포아송 확률로 가중해 더하면 $e^{\lambda\kappa\Delta t}$입니다. 가격식의 보정항 $-\lambda\kappa$가 이 효과를 상쇄합니다. 두 충격을 보정하고 나면 평균 배율에는 기본 방향만 남습니다.

```math
\mathbb{E}\!\left[S_{t+1}^{\mathrm{raw}}/S_t \mid \mathcal{F}_t\right]
= e^{\mu_t\Delta t}
```

$\mathcal{F}_t$는 오늘 가격과 변동성처럼 계산 전에 이미 아는 정보입니다. 오늘 주가가 10,000원이고 연율 드리프트가 5%이면, 이 식으로 계산한 다음 가격의 평균은 약 **10,001.98원**입니다. 게임에서는 호가 단위로 반올림하고 100원 하한을 적용하므로 실제 결과의 평균은 달라질 수 있습니다. [엔진 코드](src/admin/priceSim.js) · [상세 수학 검토](docs/PRICE_MATH_REVIEW.md)

### 2. 종가를 정해 두고 장중 시세 채우기

엑셀이나 화면에서 종가를 정했다면 브라운 브리지를 씁니다. 시작가 $P_0$와 종가 $P_{251}$를 로그 가격으로 잇고 중간에 흔들림을 더합니다. $u=k/251$는 처음부터 끝까지 얼마나 왔는지를, $W_k$는 그 시점까지 누적된 정규 충격을 뜻합니다.

```math
\begin{aligned}
\log P_k &= (1-u)\log P_0+u\log P_{251}\\
         &\quad+\sigma_B(W_k-uW_{251}).
\end{aligned}
```

**왜 종가가 그대로일까요?** 첫날은 $u=0$이고 $W_0=0$이라 흔들림이 없습니다. 마지막 날은 $u=1$이라 누적 충격 $W_{251}$에서 같은 값을 빼게 됩니다. 그래서 가운데 시세만 흔들리고 양 끝은 정해 둔 가격에 닿습니다. SQL은 가격을 원 단위로 반올림하고 양 끝값을 직접 넣습니다. [브리지 SQL](supabase/migrations/20260831000045_dual_track_price_paths.sql)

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
