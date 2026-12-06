# Dust Warnings with Statistical Guarantees: A Risk-Controlled, Transport-Aware Early-Warning System for Dust Episodes in Saudi and Gulf Cities

Khaled M. Alhawiti

Department of Computer Science, Faculty of Computers and Information Systems, University of Tabuk, Tabuk 47313, Saudi Arabia; khalhawiti@ut.edu.sa

*Draft for MDPI Systems. Every number in Results comes from `src/run_experiments.py` in https://github.com/alhawiti79/dust-ews-systems. Placeholders in [brackets] are filled only from those outputs.*

## Abstract
Dust episodes dominate particulate exposure across the Arabian Peninsula, yet operational forecasts are rarely turned into warnings with known reliability. We present a risk-controlled, transport-aware early-warning system for dust days at 23 airports in Saudi Arabia and the Gulf. Day-ahead and two-day-ahead dust-day probabilities are produced by gradient boosting on Copernicus Atmosphere Monitoring Service (CAMS) forecasts, augmented with wind-aligned upstream dust-flux features derived from a discretised advection operator. Warning thresholds are calibrated with Conformal Risk Control so that the expected fraction of missed dust days stays below a chosen level. On an independent 2026 test period, the transport-aware model reached an AUC of 0.853 (lead day 1) against 0.779 for calibrated CAMS and 0.844 for a local-feature model. The miss-rate guarantee held at all tested levels (realised 0.041, 0.062 and 0.169 for targets 0.05, 0.10 and 0.20). The guarantee has a price: limiting misses to 10% required warnings on 53% of days, about 172 false-alarm days per airport-year, 33% fewer than calibrated CAMS needed for the same guarantee. Relative economic value was highest for users whose protective action costs less than about one-tenth of the avoided loss. When the system was transferred to unseen airports, the guarantee held on average (pooled miss rate 0.098 at lead day 1) but not at every airport. The results reframe dust forecasting as a socio-technical design choice: the achievable guarantee, its cost in false alarms, and the users who benefit can be stated before a warning system is deployed.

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
Figures: `figures/fig_guarantee.png` (Figure 1), `figures/fig_rev.png` (Figure 2), `figures/fig_loso.png` (Figure 3).

### 3.1. Probabilistic skill
Training covered August 2022 to December 2024 (40,654 airport-forecast pairs), calibration 2025 (16,718) and testing January to November 2026 (13,625; October 2026 CAMS forecasts were not yet retrievable and are excluded). Dust-day frequencies were 4.8%, 4.8% and 5.3%. Table 1 summarises probabilistic skill on the test period.

**Table 1.** Probabilistic skill on the 2026 test period (GBM: mean ± SD over 5 seeds).

| Model | Lead | AUC | AUPRC | Brier | BSS |
|---|---|---|---|---|---|
| Climatology | 1 | 0.699 | 0.132 | 0.049 | 0.019 |
| Persistence | 1 | 0.702 | 0.132 | 0.050 | 0.002 |
| CAMS-calibrated | 1 | 0.779 | 0.239 | 0.046 | 0.087 |
| GBM-local | 1 | 0.844 ± 0.001 | 0.315 ± 0.003 | 0.042 | 0.151 ± 0.002 |
| GBM-transport | 1 | 0.853 ± 0.001 | 0.327 ± 0.007 | 0.042 | 0.163 ± 0.002 |
| CAMS-calibrated | 2 | 0.765 | 0.223 | 0.046 | 0.080 |
| GBM-local | 2 | 0.831 ± 0.002 | 0.290 ± 0.002 | 0.043 | 0.137 ± 0.002 |
| GBM-transport | 2 | 0.839 ± 0.001 | 0.299 ± 0.006 | 0.043 | 0.147 ± 0.003 |

Relative to calibrated CAMS, GBM-transport improved AUC by 0.076 (95% block-bootstrap CI 0.040–0.118) at lead day 1 and 0.075 (0.039–0.116) at lead day 2. Relative to GBM-local, the AUC gain from transport features was 0.010 (−0.001 to 0.019, p = 0.06) and 0.008 (−0.000 to 0.016, p = 0.05). Flux features accounted for 22.9% of the total split gain of the transport model.

### 3.2. Risk-controlled warnings
The realised test miss rates stayed at or below their targets for GBM-transport: 0.041, 0.062 and 0.169 at lead day 1 for α = 0.05, 0.10 and 0.20, and 0.040, 0.085 and 0.156 at lead day 2 (Figure 1). The season-conditional variant gave 0.027, 0.092 and 0.176 at lead day 1, and 0.044, 0.104 and 0.175 at lead day 2. The single exceedance (0.104 against 0.10) is consistent with a guarantee that holds in expectation rather than for every realisation. Conventional rules gave no guarantee: p ≥ 0.5 missed 92.6% of dust days, and the CSI-optimal threshold missed 52.3%.

