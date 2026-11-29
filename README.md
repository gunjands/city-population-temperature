# India Cities Urban Classification & Temperature Analysis

> **Project Status** In Progress - Data collection, geocoding and baseline climate data


## Overview
An end-to-end data engineering and exploratory climate analysis pipeline to examine temperature pattern of 400 India cities and small town spanning four population tiers (Megacities, Large Cities, Medium Citites and Small Towns)

**Core Question:** *Are larger Indian cities measurably warmer and what factors controlling these figures?*


## Key Features
- **Standardized City Dataset:** Classified 400 urban centers across States/Ut using official **Census of India (2011)** classes (Class I-IV) and **MoHUA URDPFI** urban settlement categories.
- **Geocoding** - Resolved city-state pairs to coordinates via Open-Meteo API.
- **Automated Weather Ingestion:** Fethes daily meand temperature above 2m ground from Open-Meteo weather API from 01-01-2018 (DD-MM-YYYY) to 31-12-2024 (DD-MM-YYYY) and grouped by monthly mean temperature.


## Repository Structure
```
city_population_temperature/
├── data/
│   ├── clean/
│   └── raw/
│       ├── average_monthly_temperature.csv    # City data grouped by monthly avergae temperature fetched from Open-Meteo API
│       ├── city_coordinates.csv               # Fetch coordinates data from Open-meteo API
│       ├── city_population_category.csv       # Master city-population data covering 400 Indian Cities
│       └── geocode_failed.csv                 # Cities whose coordinate data uavailabe in API request
├── notebook/                                  # **In progress**
├── outputs/
├── src/
│   ├── extract_coordinates.py                 # Script to extract coordinates from Open-Meteo API
│   └── extract_temperature.py                 # Extract daily temperature data and group by using monthly average
├── README.md
└── requirements.txt
```


## Dataset Schema (average_monthly_temperature.csv)

| Column | Type | Description |
| Admin1 | 'str' | City-name fetched from Open-Meteo API (https://open-meteo.com/) |
| City | 'st' | City name fetched from MoHUA through Google Gemini |
| State_UT | 'str' | State name detched from MoHUA through Gemini | 
| Lon | 'str' | Longiitude from Open-Meteo API |
| Lat | 'str' | Latitude from Open-Meteo API |
| year_month | 'datetime64' | Temperature date in format YYYY-MM |
| monthy_avg_temp_c | 'float' | Calculated average monthly temperatue in celsius 2m above ground | 


## Setup and Usage

### 1. Prerequisites
- Python3
- Recommended pakages: As on 'requirements.txt'

### 2. Installation
```bash
git clone https://github.com/gunjands/city-population-temperature.git
cd city-population-temperatue
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the Data Pipeling
```bash
python3 src/extract_coordinates.py
python3 src/extract_temperatue.py
```


# Roadmap
```text
[x] Curate 400-city data with official Census and MoHUA classification
[x] Extract Open-meteo coords and temperature data in the data pipeline.
[] Extract supporitng variables and data regarding Urban Heat Island.
[] State Hypothesis and perfom EDA - run essential tier wise analysis.
[] Visualise correlations and find Ordinary Least Square Estimates.
```

# Attribution & License
Historical weather data was retrieved via the [Open-Meteo Historical Weather API](https://open-meteo.com/) and city coordinates retrieved via the [Open-Meteo gecoding API](https://open-meteo.com/) and is shared in accordance with the **CC BY 4.0** data license with attribution to Open-Meteo and its underlying meteorological data providers.
