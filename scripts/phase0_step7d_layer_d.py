"""Step 7d Layer D residual — uses cached returns CSV; debug-friendly rebuild.

Layer D factor stack (per SPEC §4 (d) + amendment #3):
- FF5 + UMD (mktrf, smb, hml, rmw, cma, umd)
- IYT (Transportation), DBC (Commodity), XLE/XLB/XLI (Energy/Materials/Industrials sector ETF)
- USO_realvol30 (Bai-Li 2021 oil price volatility proxy, amendment #3 NEW)
- XLI_mom30 (Carvalho 2021 firm sales growth correlate proxy, amendment #3 NEW)

Output: data/phase0/step7d_layer_d_residual_car.csv + console attenuation per cell.
"""
from __future__ import annotations
import json
import sys
import numpy as np
import pandas as pd
from pathlib import Path

REPO = Path("D:/vscode/us_port_congestion_supply_chain_xs")
WRDS_DUMP = Path("E:/wrds-data-courier/output/dump")

EVENT_DATES = [
    ("2020-03-23", "COVID-WFH-week",     "in_event"),
    ("2020-04-15", "COVID-start-anchor", "in_event"),
    ("2021-03-23", "Ever-Given-Suez",    "in_event"),
    ("2021-10-15", "LA-LB-queue-peak",   "in_event"),
    ("2022-02-24", "Russia-Ukraine-d1",  "in_event"),
    ("2024-03-26", "Baltimore-Key-Br",   "in_event"),
    ("2024-06-15", "Red-Sea-Houthi",     "in_event"),
    ("2023-04-15", "baseline-pre-RS",    "baseline"),
    ("2024-01-01", "baseline-post-RS",   "baseline"),
]
HORIZONS = [5, 10, 20]
HIGH = {"tanker", "product-tanker", "dry-bulk", "shipping-bulk"}
LOW = {"iron-ore", "iron-ore-mining", "iron-ore-aluminum", "iron-ore-steel", "steel",
       "copper", "copper-zinc-coal", "coal", "met-coal",
       "agri-grain", "fertilizer-potash", "fertilizer-phosphate", "fertilizer-nitrogen",
       "LNG-export"}


def sector_tert(s: str) -> str:
    return "high_port_exposure" if s in HIGH else ("low_port_exposure" if s in LOW else "other")


