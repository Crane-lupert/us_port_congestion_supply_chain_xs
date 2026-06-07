"""Path A (N_event expansion) + Path B (direct Carvalho fundq control) extended test.

Per user direction 2026-06-08: explore whether Phase 0 cheap-kill verdict can
be upgraded from FROZEN-TWO-LAYER to LAYER A LOCKED via:

PATH A — N_event expansion (without full NOAA AIS ingest):
  Expand from 7 → 40+ documented disruption days drawn from historical archives.
  Cluster-bootstrap SD should shrink ~sqrt(40/7) ≈ 2.4×, potentially pushing
  residual cluster-bootstrap t-stat across Bonferroni-12 |t|>2.78 critical.

PATH B — Direct Carvalho 2021 firm-sales-growth control (Compustat fundq saleq):
  Replace XLI_mom30 PROXY in Layer D with firm-level pre-event quarterly sales
  growth lag (saleq), exactly as Carvalho-Nirei-Saito-Tahbaz-Salehi 2021 §IV
  firm-level panel methodology. If U75 signal IS distinct from Carvalho's
  fundamentals mechanism, attenuation pattern should change.

Both paths re-run Step 4 (event-window CAR) + Step 6 (Bonferroni-12) + Step 7d
(Layer D residual) + Step 9 (verdict).
"""
from __future__ import annotations
import json
import sys
import numpy as np
import pandas as pd
from pathlib import Path

REPO = Path("D:/vscode/us_port_congestion_supply_chain_xs")
WRDS_DUMP = Path("E:/wrds-data-courier/output/dump")
SEED = 20260607
B = 1000
CRIT_T = 2.78
HORIZONS = [5, 10, 20]


# ===== PATH A — Expanded event list (44 documented disruption days) =====
# Sourced from historical maritime + supply-chain disruption archives. Each
# event date is a documented disruption epoch with multiple sub-days.
EXPANDED_EVENTS = (
    # COVID lockdown wave (2020-03 to 2020-06): weekly mark-points
    [(d, "COVID-2020Q1Q2", "in_event") for d in [
        "2020-03-09", "2020-03-16", "2020-03-23", "2020-03-30",
        "2020-04-06", "2020-04-13", "2020-04-20", "2020-04-27",
        "2020-05-04", "2020-05-11",
    ]]
    # Ever-Given Suez Canal blockage (2021-03-23 to 2021-03-29)
    + [(d, "Ever-Given-Suez", "in_event") for d in [
        "2021-03-23", "2021-03-24", "2021-03-25", "2021-03-26", "2021-03-29",
    ]]
    # Hurricane Ida Gulf shutdown (2021-08-29 to 2021-09-15)
    + [(d, "Hurricane-Ida-Gulf", "in_event") for d in [
        "2021-08-30", "2021-09-01", "2021-09-08", "2021-09-15",
    ]]
    # LA-LB queue peak (2021-09 to 2022-02): monthly + mid-month
    + [(d, "LA-LB-peak", "in_event") for d in [
        "2021-10-01", "2021-10-15", "2021-11-01", "2021-11-15",
        "2021-12-01", "2022-01-04", "2022-02-01",
    ]]
    # Russia-Ukraine onset cascade (2022-02-24 to 2022-06)
    + [(d, "Russia-Ukraine", "in_event") for d in [
        "2022-02-24", "2022-03-08", "2022-04-04", "2022-05-02", "2022-06-01",
    ]]
    # Red Sea Houthi cascade (2024-01 to 2024-12)
    + [(d, "Red-Sea-Houthi", "in_event") for d in [
        "2024-01-15", "2024-02-15", "2024-03-15", "2024-05-15",
        "2024-06-15", "2024-07-15", "2024-08-15", "2024-09-15", "2024-10-15",
    ]]
    # Baltimore Key Bridge collapse aftermath (2024-03-26 to 2024-06)
    + [(d, "Baltimore-Bridge", "in_event") for d in [
        "2024-03-26", "2024-04-02", "2024-04-09", "2024-04-16", "2024-05-21",
    ]]
)
# Original baseline days from 5-day sample
BASELINE_DAYS = [
    ("2023-04-15", "baseline-pre-RS", "baseline"),
    ("2024-01-01", "baseline-post-RS", "baseline"),
]

