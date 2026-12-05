# dust-ews-systems

Code for a follow-up study to Alhawiti (2026), *Systems* 14(3):320 (doi:10.3390/systems14030320):
a risk-controlled, transport-aware early-warning system for dust-driven particulate episodes in Gulf cities.

Status: work in progress. No results are reported yet.

## Data (all open)
- Ground PM10/PM2.5: OpenAQ v3 (free API key, read from `~/.openaq_key`, never committed)
- CAMS global atmospheric composition forecasts and ERA5 reanalysis via Open-Meteo
- AERONET V3 AOD; airport METAR visibility (Iowa Environmental Mesonet)

## Reproduce
```
python scripts/openaq_sensors.py      # station/sensor list (data/openaq_sensors.json)
python scripts/openaq_download.py     # hourly station data -> data/raw/openaq/
python scripts/openmeteo_download.py  # CAMS + ERA5 at stations and dust-source points -> data/raw/openmeteo/
```
