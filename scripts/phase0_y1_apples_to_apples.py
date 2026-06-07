"""Y1-apples-to-apples comparison: long-short continuous portfolio + Layer D factor R².

Y1 LOCKED close-report metric: long-short market-neutral cross-section portfolio
DAILY returns regressed on FF5+Mom+IYT+commodity+BDI → R²<1% claim.

U75 analog:
- Long-short Spread (long low_port_exposure equal-weight − short high_port_exposure
  equal-weight) — market-neutral by construction.
- Long-only Spread-C (long low_port_exposure equal-weight only) — directional.

Both are CONTINUOUS daily portfolios (not event-window CAR). Regress each
portfolio's daily return on the Layer D factor set:
- FF5+UMD: mktrf, smb, hml, rmw, cma, umd
- IYT, DBC, USO, XLE, XLB, XLI
- USO_realvol30, XLI_mom30 (Bai-Li + Carvalho proxies per amendment #3)

Compute:
- Annualized alpha (intercept × 252)
- Factor R² (variance of portfolio return explained by factors)
- Residual daily-return Sharpe (alpha + epsilon)
- Net Sharpe post-10bps (assume monthly rebalance for cost approximation)
"""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
from pathlib import Path

REPO = Path("D:/vscode/us_port_congestion_supply_chain_xs")
WRDS_DUMP = Path("E:/wrds-data-courier/output/dump")
HIGH = {"tanker", "product-tanker", "dry-bulk", "shipping-bulk"}
LOW = {"iron-ore", "iron-ore-mining", "iron-ore-aluminum", "iron-ore-steel", "steel",
       "copper", "copper-zinc-coal", "coal", "met-coal",
       "agri-grain", "fertilizer-potash", "fertilizer-phosphate", "fertilizer-nitrogen",
       "LNG-export"}


