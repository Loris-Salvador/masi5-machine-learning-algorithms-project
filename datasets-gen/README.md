# Dataset Generation - NYC Air Quality

Ce dossier contient le pipeline de construction du dataset pour le projet ML.

## Sources des données

### 1. EPA Air Quality (PM2.5)
- **Source**: [EPA Download Daily Data](https://www.epa.gov/outdoor-air-quality-data/download-daily-data)
- **Localisation**: Fort Lee, NJ (zone métropolitaine NYC)
- **Période**: 2016-2022
- **Variable**: Daily Mean PM2.5 Concentration (μg/m³)
- **Fichiers**: `assets/EPA/*.csv`

### 2. NYC Weather (Open-Meteo)
- **Source**: [Kaggle - NYC Weather 2016-2022](https://www.kaggle.com/datasets/aadimator/nyc-weather-2016-to-2022)
- **Période**: 2016-2022
- **Variables**: température, précipitations, couverture nuageuse, vent
- **Fichier**: `assets/base/NYC_Weather_2016_2022.csv`

## Structure

```
datasets-gen/
├── assets/
│   ├── base/
│   │   └── NYC_Weather_2016_2022.csv    # Météo horaire
│   ├── EPA/
│   │   ├── ad_viz_plotval_data-2016.csv # PM2.5 2016
│   │   ├── 2017.csv                     # PM2.5 2017
│   │   ├── 2018.csv                     # PM2.5 2018
│   │   ├── 2019.csv                     # PM2.5 2019
│   │   ├── 2020.csv                     # PM2.5 2020
│   │   ├── 2021.csv                     # PM2.5 2021
│   │   └── 2022.csv                     # PM2.5 2022
│   └── final/
│       └── dataset_nyc_air_quality.csv  # Dataset final
├── src/
│   └── build_dataset.py                 # Script de génération
└── README.md
```

## Utilisation

```bash
python datasets-gen/src/build_dataset.py
```

## Dataset final

Le fichier `assets/final/dataset_nyc_air_quality.csv` contient:

| Colonne | Description |
|---------|-------------|
| Date | Date (YYYY-MM-DD) |
| temperature_2m (°C) | Température moyenne journalière |
| precipitation (mm) | Précipitations totales |
| rain (mm) | Pluie totale |
| cloudcover (%) | Couverture nuageuse moyenne |
| cloudcover_low/mid/high (%) | Couverture par altitude |
| windspeed_10m (km/h) | Vitesse du vent moyenne |
| winddirection_10m (°) | Direction du vent moyenne |
| PM2.5 | Concentration PM2.5 (μg/m³) - **Variable cible** |
| jour_semaine | 0=lundi, 6=dimanche |
| mois | 1-12 |
| saison | 1=hiver, 2=printemps, 3=été, 4=automne |
| est_weekend | 0 ou 1 |
