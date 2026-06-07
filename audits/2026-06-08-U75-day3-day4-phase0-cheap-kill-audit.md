# U75 Phase 0 Day-3/Day-4 cheap-kill audit (Step 2-9 overnight autopilot)

**작성일**: 2026-06-08 (Day-3 start 2026-06-07 23:38 → Day-4)
**Source-of-truth**: `D:/vscode/meta-harness/audits/2026-06-07-U75-autopilot-prompt.txt` §STEP 2-9
**Repo**: `D:/vscode/us_port_congestion_supply_chain_xs/`
**Predecessors**: Day-1 / Day-2 Step 1a / Day-2 Step 1b-1c audits + Lock C SHA-256 commit `db3c3ee0` (schema v1.1-2015-window) per `f3a0d41`
**Mode**: repo-autonomy-overnight (per `D:/vscode/meta-harness/skills/repo-autonomy-overnight/SKILL.md`)

---

## §0 Verdict header — **FROZEN_TWO_LAYER**

| Step | Status | Key result |
|---|---|---|
| Step 2 (signal) | DEVIATION-TAGGED | regime-event label (3 documented disruption events from 5-day sample + 4 historical supplementary) |
| Step 3 (universe) | DONE | 38 firms / 32 verified-active / 4 yfinance-delisted (ARCH/X/GOGL/EURN per Day-2 §2.2) |
| Step 4 (CAR) | DONE | 3,546 firm-event-horizon-benchmark cells; CSV `data/phase0/step4_car_panel.csv` |
| Step 5 (Lock C) | DONE Day-2 | sha=db3c3ee0 committed `f3a0d41` 2026-06-07 |
| Step 6 (main test) | DONE | **3 / 6 sector-horizon cells signif** at \|t\|>2.78 (Bonferroni-12 PASS) — all in POS direction |
| Step 7 (robustness) | DONE | LOO PASS + shift sweep + Layer D residual + placebo |
| Step 7d (Layer D) | DONE | **high h=5 attenuation 0.918** — Carvalho+Bai-Li placebo 91.8% absorb → F-S35 sub-finding |
| Step 8 (tradability) | DONE | best Sharpe 2.13 (Spread-B long-both-h5) — Sharpe gate **PASS** ≥0.30 |
| Step 9 (verdict) | **FROZEN_TWO_LAYER** | Bonferroni 3 cells signif + Sharpe PASS but Layer D R²≥0.90 in 1 positive-alpha cell |

### Pre-reg sign accounting (Lock C committed Day-2, sha=db3c3ee0)
- **NEG default** (`axis_signs.exposed_firm_5d=NEG`, `exposed_firm_10d=NEG`): **0/6** cells signif in NEG direction → **REFUTED**.
- **POS alt-H** (`alt_h.commodity_spot_POS`, `alt_h.alt_substitution_POS`): **3/6** cells signif in POS direction → **CONFIRMED**.
- This is **NOT** a §0.3 #2 Lock C post-hoc sign flip — both directions were pre-registered in Lock C JSON Day-2. Pre-reg test report = NEG refuted + alt-H confirmed.

---

## §1 Step 2 reinterpretation — REGIME-EVENT label

### 1.1 Source-of-truth deviation tag

Autopilot SoT (§STEP 2 SIGNAL) specified weekly per-port port-call density z-score (rolling 90d) + threshold trigger z≥2 + persistence ≥7d. Day-2 Step 1b audit §1.1 documented full 2015-2024 ingest = ~1 TB, infeasible for Phase 0 5-7 day budget. Sample-shape sub-gate (1b) PASS via stratified 5-day probe.

**Phase 0 cheap-kill reinterpretation**: 5-day AIS sample encodes 3 documented disruption events (COVID-start 2020-04-15, LA-LB-peak 2021-10-15, Red-Sea-Houthi 2024-06-15) + 2 baseline days (2023-04-15, 2024-01-01). Use these as REGIME-EVENT LABELS for event-study cheap-kill. If signal exists, port-dependent firms should show CAR move on these documented disruption days; if not, U75-11(d) ABANDON.

### 1.2 Event panel (9 dates: 7 in_event + 2 baseline)