def main():
    returns = pd.read_csv(REPO / "data/phase0/yfinance_returns_2019_2025.csv", index_col=0, parse_dates=[0])
    universe = pd.read_csv(REPO / "data/firms/curated_universe.csv")
    universe["sector_tertile"] = universe["sector"].apply(sector_tert)
    car_panel = pd.read_csv(REPO / "data/phase0/step4_car_panel.csv")

    factors = pd.read_csv(WRDS_DUMP / "ff_all.fivefactors_daily.csv.gz", compression="gzip")
    factors["date"] = pd.to_datetime(factors["date"])
    factors = factors[factors["date"].dt.year >= 2018].set_index("date").sort_index()

    # Layer D auxiliary factors
    ld_etfs = [c for c in ["IYT", "DBC", "USO", "XLE", "XLB", "XLI"] if c in returns.columns]
    print(f"Layer D ETFs available: {ld_etfs}")
    ldp = returns[ld_etfs].copy()
    if "USO" in ldp.columns:
        ldp["USO_realvol30"] = ldp["USO"].rolling(30).std() * np.sqrt(252)
    if "XLI" in ldp.columns:
        ldp["XLI_mom30"] = (1 + ldp["XLI"]).rolling(30).apply(lambda x: x.prod() - 1, raw=False)
    print(f"ldp columns: {list(ldp.columns)}")
    print(f"ldp index range: {ldp.index.min()} → {ldp.index.max()}")
    print(f"ldp first-non-NaN row indices:")
    for col in ldp.columns:
        first_nn = ldp[col].first_valid_index()
        print(f"  {col}: {first_nn}")

    ff5_cols = ["mktrf", "smb", "hml", "rmw", "cma", "umd"]
    ld_full = ld_etfs + (["USO_realvol30"] if "USO" in ldp.columns else []) + (["XLI_mom30"] if "XLI" in ldp.columns else [])

    rows = []
    n_skip_no_ticker = 0
    n_skip_short_win = 0
    n_skip_short_common = 0
    n_skip_lstsq = 0
    n_skip_no_fwd = 0
    n_skip_short_fwd_common = 0
    n_appended = 0

    for _, firm in universe.iterrows():
        tic = firm["ticker"]
        sector_t = firm["sector_tertile"]
        if tic not in returns.columns:
            n_skip_no_ticker += 1
            continue
        firm_ret = returns[tic].dropna()
        for event_date, event_label, event_class in EVENT_DATES:
            event_dt = pd.Timestamp(event_date)
            estim_end = event_dt - pd.Timedelta(days=10)
            estim_start = estim_end - pd.Timedelta(days=240)
            win_mask = (firm_ret.index >= estim_start) & (firm_ret.index <= estim_end)
            win = firm_ret.loc[win_mask].dropna()
            if len(win) < 60:
                n_skip_short_win += 1
                continue
            common_idx = win.index.intersection(factors.index).intersection(ldp.dropna(how="any").index)
            if len(common_idx) < 60:
                n_skip_short_common += 1
                continue
            fac_c = factors.loc[common_idx]
            ldp_c = ldp.loc[common_idx]
            y = (win.loc[common_idx] - fac_c["rf"]).values
            X_cols = [fac_c[c].values for c in ff5_cols] + [ldp_c[c].values for c in ld_full]
            X = np.column_stack([np.ones(len(common_idx))] + X_cols)
            try:
                coef, *_ = np.linalg.lstsq(X, y, rcond=None)
            except np.linalg.LinAlgError:
                n_skip_lstsq += 1
                continue
            alpha = coef[0]
            beta_vec = coef[1:]
            # Forward
            fwd_avail = firm_ret.index[firm_ret.index >= event_dt]
            if len(fwd_avail) < 2:
                n_skip_no_fwd += 1
                continue
            t0 = fwd_avail[0]
            for h in HORIZONS:
                fwd = firm_ret.loc[firm_ret.index > t0].head(h)
                if len(fwd) < h:
                    n_skip_short_fwd_common += 1
                    continue
                ld_valid_idx = ldp.dropna(how="any").index
                fwd_common = fwd.index.intersection(factors.index).intersection(ld_valid_idx)
                if len(fwd_common) < h:
                    n_skip_short_fwd_common += 1
                    continue
                fwd_y = (fwd.loc[fwd_common] - factors.loc[fwd_common, "rf"]).values
                X_fwd_cols = [factors.loc[fwd_common, c].values for c in ff5_cols] + [ldp.loc[fwd_common, c].values for c in ld_full]
                X_fwd = np.column_stack(X_fwd_cols)
                expected = alpha + X_fwd @ beta_vec
                residual_ar = fwd_y - expected
                car = float(residual_ar.sum())
                rows.append({
                    "ticker": tic, "sector": firm["sector"], "sector_tertile": sector_t,
                    "event_date": event_date, "event_class": event_class,
                    "horizon": h, "residual_car": car,
                })
                n_appended += 1

    print(f"\nDebug counters:")
    print(f"  n_skip_no_ticker: {n_skip_no_ticker}")
    print(f"  n_skip_short_win: {n_skip_short_win}")
    print(f"  n_skip_short_common: {n_skip_short_common}")
    print(f"  n_skip_lstsq: {n_skip_lstsq}")
    print(f"  n_skip_no_fwd: {n_skip_no_fwd}")
    print(f"  n_skip_short_fwd_common: {n_skip_short_fwd_common}")
    print(f"  n_appended: {n_appended}")

    df = pd.DataFrame(rows)
    df.to_csv(REPO / "data/phase0/step7d_layer_d_residual_car.csv", index=False)
    print(f"\n→ data/phase0/step7d_layer_d_residual_car.csv (rows={len(df)})")

    if len(df) == 0:
        print("EMPTY — layer D residual yielded no rows. Stop.")
        return False

    # Compare residual CAR to raw CAR per cell
    in_event_raw = car_panel[(car_panel["event_class"] == "in_event") & (car_panel["benchmark"] == "ff3")]
    print("\nLayer D residual per cell (in_event ff3 raw vs residual):")
    results = []
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        for h in HORIZONS:
            raw_mean = in_event_raw[(in_event_raw["sector_tertile"] == sector_t) & (in_event_raw["horizon"] == h)]["car"].mean()
            res_sub = df[(df["sector_tertile"] == sector_t) & (df["horizon"] == h) & (df["event_class"] == "in_event")]
            res_mean = res_sub["residual_car"].mean()
            attn = (1 - abs(res_mean) / abs(raw_mean)) if not np.isnan(raw_mean) and abs(raw_mean) > 1e-8 else np.nan
            print(f"  {sector_t} h={h}: raw={raw_mean:+.5f} | residual={res_mean:+.5f} | attenuation={attn:+.3f}")
            results.append({"sector_tertile": sector_t, "horizon": h,
                            "raw_mean": raw_mean, "residual_mean": res_mean, "attenuation": attn,
                            "n_residual_rows": len(res_sub)})
    pd.DataFrame(results).to_csv(REPO / "data/phase0/step7d_layer_d_attenuation.csv", index=False)
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
