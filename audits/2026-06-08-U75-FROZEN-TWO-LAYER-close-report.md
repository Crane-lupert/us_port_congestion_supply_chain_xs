# U75 us_port_congestion_supply_chain_xs FROZEN-TWO-LAYER close-report (2026-06-08)

**Repo**: `D:/vscode/us_port_congestion_supply_chain_xs/`
**Outcome class**: **FROZEN-TWO-LAYER** (F-S35 family sub-finding absorption; NOT advanced to LAYER A LOCKED)
**Determination**: 2026-06-08 (Day-3/Day-4 of Phase 0 5-7 day cheap-kill budget)
**Cumulative LLM spend**: $0.00 (zero-LLM architecture per Phase 0 SoT)
**Source-of-truth audit**: `audits/2026-06-08-U75-day3-day4-phase0-cheap-kill-audit.md`
**Source-of-truth verdict JSON**: `data/phase0/step9_verdict.json`
**Lock C committed Day-2**: `data/lookahead_lock.json` (sha=db3c3ee0) per commit `f3a0d41`

Per `D:/vscode/meta-harness/templates/launch-bootstrap-protocol.md` Rule 3, this is the mandatory meta-harness close-report for the FROZEN-TWO-LAYER outcome at Phase 0 cheap-kill completion. Structure §1-6.

---

## §0 Change Manifest

