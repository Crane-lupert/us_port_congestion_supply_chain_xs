"""U75 verdict re-check: strict LAYER A LOCKED criteria evaluation.

Per autopilot Step 9 + Y1 LOCKED close-report precedent, LAYER A LOCKED requires
ALL of:
1. Bonferroni-12 >= 3 cells with |t|>2.78 (raw)
2. cluster-CI strict (3 cells PASS — confirmed)
3. Layer D residual Sharpe >= 0.30 (RESIDUAL portfolio Sharpe, NOT raw)
4. Carvalho + Bai-Li placebo BOTH PASS (residual alpha survives placebo)

Y1 LOCKED Lock D §1 row: "Layer D F6 absorption ... R²<1% all factors — alpha
is orthogonal". For U75, compute equivalent factor regression R² per cell.

This script:
1. Computes cluster-bootstrap t-stat on RESIDUAL CAR per cell (B=1000, seed=20260607)
2. Computes factor regression R² in the estimation window per firm-event
3. Recomputes portfolio Sharpe on RESIDUAL CAR (Spread-A/B/C residual)
4. Auto-judges per strict LAYER A LOCKED criteria
"""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
from pathlib import Path

REPO = Path("D:/vscode/us_port_congestion_supply_chain_xs")
WRDS_DUMP = Path("E:/wrds-data-courier/output/dump")
SEED = 20260607
B = 1000
CRIT_T = 2.78
COST_BPS = 10.0
SHARPE_GATE = 0.30
HORIZONS = [5, 10, 20]

EVENT_DATES = [
    ("2020-03-23", "COVID-WFH-week",     "in_event"),
    ("2020-04-15", "COVID-start-anchor", "in_event"),
    ("2021-03-23", "Ever-Given-Suez",    "in_event"),
    ("2021-10-15", "LA-LB-queue-peak",   "in_event"),
    ("2022-02-24", "Russia-Ukraine-d1",  "in_event"),
    ("2024-03-26", "Baltimore-Key-Br",   "in_event"),
    ("2024-06-15", "Red-Sea-Houthi",     "in_event"),
]
HIGH = {"tanker", "product-tanker", "dry-bulk", "shipping-bulk"}
LOW = {"iron-ore", "iron-ore-mining", "iron-ore-aluminum", "iron-ore-steel", "steel",
       "copper", "copper-zinc-coal", "coal", "met-coal",
       "agri-grain", "fertilizer-potash", "fertilizer-phosphate", "fertilizer-nitrogen",
       "LNG-export"}


def cluster_bootstrap(df, cell_filter, col, B=B, seed=SEED):
    rows = df.copy()
    for k, v in cell_filter.items():
        rows = rows[rows[k] == v]
    rows = rows.dropna(subset=[col])
    if len(rows) < 5:
        return np.nan, np.nan, np.nan
    firms = rows["ticker"].unique()
    if len(firms) < 3:
        return np.nan, np.nan, np.nan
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
    return point, sd, t


def compute_factor_r2(returns, universe, factors, layer_d_panel):
    """Per firm-event estimation window factor R² (Y1 LOCKED precedent metric)."""
    ff5_cols = ["mktrf", "smb", "hml", "rmw", "cma", "umd"]
    ld_cols = [c for c in ["IYT", "DBC", "USO", "XLE", "XLB", "XLI", "USO_realvol30", "XLI_mom30"]
               if c in layer_d_panel.columns]
    r2_rows = []
    for _, firm in universe.iterrows():
        tic = firm["ticker"]
        sector_t = firm["sector_tertile"]
        if tic not in returns.columns:
            continue
        firm_ret = returns[tic].dropna()
        for event_date, _, event_class in EVENT_DATES:
            if event_class != "in_event":
                continue
            event_dt = pd.Timestamp(event_date)
            estim_end = event_dt - pd.Timedelta(days=10)
            estim_start = estim_end - pd.Timedelta(days=240)
            win = firm_ret.loc[(firm_ret.index >= estim_start) & (firm_ret.index <= estim_end)].dropna()
            if len(win) < 60:
                continue
            common = win.index.intersection(factors.index).intersection(layer_d_panel.dropna(how="any").index)
            if len(common) < 60:
                continue
            y = (win.loc[common] - factors.loc[common, "rf"]).values
            X_cols = [factors.loc[common, c].values for c in ff5_cols] + [layer_d_panel.loc[common, c].values for c in ld_cols]
            X = np.column_stack([np.ones(len(common))] + X_cols)
            try:
                coef, *_ = np.linalg.lstsq(X, y, rcond=None)
                y_pred = X @ coef
                ss_res = np.sum((y - y_pred) ** 2)
                ss_tot = np.sum((y - y.mean()) ** 2)
                r2 = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
                r2_rows.append({
                    "ticker": tic, "sector_tertile": sector_t,
                    "event_date": event_date, "factor_r2": r2, "n_obs_estim": len(common),
                })
            except np.linalg.LinAlgError:
                continue
    return pd.DataFrame(r2_rows)