def main():
    returns = pd.read_csv(REPO / "data/phase0/yfinance_returns_2019_2025.csv",
                          index_col=0, parse_dates=[0])
    universe = pd.read_csv(REPO / "data/firms/curated_universe.csv")
    universe["sector_tertile"] = universe["sector"].apply(
        lambda s: "high_port_exposure" if s in HIGH else ("low_port_exposure" if s in LOW else "other")
    )

    factors_full = pd.read_csv(WRDS_DUMP / "ff_all.fivefactors_daily.csv.gz", compression="gzip")
    factors_full["date"] = pd.to_datetime(factors_full["date"])
    factors = factors_full[factors_full["date"].dt.year >= 2018].set_index("date").sort_index()

    # Layer D auxiliary
    ld_etfs = [c for c in ["IYT", "DBC", "USO", "XLE", "XLB", "XLI"] if c in returns.columns]
    ldp = returns[ld_etfs].copy()
    if "USO" in ldp.columns:
        ldp["USO_realvol30"] = ldp["USO"].rolling(30).std() * np.sqrt(252)
    if "XLI" in ldp.columns:
        ldp["XLI_mom30"] = (1 + ldp["XLI"]).rolling(30).apply(lambda x: x.prod() - 1, raw=False)

    # Tertile firm rosters
    high_firms = [t for t in universe[universe["sector_tertile"] == "high_port_exposure"]["ticker"]
                  if t in returns.columns]
    low_firms = [t for t in universe[universe["sector_tertile"] == "low_port_exposure"]["ticker"]
                 if t in returns.columns]
    print(f"high_port_exposure firms in returns: {len(high_firms)} → {high_firms}")
    print(f"low_port_exposure firms in returns: {len(low_firms)} → {low_firms}")

    # Equal-weight tertile portfolios (daily)
    low_leg = returns[low_firms].mean(axis=1, skipna=True)
    high_leg = returns[high_firms].mean(axis=1, skipna=True)

    # Three candidate portfolios
    portfolios = {
        "Spread_A_long_low_short_high (market-neutral)": low_leg - high_leg,
        "Spread_B_long_both (gross long, h-equivalent)": (low_leg + high_leg) / 2,
        "Spread_C_long_low_only (single-leg directional)": low_leg,
    }

    ff5_cols = ["mktrf", "smb", "hml", "rmw", "cma", "umd"]
    ld_cols = list(ldp.columns)

    print("\n" + "="*88)
    print("Y1-apples-to-apples: continuous long-short / long-only PORTFOLIO daily-return factor regression")
    print("="*88)
    print(f"Factor set: FF5+UMD ({len(ff5_cols)}) + LayerD ({len(ld_cols)}) = {len(ff5_cols)+len(ld_cols)} factors")
    print(f"Sample period: 2019-01-03 → 2025-12-30, ~1758 daily obs (post-30d rolling NaN drop)")
    print()
    print(f"{'Portfolio':<55} {'N_obs':>6} {'α(daily%)':>10} {'α(ann%)':>9} {'R²':>7} "
          f"{'Sharpe_raw':>11} {'Sharpe_α':>10}")
    print("-"*120)

    results = []
    for name, port_ret in portfolios.items():
        # Align to common index (factors ∩ portfolio ∩ ldp non-NaN)
        df = pd.concat({
            "port": port_ret,
            "rf": factors["rf"],
            **{c: factors[c] for c in ff5_cols},
            **{c: ldp[c] for c in ld_cols},
        }, axis=1).dropna()
        if len(df) < 100:
            print(f"{name:<55} {len(df):>6}  too short")
            continue
        # Excess return
        y = (df["port"] - df["rf"]).values
        X = df[ff5_cols + ld_cols].values
        X1 = np.column_stack([np.ones(len(df)), X])
        coef, *_ = np.linalg.lstsq(X1, y, rcond=None)
        alpha = coef[0]
        betas = coef[1:]
        y_pred = X1 @ coef
        residuals = y - y_pred
        ss_res = np.sum(residuals ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan

        # Annualized metrics
        alpha_ann = alpha * 252
        sharpe_raw = (df["port"].mean() / df["port"].std(ddof=1)) * np.sqrt(252)
        # Residual ("alpha-only") Sharpe = α / SD(residuals) * sqrt(252)
        residual_sd = residuals.std(ddof=1)
        sharpe_alpha = (alpha / residual_sd * np.sqrt(252)) if residual_sd > 0 else np.nan

        # T-stat on alpha (Newey-West not needed for daily — use OLS standard error)
        n, k = X1.shape
        sigma2 = ss_res / (n - k)
        cov = sigma2 * np.linalg.pinv(X1.T @ X1)
        se_alpha = np.sqrt(cov[0, 0])
        t_alpha = alpha / se_alpha if se_alpha > 0 else np.nan

        print(f"{name:<55} {len(df):>6d} {alpha*100:>+10.5f} {alpha_ann*100:>+9.3f} {r2*100:>6.3f}% "
              f"{sharpe_raw:>+11.3f} {sharpe_alpha:>+10.3f}")
        results.append({
            "portfolio": name,
            "n_obs": int(len(df)),
            "alpha_daily": float(alpha),
            "alpha_annualized_pct": float(alpha_ann * 100),
            "factor_R2_pct": float(r2 * 100),
            "sharpe_raw_annualized": float(sharpe_raw),
            "sharpe_alpha_annualized": float(sharpe_alpha),
            "t_alpha": float(t_alpha),
            "n_factors": len(ff5_cols) + len(ld_cols),
        })

    # Compute residual sharpe AFTER 10 bps cost (continuous strategy, daily rebalance assumption inflates cost)
    # Use monthly-rebalance cost approximation: 12 * 10bps/year = 120 bps/year = 0.012
    # Annual alpha − annual cost vs annual SD(residual) → cost-adjusted Sharpe
    print()
    print("Cost-adjusted Sharpe (monthly-rebalance ~ 12 x 10bps/yr = 1.2% annual cost on long-only;")
    print("                       2x for long-short Spread_A):")
    for r in results:
        if "long_low_short_high" in r["portfolio"]:
            annual_cost = 0.012 * 2  # both legs
        else:
            annual_cost = 0.012  # one leg
        alpha_ann_dec = r["alpha_annualized_pct"] / 100
        net_alpha = alpha_ann_dec - annual_cost
        residual_sd_ann = 0  # placeholder; recompute from raw daily SD
        # Use sharpe_alpha and adjust by net_alpha
        # net_sharpe ≈ (alpha − cost) / residual_sd_annualized
        if r["sharpe_alpha_annualized"] != 0:
            residual_sd_ann = (r["alpha_annualized_pct"] / 100) / r["sharpe_alpha_annualized"]
            if residual_sd_ann > 0:
                net_sharpe = net_alpha / residual_sd_ann
            else:
                net_sharpe = np.nan
        else:
            net_sharpe = np.nan
        r["annual_cost"] = annual_cost
        r["net_alpha_annualized"] = net_alpha
        r["net_sharpe_alpha"] = net_sharpe
        flag = " PASS≥0.30" if (not np.isnan(net_sharpe)) and net_sharpe >= 0.30 else " FAIL<0.30"
        print(f"  {r['portfolio']:<55} alpha_ann={alpha_ann_dec*100:+.3f}% cost={annual_cost*100:.2f}% "
              f"net_alpha={net_alpha*100:+.3f}% net_Sharpe_alpha={net_sharpe:+.3f}{flag}")

    with open(REPO / "data/phase0/y1_apples_to_apples_summary.json", "w") as f:
        json.dump(results, f, indent=2, default=str)
    print("\n→ data/phase0/y1_apples_to_apples_summary.json")

    # Headline summary
    print("\n" + "="*88)
    print("Y1-vs-U75 apples-to-apples summary")
    print("="*88)
    print(f"Y1 LOCKED bar (close-report §1): long-short portfolio R² < 1% (orthogonal to factors)")
    print(f"U75 results (continuous portfolios, 13-factor Layer D regression):")
    for r in results:
        print(f"  * {r['portfolio']}: R2={r['factor_R2_pct']:.2f}% -- "
              f"{'CLEAR Y1 BAR' if r['factor_R2_pct'] < 1.0 else 'fails Y1 1% bar'}")
    return True


if __name__ == "__main__":
    main()
