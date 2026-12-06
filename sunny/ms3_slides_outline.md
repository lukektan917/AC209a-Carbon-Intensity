# Milestone 3 — slide outline (8–10 min, ~10 slides)

Figures are in `sunny/figures/`, numbers in `sunny/results/`. All scores are on the **validation year 2025**; 2026 is untouched.

| # | Slide | Figure / numbers | Talking point (one sentence) |
|---|---|---|---|
| 1 | Question + split | table in notebook §0 | Day-ahead hourly carbon intensity for PJM and ERCOT; train 2023–24, validate 2025, test 2026 sealed. |
| 2 | EDA 1: the level | `e1_daily_level.png` | Texas falls 320→290 kg/MWh (solar+wind); PJM stays ~330–345 and 2025 is *higher*: a level shift the model must track. |
| 3 | EDA 2: the daily shape moved | `e2_daily_shape.png` | Cleanest hour migrated from overnight to midday in **both** regions (Texas 28%→90% midday, PJM 17%→71%), so a fixed hour learned on old years goes stale. |
| 4 | EDA 3: memory + where persistence fails | `e3_acf.png`, `e4_persistence_error.png` | 24-h autocorrelation 0.87 (PJM) vs 0.63 (Texas); persistence breaks in Texas spring/fall afternoons → lags 24/48/168 + yesterday's summaries. |
| 5 | EDA 4: day-ahead features | `e5_features.png` | Demand forecast linear in PJM (r=0.68), weak marginally in Texas; yesterday's wind+solar predicts tomorrow in Texas (r=−0.64); weekends cleaner. |
| 6 | The prize | `e7_prize.png` | Best hour vs random: median 6% in PJM, 25% in Texas → this is the ceiling for scheduling. |
| 7 | Baseline spec | equation in §4.1 | Per-region OLS: hour/dow/month dummies + demand forecast + ci lags 24/48/168 + yesterday's mean/min/solar/wind/demand; sklearn Pipeline, no leakage. |
| 8 | Prediction results | `b1_results.png` | MAE: PJM 14.8 vs persistence 16.6 (−11%); Texas 46.0 vs 50.3 (−9%); beats mean model, climatology, persistence 168 h. Ridge changes nothing. |
| 9 | What it learned + what's left | `b2_coefficients.png`, `b3_residuals.png` | Yesterday's mean + same-hour lag carry the level, demand forecast ≈ +15 kg/MWh per SD once hour is controlled; residuals autocorrelated within the day → SARIMAX / weather / trees. |
| 10 | Scheduling metric | `b4_scheduling.png` | 1-h job: PJM baseline −4.0% vs random (fixed 2 am hour: −0.3%, oracle −7%); Texas −23.7% (fixed 10 am −22.3%, oracle −27.9%). In PJM baseline ≈ persistence's pick → ranking within the day is the next target. |
| 11 | Pipeline | diagram in §5 | One feature function, time-ordered splits, per-region models, two scores for every model, test year opened once. |

## Likely TF questions and the answer in the notebook

- *Why not a random train/test split?* Hours are autocorrelated (ACF ≈ 0.99 at 1 h); random splits leak the answer. §3.1, §5.
- *Is the demand forecast leakage?* No: it is the BA's published day-ahead forecast, available before the day starts. §3.1.
- *Why does the fixed hour fail in PJM?* It was learned on 2023–24 (2 am); 2025's cleanest hour is midday. §2.2, §4.6.
- *Why HAC standard errors?* Residuals are autocorrelated; ordinary SEs are too small. §4.3.
- *Why is the PJM train/validation gap larger than Texas's?* 2025 is ~15 kg/MWh dirtier than training years (level shift), not overfitting; ridge doesn't help. §4.2, §4.5.
- *What would help Texas most?* Tomorrow's wind: weather forecasts. Residual ACF and the STL remainder both point there. §2.6, §4.4.