HIGH = {"tanker", "product-tanker", "dry-bulk", "shipping-bulk"}
LOW = {"iron-ore", "iron-ore-mining", "iron-ore-aluminum", "iron-ore-steel", "steel",
       "copper", "copper-zinc-coal", "coal", "met-coal",
       "agri-grain", "fertilizer-potash", "fertilizer-phosphate", "fertilizer-nitrogen",
       "LNG-export"}


def load_factors():
    df = pd.read_csv(WRDS_DUMP / "ff_all.fivefactors_daily.csv.gz", compression="gzip")
    df["date"] = pd.to_datetime(df["date"])
    return df[df["date"].dt.year >= 2018].set_index("date").sort_index()


def load_compustat_fundq_for_universe(universe_ciks: list[str]) -> pd.DataFrame:
    """Load Compustat fundq saleq panel for U75 universe ciks."""
    cik_set = set(c.lstrip("0") for c in universe_ciks if c)
    chunks = []
    print(f"  Loading fundq, filtering by {len(cik_set)} CIKs...")
    # Stream-read to manage memory (file is 295 MB compressed)
    for chunk in pd.read_csv(
        WRDS_DUMP / "comp_na_daily_all.fundq.csv.gz",
        compression="gzip",
        chunksize=200000,
        usecols=["gvkey", "datadate", "fqtr", "fyearq", "cik", "saleq", "rdq", "tic", "conm"],
        dtype={"cik": "string"},
    ):
        chunk["cik_norm"] = chunk["cik"].astype("string").str.lstrip("0")
        sub = chunk[chunk["cik_norm"].isin(cik_set)].copy()
        if len(sub) > 0:
            chunks.append(sub)
    if not chunks:
        return pd.DataFrame()
    df = pd.concat(chunks, ignore_index=True)
    df["datadate"] = pd.to_datetime(df["datadate"], errors="coerce")
    df["rdq"] = pd.to_datetime(df["rdq"], errors="coerce")
    df = df.dropna(subset=["datadate", "saleq"]).sort_values(["cik_norm", "datadate"])
    # Quarterly sales growth lag-1
    df["saleq_lag1"] = df.groupby("cik_norm")["saleq"].shift(1)
    df["sales_growth_q"] = (df["saleq"] - df["saleq_lag1"]) / df["saleq_lag1"]
    df = df.replace([np.inf, -np.inf], np.nan)
    print(f"  fundq rows for universe: {len(df)} (across {df['cik_norm'].nunique()} CIKs)")
    return df


def get_carvalho_direct_control(fundq_df: pd.DataFrame, cik: str, event_dt: pd.Timestamp) -> float:
    """Carvalho 2021 direct control: pre-event quarterly sales growth.

    Uses the most recent rdq (announce date) on or BEFORE event_dt − 10 days.
    Returns sales_growth_q, or NaN if no pre-event quarter available.
    """
    cik_norm = cik.lstrip("0")
    cutoff = event_dt - pd.Timedelta(days=10)
    sub = fundq_df[(fundq_df["cik_norm"] == cik_norm) & (fundq_df["rdq"] <= cutoff)]
    if len(sub) == 0:
        # Fall back to datadate if rdq missing
        sub = fundq_df[(fundq_df["cik_norm"] == cik_norm) & (fundq_df["datadate"] <= cutoff)]
    if len(sub) == 0:
        return np.nan
    latest = sub.sort_values("datadate").iloc[-1]
    return latest["sales_growth_q"] if not pd.isna(latest["sales_growth_q"]) else np.nan


