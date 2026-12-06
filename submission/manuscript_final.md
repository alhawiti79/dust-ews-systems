TITLE: Dust Warnings with Statistical Guarantees: A Risk-Controlled, Transport-Aware Early-Warning System for Dust Episodes in Saudi Arabia and the Gulf

HIGHLIGHTS
How does this work relate to systems science?
- It treats dust early warning as a socio-technical system whose reliability, cost in false alarms and value to different users are set by design.
- It shows that guarantee levels for different user groups, rather than one public threshold, are a governance choice for city warning systems.
What are the main findings and implications?
- Conformal Risk Control kept the miss rate of dust-day warnings within the chosen limit at 23 Saudi and Gulf airports in an independent test year.
- A 10% miss-rate guarantee cost about 172 false-alarm days per airport-year, one-third fewer than calibrated CAMS forecasts required.

ABSTRACT
Dust episodes dominate particulate exposure across the Arabian Peninsula, yet operational forecasts are rarely converted into warnings of known reliability. We developed a risk-controlled, transport-aware early-warning system for dust days at 23 airports in Saudi Arabia and the Gulf. Gradient boosting corrects Copernicus Atmosphere Monitoring Service (CAMS) forecasts using wind-aligned upstream dust-flux features derived from a discretised advection operator, and Conformal Risk Control sets warning thresholds so that the expected share of missed dust days stays below a chosen level. In an independent 2026 test, the model reached an AUC of 0.853 at one-day lead, compared with 0.779 for calibrated CAMS. Realised miss rates were 0.041, 0.062 and 0.169 for targets of 0.05, 0.10 and 0.20. A 10% guarantee required warnings on 53% of days, about 172 false-alarm days per airport-year, 33% fewer than calibrated CAMS needed. Relative economic value was highest for users whose protective action costs under one-tenth of the avoided loss. At unseen airports the guarantee held on average but not at every site. Dust early warning thus becomes a socio-technical design choice whose reliability, cost and beneficiaries can be stated in advance.

KEYWORDS
dust storms; early-warning systems; conformal risk control; decision value; cost–loss model; CAMS; socio-technical systems; Saudi Arabia

H1: 1. Introduction
Mineral dust is the dominant source of particulate matter over the Arabian Peninsula, and dust and sand storms disrupt transport, health and economic activity across the region [1,2]. Operational composition forecasting systems such as the Copernicus Atmosphere Monitoring Service (CAMS) provide dust fields days ahead [3], but a forecast becomes useful to a city only when it is converted into a warning that a school, a hospital, an airport or an outdoor-work supervisor can act on. That conversion is a systems problem: a warning rule trades missed events against false alarms, and different users value that trade very differently.

Our earlier work coupled a Gaussian plume model with a residual CNN-LSTM network to predict city-scale air quality and an exposure–health index for Riyadh, Jeddah and Dammam [4]. That framework produced point forecasts. It did not quantify how often a warning built on it would miss an episode, and a local plume cannot represent long-range dust transport.

Machine-learning approaches to dust forecasting in the Middle East have advanced quickly. Deep multi-task learning detected most dust events one day ahead in the Eastern Mediterranean [5], and correcting CAMS PM10 with gradient boosting improved dust-event forecasts [6]. In Saudi Arabia, stacked machine-learning models have estimated PM10 from ground and reanalysis data [7]. Physics-guided neural networks embed advection and diffusion into air-quality forecasting [8]. These studies evaluate accuracy and detection rates, but none of them states in advance how often a warning will fail.

Conformal prediction provides distribution-free guarantees for predictive uncertainty [9,10], and it has recently been applied to day-ahead air-quality forecasts with coverage-aware intervals [11]. Probabilistic air-pollution forecasting at global scale has been evaluated through relative economic value, though without desert dust [12]. A warning rule whose miss rate is guaranteed in advance, and evaluated against the heterogeneous decision needs of the users of an urban warning system, has not been reported.

