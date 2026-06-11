"""Surviving signal tradability test — long low_port_exposure h=10 only.

Surviving signal post Path A+B re-evaluation:
- low_port_exposure h=10: raw mean +1.09%, t=+5.83 (robust across 45 events)
- after Compustat fundq direct Carvalho control: residual +0.54%, t=+1.33 (50% absorbed)

Strategy:
- Per in_event day: equal-weight LONG low_port_exposure tertile (23 firms)
- Hold horizon h=10 trading days
- 10 bps one-leg cost

Test both:
A. RAW signal strategy (gross CAR)
B. RESIDUAL signal strategy (after FF5+UMD+LayerD+Carvalho-direct hedge → trade on residual α only)

Compute:
- Per-event PnL distribution
- Annualized Sharpe
- Hit rate
- Max drawdown
- Yearly performance breakdown
"""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
from pathlib import Path

REPO = Path("<internal>/us_port_congestion_supply_chain_xs")
COST_BPS = 10.0  # one-leg long-only
SEED = 20260607
B = 1000


def annualized_sharpe(pnls, n_per_year):
    pnls = np.asarray(pnls)
    m = pnls.mean(); s = pnls.std(ddof=1)
    return (m / s * np.sqrt(n_per_year)) if s > 0 else np.nan


def cluster_bootstrap_sharpe(pnls, n_per_year, B=B, seed=SEED):
    rng = np.random.default_rng(seed)
    sharpes = []
    n = len(pnls)
    for _ in range(B):
        idx = rng.choice(n, size=n, replace=True)
        sharpes.append(annualized_sharpe(pnls[idx], n_per_year))
    return np.array(sharpes)


