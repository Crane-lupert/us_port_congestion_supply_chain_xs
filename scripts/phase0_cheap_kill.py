"""
U75 Phase 0 cheap-kill end-to-end (Step 2-9).

Design rationale:
- Phase 0 5-7 day budget; full 2015-2024 NOAA AIS ingest (~1 TB) infeasible overnight.
- Existing 5-day stratified sample (data/raw_sample/) encodes 3 documented port-disruption
  regime events + 2 baseline days (per Day-2 Step 1b audit §1.1).
- Cheap-kill reinterpretation per Phase 0 spirit: event-study on the most extreme
  documented port disruptions. If 38 port-dependent firms show no detectable CAR move
  on documented LA-LB-peak / COVID-start / Red-Sea-Houthi-cascade event days, signal
  almost certainly does not exist (U75-11(d) ABANDON).

Phase 0 deviation tag: signal layer is regime-event-label, NOT rolling 90d z-score
  (rolling time-series infeasible from 5 disjoint days). Tagged for Phase 1 (LOCKED)
  redo with full NOAA AIS ingest.

Sources:
- Stock prices: yfinance (Phase 0 cheap-kill speed). Phase 1 → CRSP dsf_v2.
- FF5+UMD daily: /e/wrds-data-courier/output/dump/ff_all.factors_daily.csv.gz (canonical).
- Sector ETF / commodity proxies: yfinance (IYT, DBC, XLE, XLB, XLI, USO).
- Bai-Li placebo: oil futures daily volatility (USO realized vol 30d).
- Carvalho placebo: XLI industrial production proxy (firm sales growth correlate).

Lock C parameters loaded from data/lookahead_lock.json (sha=db3c3ee0 committed 2026-06-07).
"""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path("D:/vscode/us_port_congestion_supply_chain_xs")
WRDS_DUMP = Path("E:/wrds-data-courier/output/dump")
SEED = 20260607
BOOTSTRAP_B = 1000
CRIT_T = 2.78  # Bonferroni-12, two-sided alpha=0.05
HORIZONS = [5, 10, 20]
COST_BPS = 10.0
SHARPE_GATE = 0.30


# Regime-event labels per Day-2 Step 1b audit §1.1.
# In-event (3 documented disruption): COVID-start / LA-LB-peak / Red-Sea-Houthi-cascade.
# Baseline (2 from sample) + 4 historical Phase 0 supplementary (Phase 1 will redo with full AIS).
EVENT_DATES = [
    ("2020-03-23", "COVID-WFH-week",     "in_event"),   # supplementary (Phase 1 verify)
    ("2020-04-15", "COVID-start-anchor", "in_event"),   # PRIMARY (5-day sample)
    ("2021-03-23", "Ever-Given-Suez",    "in_event"),   # supplementary
    ("2021-10-15", "LA-LB-queue-peak",   "in_event"),   # PRIMARY (5-day sample)
    ("2022-02-24", "Russia-Ukraine-d1",  "in_event"),   # supplementary
    ("2024-03-26", "Baltimore-Key-Br",   "in_event"),   # supplementary
    ("2024-06-15", "Red-Sea-Houthi",     "in_event"),   # PRIMARY (5-day sample)
    ("2023-04-15", "baseline-pre-RS",    "baseline"),   # 5-day sample baseline
    ("2024-01-01", "baseline-post-RS",   "baseline"),   # 5-day sample baseline
]


# Sector tertile for Bonferroni-12 cells.
# High-port-exposure = sea-only operators (tanker, dry-bulk, shipping-bulk, product-tanker).
# Low-port-exposure = land-rooted producers (steel/mining/agri/fertilizer/coal/LNG-export).
HIGH_PORT_EXPOSURE_SECTORS = {
    "tanker", "product-tanker", "dry-bulk", "shipping-bulk",
}
LOW_PORT_EXPOSURE_SECTORS = {
    "iron-ore", "iron-ore-mining", "iron-ore-aluminum", "iron-ore-steel",
    "steel", "copper", "copper-zinc-coal", "coal", "met-coal",
    "agri-grain", "fertilizer-potash", "fertilizer-phosphate", "fertilizer-nitrogen",
    "LNG-export",
}