This paper makes four contributions. First, it builds a transport-aware probabilistic forecaster of dust days that corrects CAMS forecasts with wind-aligned upstream dust-flux features, a discretised advection term evaluated on the CAMS grid. Second, it applies Conformal Risk Control [13] to environmental hazard warnings, calibrating the warning threshold so that the expected fraction of missed dust days stays below a user-chosen level, with a season-conditional variant for non-stationary dust climatology. Third, it evaluates the system at the level of its users, reporting the price of each guarantee in false alarms and the relative economic value for users with different cost–loss ratios [14–16]. Fourth, it provides an open, reproducible pipeline for 23 airports in Saudi Arabia and the Gulf and 19 reference PM10 stations in Abu Dhabi.

H1: 2. Materials and Methods
H2: 2.1. Study Area and Observations
Dust days were defined from routine airport weather reports (METAR) archived by the Iowa Environmental Mesonet for 19 Saudi airports and four Gulf airports (Bahrain, Doha, Abu Dhabi, Dubai) and Muscat, from August 2022 to November 2026. An hour is a dust hour when the present-weather group contains a dust or sand code (DU, SA, BLDU, BLSA, DS, SS or PO) and the visibility is below 5 km. A UTC day with at least 12 reports is a dust day when it contains at least one dust hour. This yields 36,246 airport-days with a dust-day frequency of 4.9%.

Hourly PM10 from 19 Abu Dhabi reference stations was obtained from OpenAQ. Daily means use days with at least 18 valid hours, and an exceedance day is a daily mean above 150 µg m−3, the United States Environmental Protection Agency 24-h PM10 standard. This yields 3310 station-days with a 9.4% exceedance frequency, concentrated between August 2023 and April 2024. No reference-grade PM10 series for Saudi cities is openly available, so airport visibility is the primary target inside the Kingdom.

H2: 2.2. CAMS Forecasts
We used CAMS global atmospheric composition forecasts [3] from the 00 UTC run, at 0.4° resolution over 12–35° N and 34–60° E, with lead times of 0–72 h every 6 h. Variables were dust and total aerosol optical depth at 550 nm, PM10, PM2.5, the 10 m wind components, 2 m temperature and surface pressure. All predictors are available at issue time, so the evaluation is operationally honest: no reanalysis or observed meteorology at the valid time is used.

H2: 2.3. Transport-Aware Features
For a target site i and issue day D, local features are the mean and maximum over leads of 24k to 24(k + 1) h at the site's grid cell, for target day D + k with k = 1, 2. Upstream transport is represented by a discretised advection operator on the CAMS grid. For each source cell j, the weight is w_ij = max(0, u_j · r_ji) / d_ij, where u_j is the forecast 10 m wind at j, r_ji is the unit vector from j to i and d_ij is the distance. The flux feature is F_i = Σ_j w_ij τ_j, where τ_j is the forecast dust optical depth, summed over three distance rings (0–250, 250–600 and 600–1200 km) and three leads preceding the target day. The feature is non-zero only when the wind carries dust toward the site, which encodes a direction of transport that a local plume or a purely local regression cannot represent.

H2: 2.4. Probabilistic Models
Five forecasters of the probability of a dust day were compared: (i) site–month climatology; (ii) persistence, a logistic model on the previous day's observation and climatology; (iii) calibrated CAMS, a logistic regression on the logarithms of the dust optical depth and PM10 maxima; (iv) GBM-local, a LightGBM model [17] on local CAMS features, persistence and seasonality, which plays the role of a point-forecast hybrid correction similar in spirit to our earlier framework [4]; and (v) GBM-transport, which adds the flux features. GBM models were trained with five random seeds (400 trees, learning rate 0.03, 15 leaves).

