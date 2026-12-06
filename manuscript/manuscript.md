# Dust Warnings with Statistical Guarantees: A Risk-Controlled, Transport-Aware Early-Warning System for Dust Episodes in Saudi and Gulf Cities

Khaled M. Alhawiti

Department of Computer Science, Faculty of Computers and Information Systems, University of Tabuk, Tabuk 47313, Saudi Arabia; khalhawiti@ut.edu.sa

*Draft for MDPI Systems. Every number in Results comes from `src/run_experiments.py` in https://github.com/alhawiti79/dust-ews-systems. Placeholders in [brackets] are filled only from those outputs.*

## Abstract
[To be written after results.]

**Keywords:** dust storms; early-warning systems; conformal risk control; decision value; cost–loss; CAMS; Saudi Arabia; socio-technical systems

## 1. Introduction
Mineral dust is the dominant source of particulate matter over the Arabian Peninsula, and dust episodes drive the highest PM10 exposures recorded in Saudi and Gulf cities. Operational composition forecasts such as the Copernicus Atmosphere Monitoring Service (CAMS) provide dust fields days ahead, but a forecast becomes useful to a city only when it is converted into a warning that a school, a hospital, an airport or an outdoor-work supervisor can act on. That conversion is a systems problem: a warning rule trades missed events against false alarms, and different users value that trade very differently.

Our earlier work coupled a Gaussian plume model with a residual CNN-LSTM to predict city-scale air quality and an exposure–health index for Riyadh, Jeddah and Dammam [Alhawiti 2026]. That framework produced point forecasts. It did not quantify how often a warning built on it would miss an episode, and it did not consider long-range dust transport, which a local plume cannot represent.

Three strands of recent work frame the gap. Machine-learning correction of CAMS PM10 improves dust-event detection in the Eastern Mediterranean [Sarafian et al. 2025]. Conformal prediction has been used to attach coverage guarantees to day-ahead AQI forecasts [CAFE-AQI]. Probabilistic PM2.5 forecasting at global scale has been evaluated through relative economic value, explicitly without desert dust [Foehn]. None of these gives a warning rule whose miss rate is guaranteed in advance, and none evaluates such a rule against the heterogeneous decision needs of the users of an urban warning system.

This paper contributes:
1. A transport-aware probabilistic forecaster of dust days that corrects CAMS forecasts with wind-aligned upstream dust-flux features, a discretised advection term evaluated on the CAMS grid.
2. The first application, to our knowledge, of Conformal Risk Control [Angelopoulos et al. 2024] to environmental hazard warnings: the warning threshold is calibrated so that the expected fraction of missed dust days stays below a user-chosen level, with a finite-sample guarantee under exchangeability, and a season-conditional (Mondrian) variant for non-stationary dust climatology.
3. A system-level evaluation that reports, for each guarantee level, the price paid in false alarms and the relative economic value for users with different cost–loss ratios [Richardson 1998; Roulston and Smith 2004].
4. An open, reproducible pipeline over 23 airports in Saudi Arabia and the Gulf and 19 reference PM10 stations in Abu Dhabi.

## 2. Materials and Methods
### 2.1. Study area and observations
Dust days were defined from routine airport weather reports (METAR) archived by the Iowa Environmental Mesonet for 19 Saudi airports and 4 Gulf airports (Bahrain, Doha, Abu Dhabi, Dubai, Muscat), August 2022 to November 2026. An hour is a dust hour when the present-weather group contains a dust or sand code (DU, SA, BLDU, BLSA, DS, SS, PO) and the visibility is below 5 km. A day (UTC) with at least 12 reports is a dust day when it contains at least one dust hour. This yields 36,246 airport-days with a dust-day frequency of 4.9%.

Hourly PM10 from 19 Abu Dhabi reference stations (October 2022 to May 2024) was obtained from OpenAQ. Daily means use days with at least 18 valid hours, and an exceedance day is a daily mean above 150 µg m⁻³, the US EPA 24-h PM10 standard. This yields 3,310 station-days with a 9.4% exceedance frequency. No reference-grade PM10 series for Saudi cities is openly available, which is why airport visibility is the primary target inside the Kingdom.

### 2.2. CAMS forecasts
We use CAMS global atmospheric composition forecasts from the 00 UTC run, at 0.4° over 12–35°N, 34–60°E, with lead times 0–72 h every 6 h: dust and total aerosol optical depth at 550 nm, PM10, PM2.5, 10 m wind components, 2 m temperature and surface pressure. All predictors are available at issue time, so the evaluation is operationally honest: no reanalysis or observed meteorology at the valid time is used.