The cost of a guarantee depends on forecast quality. For α = 0.10 at lead day 1, GBM-transport issued warnings on 52.8% of days, about 172 false-alarm days per airport-year. Calibrated CAMS needed 257 and climatology 268 for the same guarantee. Against GBM-local, the transport features lowered the false-alarm rate at α = 0.10 by 2.6 percentage points of all days (95% CI 1.5–3.8; p < 0.001) at lead day 1 and 1.4 points (0.3–2.4; p = 0.004) at lead day 2.

### 3.3. Decision value
Potential relative economic value peaked for cost/loss ratios near 0.06, at 0.52 for GBM-transport, 0.51 for GBM-local, 0.38 for calibrated CAMS and 0.29 for climatology (lead day 1; Figure 2). GBM-transport had the highest value at every cost/loss ratio between 0.02 and 0.5. Value fell below 0.15 for ratios above 0.3 for all models, so the system is most useful to users with cheap protective actions, such as rescheduling outdoor activity, and least useful where a false alarm is costly.

### 3.4. Transfer to unseen airports
In leave-one-airport-out tests, with models trained and calibrated on the remaining airports, mean AUC fell to 0.756 for GBM-transport and 0.742 for GBM-local at lead day 1. The pooled miss rate at α = 0.10 was 0.098 at lead day 1 and 0.115 at lead day 2. Per airport it ranged from 0 to 0.45 (Figure 3), with the largest misses at airports in the western Hijaz (Yanbu, Madinah, Taif) and at Doha.

### 3.5. Abu Dhabi PM10 exceedances
For 19 Abu Dhabi reference stations, the PM10 record with complete days covers only August 2023 to April 2024, and the exceedance frequency fell from 19.2% in training to 4.5% in calibration. GBM-transport reached an AUC of 0.758 against 0.680 for GBM-local and 0.546 for calibrated CAMS (lead day 1). The miss-rate targets were met (0.000, 0.004 and 0.113 for α = 0.05, 0.10, 0.20), but with warnings on 66–93% of days. This short record supports the direction of the airport results but not their magnitude.

## 4. Discussion
The main contribution is a change in what an early-warning system promises. A conventional threshold, tuned for skill scores, gives no statement about how many dust days it will miss, and on our test data it missed between half and nine-tenths of them. Conformal Risk Control turns the miss rate into a design parameter that the operator sets in advance, and our test results show that the promise held on new data at the levels tested.

The system view makes the trade-off explicit. A 10% miss guarantee costs roughly 170 false-alarm days per airport-year with the best model here. That is acceptable for an actor whose protection is cheap and whose losses from a missed event are high, such as a school moving sport indoors or a clinic contacting asthmatic patients, and unacceptable for an airport or a construction site. Relative economic value confirms this ordering. A warning system for a city should therefore offer several guarantee levels to different user groups rather than one public threshold, which is a governance choice rather than a modelling one.

Better forecasts lower the price of a guarantee. Correcting CAMS with machine learning removed about a third of the false alarms needed for the same miss rate, and wind-aligned transport features removed a further, smaller but statistically clear share. The AUC gain from transport features alone was small and only marginally significant, so the physics adds most where it matters for operations, near the low-threshold end of the probability distribution.

The guarantee is marginal. It holds on average over the population it was calibrated on, not for every airport. When an airport is held out, the pooled miss rate stays near its target but individual coastal airports are missed far more often. Deployment to a new city should therefore include local calibration data, or a group-conditional calibration by climate zone.

Limitations follow from open data. Saudi cities lack open reference PM10 records, so airport visibility serves as the in-Kingdom dust indicator, which measures visibility impact rather than exposure. The test period is a single year, and October 2026 is missing. CAMS forecasts are used at 0.4°, which cannot resolve urban-scale gradients. Health outcomes are not modelled, which avoids the weakly resolved city-level health data used in our earlier work but leaves the value analysis in relative rather than monetary terms. This work also differs from our earlier framework [Alhawiti 2026] in target (dust days, not daily concentrations), physics (regional transport, not a local plume), data and period, and in adding the risk-control and decision layers; no text, data or results are reused.

## 5. Conclusions
A forecast becomes a warning system only when its reliability can be stated in advance. Using open CAMS forecasts, airport observations and Conformal Risk Control, we built dust warnings for 23 Saudi and Gulf airports whose miss rate stayed within the chosen limit on an independent year. We quantified the price of that guarantee in false alarms and showed which users gain value from it. Future work should add local calibration for new cities, ensemble forecasts as inputs, and monetised user-specific costs.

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