H2: 2.5. Risk-Controlled Warnings
A warning is issued when the forecast probability p is at least a threshold λ. On a calibration set, the loss of dust day i at threshold λ is ℓ_i(λ) = 1[p_i < λ], a miss. Following Conformal Risk Control [13], we choose the largest λ such that (n/(n + 1)) R_n(λ) + 1/(n + 1) ≤ α, where R_n is the empirical miss rate over the n calibration dust days. Under exchangeability of calibration and test dust days, this guarantees that the expected miss rate is at most α. Because dust seasonality weakens exchangeability across the year, we also used a Mondrian variant calibrated separately for DJF, MAM, JJA and SON [9]. We compared these rules with a fixed threshold of p ≥ 0.5 and with the threshold that maximises the Critical Success Index (CSI) on the calibration data.

H2: 2.6. Evaluation
Data were split chronologically: training before 2025, calibration in 2025 and testing from January to November 2026 for airports; for Abu Dhabi PM10, training to October 2023, calibration from November 2023 to January 2024 and testing from February to April 2024. Probabilistic skill was assessed with the area under the ROC curve (AUC), the area under the precision–recall curve (AUPRC), the Brier score and the Brier skill score (BSS) against calibration-period climatology. Warnings were assessed with the probability of detection, false-alarm ratio, CSI, the realised miss rate against the target α and false-alarm days per site-year. Decision value is the relative economic value V(a) = (E_clim − E_fcst)/(E_clim − E_perfect) for cost/loss ratios a = C/L from 0.02 to 0.5 [14,15]. Differences between models were tested with a paired moving-block bootstrap over weekly blocks (1000 resamples). Spatial transfer was tested by leaving each airport out of training and calibration in turn.

H2: 2.7. Use of Generative AI
Claude (Anthropic, Claude Opus 5.5) was used to assist with writing analysis code, drafting text and checking references. All analyses were run by the author on the stated open data, and the author reviewed and verified all code, results, text and references.

H1: 3. Results
H2: 3.1. Probabilistic Skill
Training covered August 2022 to December 2024 (40,654 airport-forecast pairs), calibration 2025 (16,718) and testing January to November 2026 (13,625). CAMS forecasts for October 2026 were not available from the data store at the time of analysis, so that month is excluded. Dust-day frequencies were 4.8%, 4.8% and 5.3%. Table 1 summarises probabilistic skill in the test period.

TABLE: Table 1. Probabilistic skill in the 2026 test period. GBM values are means ± SD over five seeds.
Model|Lead day|AUC|AUPRC|Brier|BSS
Climatology|1|0.699|0.132|0.049|0.019
Persistence|1|0.702|0.132|0.050|0.002
CAMS-calibrated|1|0.779|0.239|0.046|0.087
GBM-local|1|0.844 ± 0.001|0.315 ± 0.003|0.042|0.151 ± 0.002
GBM-transport|1|0.853 ± 0.001|0.327 ± 0.007|0.042|0.163 ± 0.002
CAMS-calibrated|2|0.765|0.223|0.046|0.080
GBM-local|2|0.831 ± 0.002|0.290 ± 0.002|0.043|0.137 ± 0.002
GBM-transport|2|0.839 ± 0.001|0.299 ± 0.006|0.043|0.147 ± 0.003
ENDTABLE

Relative to calibrated CAMS, GBM-transport improved the AUC by 0.076 (95% block-bootstrap confidence interval 0.040–0.118) at lead day 1 and by 0.075 (0.039–0.116) at lead day 2. Relative to GBM-local, the AUC gain from transport features was 0.010 (−0.001 to 0.019; p = 0.06) at lead day 1 and 0.008 (−0.000 to 0.016; p = 0.05) at lead day 2. Flux features accounted for 22.9% of the total split gain of the transport model.