### 2.3. Transport-aware features
For a target site *i* and issue day *D*, local features are the mean and maximum over leads 24k–24(k+1) h at the site's grid cell, for target day *D+k*, *k* = 1, 2. Upstream transport is represented by a discretised advection operator on the CAMS grid. For each source cell *j*, the weight is w_ij = max(0, u_j · r̂_ji) / d_ij, where u_j is the forecast 10 m wind at *j*, r̂_ji is the unit vector from *j* to *i*, and d_ij is the distance. The flux feature is F_i = Σ_j w_ij τ_j, where τ_j is forecast dust AOD, summed over three distance rings (0–250, 250–600, 600–1200 km) and three leads preceding the target day. The feature is non-zero only when the wind blows dust toward the site, which encodes the direction of transport that a local plume or a purely local regression cannot.

### 2.4. Probabilistic models
We compare five forecasters of P(dust day): (i) site-month climatology; (ii) persistence (logistic model on the previous day's observation and climatology); (iii) calibrated CAMS (logistic regression on log dust AOD and log PM10 maxima); (iv) GBM-local, a gradient-boosting model on local CAMS features, persistence and seasonality, which plays the role of a point-hybrid correction similar in spirit to our earlier framework; and (v) GBM-transport, which adds the flux features. GBM models are trained with five seeds.

### 2.5. Risk-controlled warnings
A warning is issued when the forecast probability *p* ≥ λ. For a calibration set, the loss of a dust day *i* at threshold λ is ℓ_i(λ) = 1[p_i < λ], a miss. Following Conformal Risk Control, we choose the largest λ such that (n/(n+1)) R̂_n(λ) + 1/(n+1) ≤ α, where R̂_n is the empirical miss rate over the n calibration dust days. Under exchangeability of calibration and test dust days this guarantees E[miss rate] ≤ α. Because dust seasonality breaks exchangeability across the year, we also use a Mondrian variant calibrated separately for DJF, MAM, JJA and SON. We compare against p ≥ 0.5 and a threshold that maximises the Critical Success Index on calibration data.

### 2.6. Evaluation
Data are split chronologically: training before 2025, calibration in 2025, testing January–November 2026 (airports); for Abu Dhabi PM10, training to October 2023, calibration November 2023–January 2024, testing February–May 2024. Probabilistic skill is assessed with AUC, area under the precision–recall curve, Brier score and Brier skill score against calibration-period climatology. Warnings are assessed with POD, FAR, CSI, the realised miss rate against the target α, and false alarms per site-year. Decision value is the relative economic value V(a) for cost–loss ratios a = C/L from 0.02 to 0.5, where V = (E_clim − E_fcst)/(E_clim − E_perfect).

## 3. Results
[Pending full CAMS download.]

## 4. Discussion
[Pending.]

## 5. Conclusions
[Pending.]

## Back Matter
**Funding:** This research received no external funding.

**Data Availability Statement:** All data are open: CAMS forecasts (Copernicus Atmosphere Data Store), METAR reports (Iowa Environmental Mesonet), and PM10 observations (OpenAQ). Code: https://github.com/alhawiti79/dust-ews-systems.

**Use of Artificial Intelligence:** AI-assisted tools were used to help with code development and language editing. The author reviewed and verified all content, analyses and references, and takes full responsibility for the manuscript.

**Conflicts of Interest:** The author declares no conflicts of interest.

## References (verified)
- Alhawiti, K.M. A Physics-Informed Multimodal Deep Learning Framework for City-Scale Air-Quality and Health-Risk Prediction. *Systems* 2026, 14, 320. https://doi.org/10.3390/systems14030320
- Angelopoulos, A.N.; Bates, S.; Fisch, A.; Lei, L.; Schuster, T. Conformal Risk Control. In *Proceedings of ICLR 2024*, pp. 55198–55218.
- Richardson, D.S. *Skill and Relative Economic Value of the ECMWF Ensemble Prediction System*; ECMWF Technical Memorandum 262; 1998. https://doi.org/10.21957/2xjs554nr
- Roulston, M.S.; Smith, L.A. The boy who cried wolf revisited: the impact of false alarm intolerance on cost–loss scenarios. *Weather and Forecasting* 2004, 19, 391–397. https://doi.org/10.1175/1520-0434(2004)019<0391:TBWCWR>2.0.CO;2
- Sarafian, R.; Nathan, S.; Nissenbaum, D.; Khan, S.; Rudich, Y. Correction of CAMS PM10 Reanalysis Improves AI-Based Dust Event Forecast. *Remote Sensing* 2025, 17, 222. https://doi.org/10.3390/rs17020222
- Islam, M.R. et al. CAFE-AQI: Coverage-Aware Day-Ahead AQI Forecasting with Early Warning and Conformal Uncertainty in Bangladesh. arXiv:2611.23815.
- Kheder, A.; Boy, M.; Liu, Z.-S. Global probabilistic forecasting of air pollution at the kilometre scale. arXiv:2610.25941.