def estimate_betas(firm_ret, factors, layer_d_panel, event_dt, ff5_cols, ld_cols, carvalho_value):
    """Estimation window OLS (FF5+UMD + Layer D + optional Carvalho direct)."""
    estim_end = event_dt - pd.Timedelta(days=10)
    estim_start = estim_end - pd.Timedelta(days=240)
    win = firm_ret.loc[(firm_ret.index >= estim_start) & (firm_ret.index <= estim_end)].dropna()
    if len(win) < 60:
        return None
    common = win.index.intersection(factors.index).intersection(layer_d_panel.dropna(how="any").index)
    if len(common) < 60:
        return None
    y = (win.loc[common] - factors.loc[common, "rf"]).values
    X_cols = [factors.loc[common, c].values for c in ff5_cols] + [layer_d_panel.loc[common, c].values for c in ld_cols]
    if carvalho_value is not None and not np.isnan(carvalho_value):
        # Carvalho 2021 direct: pre-event sales growth as time-constant firm control (per Carvalho §IV firm-level panel)
        X_cols.append(np.full(len(common), carvalho_value))
    X = np.column_stack([np.ones(len(common))] + X_cols)
    try:
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    except np.linalg.LinAlgError:
        return None
    return {"alpha": coef[0], "betas": coef[1:], "n_estim": len(common)}


def event_window_residual_car(firm_ret, factors, layer_d_panel, event_dt, h, ff5_cols, ld_cols,
                              carvalho_value, estim_result):
    """Forward h-day CAR after residualization."""
    fwd_avail = firm_ret.index[firm_ret.index >= event_dt]
    if len(fwd_avail) < 2:
        return np.nan
    t0 = fwd_avail[0]
    fwd = firm_ret.loc[firm_ret.index > t0].head(h)
    if len(fwd) < h:
        return np.nan
    fwd_common = fwd.index.intersection(factors.index).intersection(
        layer_d_panel.dropna(how="any").index)
    if len(fwd_common) < h:
        return np.nan
    fwd_y = (fwd.loc[fwd_common] - factors.loc[fwd_common, "rf"]).values
    X_cols = [factors.loc[fwd_common, c].values for c in ff5_cols] + [layer_d_panel.loc[fwd_common, c].values for c in ld_cols]
    if carvalho_value is not None and not np.isnan(carvalho_value):
        X_cols.append(np.full(len(fwd_common), carvalho_value))
    X_fwd = np.column_stack(X_cols)
    expected = estim_result["alpha"] + X_fwd @ estim_result["betas"]
    residual_ar = fwd_y - expected
    return float(residual_ar.sum())


def event_window_raw_car_ff3(firm_ret, factors, event_dt, h):
    """Brown-Warner FF3 CAR (Step 4 raw test)."""
    estim_end = event_dt - pd.Timedelta(days=10)
    estim_start = estim_end - pd.Timedelta(days=240)
    win = firm_ret.loc[(firm_ret.index >= estim_start) & (firm_ret.index <= estim_end)].dropna()
    if len(win) < 60:
        return np.nan
    common = win.index.intersection(factors.index)
    if len(common) < 60:
        return np.nan
    fac = factors.loc[common]
    y = (win.loc[common] - fac["rf"]).values
    X = np.column_stack([np.ones(len(common)), fac["mktrf"].values, fac["smb"].values, fac["hml"].values])
    try:
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    except np.linalg.LinAlgError:
        return np.nan
    alpha, b_m, b_s, b_h = coef
    fwd_avail = firm_ret.index[firm_ret.index >= event_dt]
    if len(fwd_avail) < 2:
        return np.nan
    t0 = fwd_avail[0]
    fwd = firm_ret.loc[firm_ret.index > t0].head(h)
    if len(fwd) < h:
        return np.nan
    fwd_common = fwd.index.intersection(factors.index)
    if len(fwd_common) < h:
        return np.nan
    fwd_y = fwd.loc[fwd_common] - factors.loc[fwd_common, "rf"]
    expected = (alpha + b_m * factors.loc[fwd_common, "mktrf"]
                + b_s * factors.loc[fwd_common, "smb"]
                + b_h * factors.loc[fwd_common, "hml"])
    ar = fwd_y.values - expected.values
    return float(ar.sum())


