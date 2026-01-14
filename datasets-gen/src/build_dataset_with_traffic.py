#!/usr/bin/env python3
"""
Script de construction du dataset VERSION 3 avec trafic routier.

Ce script fusionne:
- Données EPA PM2.5 (2016-2022) - qualité de l'air officielle
- Données météo NYC (2016-2022) - Open-Meteo
- Jours fériés fédéraux US (2016-2022)
- Données de trafic MTA (ponts et tunnels NYC)

Étapes:
1. Charger et combiner tous les fichiers EPA (PM2.5)
2. Charger les données météo et agréger par jour
3. Charger et agréger les données de trafic MTA par jour
4. Fusionner sur la date
5. Ajouter les features temporelles et jours fériés
6. Sauvegarder le dataset final

Usage:
    python datasets-gen/src/build_dataset_with_traffic.py
"""

import csv
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import sys

# Import des jours fériés
from us_holidays import is_us_holiday


def parse_date_mdy(date_str: str) -> str:
    """Parse date MM/DD/YYYY -> YYYY-MM-DD"""
    date_str = date_str.strip().strip('"')
    try:
        dt = datetime.strptime(date_str, '%m/%d/%Y')
        return dt.strftime('%Y-%m-%d')
    except ValueError:
        return None


def parse_date_iso(date_str: str) -> str:
    """Parse date YYYY-MM-DDTHH:MM -> YYYY-MM-DD"""
    date_str = date_str.strip()
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime('%Y-%m-%d')
    except ValueError:
        return None


def get_season(month: int) -> int:
    """Retourne la saison: 1=hiver, 2=printemps, 3=été, 4=automne"""
    if month in (12, 1, 2):
        return 1
    elif month in (3, 4, 5):
        return 2
    elif month in (6, 7, 8):
        return 3
    else:
        return 4


def load_epa_data(epa_folder: Path) -> dict:
    """
    Charge tous les fichiers EPA et retourne un dict {date: pm25_value}
    Si plusieurs mesures pour une même date, on fait la moyenne.
    """
    pm25_data = defaultdict(list)

    csv_files = list(epa_folder.glob('*.csv'))
    print(f"Fichiers EPA trouvés: {len(csv_files)}")

    for csv_file in csv_files:
        print(f"  Lecture de {csv_file.name}...")
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                date_str = row.get('Date', '')
                pm25_str = row.get('Daily Mean PM2.5 Concentration', '')

                date_iso = parse_date_mdy(date_str)
                if date_iso is None:
                    continue

                try:
                    pm25_val = float(pm25_str)
                    pm25_data[date_iso].append(pm25_val)
                except (ValueError, TypeError):
                    continue

    # Moyenne si plusieurs valeurs par jour
    pm25_final = {}
    for date, values in pm25_data.items():
        pm25_final[date] = sum(values) / len(values)

    print(f"  Total: {len(pm25_final)} jours avec données PM2.5")
    return pm25_final


