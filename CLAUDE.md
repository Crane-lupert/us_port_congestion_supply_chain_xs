# us_port_congestion_supply_chain_xs — U75

**ID**: U75 — Port congestion × US commodity producer equity cross-section (REFRAME path)
**Status**: **Phase 0 FROZEN-TWO-LAYER (2026-06-08)** — F-S35 family (Carvalho 2021 + Bai-Li 2021) sub-finding absorption confirmed; Phase 1 re-entry conditional on prerequisites in `audits/2026-06-08-U75-FROZEN-TWO-LAYER-close-report.md` §4
**Anchor classification**: PARTIAL via **Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 QJE** anchor swap + event-study DV + US-only NOAA constraint (L2 auto-down + L4 STRONG distinct 4-of-4 verified)
**Phase 0 verdict numbers**: Bonferroni-12 = 3 / 6 sector-horizon cells signif (|t|>2.78, all POS direction); Sharpe gate PASS (best 2.13); Layer D max attenuation 0.918 (high h=5) → FROZEN-TWO-LAYER trigger
**Pre-reg accounting**: Lock C `axis_signs.exposed_firm NEG default` REFUTED (0/6 NEG-direction signif); Lock C `alt_h.commodity_spot_POS + alt_substitution_POS` CONFIRMED (3/6 POS-direction signif) — both pre-registered Day-2 Lock C sha=db3c3ee0; §0.3 #2 Lock C post-hoc sign flip NOT TRIGGERED
**Phase 0 duration**: 5-7 days nominal; actual 4 days, $0 LLM
**Rule 9 verdict**: LAUNCH-with-tag executed (user explicit override 2026-06-07); composite P(HARD KILL fire) 55-70% post-amendment resolved at FROZEN tier (NOT advanced to LOCKED, NOT ABANDONED)

## Source-of-truth pointers

- **Pre-bootstrap review (THE SoT)**: `D:/vscode/meta-harness/audits/2026-06-07-U75-port-congestion-reframe-bootstrap-review.md`
- **Sub-agent F-S35 4-paper deep-read verify**: 2026-06-07 sub-agent opus result (this CLAUDE.md §A.4 captures key findings)
- **Stage B deep verify**: `D:/vscode/meta-harness/audits/2026-06-06-iter6-stage-B-deep-verify-U75-U77.md` §2
- **Autopilot prompt SoT**: `D:/vscode/meta-harness/audits/2026-06-07-U75-autopilot-prompt.txt`
- **Phase 1 prompt SoT**: `D:/vscode/meta-harness/audits/2026-06-07-U75-phase1-autopilot-prompt.txt`
- **Sister Y1 LOCKED precedent**: `D:/vscode/meta-harness/audits/2026-05-31-Y1-ais-maritime-LAYER-A-LOCKED-close-report.md`

## Operational guardrails (P1 anti-pattern only + amendments)

### Strict 3 binary anti-pattern + 1 zero-tolerance + 1 newly-published gate (KILL)
1. **Lock F US-data deterministic violation** → KILL
2. **Lock C pre-reg sign post-hoc flip** → KILL
3. **Data-validity HARD KILL**:
   - U75-11(a): NOAA US 200-port AIS 2014-2024 coverage <80%
   - U75-11(b): US port-call density event count <30
   - U75-11(c): firm-port exposure mapping <30 firms
   - U75-11(d): Layer A pre-check 0/12 cells |t|>2.78 Bonferroni-12