def main():
    car_panel = pd.read_csv(REPO / "data/phase0/path_AB_step4_car_panel.csv")
    res_panel = pd.read_csv(REPO / "data/phase0/path_AB_step7d_residual_car.csv")
    car_panel["event_date"] = pd.to_datetime(car_panel["event_date"])
    res_panel["event_date"] = pd.to_datetime(res_panel["event_date"])

    in_raw = car_panel[(car_panel["event_class"] == "in_event")
                       & (car_panel["sector_tertile"] == "low_port_exposure")
                       & (car_panel["horizon"] == 10)].copy()
    in_res = res_panel[(res_panel["event_class"] == "in_event")
                       & (res_panel["sector_tertile"] == "low_port_exposure")
                       & (res_panel["horizon"] == 10)].copy()

    print("="*88)
    print("Surviving signal tradability — long low_port_exposure h=10 only (23 firms equal-weight)")
    print("="*88)
    print(f"Source: Path A+B extended (45 in_event days, Compustat fundq direct Carvalho)")
    print(f"Raw CAR observations: {len(in_raw)} firm-event obs ({in_raw['event_date'].nunique()} dates)")
    print(f"Residual CAR observations: {len(in_res)} firm-event obs ({in_res['event_date'].nunique()} dates)")
    print()

    # Per-event aggregation
    raw_per_event = in_raw.groupby("event_date").agg(
        mean_car=("car", "mean"), n_firms=("car", "count"),
        event_label=("event_label", "first")
    ).reset_index()
    res_per_event = in_res.groupby("event_date").agg(
        mean_res_car=("residual_car", "mean"), n_firms=("residual_car", "count"),
        event_label=("event_label", "first")
    ).reset_index()

    # Net PnL (one-leg long-only cost)
    cost_dec = COST_BPS / 10000.0
    raw_per_event["net_pnl_raw"] = raw_per_event["mean_car"] - cost_dec
    res_per_event["net_pnl_res"] = res_per_event["mean_res_car"] - cost_dec

    # Annualization basis: events spread over ~5 years (2020-2024)
    date_range = (raw_per_event["event_date"].max() - raw_per_event["event_date"].min()).days / 365.25
    n_per_year = len(raw_per_event) / date_range
    print(f"Event time span: {date_range:.2f} years; ~{n_per_year:.2f} events/year")
    print()

    raw_pnls = raw_per_event["net_pnl_raw"].values
    res_pnls = res_per_event["net_pnl_res"].values

    raw_sharpe = annualized_sharpe(raw_pnls, n_per_year)
    res_sharpe = annualized_sharpe(res_pnls, n_per_year)

    # Bootstrap CI on Sharpe (resample events with replacement)
    raw_sharpe_boot = cluster_bootstrap_sharpe(raw_pnls, n_per_year, B=B, seed=SEED)
    res_sharpe_boot = cluster_bootstrap_sharpe(res_pnls, n_per_year, B=B, seed=SEED+1)
    raw_sharpe_ci = np.percentile(raw_sharpe_boot[~np.isnan(raw_sharpe_boot)], [2.5, 97.5])
    res_sharpe_ci = np.percentile(res_sharpe_boot[~np.isnan(res_sharpe_boot)], [2.5, 97.5])

    # Hit rate (% events with positive net PnL)
    raw_hit = (raw_pnls > 0).mean() * 100
    res_hit = (res_pnls > 0).mean() * 100

    # Max drawdown (cumulative event PnL)
    raw_cum = np.cumsum(raw_pnls)
    res_cum = np.cumsum(res_pnls)
    raw_dd = (raw_cum - np.maximum.accumulate(raw_cum)).min() * 100
    res_dd = (res_cum - np.maximum.accumulate(res_cum)).min() * 100

    # Total return
    raw_total = raw_pnls.sum() * 100
    res_total = res_pnls.sum() * 100

    # Mean event PnL (annualized %)
    raw_ann_return = raw_pnls.mean() * n_per_year * 100
    res_ann_return = res_pnls.mean() * n_per_year * 100

    # Display per-event PnL
    print(f"{'event_date':<12} {'label':<22} {'mean_raw_CAR':>13} {'net_PnL_raw':>13} {'net_PnL_res':>13}")
    print("-" * 76)
    merged = raw_per_event.merge(res_per_event[["event_date", "mean_res_car", "net_pnl_res"]], on="event_date", how="left")
    for _, r in merged.iterrows():
        print(f"{str(r['event_date'].date()):<12} {r['event_label']:<22} "
              f"{r['mean_car']*100:>+12.3f}% {r['net_pnl_raw']*100:>+12.3f}% "
              f"{r['net_pnl_res']*100:>+12.3f}%" if not np.isnan(r['net_pnl_res']) else
              f"{str(r['event_date'].date()):<12} {r['event_label']:<22} "
              f"{r['mean_car']*100:>+12.3f}% {r['net_pnl_raw']*100:>+12.3f}% {'(missing)':>13}")

    # Yearly breakdown
    print("\n" + "="*88)
    print("Yearly breakdown")
    print("="*88)
    raw_per_event["year"] = raw_per_event["event_date"].dt.year
    res_per_event["year"] = res_per_event["event_date"].dt.year
    print(f"{'year':>5} {'n_events':>9} {'raw_mean':>10} {'raw_net':>10} {'res_mean':>10} {'res_net':>10}")
    for yr in sorted(raw_per_event["year"].unique()):
        sub_raw = raw_per_event[raw_per_event["year"] == yr]
        sub_res = res_per_event[res_per_event["year"] == yr]
        r_mean = sub_raw["mean_car"].mean() * 100
        r_net = sub_raw["net_pnl_raw"].mean() * 100
        s_mean = sub_res["mean_res_car"].mean() * 100 if len(sub_res) else np.nan
        s_net = sub_res["net_pnl_res"].mean() * 100 if len(sub_res) else np.nan
        print(f"{yr:>5} {len(sub_raw):>9} {r_mean:>+9.3f}% {r_net:>+9.3f}% {s_mean:>+9.3f}% {s_net:>+9.3f}%")

    print("\n" + "="*88)
    print("Summary statistics")
    print("="*88)
    print(f"\nRaw signal strategy (long low_port_exposure h=10):")
    print(f"  Annualized Sharpe:       {raw_sharpe:+.3f}  (95% CI: [{raw_sharpe_ci[0]:+.3f}, {raw_sharpe_ci[1]:+.3f}])")
    print(f"  Annualized return:       {raw_ann_return:+.3f}%")
    print(f"  Hit rate:                {raw_hit:.1f}%")
    print(f"  Total cumulative PnL:    {raw_total:+.3f}%")
    print(f"  Max drawdown:            {raw_dd:.3f}%")
    print(f"  Gate ≥0.30:              {'PASS' if raw_sharpe >= 0.30 else 'FAIL'}")
    print(f"  Gate ≥0.30 CI lower:     {'PASS' if raw_sharpe_ci[0] >= 0.30 else 'FAIL'}")

    print(f"\nResidual signal strategy (Carvalho-orthogonal alpha):")
    print(f"  Annualized Sharpe:       {res_sharpe:+.3f}  (95% CI: [{res_sharpe_ci[0]:+.3f}, {res_sharpe_ci[1]:+.3f}])")
    print(f"  Annualized return:       {res_ann_return:+.3f}%")
    print(f"  Hit rate:                {res_hit:.1f}%")
    print(f"  Total cumulative PnL:    {res_total:+.3f}%")
    print(f"  Max drawdown:            {res_dd:.3f}%")
    print(f"  Gate ≥0.30:              {'PASS' if res_sharpe >= 0.30 else 'FAIL'}")
    print(f"  Gate ≥0.30 CI lower:     {'PASS' if res_sharpe_ci[0] >= 0.30 else 'FAIL'}")

    # Save results
    out = {
        "surviving_signal": "low_port_exposure_h10",
        "n_events": int(len(raw_per_event)),
        "event_time_span_years": float(date_range),
        "events_per_year": float(n_per_year),
        "cost_bps_one_leg": COST_BPS,
        "raw_signal": {
            "annualized_sharpe": float(raw_sharpe),
            "sharpe_ci_95": [float(raw_sharpe_ci[0]), float(raw_sharpe_ci[1])],
            "annualized_return_pct": float(raw_ann_return),
            "hit_rate_pct": float(raw_hit),
            "total_cumulative_pnl_pct": float(raw_total),
            "max_drawdown_pct": float(raw_dd),
            "sharpe_gate_pass": bool(raw_sharpe >= 0.30),
            "sharpe_gate_pass_ci_lower": bool(raw_sharpe_ci[0] >= 0.30),
        },
        "residual_signal": {
            "annualized_sharpe": float(res_sharpe),
            "sharpe_ci_95": [float(res_sharpe_ci[0]), float(res_sharpe_ci[1])],
            "annualized_return_pct": float(res_ann_return),
            "hit_rate_pct": float(res_hit),
            "total_cumulative_pnl_pct": float(res_total),
            "max_drawdown_pct": float(res_dd),
            "sharpe_gate_pass": bool(res_sharpe >= 0.30),
            "sharpe_gate_pass_ci_lower": bool(res_sharpe_ci[0] >= 0.30),
            "interpretation": "After Carvalho 2021 firm-sales-growth direct control (Compustat fundq saleq lag-1), residual is U75-distinct alpha component",
        },
    }
    with open(REPO / "data/phase0/surviving_signal_tradability.json", "w") as f:
        json.dump(out, f, indent=2, default=str)
    print(f"\n→ data/phase0/surviving_signal_tradability.json")
    return True


if __name__ == "__main__":
    main()