H2: 3.2. Risk-Controlled Warnings
Realised test miss rates stayed at or below their targets for GBM-transport: 0.041, 0.062 and 0.169 at lead day 1 for α = 0.05, 0.10 and 0.20, and 0.040, 0.085 and 0.156 at lead day 2 (Figure 1). The season-conditional variant gave 0.027, 0.092 and 0.176 at lead day 1, and 0.044, 0.104 and 0.175 at lead day 2. The single exceedance (0.104 against 0.10) is consistent with a guarantee that holds in expectation rather than for every realisation. Conventional rules gave no guarantee: p ≥ 0.5 missed 92.6% of dust days, and the CSI-optimal threshold missed 52.3%.

FIGURE: fig_guarantee.png | Figure 1. Left: realised miss rate in the 2026 test period against the guaranteed level α (dashed line: realised = target). Right: false-alarm days per airport-year needed to meet each guarantee. Lead day 1.

The cost of a guarantee depends on forecast quality. For α = 0.10 at lead day 1, GBM-transport issued warnings on 52.8% of days, about 172 false-alarm days per airport-year, whereas calibrated CAMS needed 257 and climatology 268 for the same guarantee. Compared with GBM-local, the transport features lowered the false-alarm rate at α = 0.10 by 2.6 percentage points of all days (95% confidence interval 1.5–3.8; p < 0.001) at lead day 1 and by 1.4 points (0.3–2.4; p = 0.004) at lead day 2.

H2: 3.3. Decision Value
Potential relative economic value peaked at cost/loss ratios near 0.06, at 0.52 for GBM-transport, 0.51 for GBM-local, 0.38 for calibrated CAMS and 0.29 for climatology (lead day 1; Figure 2). GBM-transport had the highest value at every cost/loss ratio between 0.02 and 0.5. Value fell below 0.15 for ratios above 0.3 for all models, so the system is most useful to users with inexpensive protective actions, such as rescheduling outdoor activity, and least useful where a false alarm is costly.

FIGURE: fig_rev.png | Figure 2. Potential relative economic value of dust-day probabilities as a function of the user's cost/loss ratio in the 2026 test period.

H2: 3.4. Transfer to Unseen Airports
In leave-one-airport-out tests, with models trained and calibrated on the remaining airports, the mean AUC fell to 0.756 for GBM-transport and 0.742 for GBM-local at lead day 1. The pooled miss rate at α = 0.10 was 0.098 at lead day 1 and 0.115 at lead day 2. Per airport it ranged from 0 to 0.45 (Figure 3), with the largest misses at airports in the western Hijaz (Yanbu, Madinah and Taif) and at Doha.

FIGURE: fig_loso.png | Figure 3. Miss rate at each held-out airport (leave-one-airport-out, GBM-transport, lead day 1, α = 0.10). Three airports with fewer than three test dust days are omitted.

H2: 3.5. Abu Dhabi PM10 Exceedances
For the 19 Abu Dhabi reference stations, the PM10 record with complete days covers only August 2023 to April 2024, and the exceedance frequency fell from 19.2% in training to 4.5% in calibration. GBM-transport reached an AUC of 0.758, compared with 0.680 for GBM-local and 0.546 for calibrated CAMS (lead day 1). The miss-rate targets were met (0.000, 0.004 and 0.113 for α = 0.05, 0.10 and 0.20), but with warnings on 66–93% of days. This short record supports the direction of the airport results but not their magnitude.

H1: 4. Discussion
The main contribution is a change in what an early-warning system promises. A conventional threshold tuned for skill scores gives no statement about how many dust days it will miss, and in our test data such thresholds missed between half and nine-tenths of them. Conformal Risk Control turns the miss rate into a design parameter that the operator sets in advance, and the test results show that the promise held on new data at the levels tested.

The systems view makes the trade-off explicit. A 10% miss guarantee costs roughly 170 false-alarm days per airport-year with the best model here. That is acceptable for an actor whose protection is cheap and whose losses from a missed event are high, such as a school moving sport indoors or a clinic contacting patients with asthma, and unacceptable for an airport or a construction site. Relative economic value confirms this ordering, and false-alarm intolerance can erode trust even when expected value is positive [16]. A city warning system should therefore offer several guarantee levels to different user groups rather than one public threshold, which is a governance choice rather than a modelling one.

