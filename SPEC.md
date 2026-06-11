# SPEC — us_port_congestion_supply_chain_xs (U75)

**Status**: Phase 0 entry (REFRAME + post-sub-agent-verify + 6 amendments)
**Bootstrapped**: 2026-06-07
**Source-of-truth review**: `<internal>/meta-harness/audits/2026-06-07-U75-port-congestion-reframe-bootstrap-review.md`
**Autopilot prompt SoT**: `<internal>/meta-harness/audits/2026-06-07-U75-autopilot-prompt.txt`
**Rule 9 verdict**: LAUNCH-with-tag (post-amendment 55-70%, 사용자 explicit override 의무)
**Anchor**: PARTIAL via Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 QJE swap (L2 auto-down + L4 STRONG distinct 4-of-4 verified)

## §0.3 Lock 숫자 (P1 anti-pattern only + amendment #4 newly-published gate)

### Strict 3 binary + 1 zero-tolerance + 1 saturation HARD KILL (KILL)
1. **Lock F US-data deterministic violation** → KILL
2. **Lock C pre-reg sign post-hoc flip** → KILL
3. **Data-validity HARD KILL**:
   - U75-11(a): NOAA US 200-port AIS 2014-2024 coverage <80%
   - U75-11(b): US port-call density event count <30
   - U75-11(c): firm-port exposure mapping <30 firms
   - U75-11(d): Layer A pre-check 0/12 cells |t|>2.78 Bonferroni-12