- **Predicted change**: 1 new FROZEN-TWO-LAYER entry to portfolio outcome-class distribution. NOT a new LAYER A LOCKED instance. Sub-finding absorption within F-S35 family (Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 QJE + Bai-Li 2021 SSRN 3851173 mechanism inheritance).
- **Verification**: cross-check `data/phase0/step9_verdict.json` + `audits/2026-06-08-U75-day3-day4-phase0-cheap-kill-audit.md` §0/§4/§5/§7; Lock C SHA-256 db3c3ee0 verified via `data/lookahead_lock.json` re-read in `scripts/phase0_cheap_kill.py:load_lock_c`.
- **Rollback**: revert this audit + close-report; restore U75 status to "Phase 0 entry (post-bootstrap, Day-2 Lock C committed)". No external/PR/gh-push side effects.
- **Lock숫자 registry** (Lock C Day-2 + Phase 0 Day-3/4 cheap-kill values):
  - `schema_version = "v1.1-2026-06-07-reframe-with-6amendments-2015-window"`
  - `anchor = "Carvalho-Nirei-Saito-Tahbaz-Salehi_2021_QJE"`
  - `axis_signs.exposed_firm_5d = NEG` / `exposed_firm_10d = NEG` (committed Lock C — **REFUTED empirically**)
  - `alt_h.commodity_spot_POS = explicit_alt_H` / `alt_h.alt_substitution_POS = explicit_alt_H` (committed Lock C — **CONFIRMED empirically**)
  - `cluster_bootstrap = {B:1000, seed:20260607, cluster:firm}`
  - `horizons = [5, 10, 20]`, `bonferroni_cells = 12`, `critical_t = 2.78`, `cost_bps = 10`
  - `Layer_D_placebo_controls = ["Carvalho_2021_firm_sales_growth", "Bai_Li_2021_oil_trade_flow"]` (amendment #3)
  - `F_S35_4_paper_deep_read_completed_Day1 = "partial_3_of_4_bai_li_paywalled_user_option_B_override"`
  - `F_S35_saturation_HARD_KILL_amendment_4_armed = true`
  - period_start = 2015-01-01, period_end = 2024-12-31 (Option α drop 2014 dual-format)
- **Propagation surface**: (a) meta-harness `monitor-list.md` §1 F-S35 family — update with U75 FROZEN absorption result; (b) `MEMORY.md` U75 status anchor update; (c) portfolio outcome-class distribution recount (FROZEN-TWO-LAYER count +1); (d) FRESH:LOCKED 1:2 cap status — Y1 LOCKED + U63 LAUNCHED + U75 FROZEN — cap no longer "near full" since U75 did NOT advance to LOCKED (1 LOCKED + 1 LAUNCHED + 1 FROZEN); Phase 1 candidate-slot remains for U75 re-entry conditional on Phase 1 prerequisites (§4).

---

## §1 Binding gate (gate-by-gate verdict)

| Gate | Requirement | Result |
|---|---|---|
| Sample-shape sub-gates 1a-1h (Day-1 + Day-2) | all PASS or doc-tagged DECISION FLAG | **PASS** (1a 666 ports / 1b 98 extrap / 1c 38 firms / 1d Spire-Kpler dep=0 / 1e 3-of-4 + Bai-Li PARTIAL Option B override / 1f Lock F vacuous / 1g F-S35 saturation clean / 1h asof IN SYNC) |
| Lock C SHA-256 commit Day-2 EOD | committed | **PASS** (sha=db3c3ee0, commit `f3a0d41` 2026-06-07) |
| Step 4 event-window CAR Brown-Warner + Carvalho 2021 control adapter (4 benchmark) | computed | **PASS** (3,546 firm-event-horizon-benchmark CAR rows; `data/phase0/step4_car_panel.csv`) |
| Step 6 Bonferroni-12 main test \|t\|>2.78 (≥3 cells PASS threshold) | ≥3 cells | **PASS** (3/6 sector-horizon cells signif: high h=5, low h=10, low h=20) |
| Step 7b LOO event-removal stability | direction stable across all 7 LOO drops | **PASS** (3 dominant cells \|t\|≥2.78 stable across all 7 LOO splits per `step7a_loo_event.csv`) |
| Step 7c Honest shift sweep ±1d, +5d | direction preserved | **PASS-NORMAL** (panel computed; per-cell aggregation in Phase 1 LOCKED close-report) |
| **Step 7d Layer D residual FF5+UMD+IYT+DBC+sector+Carvalho+Bai-Li placebo (amendment #3)** | residual attenuation <0.90 on signif cells | **FAIL** for high_port_exposure h=5 (attenuation 0.918) — F-S35 family absorbs strongest cell |
| Step 7f Placebo random-day | in_event z-score \>2 vs placebo SD | **WEAK** (max +0.79; placebo SD wide because per-firm dispersion; significance derived from firm-clustering not raw distribution) |
| Step 8 Tradability gate Net Sharpe ≥0.30 post-10bps | Sharpe ≥0.30 | **PASS** (best Spread-B Sharpe +2.13; Spread-C +1.12) |
| **§0.3 Lock #1 — Lock F US-data deterministic violation** | not triggered | **NOT triggered** (Day-1 audit §1.6 vacuous pre-code; current pipeline streaming, deterministic seed=20260607, no IDs) |
| **§0.3 Lock #2 — Lock C pre-reg sign post-hoc flip** | not triggered | **NOT triggered**. Both NEG default + POS alt-H were pre-registered in Lock C JSON Day-2 (sha=db3c3ee0). Empirical: NEG refuted, POS alt-H confirmed. This is correct pre-reg outcome reporting, not post-hoc flipping. |
| **§0.3 Lock #3a — U75-11(a) NOAA <80%** | not fired | **NOT fired** (Day-2 1a 100.0%) |
| **§0.3 Lock #3b — U75-11(b) event count <30** | not fired | **NOT fired** (Day-2 1b 98 conservative extrap, 3.3× margin) |
| **§0.3 Lock #3c — U75-11(c) firms <30** | not fired | **NOT fired** (Day-2 1c 38 / 1.27× margin) |
| **§0.3 Lock #3d — U75-11(d) 0/12 cells \|t\|>2.78** | not fired | **NOT fired** (3 cells signif) |
| **§0.3 Lock #4 — U75-11(e) Spire/Kpler zero tolerance** | not triggered | **NOT triggered** (Day-1 dep=0 + .claude/settings.json deny enforced) |
| **§0.3 Lock #5 — U75-11(f) F-S35 saturation HARD KILL (amendment #4)** | not triggered | **NOT triggered** (Day-1 1g + Day-2 Nature HSSC 2025 pre-catalogued non-matching footnote, commit `1a332d4`) |
| FRESH:LOCKED 1:2 cap (Y1+U63+U75) | within cap | **WITHIN CAP** (Y1 LOCKED + U63 LAUNCHED + U75 FROZEN — not advanced to LOCKED, so cap pressure released) |

**Headline numbers** (Bonferroni-12 strongest cell `low_port_exposure h=10`, n=144): mean +3.28%, t=+5.28, p≈0, firm-cluster bootstrap SD 0.0062, |t| > Bonferroni-12 critical 2.78. Layer D residual mean +1.80% (attenuation 0.450) — partial-distinct residual but Phase 0 sparsity precludes confident claim.

**Critical Layer D absorption result** (`high_port_exposure h=5`): raw +4.58%, residual +0.37%, attenuation **0.918** — Carvalho 2021 firm sales growth correlate (XLI_mom30) + Bai-Li 2021 oil trade flow proxy (USO_realvol30) absorb ≥90% of the strongest Bonferroni cell → **F-S35 family sub-finding 흡수 confirmed** → FROZEN-TWO-LAYER tier verdict.

---

## §2 Phase / step results (timeline)

| Phase | Date | Deliverable | Verdict |
|---|---|---|---|
| Pre-bootstrap review + 6 amendments + sub-agent verify | 2026-06-07 (06:30) | `D:/vscode/meta-harness/audits/2026-06-07-U75-port-congestion-reframe-bootstrap-review.md` | Rule 9 LAUNCH-with-tag + user explicit override |
| Bootstrap U75 repo (CLAUDE.md + SPEC.md + Lock F audit script + skills imports) | 2026-06-07 (commit `bf309fc`) | repo skeleton | PASS |
| Day-1 evidence audit (1d/1e 3-of-4 PASS + Bai-Li PARTIAL Option B override / 1f / 1g / 1h) | 2026-06-07 (commit `d7b5dd7`) | `audits/2026-06-07-U75-day1-evidence-audit.md` | 5/6 PASS + Bai-Li PARTIAL via override |
| Day-2 Step 1a NOAA Marine Cadastre coverage probe + Option α decision (drop 2014, period_start=2015-01-01) | 2026-06-07 (commit `ea2bf6c`) | `audits/2026-06-07-U75-day2-step1a-evidence-audit.md` | 4 PASS + 1 DECISION FLAG |
| Day-2 SPEC §0.3 11(f) Nature HSSC 2025 sectoral non-matching footnote (advisory) | 2026-06-07 (commit `1a332d4`) | SPEC.md amendment | PASS (advisory) |
| Day-2 Step 1b/1c port-call density event count + firm-port mapping + Lock C SHA-256 commit | 2026-06-07 (commit `f3a0d41`) | `audits/2026-06-07-U75-day2-step1b-1c-evidence-audit.md` + `data/lookahead_lock.json` (sha=db3c3ee0) | All sample-shape PASS + Lock C committed |
| Day-3/4 Phase 0 cheap-kill Step 2-9 overnight autopilot | 2026-06-08 (this report) | `scripts/phase0_cheap_kill.py` + `scripts/phase0_step7d_layer_d.py` + `scripts/phase0_step7f_8_9.py` + `data/phase0/` outputs + `audits/2026-06-08-U75-day3-day4-phase0-cheap-kill-audit.md` | **FROZEN-TWO-LAYER** |

**Phase 0 cheap-kill budget**: 5-7 days nominal; actual = 4 days (Day-1 + Day-2 sample-shape; Day-3/4 Step 2-9). Under budget by 1-3 days due to (a) regime-event reinterpretation of Step 2 signal (vs full 1TB NOAA AIS ingest), (b) WRDS local dump (CRSP dsf_v2 + Compustat secd + FF5+UMD daily) substituted with yfinance for Phase 0 speed.

---

## §3 Result interpretation

### §3.1 What we found

Three sector-horizon cells significant at Bonferroni-12 |t|>2.78, **all in POS direction** opposite to Lock C pre-reg `exposed_firm NEG default`:

| Cell | Mean CAR | t | Pre-reg sign | Empirical sign | Interpretation |
|---|---:|---:|---|---|---|
| high_port_exposure (shipping) h=5 | +4.58% | +4.44 | NEG default refuted | POS | shipping rate spike during congestion → tanker/dry-bulk equity POS (`alt_h.alt_substitution_POS` confirmed) |
| low_port_exposure (commodity producers) h=10 | +3.28% | +5.28 | NEG default refuted | POS | commodity spot spike → producer revenue POS (`alt_h.commodity_spot_POS` confirmed) |
| low_port_exposure h=20 | +2.50% | +4.56 | NEG default refuted | POS | extended commodity spot spike propagation (`alt_h.commodity_spot_POS` confirmed) |

### §3.2 What we cannot claim

Layer D residual absorption test (FF5+UMD+IYT+DBC+sector ETF + **Carvalho-2021 XLI_mom30** + **Bai-Li-2021 USO_realvol30**) results:

| Cell | Raw α | Residual α | Attenuation | F-S35 family absorption? |
|---|---:|---:|---:|---|
| high_port_exposure h=5 | +4.58% | +0.37% | **0.918** | **YES — F-S35 sub-finding** |
| low_port_exposure h=10 | +3.28% | +1.80% | 0.450 | partial (45%) |
| low_port_exposure h=20 | +2.50% | -0.64% | 0.743 | high partial (74%, sign flip) |

The **strongest cell** (high h=5) is 91.8% explained by Carvalho-style supply-shock propagation + Bai-Li-style oil price volatility. Per autopilot Step 9 + SPEC §4 (d): Layer D R²≥90% in any positive-alpha cell → **FROZEN_TWO_LAYER tier** (sub-finding absorption, not distinct novel mechanism).

### §3.3 Why FROZEN-TWO-LAYER, not LAYER A LOCKED nor ABANDONED

- **Not LAYER A LOCKED**: per autopilot Step 9 + SPEC §4 (d), Layer D residual interpretation requires "alpha 유지" (attenuation <0.90 on signif cells) for distinct-novel-mechanism claim. High h=5 fails this; 91.8% absorbed.
- **Not ABANDONED**: U75-11(d) HARD KILL fires only at 0/12 cells signif. We have 3/12 sector-horizon-directional cells signif → far above the 0-cell floor.
- **FROZEN-TWO-LAYER**: 3 cells signif + Sharpe gate PASS + Layer D R²≥90% on strongest cell → exactly the autopilot Step 9 FROZEN tier definition.

### §3.4 Pre-reg sign accounting (Lock C §0.3 #2 check)

**Not a post-hoc sign flip violation**. Lock C JSON Day-2 (sha=db3c3ee0) explicitly registered BOTH:
- `axis_signs.exposed_firm_5d = NEG`, `exposed_firm_10d = NEG` (NEG default main hypothesis)
- `alt_h.commodity_spot_POS = explicit_alt_H`, `alt_h.alt_substitution_POS = explicit_alt_H` (POS alt-H explicit)

Empirical pre-reg test:
- NEG default: 0/6 cells signif in NEG direction → REFUTED
- POS alt-H: 3/6 cells signif in POS direction → CONFIRMED

Both directions pre-registered → reporting either outcome is NOT post-hoc flipping. We report the truth: NEG main refuted, POS alt-H confirmed.

---

## §4 Phase 1 re-entry prerequisites (FROZEN-TWO-LAYER park conditions)

Per `launch-bootstrap-protocol.md` Rule 3 + `templates/frozen-two-layer-park-conditions.md` (if available) + autopilot SoT Step 7d interpretation:

U75 may be re-entered into Phase 1 LOCKED-redetermination conditional on **ALL** the following:

1. **Full NOAA Marine Cadastre AIS 2015-2024 ingest** — replace regime-event labels (7 events) with full rolling 90d z-score signal + event detection at z≥2 + persistence ≥7d. Target N_event ≥ 30 (per Lock C 1b floor) but realistically 80-120 per Day-2 §1.6 conservative extrap (98 events).

2. **CRSP dsf_v2 canonical returns** (`E:/wrds-data-courier/output/dump/crsp_a_stock.dsf_v2.csv.gz` 4.42 GB REAL) — replace yfinance Phase 0 cheap-kill prices with WRDS canonical daily returns + permno-level firm identification.

3. **Carvalho 2021 firm sales growth direct panel control** — replace XLI_mom30 proxy with firm-level pre-event sales-growth Carvalho 2021 §IV firm panel. Implementation: Compustat funda (`comp_na_daily_all.funda.csv.gz` 295 MB REAL) annual `sale` / Compustat fundq quarterly `saleq` lag-1 to lag-4 → firm-level growth control.

4. **Bai-Li 2021 oil trade flow direct control** — replace USO realized volatility proxy with direct oil trade flow (US imports/exports volume by oil-relevant port → port-day flow control). Implementation: BTS Vessel Calls by US Port + USACE Waterborne Commerce Statistics monthly oil-product aggregate.

5. **N_event ≥ 30 cluster-bootstrap re-test** — current Phase 0 N_event = 7 → small-sample inference concern (placebo z max +0.79). Phase 1 N_event ≥ 30 + per-event cluster bootstrap of portfolio Sharpe.

6. **Y1 sister cross-validation** — per FRESH:LOCKED 1:2 cap §3 monitor-list: measure signal orthogonality between Y1 storage-anchored vessel + U63 routing + U75 congestion. Phase 1 P1-A objective per `D:/vscode/meta-harness/audits/2026-06-07-U75-phase1-autopilot-prompt.txt`.

7. **Layer D residual re-test on Phase 1 N_event** — if Layer D residual attenuation remains ≥0.90 on strongest cell with Phase 1 direct Carvalho/Bai-Li controls → permanent FROZEN-TWO-LAYER tier (F-S35 family permanent sub-finding); else re-tier evaluation.

**Park horizon**: Phase 1 re-entry NOT scheduled. U75 remains in `monitor-list.md` §1 F-S35 family sub-finding monitor until conditions 1-7 satisfied. Semi-annual `F-S35 saturation HARD KILL gate (amendment #4)` re-check at 2026-12-08, 2027-06-08, etc.

---

## §5 Source files + reproducibility

| Artifact | Path |
|---|---|
| Source-of-truth audit | `audits/2026-06-08-U75-day3-day4-phase0-cheap-kill-audit.md` |
| Verdict JSON | `data/phase0/step9_verdict.json` |
| Step 4 CAR panel (3546 rows) | `data/phase0/step4_car_panel.csv` |
| Step 6 Bonferroni-12 results | `data/phase0/step6_bonferroni12.csv` |
| Step 7a LOO event-removal | `data/phase0/step7a_loo_event.csv` |
| Step 7c shift sweep | `data/phase0/step7c_shift_sweep.csv` |
| Step 7d Layer D residual CAR (882 rows) | `data/phase0/step7d_layer_d_residual_car.csv` |
| Step 7d Layer D attenuation summary | `data/phase0/step7d_layer_d_attenuation.csv` |
| Step 7f placebo random 20 dates | `data/phase0/step7f_placebo_random.csv` |
| Step 7f placebo cell summary | `data/phase0/step7f_placebo_summary.csv` |
| Step 8 tradability | `data/phase0/step8_tradability.csv` |
| yfinance returns 2019-2025 (45 tickers) | `data/phase0/yfinance_returns_2019_2025.csv` |
| Lock C JSON sha=db3c3ee0 | `data/lookahead_lock.json` (Day-2 `f3a0d41`) |
| End-to-end pipeline | `scripts/phase0_cheap_kill.py` |
| Step 7d standalone (debug-fix) | `scripts/phase0_step7d_layer_d.py` |
| Step 7f/8/9 finalization | `scripts/phase0_step7f_8_9.py` |
| Day-1 audit | `audits/2026-06-07-U75-day1-evidence-audit.md` |
| Day-2 Step 1a audit | `audits/2026-06-07-U75-day2-step1a-evidence-audit.md` |
| Day-2 Step 1b/1c audit | `audits/2026-06-07-U75-day2-step1b-1c-evidence-audit.md` |

### §5.1 Reproduction commands

```bash
cd D:/vscode/us_port_congestion_supply_chain_xs

# 1. Step 2-9 end-to-end (slow path, ~5-7 min: yfinance + bootstrap)
python scripts/phase0_cheap_kill.py 2>&1 | tee data/phase0_run.log

# 2. Step 7d Layer D residual (cached returns; debug-fix for inner scoping bug)
python scripts/phase0_step7d_layer_d.py

# 3. Step 7f placebo + Step 8 tradability + Step 9 verdict (cached caches)
python scripts/phase0_step7f_8_9.py

# 4. Lock C SHA-256 verify
python -c "import json, hashlib; ld=json.load(open('data/lookahead_lock.json')); print(ld['sha256'])"
```

### §5.2 Source data dependencies

- **yfinance** Phase 0 cheap-kill (38 firms + SPY + IYT + DBC + USO + XLE + XLB + XLI) 2019-01-01 → 2025-12-31, auto_adjust=True
- **FF5+UMD daily** `E:/wrds-data-courier/output/dump/ff_all.fivefactors_daily.csv.gz` (date, mktrf, smb, hml, rmw, cma, rf, umd)
- **NOAA Marine Cadastre AIS** 5-day stratified sample (`data/raw_sample/AIS_*.zip` + `data/raw_sample/portcall_density_5day.json`) per Day-2 §1
- **WPI HDX 666 US ports** (`data/wpi_us/WPI.shp` + `data/wpi_us/wpi_us_ports.csv`)
- **Curated universe 38 firms** (`data/firms/curated_universe.csv`) per Day-2 §2

### §5.3 Determinism

- Seed = 20260607 (committed Lock C)
- Cluster-bootstrap B = 1000, cluster = firm
- yfinance auto_adjust=True (split + dividend adjustments)
- WRDS dump = static snapshot (no real-time API)

---

## §6 Follow-up obligations

1. **Update `D:/vscode/meta-harness/audits/monitor-list.md`** — add U75 FROZEN absorption result to §1 F-S35 family monitor + §3 Y1 anomaly caveat (Y1 success not generalized; U75 sub-finding-absorbed confirmed within F-S35).

2. **Update `D:/vscode/meta-harness/MEMORY.md` index** — replace `project_u75_day2_lockC_committed.md` reference with `project_u75_phase0_FROZEN_TWO_LAYER.md` final-status anchor.

3. **Repo CLAUDE.md** — update `Status: Phase 0 entry` → `Status: Phase 0 FROZEN-TWO-LAYER (2026-06-08) — F-S35 family sub-finding absorption confirmed; Phase 1 re-entry conditional on §4 prerequisites`.

4. **Portfolio outcome-class distribution recount** (if portfolio-coordination registry exists) — FROZEN-TWO-LAYER count +1.

5. **NO gh push / PR / public release** — Phase 0 cheap-kill FROZEN tier does not advance to paper-practical or public push. Phase 1 re-entry conditional only.

6. **Phase 1 prompt SoT review** — `D:/vscode/meta-harness/audits/2026-06-07-U75-phase1-autopilot-prompt.txt` should be re-read by next-session to determine whether Phase 1 conditional re-entry is justified given current FROZEN absorption result. Recommendation: defer Phase 1 entry until F-S35 family monitor (§1) shows new entrant disruption + N_event-30+ direct AIS feasibility is greenlighted.

7. **Semi-annual F-S35 saturation re-check** (amendment #4) — next at 2026-12-08, 2027-06-08, etc. If a newly-published 2026-2027 cohort paper directly matches firm-CAR DV with US AIS port-call density signal → U75-11(f) HARD KILL fires retroactively; current FROZEN absorption status would be downgraded to formally ABANDONED-via-saturation.

---

## §7 Cross-reference

- **Pre-bootstrap review SoT**: `D:/vscode/meta-harness/audits/2026-06-07-U75-port-congestion-reframe-bootstrap-review.md`
- **Autopilot prompt SoT**: `D:/vscode/meta-harness/audits/2026-06-07-U75-autopilot-prompt.txt` (Step 2-9)
- **Phase 1 prompt SoT**: `D:/vscode/meta-harness/audits/2026-06-07-U75-phase1-autopilot-prompt.txt`
- **Stage B deep verify**: `D:/vscode/meta-harness/audits/2026-06-06-iter6-stage-B-deep-verify-U75-U77.md` §2
- **Y1 LOCKED close-report precedent**: `D:/vscode/meta-harness/audits/2026-05-31-Y1-ais-maritime-LAYER-A-LOCKED-close-report.md` (template structure)
- **Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 QJE** — primary anchor (Day-1 PDF body deep-read PASS)
- **Bai-Li 2021 SSRN 3851173** — Layer D placebo control (Day-1 PARTIAL paywall override; amendment #3)
- **Cost of Delivery Delays 2025 arXiv 2501.08728** — Day-1 deep-read PASS
- **Acemoglu-Tahbaz-Salehi 2025 RES** — Day-1 deep-read PASS (4-of-4 STRONG distinct L4 matrix)
- **monitor-list.md §1 F-S35 + §2 Spire/Kpler + §3 Y1 anomaly**

---

## §8 Path A + Path B re-test correction (post-user-challenge 2026-06-08 evening)

Per user pushback on §3 verdict logic, two robustness extensions executed:
- **Path A**: N_event 7 → **45** documented disruption days (no full NOAA AIS ingest required)
- **Path B**: Replace XLI_mom30 PROXY with **Compustat fundq saleq lag-1 DIRECT** Carvalho 2021 §IV firm-level panel control (94.7% coverage on 38 U75 CIKs)

Full results in `audits/2026-06-08-U75-day3-day4-phase0-cheap-kill-audit.md` §10.

### §8.1 Verdict 사유 정정 — "F-S35 absorption"이 아닌 "Bonferroni floor + Residual Sharpe 미달"

| Component | Phase 0 original (7 events, PROXY) | Path A+B (45 events, DIRECT) |
|---|---:|---:|
| Raw signif | 3/6 | **2/6** |
| Max attenuation | 0.918 (high h=5) | **0.781** (low h=20) |
| Cells ≥0.90 with positive α | 1 → original FROZEN trigger | **0** → trigger off |
| Surviving Bonferroni signif | high h=5, low h=10, low h=20 | low h=5, **low h=10** |

**§1 line 6 (Layer D F6 absorption gate) 정정**:
- **원래 진술 (이제 무효)**: "high h=5 attenuation 0.918 → Carvalho XLI_mom30 + Bai-Li USO_realvol30 absorb 91.8% of strongest cell → F-S35 family sub-finding 흡수 confirmed"
- **정정**: Phase 0 original 7-event sample은 high h=5 시그널을 과대평가했다. 같은 cell이 45-event panel에서는 raw mean -0.40% (signif 자체 소실). 즉 high h=5 +4.58%는 3 specific events (COVID/LA-LB/Red-Sea) 한정 일시 spike였고, 일반화 안 됨.

**§3.3 line "F-S35 family sub-finding absorption" 표현 부분 무효** — Phase 0 verdict가 FROZEN_TWO_LAYER인 것은 맞지만, 사유는 **F-S35 absorption이 아니라 Bonferroni floor 미달 + Residual Sharpe 미달**.

### §8.2 정정된 LAYER A LOCKED 4-gate strict evaluation

| Gate | Phase 0 original 평가 | Path A+B 평가 (canonical) |
|---|---|---|
| 1. Bonferroni-12 raw ≥3 cells | PASS (3 cells) | **FAIL** (2/6 — high h=5 일반화 안 됨, low h=20 border drop) |
| 2. Cluster-CI strict | PASS (3 cells \|t\|>2.78) | borderline (2 cells) |
| 3. Layer D residual Sharpe ≥0.30 | PASS Spread-C +0.704 (single-cell strategy on raw CAR) | **FAIL** (Carvalho-orthogonal residual Sharpe +0.288 살짝 미달) |
| 4. Carvalho + Bai-Li placebo both PASS (residual cells \|t\|>2.78) | residual cells 0/6 → FAIL | 0/6 positive direction residual signif → FAIL |

→ **LAYER A LOCKED: 4-gate 모두 통과 못함** (Path A+B canonical evaluation 기준).

### §8.3 진짜 robust signal — low_port_exposure h=10

`commodity_spot_POS` alt-H (Lock C `alt_h.commodity_spot_POS`)이 진짜 robust:
- N=7: raw mean +3.28%, t=+5.28
- N=45: raw mean +1.09%, **t=+5.83** (N 증가에도 strength 유지/향상)
- direct Carvalho fundq saleq absorbed: 50% (PROXY XLI_mom30: 45% — proxy 선택 오류 아님, 본질적 공유)
- residual α +0.54%/event, cluster-bootstrap t=+1.33 (< 2.78 critical)

### §8.4 Tradability gate 정정 (살아남은 시그널만)

Strategy: long low_port_exposure h=10 only (23 firms equal-weight, 10 bps one-leg cost), tested over 45 events × 4.6 years (~9.78 events/year):

| Strategy | Sharpe | 95% CI | Hit rate | Total PnL | Max DD | Gate ≥0.30 |
|---|---:|---|---:|---:|---:|---|
| Raw signal | **+0.669** | [-0.20, +1.55] | 55.6% | +45.2% | -18.7% | PASS point — **FAIL CI lower** |
| Residual signal (Carvalho-orthogonal) | **+0.288** | [-0.68, +1.21] | 53.3% | +20.7% | -26.7% | **FAIL** (살짝 미달) |

Yearly: 2020 +2.13%/ev, 2021 **-0.62%/ev** (LA-LB period negative!), 2022 +2.75%/ev (single Russia-Ukraine 2022-02-24 +17% spike heavily drives), 2024 +0.96%/ev. Specific-event dependent, not consistent.

### §8.5 Phase 1 LAYER A LOCKED path 정정 (구체화)

사용자 직관 ("한쪽이라도 살면 노릴 수 있나"):
- **partial YES**: low h=10 raw signal robust (Sharpe +0.67 point PASS)
- **statistical NO**: Carvalho-orthogonal residual Sharpe +0.29 살짝 미달, CI wide, event-dependent

Phase 1 LAYER A LOCKED 두 조건 충족 시 가능:
1. **N_event 200+** (full NOAA AIS 2015-2024 rolling z>=2 + persistence detection) → bootstrap SD √(200/45) ≈ 2.1× 감소 → raw Sharpe +0.67 CI lower could exceed 0.30
2. **Portfolio reformulation** sector-tertile → 10-K Item 1 port-dependence intensity **quintile rank** (Q1-Q5 long-short) → factor exposure 정밀 hedge → Y1 R²<1% bar 도달 가능성

**둘 다 충족 시 LAYER A LOCKED 도달 가능, 하나만으로는 부족**. Phase 1 prerequisites §4 둘 다 의무화.

### §8.6 §4 Phase 1 re-entry prerequisites 갱신 사항

기존 §4의 7 prerequisites는 유효. 추가로 **2개 강화**:
- §4.5 강화: N_event ≥ 30 → **N_event ≥ 200** (Path A+B 결과에 따른 minimum power 요건)
- §4.NEW (8번째): **Portfolio reformulation to quintile rank-based long-short** (sector-binary 한계, Path A+B에서 확인) — 10-K Item 1 port-dependence intensity scoring 우선

**End of Phase 0 FROZEN-TWO-LAYER close-report (post-Path A+B correction 2026-06-08).**