Better forecasts lower the price of a guarantee. Correcting CAMS with machine learning removed about one-third of the false alarms needed for the same miss rate, and wind-aligned transport features removed a further, smaller but statistically clear share. The AUC gain from transport features alone was small and only marginally significant, so the physics adds most where it matters for operations: in the low-threshold region where guaranteed warnings operate.

The guarantee is marginal. It holds on average over the population on which it was calibrated, not for every airport. When an airport is held out, the pooled miss rate stays near its target, but individual airports in the western Hijaz are missed far more often. Deployment to a new city should therefore include local calibration data or group-conditional calibration by climate zone, together with monitoring of the shift between calibration and operating conditions, as has been proposed for scientific neural surrogates under physical distribution shift [18].

The limitations follow from open data. Saudi cities lack open reference PM10 records, so airport visibility serves as the in-Kingdom dust indicator; it measures visibility impact rather than exposure. The test period is a single year and excludes October 2026. CAMS forecasts at 0.4° cannot resolve urban-scale gradients. Health outcomes are not modelled, which avoids the coarse city-level health data used in our earlier work but leaves the value analysis in relative rather than monetary terms. This work differs from our earlier framework [4] in its target (dust days rather than daily concentrations), its physics (regional transport rather than a local plume), its data and period, and its risk-control and decision layers; no text, data or results are reused.

H1: 5. Conclusions
A forecast becomes a warning system only when its reliability can be stated in advance. Using open CAMS forecasts, airport observations and Conformal Risk Control, we built dust warnings for 23 Saudi and Gulf airports whose miss rate stayed within the chosen limit in an independent year. We quantified the price of that guarantee in false alarms and showed which users gain value from it. Future work should add local calibration for new cities, ensemble forecasts as inputs and monetised user-specific costs.

BACKMATTER
Author Contributions: Conceptualization, K.M.A.; methodology, K.M.A.; software, K.M.A.; validation, K.M.A.; formal analysis, K.M.A.; investigation, K.M.A.; data curation, K.M.A.; writing—original draft preparation, K.M.A.; writing—review and editing, K.M.A.; visualization, K.M.A. The author has read and agreed to the published version of the manuscript.
Funding: This research received no external funding.
Data Availability Statement: All data used are openly available: CAMS global atmospheric composition forecasts from the Copernicus Atmosphere Data Store, METAR reports from the Iowa Environmental Mesonet and PM10 observations from OpenAQ. Code and processed results are available at https://github.com/alhawiti79/dust-ews-systems.
Acknowledgments: During the preparation of this manuscript, the author used Claude (Anthropic, Claude Opus 5.5) to assist with writing analysis code, drafting text and checking references. The author reviewed and edited the output and takes full responsibility for the content of this publication. The author thanks the Copernicus Atmosphere Monitoring Service, the Iowa Environmental Mesonet and OpenAQ for open data.
Conflicts of Interest: The author declares no conflicts of interest.

