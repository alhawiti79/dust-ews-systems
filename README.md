# dust-ews-systems

Code, processed results and figures for:

**Alhawiti, K.M. Dust Warnings with Statistical Guarantees: A Risk-Controlled, Transport-Aware Early-Warning System for Dust Episodes in Saudi Arabia and the Gulf.** Manuscript submitted to *Systems* (MDPI), 2026.

The study builds on Alhawiti (2026), *Systems* 14(3):320, doi:10.3390/systems14030320.

## What is here
| Path | Content |
|---|---|
| `scripts/` | Download scripts for the open data (OpenAQ, Iowa Environmental Mesonet METAR, CAMS forecasts via the Copernicus Atmosphere Data Store, Open-Meteo) |
| `src/prep_metar.py`, `src/labels.py` | Daily dust-day labels (airports) and PM10 exceedance labels (Abu Dhabi) |
| `src/extract_cams.py` | Local CAMS features and wind-aligned upstream dust-flux (transport) features |
| `src/models.py` | Climatology, persistence, calibrated CAMS, GBM-local, GBM-transport |
| `src/conformal.py` | Conformal Risk Control (miss-rate guarantee) and Mondrian variant |
| `src/value.py` | Contingency scores and relative economic value (cost–loss) |
| `src/run_experiments.py` | Main experiment (`airport` or `pm10`) |
| `src/significance.py`, `src/loso.py` | Block-bootstrap tests and leave-one-airport-out transfer |
| `src/figures.py` | Figures 1–3 |
| `results/` | All result tables reported in the manuscript (CSV) |
| `figures/` | Figures as submitted |
| `submission/` | Manuscript source and submission files |
| `tests/` | Unit test of the conformal and value modules |

## Reproduce
Requires Python 3.11+, `pandas numpy scikit-learn lightgbm xarray netCDF4 cdsapi matplotlib python-docx`.
Credentials are read from local files and are never stored in this repository:
`~/.openaq_key` (OpenAQ API key) and `~/.adsapirc` (Copernicus ADS key; accept the CAMS licence first).

```
python scripts/openaq_download.py          # hourly PM10/PM2.5
python scripts/metar_download.py           # airport METAR
python scripts/cams_download.py            # CAMS 00 UTC forecasts, Aug 2022 - Nov 2026
python src/prep_metar.py && python src/labels.py && python src/extract_cams.py
python src/run_experiments.py airport && python src/run_experiments.py pm10
python src/significance.py && python src/loso.py && python src/figures.py
```

Raw downloads (about 1.6 GB) are not committed; the scripts recreate them from the original open sources.

## Data sources and licences
- CAMS global atmospheric composition forecasts, Copernicus Atmosphere Monitoring Service (Copernicus licence).
- METAR reports, Iowa Environmental Mesonet, Iowa State University.
- PM10 observations via OpenAQ (licence per provider; Abu Dhabi Environment Agency stations).

## Contact
Khaled M. Alhawiti, Department of Computer Science, Faculty of Computers and Information Systems, University of Tabuk, Tabuk 47313, Saudi Arabia; khalhawiti@ut.edu.sa