4. **U75-11(e) ZERO TOLERANCE** (Y1 sister inheritance from monitor-list §2): Spire/Kpler API import/data fetch → AUTO ABANDON
5. **U75-11(f) SATURATION HARD KILL (amendment #4)**: F-S35 family newly-published firm-CAR DV paper detected during Phase 0 → ABANDON. Stage 1 semi-annual search 의무.

> **Note (2026-06-07) — Pre-catalogued non-matching newer entrant**: F-S35 family Stage 1 semi-annual search 에서 **Nature HSSC 2025 (s41599-025-04634-0, China sectoral × GSC pressure index, "The impact of global supply chain pressure on the stock market: A sectoral view")** 사전 catalogued as **non-matching newer entrant** (sectoral aggregate not firm-CAR + China not US + GSC pressure index not AIS port-call density). 추후 동일 paper 가 search hit 으로 11(f) HARD KILL fire 하지 않도록 백서. Source: `<internal>/meta-harness/audits/2026-06-07-U75-already-fixed-plus-nature-2025-newer-entrant-advisory.md`.

### Advisory floor (NOT strict KILL)
- Sub-period event distribution
- Bonferroni-K threshold
- LOO robustness margin

## §0.4 Risks + Bayesian prior explicit (amendment #5)

### Bayesian prior explicit
- Event-study class default: 25-35%
- PARTIAL tier L2 auto-down: 17.5-30%
- L4 STRONG distinct 4-of-4 verified → 회복 25-35%
- Composite P(HARD KILL fire) post-amendment: **55-70%** (Rule 9 LAUNCH-with-tag)

### 4 critical risks
1. F-S35 saturation family (monitor-list §1 Tier 2) — mitigation: L4 matrix §1.X + Bai-Li placebo (amendment #3) + 1f HARD KILL (amendment #4)
2. Y1 sister + FRESH:LOCKED 1:2 cap 도달 (Y1 + U63 + U75 = 3 NOAA-AIS) — mitigation: signal axis distinct (Y1 storage / U63 routing / U75 congestion) + Phase 1 cross-validation
3. Bai-Li 2021 oil narrow overlap (weakest L4 edge) — mitigation: Layer D residual orthogonality test
4. Carvalho 2021 firm-output panel adjacent — mitigation: Layer D residual placebo control

### Y1 anomaly caveat (per monitor-list.md §3)
Y1 success = rare anomaly. U75 PROCEED via Carvalho swap PARTIAL + L4 STRONG distinct + amendments.

## §1 Prior art (amendment #1 — citation 정정)
**See review §4** — F-S35 4-paper sub-agent deep-read verified 2026-06-07:
1. **Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 QJE** (NEW PRIMARY ANCHOR) — Japan 2011 earthquake firm sales growth panel DiD
2. Acemoglu-Tahbaz-Salehi 2025 RES — theoretical macro model
3. Bai-Li 2021 SSRN 3851173 — oil trade flow + price volatility, search-matching
4. Cost of Delivery Delays 2025 arXiv 2501.08728 — calibrated macro output/price/inventory

**Author정정 사항**: Carvalho 2021 QJE 저자 = Carvalho-**Nirei-Saito**-Tahbaz-Salehi (NOT Hortacsu, sub-agent verify 2026-06-07).

## §1.X Anchor faithfulness verdict + L4 STRONG distinct matrix (amendment #2)

### Verdict
**PARTIAL via Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 swap + L2 auto-down + L4 STRONG distinct 4-of-4 verified**.

### L4 STRONG distinct matrix (sub-agent 2026-06-07 deep-read)

| Paper | DV distinct | Sample distinct | Trigger distinct | Mechanism distinct | Verdict |
|---|---|---|---|---|---|
| Carvalho 2021 QJE (firm sales growth panel, Japan 2011 earthquake) | STRONG | STRONG | STRONG | weak | 3 STRONG |
| Acemoglu 2025 RES (theory, no empirical) | STRONG | STRONG | STRONG | STRONG | 4 STRONG |
| Bai-Li 2021 (oil trade flow + price, search-matching) | STRONG | weak (oil overlap) | weak (search-matching) | STRONG | 2 STRONG ⚠️ weakest |
| Cost of Delivery Delays 2025 (calibrated macro) | STRONG | weak (US imports) | STRONG | STRONG | 3 STRONG |

L4 PASS: 4-of-4 papers ≥2 axes STRONG distinct.

## §2 9-step probe
**See review §6.1 + autopilot prompt SoT** for full design. Key amendments:
1. Sample-shape 6 sub-gates (NOAA / event count / firm-port mapping / **Spire-Kpler dep=0** / **F-S35 4-paper L2 anchor body PDF deep-read Day-1, amendment #6** / Lock F grep)
2. Signal: weekly port-call density z-score (rolling 90d)
3. Universe: tanker + iron ore ADR + agri ≥30 firms × NOAA US 200 ports
4. Cheap-kill: event-window CAR — Brown-Warner 1985 + Carvalho 2021 control variables (adapted)
5. Lock C SHA-256 commit (exposed firm NEG default + commodity spot POS alt-H + alt-substitution alt-H)
6. Bonferroni-12 cluster-bootstrap B=1000 seed=20260607
7. Robustness 4 axes + **Layer D Bai-Li + Carvalho placebo control (amendment #3)**
8. Tradability gate
9. Verdict + HARD KILL (1a-1f including amendment #4 saturation gate)

## §3 Trading rule
**See review §5** — exposed firm NEG default, hold 5/10/20d, IYT+DBC hedge.

## §4 Robustness program (Step 7) — amendment #3 강화

### 4 axes mandatory
- (a) Sub-period: 2014-2019 vs 2020-2025 (COVID LA-LB congestion + Red Sea US-spillover)
- (b) LOO event-removal: drop top-3 max-magnitude events
- (c) Honest shift sweep: +1d, +5d
- (d) Layer D residualization: FF5+UMD+IYT+DBC + sector ETF + **Carvalho 2021 firm sales growth placebo control** + **Bai-Li 2021 oil trade flow placebo control (amendment #3, NEW)** — F-S35 orthogonality 직접 측정
- (e) Cross-port consistency
- (f) Placebo random-day congestion events

### Layer D residual interpretation
- residual 후 alpha 소실 시 → frozen-two-layer (F-S35 family sub-finding 흡수)
- residual 후 alpha 유지 시 → U75 distinct novel mechanism 입증

## §5 Lock F US-data check
- `scripts/audit-pipeline-determinism.sh` 3 anti-pattern grep Day-1
- NOAA + CRSP merge sort-before-drop_duplicates
- `pipeline_determinism_test.py` Day-1

## §6 Cross-reference
- Review SoT (amendment-applied), monitor-list §1+§2+§3, sister Y1+U63
- Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 QJE (Day-1 PDF deep-read mandatory)
- Bai-Li 2021 SSRN 3851173 (Day-1 deep-read)
- Cost of Delivery Delays 2025 arXiv 2501.08728 (Day-1 deep-read)
- Acemoglu-Tahbaz-Salehi 2025 RES (Day-1 intro/conclusion)

**End of SPEC.**