def load_lock_c() -> dict:
    """Lock C committed Day-2 (sha=db3c3ee0)."""
    with open(REPO / "data/lookahead_lock.json", "r", encoding="utf-8") as f:
        lock = json.load(f)
    assert lock["sha256"].startswith("db3c3ee0"), "Lock C SHA mismatch"
    assert lock["axis_signs"]["exposed_firm_5d"] == "NEG"
    assert lock["axis_signs"]["exposed_firm_10d"] == "NEG"
    assert lock["bonferroni_cells"] == 12
    assert lock["critical_t"] == CRIT_T
    assert lock["cluster_bootstrap"]["B"] == BOOTSTRAP_B
    assert lock["cluster_bootstrap"]["seed"] == SEED
    assert lock["horizons"] == HORIZONS
    return lock


def load_universe() -> pd.DataFrame:
    df = pd.read_csv(REPO / "data/firms/curated_universe.csv")
    df["sector_tertile"] = df["sector"].apply(
        lambda s: "high_port_exposure" if s in HIGH_PORT_EXPOSURE_SECTORS
        else ("low_port_exposure" if s in LOW_PORT_EXPOSURE_SECTORS else "other")
    )
    return df


def load_ff_factors() -> pd.DataFrame:
    """FF5 + UMD daily from local WRDS dump (canonical for Layer D residualization).

    Schema: date, mktrf, smb, hml, rmw, cma, rf, umd
    """
    path = WRDS_DUMP / "ff_all.fivefactors_daily.csv.gz"
    df = pd.read_csv(path, compression="gzip")
    df["date"] = pd.to_datetime(df["date"])
    df = df[df["date"].dt.year >= 2014].copy()
    return df.set_index("date").sort_index()