4. **U75-11(e) ZERO TOLERANCE**: Spire/Kpler API import/data fetch (Y1 sister inheritance from monitor-list §2) → AUTO ABANDON
5. **U75-11(f) NEW (amendment #4)**: F-S35 saturation family newly-published direct-match firm-CAR DV paper (2026 cohort) detected during Phase 0 → ABANDON. Stage 1 search semi-annual 의무.

### Advisory floor (NOT strict KILL)
- Sub-period event distribution
- Bonferroni-K threshold (K 조정 가능)
- LOO robustness margin

## 4-layer governance (mandatory)

### (a) WRDS access — local dump path only (Rule 6)
- `E:/wrds-data-courier/output/dump/` files only
- 사용 schemas: `crsp_a_stock.dsf_v2` 4.42 GB REAL + `comp_na_daily_all.funda` 295 MB REAL

### (b) LLM call — portfolio-coordination only (Rule 6)
- $0 LLM expected for Phase 0 (numerical signal)

### (c) External-API reachability (Rule 7 CDP corroboration)
- NOAA Marine Cadastre (`marinecadastre.gov`) — verified §A free, Y1 path
- DO NOT touch: Spire (`spire.com`), Kpler (`kpler.com`) — zero tolerance lock
- F-S35 anchor PDFs: arXiv 2501.08728 / NBER w19246 / SSRN 3851173 — urllib first, CDP fallback if 403

### (d) As-of date semantics (Rule 8 vendored asof)
- AIS event-date join with CRSP CAR via sort-before-drop_duplicates
- Compustat Pattern A: `rdq` SAFE, `datadate` UNSAFE

## Skills imported

@D:/vscode/meta-harness/skills/karpathy-guidelines/SKILL.md
@D:/vscode/meta-harness/skills/abandon-criteria/SKILL.md
@D:/vscode/meta-harness/skills/drift-watchdog/SKILL.md
@D:/vscode/meta-harness/skills/protected-long-task/SKILL.md
@D:/vscode/meta-harness/skills/inter-repo-autonomy/SKILL.md
@D:/vscode/meta-harness/skills/repo-autonomy-overnight/SKILL.md

## §A L4 STRONG distinct 4-paper matrix (amendment #2 — sub-agent verify 2026-06-07)

F-S35 saturation family 4-paper Stage 3 deep-read 결과 **4-of-4 모두 firm-level event-window CAR DV 사용 안 함**:

| Paper | DV class distinct | Sample distinct | Event trigger distinct | Mechanism distinct | Verdict |
|---|---|---|---|---|---|
| Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 QJE (firm sales growth panel, Japan 2011 earthquake) | STRONG | STRONG | STRONG | weak | **3 STRONG + 1 weak** |
| Acemoglu-Tahbaz-Salehi 2025 RES (theoretical macro model, no empirical) | STRONG | STRONG | STRONG | STRONG | **4 STRONG** |
| Bai-Li 2021 SSRN 3851173 (oil trade flow + price volatility, search-matching) | STRONG | weak (oil overlap) | weak (search-matching) | STRONG | **2 STRONG + 2 weak** ⚠️ weakest edge |
| Cost of Delivery Delays 2025 arXiv 2501.08728 (calibrated macro output/price) | STRONG | weak (US imports) | STRONG | STRONG | **3 STRONG + 1 weak** |

L4 verdict per `templates/prior-art-strict-checklist.md` §3: **4-of-4 papers ≥2 axes STRONG distinct → PROCEED launch consideration**.

## §0.4 Risks + Y1 anomaly caveat + Bayesian prior explicit (amendment #5)

### Bayesian prior explicit (amendment #5)
- Event-study class default: 25-35%
- PARTIAL tier L2 auto-down: -5pp to -10pp → 17.5-30%
- L4 STRONG distinct 4-of-4 verified → prior 회복 25-35%
- composite P(HARD KILL fire) post-amendment: **55-70%** (Rule 9 LAUNCH-with-tag bracket)

### 4 critical risks (post-amendment)
1. **F-S35 saturation family (monitor-list §1 Tier 2)** — mitigation = L4 STRONG distinct 4-of-4 verified + Bai-Li placebo control (amendment #3) + saturation HARD KILL (1f, amendment #4)
2. **Y1 sister cluster + FRESH:LOCKED 1:2 cap 도달 risk** — Y1 LOCKED + U63 LAUNCHED + U75 LAUNCH = 3 NOAA-AIS candidates. cap 도달. Mitigation = signal axis differentiation explicit (Y1 = anchored-vessel SOG + storage; U63 = fleet diversion routing; U75 = port-call density congestion). Phase 1 cross-validation 의무.
3. **Bai-Li 2021 oil narrow overlap (weakest L4 edge)** — mitigation = Layer D residual 안 Bai-Li placebo control (amendment #3) → orthogonality 직접 측정. residual 후 alpha 소실 시 frozen-two-layer (Bai-Li sub-finding 흡수).
4. **Carvalho 2021 firm-output panel adjacent DV** — mitigation = Layer D residual 안 Carvalho firm-output growth placebo control.

### Y1 anomaly caveat (mandatory per monitor-list.md §3)
Y1 success = rare anomaly. U75 PROCEED via Carvalho swap PARTIAL + L4 STRONG distinct + F-S35 mitigation. NOT generalizable alt-data claim.

## Probe-repo-local-only lock
- Phase 0 probe 실행 = 본 repo session 만

## DO NOT TOUCH
- `D:/vscode/ais_maritime_shipping_xs/` (Y1 LOCKED, sister)
- `D:/vscode/us_ais_route_diversion_event_study_xs/` (U63 sister, separate)
- `D:/vscode/personal_bot_*/`

## Cross-reference
- `D:/vscode/meta-harness/CLAUDE.md`
- `D:/vscode/meta-harness/audits/monitor-list.md` §1 Tier 2 F-S35 + §2 Spire/Kpler + §3 Y1 anomaly
- Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 QJE (NEW PRIMARY ANCHOR — Day-1 PDF body deep-read mandatory, amendment #6)
- Bai-Li 2021 SSRN 3851173 / Cost of Delivery Delays arXiv 2501.08728 / Acemoglu-Tahbaz-Salehi 2025 RES (Day-1 deep-read mandatory)

**End of CLAUDE.md (≤200 lines).**