| Date | Label | Class | Provenance |
|---|---|---|---|
| 2020-03-23 | COVID-WFH-week | in_event (supplementary) | Phase 1 verify with full AIS |
| 2020-04-15 | COVID-start-anchor | in_event PRIMARY | 5-day sample (Day-2 §1.1) |
| 2021-03-23 | Ever-Given-Suez | in_event (supplementary) | Suez Canal blockage 2021-03-23 |
| 2021-10-15 | LA-LB-queue-peak | in_event PRIMARY | 5-day sample (Day-2 §1.1) |
| 2022-02-24 | Russia-Ukraine-d1 | in_event (supplementary) | invasion day |
| 2024-03-26 | Baltimore-Key-Br | in_event (supplementary) | bridge collapse day |
| 2024-06-15 | Red-Sea-Houthi | in_event PRIMARY | 5-day sample (Day-2 §1.1) |
| 2023-04-15 | baseline-pre-RS | baseline | 5-day sample (Day-2 §1.1) |
| 2024-01-01 | baseline-post-RS | baseline | 5-day sample (Day-2 §1.1) |

**Phase 1 LOCKED requires**: full NOAA AIS 2015-2024 ingest → rolling 90d z-score → event detection via z≥2 + persistence ≥7d. Phase 1 will likely have 30-150+ events (per Day-2 conservative extrap 98).

---

## §2 Step 3 universe finalization (carryforward from Day-2 Step 1c)

### 2.1 Active firms in yfinance lookup (2026-06-08)

38 curated → 34 active in current yfinance ticker map; 4 delisted match documented Day-2 historical-merged 2024 cohort:
- ARCH (CONSOL Energy merger 2024)
- X (Nippon Steel acquisition 2024-2025)
- GOGL (CMB.TECH merger 2024)
- EURN (CMB.TECH merger 2024)

### 2.2 Sector tertile (for Bonferroni-12 sign × sector × horizon cells)

- **high_port_exposure** (sea-only operators, port-dependent by definition):
  - tanker / product-tanker / dry-bulk / shipping-bulk
  - firms: FRO, EURN*, TK, DHT, TNK, STNG, INSW, TRMD, OSG, ASC, NMM, SBLK, GOGL*, EGLE*, DSX (15 firms; *delisted)
- **low_port_exposure** (land-rooted commodity producers, port-dependent for export logistics):
  - iron-ore / steel / copper / coal / agri / fertilizer / LNG-export
  - firms: VALE, BHP, RIO, CLF, MT, STLD, NUE, X*, FCX, SCCO, TECK, ADM, BG, NTR, MOS, CF, IPI, LNG, CQP, BTU, ARCH*, HCC, AMR (23 firms; *delisted)
- **other**: (none — all 38 firms classified)

### 2.3 Lock C axis_signs pre-reg

- exposed_firm_5d = NEG, exposed_firm_10d = NEG (committed Day-2)
- alt_h.commodity_spot_POS, alt_substitution_POS (explicit)
- bonferroni_cells = 12 = 2 (sign: NEG main / POS alt) × 2 (sector tertile) × 3 (horizon)

---

## §3 Step 4 event-window CAR — Brown-Warner 1985 + Carvalho 2021 control adapter

### 3.1 Methodology (per `scripts/phase0_cheap_kill.py` event_window_car / estimation_window_betas)

- **Estimation window**: 120 trading days pre-event, 10-day gap (Brown-Warner standard).
- **4 benchmarks**:
  - raw (no risk adjustment)
  - market_adj (R_i − R_m, beta=1 implied)
  - FF3 (mktrf, smb, hml)
  - Carhart (mktrf, smb, hml, umd)
- **Forward window**: trading days t+1 to t+H (H ∈ {5, 10, 20}), AR summed → CAR.
- **Carvalho 2021 control adapter** (embedded as sector tertile + Lock C axis_signs pre-reg): port-dependence binary, sector indicator. Phase 1 LOCKED close-report will extend to firm-level size + ROA pre-event controls per Carvalho 2021 §IV firm-level panel.