REFERENCES
UNEP; WMO; UNCCD. Global Assessment of Sand and Dust Storms; United Nations Environment Programme: Nairobi, Kenya, 2016; ISBN 978-92-807-3551-2.
Middleton, N.J. Desert dust hazards: A global review. Aeolian Res. 2017, 24, 53–63. https://doi.org/10.1016/j.aeolia.2016.12.001.
Inness, A.; Ades, M.; Agustí-Panareda, A.; et al. The CAMS reanalysis of atmospheric composition. Atmos. Chem. Phys. 2019, 19, 3515–3556. https://doi.org/10.5194/acp-19-3515-2019.
Alhawiti, K.M. A Physics-Informed Multimodal Deep Learning Framework for City-Scale Air-Quality and Health-Risk Prediction. Systems 2026, 14, 320. https://doi.org/10.3390/systems14030320.
Sarafian, R.; Nissenbaum, D.; Raveh-Rubin, S.; Agrawal, V.; Rudich, Y. Deep multi-task learning for early warnings of dust events implemented for the Middle East. npj Clim. Atmos. Sci. 2023, 6, 23.
Sarafian, R.; Nathan, S.; Nissenbaum, D.; Khan, S.; Rudich, Y. Correction of CAMS PM10 Reanalysis Improves AI-Based Dust Event Forecast. Remote Sens. 2025, 17, 222. https://doi.org/10.3390/rs17020222.
Alkhodaidi, A.; Hakeem, A.; Attiah, A.; Mhawish, A.; Almakky, A. Air pollutant PM10 estimation in Saudi Arabia using machine learning. AIMS Environ. Sci. 2026, 13, 126–158. https://doi.org/10.3934/environsci.2026006.
Hettige, K.H.; Ji, J.; Xiang, S.; Long, C.; Cong, G.; Wang, J. AirPhyNet: Harnessing Physics-Guided Neural Networks for Air Quality Prediction. In Proceedings of the International Conference on Learning Representations (ICLR 2024), Vienna, Austria, 2024; pp. 45307–45323.
Vovk, V.; Gammerman, A.; Shafer, G. Algorithmic Learning in a Random World, 2nd ed.; Springer: Cham, Switzerland, 2022. https://doi.org/10.1007/978-3-031-06649-8.
Angelopoulos, A.N.; Bates, S. Conformal Prediction: A Gentle Introduction. Found. Trends Mach. Learn. 2023, 16, 494–591. https://doi.org/10.1561/2200000101.
Islam, M.R.; Jany, R.; Zaman, R.B.; Islam, M.F.; Rahman, H.A. CAFE-AQI: Coverage-Aware Day-Ahead AQI Forecasting with Early Warning and Conformal Uncertainty in Bangladesh. arXiv 2026, arXiv:2611.23815.
Kheder, A.; Boy, M.; Liu, Z.-S. Global probabilistic forecasting of air pollution at the kilometre scale. arXiv 2026, arXiv:2610.25941.
Angelopoulos, A.N.; Bates, S.; Fisch, A.; Lei, L.; Schuster, T. Conformal Risk Control. In Proceedings of the International Conference on Learning Representations (ICLR 2024), Vienna, Austria, 2024; pp. 55198–55218.
Murphy, A.H. The value of climatological, categorical and probabilistic forecasts in the cost-loss ratio situation. Mon. Weather Rev. 1977, 105, 803–816.
Richardson, D.S. Skill and Relative Economic Value of the ECMWF Ensemble Prediction System; ECMWF Technical Memorandum 262; ECMWF: Reading, UK, 1998. https://doi.org/10.21957/2xjs554nr.
Roulston, M.S.; Smith, L.A. The boy who cried wolf revisited: The impact of false alarm intolerance on cost–loss scenarios. Weather Forecast. 2004, 19, 391–397. https://doi.org/10.1175/1520-0434(2004)019<0391:TBWCWR>2.0.CO;2.
Ke, G.; Meng, Q.; Finley, T.; Wang, T.; Chen, W.; Ma, W.; Ye, Q.; Liu, T.-Y. LightGBM: A Highly Efficient Gradient Boosting Decision Tree. In Advances in Neural Information Processing Systems 30 (NIPS 2017); Curran Associates: Red Hook, NY, USA, 2017; pp. 3146–3154.
Aljohani, A.M.D.; Alhawiti, K.M. Source-Conformal Physics-Representation Monitoring for Scientific Neural Surrogates under Physical Distribution Shift (Reproducibility Package, Version 1.1.0); Zenodo, 2026. https://doi.org/10.5281/zenodo.21840919.