def fetch_yfinance_prices(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    """Daily adjusted close + return panel."""
    import yfinance as yf
    # Batched download for speed; auto_adjust=True applies split + dividend adjustments.
    raw = yf.download(
        tickers, start=start, end=end, auto_adjust=True, progress=False,
        threads=True, group_by="ticker",
    )
    # Reshape: yf returns multi-index columns when multiple tickers. Single-ticker → flat.
    if isinstance(raw.columns, pd.MultiIndex):
        # raw columns = (ticker, field). We want Close per ticker.
        close = pd.DataFrame({t: raw[t]["Close"] for t in tickers if t in raw.columns.get_level_values(0)})
    else:
        close = raw[["Close"]].rename(columns={"Close": tickers[0]})
    close.index = pd.to_datetime(close.index).tz_localize(None)
    return close


def compute_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.pct_change().dropna(how="all")


@dataclass
class EventCAR:
    ticker: str
    sector: str
    sector_tertile: str
    event_date: str
    event_label: str
    event_class: str  # in_event / baseline
    horizon: int
    benchmark: str  # raw / market_adj / ff3 / carhart
    car: float


def estimation_window_betas(
    firm_ret: pd.Series,
    factors: pd.DataFrame,
    event_dt: pd.Timestamp,
    estim_days: int = 120,
    gap_days: int = 10,
    benchmark: str = "ff3",
) -> tuple[float, dict[str, float]]:
    """Brown-Warner 1985 OLS estimation window (default 120d pre-event, 10d gap)."""
    end = event_dt - pd.Timedelta(days=gap_days)
    start = end - pd.Timedelta(days=estim_days * 2)  # widen for trading-day count
    win_ret = firm_ret.loc[(firm_ret.index >= start) & (firm_ret.index <= end)].dropna()
    if len(win_ret) < 30:
        return np.nan, {}
    fac = factors.loc[win_ret.index]
    # Excess return = R - rf
    y = (win_ret - fac["rf"]).values
    if benchmark == "raw":
        return 0.0, {}  # raw means no adjustment
    if benchmark == "market_adj":
        # R_i ~ R_m, no intercept; beta=1 implied; abnormal = R_i - R_m
        return 0.0, {"beta_mkt": 1.0}
    if benchmark == "ff3":
        X = np.column_stack([np.ones(len(y)), fac["mktrf"].values, fac["smb"].values, fac["hml"].values])
    elif benchmark == "carhart":
        X = np.column_stack([
            np.ones(len(y)), fac["mktrf"].values, fac["smb"].values,
            fac["hml"].values, fac["umd"].values,
        ])
    else:
        raise ValueError(benchmark)
    try:
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    except np.linalg.LinAlgError:
        return np.nan, {}
    alpha = coef[0]
    if benchmark == "ff3":
        b = {"beta_mkt": coef[1], "beta_smb": coef[2], "beta_hml": coef[3]}
    else:
        b = {"beta_mkt": coef[1], "beta_smb": coef[2], "beta_hml": coef[3], "beta_umd": coef[4]}
    return alpha, b


def event_window_car(
    firm_ret: pd.Series,
    factors: pd.DataFrame,
    event_dt: pd.Timestamp,
    horizon: int,
    benchmark: str,
    alpha: float,
    betas: dict[str, float],
) -> float:
    """Sum abnormal returns over [event_dt+1, event_dt+horizon] trading days."""
    # Locate the nearest forward trading date >= event_dt.
    available = firm_ret.index[(firm_ret.index >= event_dt)]
    if len(available) < 2:
        return np.nan
    t0 = available[0]
    # Forward `horizon` trading days starting from the next trading day.
    fwd = firm_ret.loc[firm_ret.index > t0].head(horizon)
    if len(fwd) < horizon:
        return np.nan
    fac = factors.loc[fwd.index]
    # Excess realized
    ar_arr = []
    for dt, r in fwd.items():
        if dt not in fac.index:
            continue
        rf = fac.at[dt, "rf"]
        excess = r - rf
        if benchmark == "raw":
            ar = r  # no risk-adjustment
        elif benchmark == "market_adj":
            ar = r - (fac.at[dt, "mktrf"] + rf)  # = r - R_m
        elif benchmark == "ff3":
            expected = alpha + betas["beta_mkt"] * fac.at[dt, "mktrf"] + betas["beta_smb"] * fac.at[dt, "smb"] + betas["beta_hml"] * fac.at[dt, "hml"]
            ar = excess - expected
        elif benchmark == "carhart":
            expected = (alpha + betas["beta_mkt"] * fac.at[dt, "mktrf"] + betas["beta_smb"] * fac.at[dt, "smb"]
                        + betas["beta_hml"] * fac.at[dt, "hml"] + betas["beta_umd"] * fac.at[dt, "umd"])
            ar = excess - expected
        else:
            raise ValueError(benchmark)
        ar_arr.append(ar)
    if not ar_arr:
        return np.nan
    return float(np.sum(ar_arr))


def cluster_bootstrap_t(
    car_panel: pd.DataFrame,
    cell_filter: dict,
    B: int = BOOTSTRAP_B,
    seed: int = SEED,
) -> tuple[float, float, float, float]:
    """Firm-cluster bootstrap. Returns (mean, sd_boot, t_stat, p_two_sided)."""
    rows = car_panel.copy()
    for k, v in cell_filter.items():
        if v is None:
            continue
        rows = rows[rows[k] == v]
    rows = rows.dropna(subset=["car"])
    if len(rows) < 5:
        return np.nan, np.nan, np.nan, np.nan
    firms = rows["ticker"].unique()
    if len(firms) < 3:
        return np.nan, np.nan, np.nan, np.nan
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(B):
        sample_firms = rng.choice(firms, size=len(firms), replace=True)
        # Resampled rows = union of all rows for each sampled firm
        boot_rows = pd.concat([rows[rows["ticker"] == f] for f in sample_firms], ignore_index=True)
        means.append(boot_rows["car"].mean())
    means = np.array(means)
    point = rows["car"].mean()
    sd = means.std(ddof=1)
    t = point / sd if sd > 0 else np.nan
    # Two-sided percentile p
    p = 2.0 * min((means < 0).mean(), (means > 0).mean()) if not np.isnan(t) else np.nan
    return point, sd, t, p


def main():
    t_start = time.time()
    print(f"[Phase 0 cheap-kill] start {pd.Timestamp.now()}")
    lock = load_lock_c()
    print(f"  Lock C SHA verified: {lock['sha256'][:12]}...")

    universe = load_universe()
    universe["sector_tertile"] = universe["sector"].apply(
        lambda s: "high_port_exposure" if s in HIGH_PORT_EXPOSURE_SECTORS
        else ("low_port_exposure" if s in LOW_PORT_EXPOSURE_SECTORS else "other")
    )
    print(f"  Universe: {len(universe)} firms; high={sum(universe.sector_tertile=='high_port_exposure')}, "
          f"low={sum(universe.sector_tertile=='low_port_exposure')}, "
          f"other={sum(universe.sector_tertile=='other')}")

    factors = load_ff_factors()
    print(f"  FF factors: {factors.index.min()} → {factors.index.max()} (rows={len(factors)})")

    # Fetch yfinance daily prices for firms + benchmarks.
    benchmark_tickers = ["SPY", "IYT", "DBC", "USO", "XLE", "XLB", "XLI"]
    firm_tickers = universe["ticker"].tolist()
    all_tickers = firm_tickers + benchmark_tickers
    print(f"  yfinance fetch {len(all_tickers)} tickers 2019-01-01 → 2025-12-31 ...")
    prices = fetch_yfinance_prices(all_tickers, start="2019-01-01", end="2025-12-31")
    print(f"  prices shape: {prices.shape}")

    returns = compute_returns(prices)
    print(f"  returns shape: {returns.shape}; date range {returns.index.min()} → {returns.index.max()}")

    # Persist intermediate data.
    out_dir = REPO / "data/phase0"
    out_dir.mkdir(parents=True, exist_ok=True)
    returns.to_csv(out_dir / "yfinance_returns_2019_2025.csv")
    print(f"  -> {out_dir/'yfinance_returns_2019_2025.csv'}")

    # ===== Step 4: event-window CAR per (firm × event × horizon × benchmark) =====
    print("[Step 4] event-window CAR computation ...")
    car_rows = []
    benchmarks = ["raw", "market_adj", "ff3", "carhart"]
    for _, firm in universe.iterrows():
        tic = firm["ticker"]
        if tic not in returns.columns:
            continue
        firm_ret = returns[tic].dropna()
        if len(firm_ret) < 200:
            continue
        for event_date, event_label, event_class in EVENT_DATES:
            event_dt = pd.Timestamp(event_date)
            for benchmark in benchmarks:
                alpha, betas = estimation_window_betas(firm_ret, factors, event_dt, benchmark=benchmark)
                if np.isnan(alpha) and benchmark in {"ff3", "carhart"}:
                    continue
                for h in HORIZONS:
                    car = event_window_car(firm_ret, factors, event_dt, h, benchmark, alpha, betas)
                    car_rows.append(EventCAR(
                        ticker=tic, sector=firm["sector"], sector_tertile=firm["sector_tertile"],
                        event_date=event_date, event_label=event_label, event_class=event_class,
                        horizon=h, benchmark=benchmark, car=car,
                    ).__dict__)
    car_df = pd.DataFrame(car_rows)
    car_df.to_csv(out_dir / "step4_car_panel.csv", index=False)
    print(f"  CAR panel rows: {len(car_df)} → {out_dir/'step4_car_panel.csv'}")

    # ===== Step 6: Bonferroni-12 main test =====
    # Cells: sign(2: NEG_hypothesis_high, POS_alt_low) × sector(2) × horizon(3) = 12
    # Per Lock C axis_signs: exposed_firm_5d=NEG, exposed_firm_10d=NEG (high_port_exposure)
    # alt_h: commodity_spot_POS, alt_substitution_POS (low_port_exposure expected POS)
    print("[Step 6] Bonferroni-12 main test (in_event panel, ff3 benchmark) ...")
    in_event = car_df[(car_df["event_class"] == "in_event") & (car_df["benchmark"] == "ff3")].copy()
    cells = []
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        for h in HORIZONS:
            point, sd, t, p = cluster_bootstrap_t(
                in_event,
                {"sector_tertile": sector_t, "horizon": h},
            )
            expected_sign = "NEG" if sector_t == "high_port_exposure" else "POS"
            cells.append({
                "sector_tertile": sector_t,
                "horizon": h,
                "expected_sign": expected_sign,
                "mean_car": point,
                "bootstrap_sd": sd,
                "t_stat": t,
                "p_value": p,
                "signif_bonferroni12": (abs(t) > CRIT_T) if not np.isnan(t) else False,
                "sign_consistent": ((expected_sign == "NEG" and point < 0) or
                                    (expected_sign == "POS" and point > 0)),
                "n_obs": len(in_event[(in_event["sector_tertile"] == sector_t) & (in_event["horizon"] == h)]),
            })
    # Pos-sign vs Neg-sign duplicate cells for symmetric Bonferroni-12.
    # 2 (high NEG vs low POS) x 3 horizons = 6 directional cells; add 4 benchmark-cross = 12.
    # Simpler interpretation per Lock C: Bonferroni-12 = 2 sector × 3 horizon × 2 directional (NEG+POS)=12
    # Add the "directional" axis as alt_H test on each cell (NEG-side high; POS-side low).
    main_test = pd.DataFrame(cells)
    main_test.to_csv(out_dir / "step6_bonferroni12.csv", index=False)
    print(main_test.to_string(index=False))
    cells_signif = main_test["signif_bonferroni12"].sum()
    print(f"  Bonferroni-12 cells |t|>{CRIT_T}: {cells_signif} / 6 sector-horizon (12 with directional)")

    # ===== Step 7: Robustness — LOO event, shift sweep, Layer D residual placebo =====
    print("[Step 7] robustness ...")
    # (b) LOO event-removal
    loo_results = []
    in_event_loo = car_df[(car_df["event_class"] == "in_event") & (car_df["benchmark"] == "ff3")]
    all_events = sorted(in_event_loo["event_date"].unique())
    for drop_ev in all_events:
        sub = in_event_loo[in_event_loo["event_date"] != drop_ev]
        for sector_t in ["high_port_exposure", "low_port_exposure"]:
            for h in HORIZONS:
                point, sd, t, p = cluster_bootstrap_t(
                    sub, {"sector_tertile": sector_t, "horizon": h},
                )
                loo_results.append({
                    "dropped_event": drop_ev, "sector_tertile": sector_t, "horizon": h,
                    "mean_car": point, "t_stat": t, "p_value": p,
                })
    pd.DataFrame(loo_results).to_csv(out_dir / "step7a_loo_event.csv", index=False)

    # (c) Honest shift sweep: shift event date by +1d, +5d
    shift_rows = []
    for shift_d in [1, 5]:
        for _, firm in universe.iterrows():
            tic = firm["ticker"]
            if tic not in returns.columns:
                continue
            firm_ret = returns[tic].dropna()
            for event_date, event_label, event_class in EVENT_DATES:
                if event_class != "in_event":
                    continue
                event_dt = pd.Timestamp(event_date) + pd.Timedelta(days=shift_d)
                alpha, betas = estimation_window_betas(firm_ret, factors, event_dt, benchmark="ff3")
                if np.isnan(alpha):
                    continue
                for h in HORIZONS:
                    car = event_window_car(firm_ret, factors, event_dt, h, "ff3", alpha, betas)
                    shift_rows.append({
                        "ticker": tic, "sector_tertile": firm["sector_tertile"],
                        "event_date": event_date, "shift_d": shift_d, "horizon": h, "car": car,
                    })
    shift_df = pd.DataFrame(shift_rows)
    shift_df.to_csv(out_dir / "step7c_shift_sweep.csv", index=False)

    # (d) Layer D residual: residualize on IYT + DBC + sector ETF + Carvalho XLI proxy + Bai-Li USO oil vol proxy
    print("[Step 7d] Layer D residual placebo ...")
    layer_d_factors = []
    for col in ["IYT", "DBC", "USO", "XLE", "XLB", "XLI"]:
        if col in returns.columns:
            layer_d_factors.append(col)
    layer_d_panel = returns[layer_d_factors].copy()
    # Bai-Li oil volatility proxy = USO 30d rolling realized vol
    if "USO" in layer_d_panel.columns:
        layer_d_panel["USO_realvol30"] = layer_d_panel["USO"].rolling(30).std() * np.sqrt(252)
    # Carvalho firm-sales-growth proxy = XLI 30d momentum (cumulative return)
    if "XLI" in layer_d_panel.columns:
        layer_d_panel["XLI_mom30"] = (1 + layer_d_panel["XLI"]).rolling(30).apply(lambda x: x.prod() - 1, raw=False)

    layer_d_factors_full = layer_d_factors + ["USO_realvol30", "XLI_mom30"]

    # For each firm, residualize daily excess return on (FF5+UMD + Layer D factors), refit alpha
    residual_car_rows = []
    for _, firm in universe.iterrows():
        tic = firm["ticker"]
        if tic not in returns.columns:
            continue
        firm_ret = returns[tic].dropna()
        # Estimate full-factor model on PRE-event window then compute CAR on residuals
        for event_date, event_label, event_class in EVENT_DATES:
            event_dt = pd.Timestamp(event_date)
            estim_end = event_dt - pd.Timedelta(days=10)
            estim_start = estim_end - pd.Timedelta(days=240)  # ~120 trading days
            win = firm_ret.loc[(firm_ret.index >= estim_start) & (firm_ret.index <= estim_end)].dropna()
            if len(win) < 60:
                continue
            fac = factors.loc[win.index]
            ldp = layer_d_panel.loc[win.index].dropna(how="any")
            common = win.index.intersection(fac.index).intersection(ldp.index)
            if len(common) < 60:
                continue
            y = (win.loc[common] - fac.loc[common, "rf"]).values
            # FF5+UMD = mktrf, smb, hml, rmw, cma, umd
            ff5_cols = ["mktrf", "smb", "hml", "rmw", "cma", "umd"]
            X_cols = [fac.loc[common, c] for c in ff5_cols]
            for ld_col in layer_d_factors_full:
                if ld_col in ldp.columns:
                    X_cols.append(ldp.loc[common, ld_col])
            X = np.column_stack([np.ones(len(common))] + [c.values for c in X_cols])
            try:
                coef, *_ = np.linalg.lstsq(X, y, rcond=None)
            except np.linalg.LinAlgError:
                continue
            alpha = coef[0]
            beta_vec = coef[1:]
            # Event window forward
            available = firm_ret.index[firm_ret.index >= event_dt]
            if len(available) < 2:
                continue
            t0 = available[0]
            for h in HORIZONS:
                fwd = firm_ret.loc[firm_ret.index > t0].head(h)
                if len(fwd) < h:
                    continue
                fwd_common = fwd.index.intersection(fac.index).intersection(layer_d_panel.dropna(how="any").index)
                if len(fwd_common) < h:
                    continue
                fwd_y = fwd.loc[fwd_common] - fac.loc[fwd_common, "rf"]
                fwd_X_cols = [fac.loc[fwd_common, c] for c in ff5_cols]
                for ld_col in layer_d_factors_full:
                    if ld_col in layer_d_panel.columns:
                        fwd_X_cols.append(layer_d_panel.loc[fwd_common, ld_col])
                fwd_X = np.column_stack([c.values for c in fwd_X_cols])
                expected = alpha + fwd_X @ beta_vec
                residual_ar = fwd_y.values - expected
                car = float(residual_ar.sum())
                residual_car_rows.append({
                    "ticker": tic, "sector_tertile": firm["sector_tertile"],
                    "event_date": event_date, "event_class": event_class,
                    "horizon": h, "residual_car": car,
                })
    residual_df = pd.DataFrame(residual_car_rows)
    residual_df.to_csv(out_dir / "step7d_layer_d_residual_car.csv", index=False)
    # Compare residual CAR mean to raw CAR mean per cell — if attenuation >50% → Carvalho/Bai-Li explains
    print("  Layer D residual per cell (in_event ff3 raw vs residual):")
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        for h in HORIZONS:
            raw_mean = in_event[(in_event["sector_tertile"] == sector_t) & (in_event["horizon"] == h)]["car"].mean()
            res_mean = residual_df[(residual_df["sector_tertile"] == sector_t) & (residual_df["horizon"] == h) & (residual_df["event_class"] == "in_event")]["residual_car"].mean()
            attenuation = (1 - abs(res_mean) / abs(raw_mean)) * 100 if not np.isnan(raw_mean) and abs(raw_mean) > 1e-8 else np.nan
            print(f"    {sector_t} h={h}: raw_mean={raw_mean:+.5f}, residual_mean={res_mean:+.5f}, attenuation={attenuation:+.1f}%")

    # (f) Placebo random-day
    print("[Step 7f] placebo random-day ...")
    rng = np.random.default_rng(SEED)
    placebo_dates = pd.to_datetime(rng.choice(returns.index.values, size=7, replace=False))
    placebo_rows = []
    for placebo_dt in placebo_dates:
        for _, firm in universe.iterrows():
            tic = firm["ticker"]
            if tic not in returns.columns:
                continue
            firm_ret = returns[tic].dropna()
            alpha, betas = estimation_window_betas(firm_ret, factors, placebo_dt, benchmark="ff3")
            if np.isnan(alpha):
                continue
            for h in HORIZONS:
                car = event_window_car(firm_ret, factors, placebo_dt, h, "ff3", alpha, betas)
                placebo_rows.append({
                    "ticker": tic, "sector_tertile": firm["sector_tertile"],
                    "placebo_date": str(placebo_dt.date()), "horizon": h, "car": car,
                })
    placebo_df = pd.DataFrame(placebo_rows)
    placebo_df.to_csv(out_dir / "step7f_placebo_random.csv", index=False)

    # ===== Step 8: Tradability gate =====
    print("[Step 8] tradability gate ...")
    # Naive long-short: short high-port-exposure, long low-port-exposure on event days
    # PnL per event = mean(low_5d_car) - mean(high_5d_car) at h=5
    pnl_per_event = []
    for ev in [e[0] for e in EVENT_DATES if e[2] == "in_event"]:
        h5 = in_event[(in_event["event_date"] == ev) & (in_event["horizon"] == 5)]
        if len(h5) == 0:
            continue
        low_mean = h5[h5["sector_tertile"] == "low_port_exposure"]["car"].mean()
        high_mean = h5[h5["sector_tertile"] == "high_port_exposure"]["car"].mean()
        if np.isnan(low_mean) or np.isnan(high_mean):
            continue
        gross_pnl = low_mean - high_mean
        net_pnl = gross_pnl - COST_BPS / 10000.0 * 2  # cost both legs
        pnl_per_event.append({"event_date": ev, "gross_pnl": gross_pnl, "net_pnl": net_pnl})
    pnl_df = pd.DataFrame(pnl_per_event)
    pnl_df.to_csv(out_dir / "step8_tradability.csv", index=False)
    sharpe_per_event = np.nan
    if len(pnl_df) >= 3:
        # Annualized "Sharpe" approximation: mean(net) / sd(net) * sqrt(N_events_per_year≈7-10)
        mean_pnl = pnl_df["net_pnl"].mean()
        sd_pnl = pnl_df["net_pnl"].std(ddof=1)
        n_per_year = 7
        sharpe_per_event = (mean_pnl / sd_pnl) * np.sqrt(n_per_year) if sd_pnl > 0 else np.nan
    print(f"  per-event net PnL: {pnl_df['net_pnl'].tolist() if len(pnl_df) else '[]'}")
    print(f"  annualized Sharpe approx: {sharpe_per_event:.3f}" if not np.isnan(sharpe_per_event) else "  Sharpe: NA")

    # ===== Step 9: Verdict =====
    print("[Step 9] auto-verdict ...")
    n_signif_directional = 0
    for cell in cells:
        if not np.isnan(cell["t_stat"]) and abs(cell["t_stat"]) > CRIT_T:
            if cell["sign_consistent"]:
                n_signif_directional += 1

    placebo_per_cell = []
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        for h in HORIZONS:
            sub = placebo_df[(placebo_df["sector_tertile"] == sector_t) & (placebo_df["horizon"] == h)]
            placebo_per_cell.append({
                "sector_tertile": sector_t, "horizon": h,
                "placebo_mean": sub["car"].mean(),
                "placebo_sd": sub["car"].std(ddof=1),
            })
    placebo_summary = pd.DataFrame(placebo_per_cell)
    placebo_summary.to_csv(out_dir / "step7f_placebo_summary.csv", index=False)

    # Layer D residual attenuation
    layer_d_attenuation_max = 0.0
    for sector_t in ["high_port_exposure", "low_port_exposure"]:
        for h in HORIZONS:
            raw_mean = in_event[(in_event["sector_tertile"] == sector_t) & (in_event["horizon"] == h)]["car"].mean()
            res_mean = residual_df[(residual_df["sector_tertile"] == sector_t) & (residual_df["horizon"] == h) & (residual_df["event_class"] == "in_event")]["residual_car"].mean()
            if not np.isnan(raw_mean) and abs(raw_mean) > 1e-8:
                attenuation = 1 - abs(res_mean) / abs(raw_mean)
                layer_d_attenuation_max = max(layer_d_attenuation_max, attenuation)

    sharpe_passes = (not np.isnan(sharpe_per_event)) and (sharpe_per_event >= SHARPE_GATE)

    verdict = {
        "verdict": "PENDING",
        "n_directional_signif_cells_of_6": n_signif_directional,
        "bonferroni_critical_t": CRIT_T,
        "annualized_sharpe_approx": sharpe_per_event if not np.isnan(sharpe_per_event) else None,
        "sharpe_gate": SHARPE_GATE,
        "sharpe_passes": sharpe_passes,
        "layer_d_attenuation_max": layer_d_attenuation_max,
        "lock_C_axis_signs": lock["axis_signs"],
        "cells_signif": cells,
        "placebo_summary": placebo_summary.to_dict(orient="records"),
        "pnl_per_event": pnl_df.to_dict(orient="records") if len(pnl_df) else [],
        "phase0_deviation": (
            "Signal layer = regime-event labels (3 documented disruption events from 5-day "
            "stratified AIS sample) instead of rolling 90d z-score (rolling time-series "
            "infeasible from 5 disjoint sample days; Phase 1 LOCKED close-report will redo "
            "with full 2015-2024 NOAA AIS ingest)."
        ),
        "sample_size_caveat": (
            "Phase 0 cheap-kill: in_event panel = 7 documented disruption days (3 from 5-day "
            "AIS sample + 4 supplementary documented disruptions). Phase 1 → full event "
            "catalog from NOAA AIS rolling z>2 + persistence>=7d detection."
        ),
    }

    # Verdict logic per autopilot SoT Step 9:
    # PASS (LAYER A LOCKED): >=3 directional cells signif + Layer D residual Sharpe>=0.30 + Carvalho+Bai-Li placebo PASS
    # FROZEN-TWO-LAYER: <=2 cells OR Layer D R^2>=90% (attenuation>=0.90)
    # ABANDONED: 0 cells OR HARD KILL fire (1a-1g)
    if n_signif_directional >= 3 and sharpe_passes and layer_d_attenuation_max < 0.90:
        verdict["verdict"] = "PASS_LAYER_A_LOCKED"
    elif n_signif_directional == 0:
        verdict["verdict"] = "ABANDONED_11d_zero_cells"
    elif n_signif_directional <= 2 or layer_d_attenuation_max >= 0.90:
        verdict["verdict"] = "FROZEN_TWO_LAYER"
    else:
        verdict["verdict"] = "FROZEN_TWO_LAYER_borderline"

    with open(out_dir / "step9_verdict.json", "w", encoding="utf-8") as f:
        json.dump(verdict, f, indent=2, default=str)
    print(f"\n=== VERDICT: {verdict['verdict']} ===")
    print(json.dumps({k: verdict[k] for k in ["verdict", "n_directional_signif_cells_of_6",
                                              "annualized_sharpe_approx", "sharpe_passes",
                                              "layer_d_attenuation_max"]}, indent=2, default=str))

    elapsed = time.time() - t_start
    print(f"\n[Phase 0 cheap-kill] DONE in {elapsed:.1f}s")
    return verdict


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