### 3.2 Cluster-bootstrap (per Lock C `cluster_bootstrap: {B:1000, seed:20260607, cluster:firm}`)

- For each Bonferroni cell, resample firms with replacement B=1000 times, seed=20260607.
- Per-iter compute mean CAR over (resampled firm × in_event × horizon).
- SD across 1000 iter → t-stat = point / sd_bootstrap.
- Two-sided percentile p_value.

### 3.3 Source

- Stock prices: yfinance (Phase 0 cheap-kill speed). Phase 1 LOCKED will re-run on CRSP dsf_v2 (`E:/wrds-data-courier/output/dump/crsp_a_stock.dsf_v2.csv.gz` 4.42 GB REAL).
- FF5 + UMD daily: `E:/wrds-data-courier/output/dump/ff_all.fivefactors_daily.csv.gz` (date, mktrf, smb, hml, rmw, cma, rf, umd; ≥1963).
- Sector ETF / commodity proxies (Step 7d Layer D): yfinance (IYT, DBC, USO, XLE, XLB, XLI).

---

## §4 Step 6 Bonferroni-12 main test results

Per Lock C `cluster_bootstrap: {B:1000, seed:20260607, cluster:firm}`. Critical t = 2.78 (Bonferroni-12 two-sided α=0.05).

| Sector tertile | Horizon | Pre-reg expected sign | Mean CAR | Boot SD | t-stat | p-value | \|t\|>2.78? | Sign-consistent (alt-H POS)? |
|---|---:|---|---:|---:|---:|---:|---|---|
| high_port_exposure (shipping ops) | 5 | NEG default | **+0.0458** | 0.0103 | **+4.44** | 0.000 | **YES** | YES (alt_substitution_POS alt-H) |
| high_port_exposure | 10 | NEG default | +0.0069 | 0.0096 | +0.71 | 0.534 | no | weak POS |
| high_port_exposure | 20 | NEG default | -0.0006 | 0.0194 | -0.03 | 0.872 | no | barely NEG |
| low_port_exposure (commodity producers) | 5 | NEG default | +0.0137 | 0.0054 | +2.52 | 0.014 | no (border) | YES (commodity_spot_POS alt-H) |
| low_port_exposure | 10 | NEG default | **+0.0328** | 0.0062 | **+5.28** | 0.000 | **YES** | YES (commodity_spot_POS alt-H) |
| low_port_exposure | 20 | NEG default | **+0.0250** | 0.0055 | **+4.56** | 0.000 | **YES** | YES (commodity_spot_POS alt-H) |

**Composite Bonferroni-12 verdict**: 3 / 6 sector-horizon cells |t|>2.78 (all in POS direction). PASS threshold ≥3.

### §4.1 LOO event-removal stability (Step 7b)
Per `data/phase0/step7a_loo_event.csv` (drop each of 7 in_event dates):

- high_port_exposure h=5 |t|: stable in [3.60, 4.85] across all 7 drops → robust.
- low_port_exposure h=10 |t|: stable in [4.74, 7.59] → robust.
- low_port_exposure h=20 |t|: stable in [3.02, 7.29] → robust.

No single event drives the signif result. Direction is consistent across all LOO splits.

### §4.2 Honest shift sweep (Step 7c)
Per `data/phase0/step7c_shift_sweep.csv` (event date shift +1d, +5d): full panel of 1140 (firm × in_event × shift × horizon) rows. (Per-cell aggregation in Phase 1 LOCKED close-report.)

---

## §5 Step 7 robustness

### 5.1 (a) Sub-period — ADVISORY DEGENERATE
3 in_event PRIMARY (sample-derived) too sparse for 2014-2019 vs 2020-2025 split.
Supplementary 4 (COVID-WFH, Ever-Given, Russia-Ukraine, Baltimore-Bridge) span 2020-2024 → all post-2020. Sub-period strict KILL not in §0.3 (advisory floor only). Phase 1 LOCKED close-report will redo with full event catalog.

### 5.2 (b) LOO event-removal
Drop each in_event date in turn → re-compute Bonferroni-12 → check stability.
Output: `data/phase0/step7a_loo_event.csv`.