def load_weather_data(weather_file: Path) -> dict:
    """
    Charge les données météo horaires et agrège par jour (moyenne).
    Retourne un dict {date: {col: value}}
    """
    print(f"Lecture météo: {weather_file.name}...")

    daily_sums = defaultdict(lambda: defaultdict(float))
    daily_counts = defaultdict(lambda: defaultdict(int))

    with open(weather_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames

        # Identifier la colonne de temps
        time_col = None
        for fn in fieldnames:
            if fn.lower() == 'time':
                time_col = fn
                break

        if time_col is None:
            raise ValueError("Colonne 'time' non trouvée dans le fichier météo")

        # Colonnes numériques (tout sauf time)
        numeric_cols = [fn for fn in fieldnames if fn != time_col]

        for row in reader:
            date_iso = parse_date_iso(row.get(time_col, ''))
            if date_iso is None:
                continue

            for col in numeric_cols:
                try:
                    val = float(row.get(col, '').replace(',', '.'))
                    daily_sums[date_iso][col] += val
                    daily_counts[date_iso][col] += 1
                except (ValueError, TypeError):
                    continue

    # Calculer les moyennes
    weather_data = {}
    for date in daily_sums:
        weather_data[date] = {}
        for col in numeric_cols:
            count = daily_counts[date][col]
            if count > 0:
                weather_data[date][col] = daily_sums[date][col] / count
            else:
                weather_data[date][col] = None

    print(f"  Total: {len(weather_data)} jours avec données météo")
    return weather_data, numeric_cols


def load_traffic_data(traffic_file: Path) -> dict:
    """
    Charge les données de trafic MTA et agrège par jour (somme de tous les plazas).
    Retourne un dict {date: total_traffic}
    """
    print(f"Lecture trafic MTA: {traffic_file.name}...")

    daily_traffic = defaultdict(int)

    with open(traffic_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            date_str = row.get('Collection Date', '')
            total_str = row.get('Total', '')

            date_iso = parse_date_mdy(date_str)
            if date_iso is None:
                continue

            try:
                total_val = int(total_str)
                daily_traffic[date_iso] += total_val
            except (ValueError, TypeError):
                continue

    print(f"  Total: {len(daily_traffic)} jours avec données de trafic")
    return daily_traffic


def build_final_dataset(epa_folder: Path, weather_file: Path, traffic_file: Path, output_file: Path):
    """Construit et sauvegarde le dataset final VERSION 3 avec trafic."""

    # Charger les données
    pm25_data = load_epa_data(epa_folder)
    weather_data, weather_cols = load_weather_data(weather_file)
    traffic_data = load_traffic_data(traffic_file)

    # Trouver les dates communes (intersection des 3 sources + EPA)
    common_dates = sorted(
        set(pm25_data.keys()) &
        set(weather_data.keys()) &
        set(traffic_data.keys())
    )

    print(f"\nDates communes (PM2.5 + météo + trafic): {len(common_dates)}")
    print(f"  Période: {common_dates[0]} → {common_dates[-1]}")

    # Compter les jours fériés
    holidays_count = sum(1 for date in common_dates if is_us_holiday(date))
    print(f"  Jours fériés: {holidays_count}")

    # Colonnes de sortie (avec trafic_total)
    output_cols = ['Date'] + weather_cols + ['PM2.5', 'trafic_total', 'jour_semaine', 'mois', 'saison', 'est_weekend', 'est_jour_ferie']

    # Créer le dossier de sortie si nécessaire
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Écrire le fichier
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=output_cols)
        writer.writeheader()

        rows_written = 0
        for date in common_dates:
            dt = datetime.strptime(date, '%Y-%m-%d')

            row = {'Date': date}

            # Données météo
            for col in weather_cols:
                val = weather_data[date].get(col)
                row[col] = f"{val:.6f}" if val is not None else ''

            # PM2.5
            row['PM2.5'] = f"{pm25_data[date]:.2f}"

            # Trafic total (NOUVELLE FEATURE)
            row['trafic_total'] = traffic_data[date]

            # Features temporelles
            row['jour_semaine'] = dt.weekday()  # 0=lundi, 6=dimanche
            row['mois'] = dt.month
            row['saison'] = get_season(dt.month)
            row['est_weekend'] = 1 if dt.weekday() >= 5 else 0

            # Jour férié
            row['est_jour_ferie'] = 1 if is_us_holiday(date) else 0

            writer.writerow(row)
            rows_written += 1

    print(f"\nDataset final généré: {output_file}")
    print(f"  {rows_written} lignes × {len(output_cols)} colonnes")

    # Stats sur le trafic
    traffic_values = [traffic_data[d] for d in common_dates]
    avg_traffic = sum(traffic_values) / len(traffic_values)
    min_traffic = min(traffic_values)
    max_traffic = max(traffic_values)
    print(f"\nStatistiques trafic:")
    print(f"  Moyenne: {avg_traffic:,.0f} véhicules/jour")
    print(f"  Min: {min_traffic:,} véhicules/jour")
    print(f"  Max: {max_traffic:,} véhicules/jour")

    return rows_written


def main():
    repo_root = Path(__file__).parents[1]

    epa_folder = repo_root / 'assets' / 'EPA'
    weather_file = repo_root / 'assets' / 'base' / 'NYC_Weather_2016_2022.csv'
    traffic_file = repo_root / 'assets' / 'MTA_Bridges___Tunnels_Daily_Traffic_Rates_by_Vehicle_Class__2005-2024.csv'
    output_file = repo_root / 'assets' / 'final' / 'dataset_nyc_air_quality_v3.csv'

    if not epa_folder.exists():
        print(f"ERREUR: Dossier EPA non trouvé: {epa_folder}", file=sys.stderr)
        return 1

    if not weather_file.exists():
        print(f"ERREUR: Fichier météo non trouvé: {weather_file}", file=sys.stderr)
        return 1

    if not traffic_file.exists():
        print(f"ERREUR: Fichier trafic non trouvé: {traffic_file}", file=sys.stderr)
        return 1

    print("=" * 60)
    print("CONSTRUCTION DU DATASET V3 - NYC AIR QUALITY")
    print("(avec météo + jours fériés + trafic routier)")
    print("=" * 60)
    print()

    rows = build_final_dataset(epa_folder, weather_file, traffic_file, output_file)

    if rows < 1000:
        print(f"\n⚠ ATTENTION: Seulement {rows} lignes (minimum requis: 1000)")
    else:
        print(f"\n✓ Dataset valide ({rows} >= 1000 lignes)")

    return 0


if __name__ == '__main__':
    sys.exit(main())