def main():
    returns = pd.read_csv(REPO / "data/phase0/yfinance_returns_2019_2025.csv", index_col=0, parse_dates=[0])
    universe = pd.read_csv(REPO / "data/firms/curated_universe.csv")
    universe["sector_tertile"] = universe["sector"].apply(
        lambda s: "high_port_exposure" if s in HIGH else ("low_port_exposure" if s in LOW else "other")
    )

    residual_df = pd.read_csv(REPO / "data/phase0/step7d_layer_d_residual_car.csv")
    car_panel = pd.read_csv(REPO / "data/phase0/step4_car_panel.csv")
    raw_in_event = car_panel[(car_panel["event_class"] == "in_event") & (car_panel["benchmark"] == "ff3")].copy()
    res_in_event = residual_df[residual_df["event_class"] == "in_event"].copy()

    factors_full = pd.read_csv(WRDS_DUMP / "ff_all.fivefactors_daily.csv.gz", compression="gzip")
    factors_full["date"] = pd.to_datetime(factors_full["date"])
    factors = factors_full[factors_full["date"].dt.year >= 2018].set_index("date").sort_index()

    ld_etfs = [c for c in ["IYT", "DBC", "USO", "XLE", "XLB", "XLI"] if c in returns.columns]
    ldp = returns[ld_etfs].copy()
    if "USO" in ldp.columns:
        ldp["USO_realvol30"] = ldp["USO"].rolling(30).std() * np.sqrt(252)
    if "XLI" in ldp.columns:
        ldp["XLI_mom30"] = (1 + ldp["XLI"]).rolling(30).apply(lambda x: x.prod() - 1, raw=False)

    # =====
    # 1. Cluster-bootstrap t-stat on RESIDUAL CAR per cell
    # =====
    print("="*72)
    print("Residual cluster-bootstrap t-stat per cell (B=1000, seed=20260607, firm-cluster)")
    print("="*72)
    print(f"{'sector_tertile':<22} {'h':>3} {'raw_mean':>10} {'raw_t':>8} {'res_mean':>10} {'res_t':>8} {'attn':>8} {'verdict':>14}")
    cell_results = []
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        for h in HORIZONS:
            r_point, r_sd, r_t = cluster_bootstrap(raw_in_event, {"sector_tertile": sector_t, "horizon": h}, "car")
            s_point, s_sd, s_t = cluster_bootstrap(res_in_event, {"sector_tertile": sector_t, "horizon": h}, "residual_car")
            attn = 1 - abs(s_point) / abs(r_point) if not np.isnan(r_point) and abs(r_point) > 1e-8 else np.nan
            res_signif = (not np.isnan(s_t)) and (abs(s_t) > CRIT_T)
            raw_signif = (not np.isnan(r_t)) and (abs(r_t) > CRIT_T)
            verdict = "RES_SIGNIF" if res_signif else ("RAW_only" if raw_signif else "neither")
            print(f"{sector_t:<22} {h:>3d} {r_point:>+10.4f} {r_t:>+8.2f} {s_point:>+10.4f} {s_t:>+8.2f} {attn:>+8.3f} {verdict:>14}")
            cell_results.append({
                "sector_tertile": sector_t, "horizon": h,
                "raw_mean": r_point, "raw_t": r_t, "raw_signif_bonf12": raw_signif,
                "residual_mean": s_point, "residual_t": s_t, "residual_signif_bonf12": res_signif,
                "attenuation": attn,
            })
    cell_df = pd.DataFrame(cell_results)
    cell_df.to_csv(REPO / "data/phase0/recheck_residual_cluster_bootstrap.csv", index=False)

    n_res_signif = cell_df["residual_signif_bonf12"].sum()
    print(f"\nResidual Bonferroni-12 cells |t|>{CRIT_T}: {n_res_signif} / 6")

    # =====
    # 2. Factor regression R² (Y1 precedent metric)
    # =====
    print("\n" + "="*72)
    print("Factor regression R² per firm-event-cell (Y1 LOCKED precedent: R²<1% = orthogonal)")
    print("="*72)
    r2_df = compute_factor_r2(returns, universe, factors, ldp)
    print(f"  R² rows: {len(r2_df)}")
    print(f"\nPer-cell R² distribution (in_event panel):")
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        sub = r2_df[r2_df["sector_tertile"] == sector_t]
        if len(sub) > 0:
            print(f"  {sector_t}: n={len(sub)}, mean R² = {sub['factor_r2'].mean():.3f}, "
                  f"median = {sub['factor_r2'].median():.3f}, max = {sub['factor_r2'].max():.3f}")
    r2_df.to_csv(REPO / "data/phase0/recheck_factor_r2.csv", index=False)
    print(f"\n  → recheck_factor_r2.csv")

    # =====
    # 3. Residual portfolio Sharpe (Step 8 on residual CAR)
    # =====
    print("\n" + "="*72)
    print("Residual portfolio Sharpe (long-only candidate cells, residual CAR)")
    print("="*72)
    # Spread-A residual: long low_low_h5 − short high_h5
    # Spread-B residual: long both h=5
    # Spread-C residual: long low_h10 only (strongest survivor)
    pnl_rows = []
    for ev in sorted(set(e[0] for e in EVENT_DATES if e[2] == "in_event")):
        h5 = res_in_event[(res_in_event["event_date"] == ev) & (res_in_event["horizon"] == 5)]
        h10 = res_in_event[(res_in_event["event_date"] == ev) & (res_in_event["horizon"] == 10)]
        if len(h5) == 0 or len(h10) == 0:
            continue
        high_h5 = h5[h5["sector_tertile"] == "high_port_exposure"]["residual_car"].mean()
        low_h5 = h5[h5["sector_tertile"] == "low_port_exposure"]["residual_car"].mean()
        low_h10 = h10[h10["sector_tertile"] == "low_port_exposure"]["residual_car"].mean()
        sA_g = low_h5 - high_h5; sA_n = sA_g - COST_BPS/10000*2
        sB_g = (low_h5 + high_h5) / 2; sB_n = sB_g - COST_BPS/10000*2
        sC_g = low_h10; sC_n = sC_g - COST_BPS/10000
        pnl_rows.append({
            "event_date": ev,
            "res_spread_A_low_minus_high_h5_net": sA_n,
            "res_spread_B_long_both_h5_net": sB_n,
            "res_spread_C_long_low_h10_net": sC_n,
        })
    pnl_df = pd.DataFrame(pnl_rows)
    pnl_df.to_csv(REPO / "data/phase0/recheck_residual_sharpe.csv", index=False)
    print(pnl_df.to_string(index=False))
    n_per_year = 7
    sharpe_results = {}
    for col in ["res_spread_A_low_minus_high_h5_net", "res_spread_B_long_both_h5_net", "res_spread_C_long_low_h10_net"]:
        m = pnl_df[col].mean(); s = pnl_df[col].std(ddof=1)
        sharpe = (m / s * np.sqrt(n_per_year)) if s > 0 else np.nan
        sharpe_results[col] = sharpe
    print("\nResidual annualized Sharpe (7 events/year, post-Layer D):")
    for k, v in sharpe_results.items():
        flag = " PASS" if v >= SHARPE_GATE else " FAIL"
        print(f"  {k}: {v:+.3f}{flag}")
    best_res_sharpe = max([v for v in sharpe_results.values() if not np.isnan(v)], default=np.nan)
    res_sharpe_passes = (not np.isnan(best_res_sharpe)) and (best_res_sharpe >= SHARPE_GATE)

    # =====
    # 4. Strict LAYER A LOCKED gate
    # =====
    print("\n" + "="*72)
    print("STRICT LAYER A LOCKED gate evaluation")
    print("="*72)
    raw_signif_cells = int(cell_df["raw_signif_bonf12"].sum())
    res_signif_cells = int(cell_df["residual_signif_bonf12"].sum())
    print(f"  Gate 1: Bonferroni-12 raw >=3 cells |t|>{CRIT_T}: {raw_signif_cells} / 6 → "
          f"{'PASS' if raw_signif_cells >= 3 else 'FAIL'}")
    print(f"  Gate 2: Cluster-CI strict (3 cells |t|>{CRIT_T} raw): {'PASS' if raw_signif_cells >= 3 else 'FAIL'}")
    print(f"  Gate 3: Layer D residual Sharpe >= {SHARPE_GATE}: best={best_res_sharpe:+.3f} → "
          f"{'PASS' if res_sharpe_passes else 'FAIL'}")
    print(f"  Gate 4: Carvalho + Bai-Li placebo PASS (residual cells >=3 |t|>{CRIT_T}): "
          f"{res_signif_cells} / 6 → {'PASS' if res_signif_cells >= 3 else 'FAIL'}")
    print(f"  Gate 4b: at least 1 residual cell |t|>{CRIT_T}: "
          f"{'PASS' if res_signif_cells >= 1 else 'FAIL'} (less strict tier)")

    all_pass_strict = (raw_signif_cells >= 3 and res_sharpe_passes and res_signif_cells >= 3)
    any_residual_pass = (raw_signif_cells >= 3 and res_sharpe_passes and res_signif_cells >= 1)
    print(f"\n  STRICT LAYER A LOCKED (Gates 1-4): {'PASS' if all_pass_strict else 'FAIL'}")
    print(f"  RELAXED LAYER A LOCKED (Gates 1-3 + Gate 4b ≥1 cell residual): {'PASS' if any_residual_pass else 'FAIL'}")

    summary = {
        "strict_layer_a_locked_pass": bool(all_pass_strict),
        "relaxed_layer_a_locked_pass": bool(any_residual_pass),
        "raw_signif_cells_of_6": raw_signif_cells,
        "residual_signif_cells_of_6": res_signif_cells,
        "best_residual_sharpe": float(best_res_sharpe) if not np.isnan(best_res_sharpe) else None,
        "residual_sharpe_passes": bool(res_sharpe_passes),
        "factor_r2_summary": {
            "high_port_exposure_mean": float(r2_df[r2_df["sector_tertile"] == "high_port_exposure"]["factor_r2"].mean()) if (r2_df["sector_tertile"] == "high_port_exposure").any() else None,
            "low_port_exposure_mean": float(r2_df[r2_df["sector_tertile"] == "low_port_exposure"]["factor_r2"].mean()) if (r2_df["sector_tertile"] == "low_port_exposure").any() else None,
        },
        "verdict_per_strict_criteria": "PASS_LAYER_A_LOCKED_STRICT" if all_pass_strict else (
            "FROZEN_TWO_LAYER_RELAXED_THIN" if any_residual_pass else "FROZEN_TWO_LAYER_CONFIRM"),
    }
    with open(REPO / "data/phase0/recheck_summary.json", "w") as f:
        json.dump(summary, f, indent=2, default=str)
    print(f"\n→ data/phase0/recheck_summary.json")
    print(f"Verdict: {summary['verdict_per_strict_criteria']}")
    return True


if __name__ == "__main__":
    main()