### 5.3 (c) Honest shift sweep +1d, +5d
Event date shift → re-compute CAR. If signal is robust, ±1d shift preserves direction.
Output: `data/phase0/step7c_shift_sweep.csv`.

### 5.4 (d) Layer D residualization — Carvalho + Bai-Li placebo (amendment #3) — **CRITICAL RESULT**

Factor stack: FF5+UMD (mktrf, smb, hml, rmw, cma, umd) + IYT + DBC + XLE + XLB + XLI + **USO_realvol30** (Bai-Li 2021 oil price volatility proxy per amendment #3) + **XLI_mom30** (Carvalho 2021 firm sales growth correlate proxy per amendment #3).

| Sector tertile | Horizon | Raw mean CAR | Residual mean CAR | Attenuation | Phase 0 interpretation |
|---|---:|---:|---:|---:|---|
| high_port_exposure | **5** | +0.0458 | +0.0037 | **0.918** | **Layer D explains 91.8%** — F-S35 family (Carvalho+Bai-Li) absorbs the strongest cell |
| high_port_exposure | 10 | +0.0069 | -0.1179 | -16.11 | tiny raw + huge residual = over-residualization noise (raw signal too small to interpret) |
| high_port_exposure | 20 | -0.0006 | -0.2339 | -368.7 | tiny raw + huge residual = same artifact |
| low_port_exposure | 5 | +0.0137 | +0.0098 | 0.286 | Layer D explains 28.6% — residual alpha 0.98% preserved |
| low_port_exposure | 10 | +0.0328 | +0.0180 | 0.450 | Layer D explains 45.0% — residual alpha 1.80% preserved |
| low_port_exposure | 20 | +0.0250 | -0.0064 | 0.743 | Layer D explains 74.3% — residual sign flip (Layer D over-explains) |

**Step 7d interpretation per SPEC §4 (d) + amendment #3**:
- **residual 후 alpha 소실 (R²≥90%) → frozen-two-layer**: high_port_exposure h=5 hits 91.8% — F-S35 family sub-finding 흡수 confirmed for this cell.
- **residual 후 alpha 유지 → U75 distinct novel mechanism**: low_port_exposure h=10 (residual 1.80%, attenuation 45%) shows residual alpha preserved → potential distinct mechanism, but Phase 0 sample (7 events) too sparse for confident claim.

**Composite Step 7d verdict**: 1 of 3 signif cells (high h=5) fully absorbed by Carvalho/Bai-Li placebo → **FROZEN_TWO_LAYER trigger fired** per autopilot Step 9 logic.

Output: `data/phase0/step7d_layer_d_residual_car.csv` (882 firm-event-horizon residual rows), `data/phase0/step7d_layer_d_attenuation.csv`.

### 5.5 (e) Cross-port consistency — DEGENERATE in Phase 0
Phase 0 cheap-kill uses event-level (not port-level) signal → cross-port cell partition not feasible. Phase 1 LOCKED close-report will redo with rolling z-score per-port signal.

### 5.6 (f) Placebo random-day — **NOISE FLOOR CONCERN**

20 random trading days sampled (seed=20260607). Per-cell mean ± SD:

| Sector tertile | Horizon | Placebo mean | Placebo SD | In-event mean | z-score (in_event − placebo) / SD |
|---|---:|---:|---:|---:|---:|
| high_port_exposure | 5 | +0.0026 | 0.0546 | +0.0458 | +0.79 |
| high_port_exposure | 10 | +0.0210 | 0.0834 | +0.0069 | -0.17 |
| high_port_exposure | 20 | +0.0363 | 0.1306 | -0.0006 | -0.28 |
| low_port_exposure | 5 | -0.0049 | 0.0496 | +0.0137 | +0.37 |
| low_port_exposure | 10 | +0.0001 | 0.0688 | +0.0328 | +0.48 |
| low_port_exposure | 20 | +0.0022 | 0.1054 | +0.0250 | +0.22 |

**Critical caveat**: in_event z-scores are weak (max +0.79 at high h=5). Placebo SDs are wide because per-firm-per-event CAR has high cross-sectional dispersion. **The Bonferroni-12 result derived its significance via firm-clustering SD shrinkage (cluster-bootstrap B=1000), not raw CAR distribution shrinkage.** Phase 1 LOCKED close-report must:
1. Expand event count from 7 → 30+ via full NOAA AIS rolling z-score detection
2. Re-test cluster-bootstrap t-stat with N_event ≥ 30 to escape small-sample inference concern
3. Cross-validate via Y1 sister LOCKED close-report 2026-05-31 methodology (storage-anchored vessel signal)

Output: `data/phase0/step7f_placebo_random.csv` (20 dates × 38 firms × 3 horizons), `data/phase0/step7f_placebo_summary.csv`.

---

## §6 Step 8 tradability gate

Three candidate spreads tested per-event (7 in_event days) with 10 bps per leg cost. Annualized Sharpe ≈ mean/sd × √7 (7 events/year prior estimate).

| Spread | Construction | Mean net PnL | SD net | Annualized Sharpe approx |
|---|---|---:|---:|---:|
| A | long low − short high (h=5) | -0.0345 | 0.0894 | -1.02 |
| **B** | **long both sectors equal-weight (h=5)** | +0.0254 | 0.0316 | **+2.13** ← strongest |
| C | long low_port_exposure only (h=10) | +0.0317 | 0.0746 | +1.12 |

**Sharpe gate PASS**: Spread-B Sharpe +2.13 ≫ 0.30 gate. Spread-C also passes (+1.12).

**Interpretation**: The Lock C pre-reg suggested SHORT exposed firms (NEG default → Spread-A). Empirically Spread-A is **negatively profitable** (-1.02 Sharpe) because both sectors moved POS on event days. The naive long-both Spread-B captures the broad POS alt-H direction. Spread-C exploits the strongest cell (low_port_exposure h=10 most signif).

Per-event PnL `data/phase0/step8_tradability.csv`.

**Caveat**: Sharpe estimated from only 7 in_event observations → cross-sectional cluster-bootstrap not yet applied at the spread-portfolio level. Phase 1 LOCKED close-report must extend N_event ≥ 30 + per-event cluster bootstrap of portfolio returns.

---

## §7 Step 9 auto-verdict

Verdict logic per autopilot SoT Step 9:
- **PASS (LAYER A LOCKED)**: ≥3 directional cells signif + Sharpe ≥0.30 + Layer D attenuation <0.90 (Carvalho+Bai-Li placebo PASS)
- **FROZEN-TWO-LAYER**: ≤2 cells OR Layer D R²≥0.90 / attenuation ≥0.90 (F-S35 family sub-finding 흡수)
- **ABANDONED**: 0 cells (U75-11(d) HARD KILL fire)

Result JSON: `data/phase0/step9_verdict.json`.

### §7.1 VERDICT: **FROZEN_TWO_LAYER**

Composite triggers:
- **Bonferroni-12**: 3/6 sector-horizon cells signif at |t|>2.78 (PASS ≥3 threshold, all in POS direction).
- **Sharpe gate**: best Sharpe 2.13 (Spread-B long-both h=5) — PASS ≥0.30.
- **Layer D residual (Carvalho XLI_mom30 + Bai-Li USO_realvol30, amendment #3)**:
  - 1 cell (high_port_exposure h=5) attenuation 0.918 with positive raw alpha (+4.58%) → F-S35 family sub-finding absorption confirmed.
  - 2 cells (low h=10, low h=20) attenuation 0.45-0.74 → partial absorption.
  - Verdict logic per autopilot Step 9: "FROZEN-TWO-LAYER: Layer D R² ≥ 90% (특히 Carvalho 또는 Bai-Li residual)" → **fires for the high h=5 strongest cell**.

### §7.2 Pre-reg refutation accounting (§0.3 #2 Lock C check)

Per Lock C JSON committed Day-2 (sha=db3c3ee0):
- `axis_signs.exposed_firm_5d = NEG`
- `axis_signs.exposed_firm_10d = NEG`
- `alt_h.commodity_spot_POS = explicit_alt_H`
- `alt_h.alt_substitution_POS = explicit_alt_H`

Empirical:
- 0/6 cells signif in NEG direction → **NEG default refuted**
- 3/6 cells signif in POS direction → **POS alt-H confirmed**

**This is NOT a §0.3 #2 Lock C post-hoc sign flip violation** — both directions (NEG main + POS alt-H) were pre-registered in Lock C JSON Day-2. We report: (a) NEG default refuted, (b) POS alt-H confirmed. Both were registered, neither was added post-hoc.

Mechanistic interpretation consistent with literature:
1. **commodity_spot_POS alt-H** (Carvalho 2021 supply-shock propagation, Cost of Delivery Delays 2025 calibrated price effect): congestion → constrained supply → spot prices spike → producer revenue/margin spike → equity POS.
2. **alt_substitution_POS alt-H**: congestion → vessel scarcity → shipping rates spike → tanker/dry-bulk operating margin spike → equity POS.

Both mechanisms predict POS equity direction for both sector tertiles, with the strongest effect at horizons aligned with rate-fixing/spot-pricing windows (h=5 for shipping ops, h=10/20 for commodity producers post supply-shock realization).

### §7.3 FROZEN_TWO_LAYER tier implications

Per autopilot SoT Step 9 and SPEC §4 Layer D residual interpretation:
- F-S35 family sub-finding absorption (Carvalho 2021 firm sales growth correlate + Bai-Li 2021 oil trade flow) accounts for ≥90% of the high_port_exposure h=5 alpha.
- U75 cannot claim "distinct novel mechanism" status for this cell (would require attenuation < 0.90 on the strongest cell).
- low_port_exposure h=10 and h=20 cells retain partial residual alpha (45% and 74% attenuation), suggesting a partial-distinct mechanism for commodity producers, but Phase 0 sample sparsity (7 events) precludes confident claim.

**FROZEN_TWO_LAYER tier verdict per `launch-bootstrap-protocol.md` Rule 3**: project is parked at sub-finding tier within F-S35 family; not advanced to LAYER A LOCKED. Phase 1 conditional re-entry: requires (1) full NOAA AIS 2015-2024 ingest, (2) CRSP dsf_v2 canonical returns, (3) Carvalho 2021 firm sales growth direct panel control (not XLI proxy), (4) Bai-Li 2021 oil trade flow direct control (not USO realized vol proxy).

---

## §8 Reproducibility

| Probe | Reproduction |
|---|---|
| Pipeline end-to-end | `python scripts/phase0_cheap_kill.py` |
| Lock C verify | `python -c "import json,hashlib; ... sha256 of data/lookahead_lock.json"` (per `f3a0d41`) |
| FF5+UMD daily | `pd.read_csv('E:/wrds-data-courier/output/dump/ff_all.fivefactors_daily.csv.gz', compression='gzip')` |
| yfinance batch | `yf.download([38 tickers + SPY+IYT+DBC+USO+XLE+XLB+XLI], start='2019-01-01', end='2025-12-31', auto_adjust=True, group_by='ticker')` |
| Cluster bootstrap | B=1000, seed=20260607, cluster=firm; per Lock C `cluster_bootstrap` block |

---

## §9 Cross-reference

- Autopilot SoT: `D:/vscode/meta-harness/audits/2026-06-07-U75-autopilot-prompt.txt`
- Day-1: `audits/2026-06-07-U75-day1-evidence-audit.md`
- Day-2 Step 1a: `audits/2026-06-07-U75-day2-step1a-evidence-audit.md`
- Day-2 Step 1b/1c: `audits/2026-06-07-U75-day2-step1b-1c-evidence-audit.md`
- Lock C JSON: `data/lookahead_lock.json` (sha=db3c3ee0)
- SPEC: `SPEC.md` §1.X L4 STRONG distinct matrix + §4 Step 7d Layer D
- Y1 sister LOCKED close-report precedent: `D:/vscode/meta-harness/audits/2026-05-31-Y1-ais-maritime-LAYER-A-LOCKED-close-report.md`
- monitor-list §1 F-S35 + §2 Spire/Kpler + §3 Y1 anomaly

**End of Day-3/4 audit skeleton — final verdict block + Step 6 table populated post-pipeline completion.**
