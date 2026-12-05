# Dust early-warning paper (Systems) — experiment design v0 (2026-12-05)

## Research questions
RQ1 Does a transport-aware residual correction of CAMS forecasts reduce error for PM10 at Gulf stations (lead 0–72 h)?
RQ2 Do conformal intervals keep nominal coverage across seasons and on a held-out city?
RQ3 What is the relative economic value (cost–loss) of warnings issued from calibrated probabilities vs raw CAMS and a point-forecast hybrid (base-paper style)?

## Data (all open)
- CAMS global forecasts (dust, PM10, PM2.5, AOD) via Open-Meteo, hourly, Aug 2022 -> present (verified reachable, no key)
- ERA5 meteorology via Open-Meteo archive (no key)
- AERONET V3 AOD at Solar_Village, Riyadh_Airport_SDSC, KAUST_Campus, Kuwait_*, Abu_Dhabi, Mezaira, Masdar (no key)
- Ground PM10/PM2.5: OpenAQ v3 (free key needed) — target variable
- Optional: CAMS EAC4 (ADS key), MERRA-2 (Earthdata login)
- Population: GHS-POP for exposure weighting

## Graph
Nodes = target cities + upwind source cells (Rub al Khali, Dahna, Nafud, S. Iraq, Tigris-Euphrates); edges weighted by wind-alignment (ERA5 u,v at 850 hPa / 10 m) -> advection term.

## Models / baselines
B0 persistence; B1 raw CAMS; B2 XGBoost residual correction (Sarafian-2025 style); B3 CNN-LSTM hybrid point model (base-paper style, re-implemented); P = transport-aware graph residual model + split/adaptive conformal.

## Evaluation
Chronological split; leave-one-city-out. MAE/RMSE, CRPS, PICP/width, reliability; events PM10 > threshold (e.g. WHO 24h 45 ug/m3 and an extreme dust threshold): POD/FAR/CSI; relative economic value curves over cost/loss ratio; exposure person-days. Multiple seeds, paired tests (Diebold–Mariano).