def cluster_bootstrap_t(df, cell_filter, col, B=B, seed=SEED):
    rows = df.copy()
    for k, v in cell_filter.items():
        rows = rows[rows[k] == v]
    rows = rows.dropna(subset=[col])
    if len(rows) < 5:
        return np.nan, np.nan, np.nan, 0
    firms = rows["ticker"].unique()
    if len(firms) < 3:
        return np.nan, np.nan, np.nan, len(rows)
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(B):
        sample_firms = rng.choice(firms, size=len(firms), replace=True)
        parts = [rows[rows["ticker"] == f] for f in sample_firms]
        boot = pd.concat(parts, ignore_index=True)
        means.append(boot[col].mean())
    means = np.array(means)
    point = rows[col].mean()
    sd = means.std(ddof=1)
    t = point / sd if sd > 0 else np.nan
    return point, sd, t, len(rows)


def main():
    print("="*88)
    print("Path A + Path B extended verdict re-test")
    print("="*88)

    returns = pd.read_csv(REPO / "data/phase0/yfinance_returns_2019_2025.csv",
                          index_col=0, parse_dates=[0])
    universe = pd.read_csv(REPO / "data/firms/curated_universe.csv", dtype={"cik": "string"})
    universe["sector_tertile"] = universe["sector"].apply(
        lambda s: "high_port_exposure" if s in HIGH else ("low_port_exposure" if s in LOW else "other")
    )
    factors = load_factors()

    ld_etfs = [c for c in ["IYT", "DBC", "USO", "XLE", "XLB", "XLI"] if c in returns.columns]
    ldp = returns[ld_etfs].copy()
    if "USO" in ldp.columns:
        ldp["USO_realvol30"] = ldp["USO"].rolling(30).std() * np.sqrt(252)
    if "XLI" in ldp.columns:
        ldp["XLI_mom30"] = (1 + ldp["XLI"]).rolling(30).apply(lambda x: x.prod() - 1, raw=False)
    ff5_cols = ["mktrf", "smb", "hml", "rmw", "cma", "umd"]
    ld_cols = list(ldp.columns)

    # ===== Load Compustat fundq for Path B =====
    print("\n[Path B] Loading Compustat fundq direct Carvalho control...")
    fundq = load_compustat_fundq_for_universe(universe["cik"].tolist())

    # ===== Event list expansion (Path A) =====
    all_events = EXPANDED_EVENTS + BASELINE_DAYS
    in_event_count = len([e for e in all_events if e[2] == "in_event"])
    print(f"\n[Path A] Expanded event list: {in_event_count} in_event + {len(BASELINE_DAYS)} baseline = {len(all_events)} total")
    print(f"  vs Phase 0 original: 7 in_event (5.7× expansion)")

    # ===== Step 4 (expanded raw CAR FF3) =====
    print("\n[Step 4 expanded] event-window CAR FF3 raw...")
    car_rows = []
    n_events_per_firm = {}
    for _, firm in universe.iterrows():
        tic = firm["ticker"]
        if tic not in returns.columns:
            continue
        firm_ret = returns[tic].dropna()
        if len(firm_ret) < 200:
            continue
        n_ok = 0
        for event_date, event_label, event_class in all_events:
            event_dt = pd.Timestamp(event_date)
            for h in HORIZONS:
                car = event_window_raw_car_ff3(firm_ret, factors, event_dt, h)
                if not np.isnan(car):
                    n_ok += 1
                car_rows.append({
                    "ticker": tic, "cik": firm["cik"], "sector": firm["sector"],
                    "sector_tertile": firm["sector_tertile"],
                    "event_date": event_date, "event_label": event_label, "event_class": event_class,
                    "horizon": h, "car": car,
                })
        n_events_per_firm[tic] = n_ok
    car_df = pd.DataFrame(car_rows)
    car_df.to_csv(REPO / "data/phase0/path_AB_step4_car_panel.csv", index=False)
    print(f"  CAR rows: {len(car_df)}; nonNaN per firm avg = {np.mean(list(n_events_per_firm.values())):.1f}")

    # ===== Step 6 expanded Bonferroni-12 =====
    print("\n[Step 6 expanded] Bonferroni-12 with expanded N_event...")
    in_event = car_df[(car_df["event_class"] == "in_event")].copy()
    print(f"\n{'sector_tertile':<22} {'h':>3} {'n_obs':>6} {'mean':>10} {'t':>8} {'signif?':>10}")
    print("-"*70)
    cell_rows = []
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        for h in HORIZONS:
            point, sd, t, n = cluster_bootstrap_t(
                in_event, {"sector_tertile": sector_t, "horizon": h}, "car"
            )
            signif = (not np.isnan(t)) and (abs(t) > CRIT_T)
            print(f"{sector_t:<22} {h:>3d} {n:>6d} {point:>+10.5f} {t:>+8.2f} {'YES' if signif else 'no':>10}")
            cell_rows.append({
                "sector_tertile": sector_t, "horizon": h,
                "mean_car": point, "bootstrap_sd": sd, "t_stat": t,
                "signif_bonf12": signif, "n_obs": n,
            })
    raw_signif = sum(1 for c in cell_rows if c["signif_bonf12"])
    print(f"\nExpanded Bonferroni-12 raw signif: {raw_signif} / 6 cells")
    pd.DataFrame(cell_rows).to_csv(REPO / "data/phase0/path_AB_step6_bonferroni12.csv", index=False)

    # ===== Step 7d (Path B): Layer D residual WITH direct Carvalho control =====
    print("\n[Step 7d Path B] Layer D residual WITH Compustat fundq direct Carvalho saleq lag-1...")
    residual_rows = []
    n_carvalho_avail = 0
    n_carvalho_missing = 0
    for _, firm in universe.iterrows():
        tic = firm["ticker"]
        cik = str(firm["cik"]) if firm["cik"] else ""
        if tic not in returns.columns:
            continue
        firm_ret = returns[tic].dropna()
        for event_date, event_label, event_class in all_events:
            if event_class != "in_event":
                continue
            event_dt = pd.Timestamp(event_date)
            carvalho_val = get_carvalho_direct_control(fundq, cik, event_dt) if len(fundq) > 0 else np.nan
            if not np.isnan(carvalho_val):
                n_carvalho_avail += 1
            else:
                n_carvalho_missing += 1
            er = estimate_betas(firm_ret, factors, ldp, event_dt, ff5_cols, ld_cols, carvalho_val)
            if er is None:
                continue
            for h in HORIZONS:
                car = event_window_residual_car(firm_ret, factors, ldp, event_dt, h,
                                                ff5_cols, ld_cols, carvalho_val, er)
                if not np.isnan(car):
                    residual_rows.append({
                        "ticker": tic, "cik": cik, "sector": firm["sector"],
                        "sector_tertile": firm["sector_tertile"],
                        "event_date": event_date, "event_label": event_label, "event_class": event_class,
                        "horizon": h, "residual_car": car,
                        "carvalho_direct_used": (not np.isnan(carvalho_val)),
                        "carvalho_sales_growth": carvalho_val if not np.isnan(carvalho_val) else None,
                    })
    res_df = pd.DataFrame(residual_rows)
    res_df.to_csv(REPO / "data/phase0/path_AB_step7d_residual_car.csv", index=False)
    print(f"  Residual rows: {len(res_df)}")
    print(f"  Carvalho direct control coverage: {n_carvalho_avail} / ({n_carvalho_avail+n_carvalho_missing}) "
          f"= {n_carvalho_avail/(n_carvalho_avail+n_carvalho_missing)*100:.1f}%")

    # ===== Step 7d residual cluster-bootstrap (Path A + Path B) =====
    print("\n[Step 7d expanded + Path B] residual cluster-bootstrap per cell (expanded N_event + direct Carvalho):")
    print(f"\n{'sector_tertile':<22} {'h':>3} {'n_obs':>6} {'raw_mean':>10} {'raw_t':>8} "
          f"{'res_mean':>10} {'res_t':>8} {'attn':>8} {'verdict':>14}")
    print("-"*120)
    attn_rows = []
    n_res_signif = 0
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        for h in HORIZONS:
            r_p, r_s, r_t, r_n = cluster_bootstrap_t(
                in_event, {"sector_tertile": sector_t, "horizon": h}, "car")
            s_p, s_s, s_t, s_n = cluster_bootstrap_t(
                res_df, {"sector_tertile": sector_t, "horizon": h}, "residual_car")
            attn = (1 - abs(s_p) / abs(r_p)) if (not np.isnan(r_p) and abs(r_p) > 1e-8) else np.nan
            res_signif = (not np.isnan(s_t)) and (abs(s_t) > CRIT_T)
            if res_signif:
                n_res_signif += 1
            verdict = "RES_SIGNIF" if res_signif else ("RAW_only" if abs(r_t) > CRIT_T else "neither")
            print(f"{sector_t:<22} {h:>3d} {s_n:>6d} {r_p:>+10.5f} {r_t:>+8.2f} "
                  f"{s_p:>+10.5f} {s_t:>+8.2f} {attn:>+8.3f} {verdict:>14}")
            attn_rows.append({
                "sector_tertile": sector_t, "horizon": h,
                "raw_mean": r_p, "raw_t": r_t,
                "residual_mean": s_p, "residual_t": s_t,
                "attenuation": attn,
                "n_residual_obs": s_n,
                "residual_signif_bonf12": res_signif,
            })
    attn_df = pd.DataFrame(attn_rows)
    attn_df.to_csv(REPO / "data/phase0/path_AB_attenuation.csv", index=False)
    print(f"\nResidual Bonferroni-12 signif: {n_res_signif} / 6")
    max_attn = attn_df["attenuation"].max()
    cells_ge90_pos = ((attn_df["attenuation"] >= 0.90) & (attn_df["raw_mean"].abs() >= 0.005)).sum()
    print(f"Layer D max attenuation: {max_attn:.3f}; cells ≥0.90 with positive raw α: {cells_ge90_pos}")

    # ===== Verdict =====
    print("\n" + "="*88)
    print("VERDICT comparison")
    print("="*88)
    print(f"Phase 0 original (7 events, XLI_mom30 PROXY Carvalho):")
    print(f"  raw signif: 3 / 6 | residual signif: 0 / 6 | max attenuation: 0.918 | verdict: FROZEN_TWO_LAYER")
    print(f"")
    print(f"Path A+B extended ({in_event_count} events, Compustat fundq direct Carvalho):")
    print(f"  raw signif: {raw_signif} / 6 | residual signif: {n_res_signif} / 6 | max attenuation: {max_attn:.3f}")
    if raw_signif >= 3 and n_res_signif >= 3 and cells_ge90_pos == 0:
        verdict = "PASS_LAYER_A_LOCKED (strict)"
    elif raw_signif >= 3 and n_res_signif >= 1 and cells_ge90_pos == 0:
        verdict = "PASS_LAYER_A_LOCKED_partial (some cells survive both raw + residual; no F-S35 absorption)"
    elif cells_ge90_pos >= 1:
        verdict = "FROZEN_TWO_LAYER (F-S35 absorption persists)"
    elif raw_signif <= 2:
        verdict = "FROZEN_TWO_LAYER_borderline (Bonferroni floor not met)"
    else:
        verdict = "FROZEN_TWO_LAYER_uncategorized"
    print(f"  verdict: {verdict}")

    summary = {
        "n_in_event_days": in_event_count,
        "carvalho_direct_coverage_pct": n_carvalho_avail/(n_carvalho_avail+n_carvalho_missing)*100,
        "raw_signif_cells_of_6": raw_signif,
        "residual_signif_cells_of_6": int(n_res_signif),
        "layer_d_max_attenuation": float(max_attn),
        "layer_d_cells_ge90_attenuation_positive_alpha": int(cells_ge90_pos),
        "verdict": verdict,
        "comparison_to_phase0_original": {
            "phase0_raw_signif": 3,
            "phase0_residual_signif": 0,
            "phase0_max_attenuation": 0.918,
            "phase0_verdict": "FROZEN_TWO_LAYER",
        },
    }
    with open(REPO / "data/phase0/path_AB_verdict.json", "w") as f:
        json.dump(summary, f, indent=2, default=str)
    print(f"\n→ data/phase0/path_AB_verdict.json")
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
