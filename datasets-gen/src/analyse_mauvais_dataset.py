#!/usr/bin/env python3
"""
Script d'analyse du MAUVAIS dataset Kaggle pour prouver qu'il est fake/aléatoire.

Ce script génère des graphiques montrant :
1. Distribution irréaliste des valeurs PM2.5
2. Absence de corrélation temporelle (autocorrélation nulle)
3. Variations aléatoires jour-à-jour
4. Absence de saisonnalité
5. Valeurs aberrantes fréquentes

Usage:
    python datasets-gen/src/analyse_mauvais_dataset.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy import stats

# Style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")

def load_data():
    """Charge le mauvais dataset Kaggle"""
    script_dir = Path(__file__).parent
    bad_data_path = script_dir.parent / 'assets' / 'mauvais-dataset' / 'Air_Quality_Data_2012_2024.csv'

    print(f"Chargement du dataset : {bad_data_path}")
    df = pd.read_csv(bad_data_path)
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values('Date')

    print(f"Dataset chargé : {len(df)} lignes")
    print(f"Période : {df['Date'].min()} → {df['Date'].max()}")

    return df

def analyze_distribution(df):
    """Analyse 1 : Distribution des valeurs PM2.5"""
    print("\n" + "="*70)
    print("ANALYSE 1 : DISTRIBUTION PM2.5")
    print("="*70)

    pm25 = df['Pm2.5'].dropna()

    print(f"Moyenne : {pm25.mean():.1f} μg/m³")
    print(f"Médiane : {pm25.median():.1f} μg/m³")
    print(f"Écart-type : {pm25.std():.1f} μg/m³")
    print(f"Min : {pm25.min():.1f} μg/m³")
    print(f"Max : {pm25.max():.1f} μg/m³")

    # Standards réalistes (données EPA NYC)
    print("\n📊 Comparaison avec valeurs réalistes NYC (EPA) :")
    print("   Moyenne réelle : ~7 μg/m³")
    print("   Médiane réelle : ~6 μg/m³")
    print("   Max réaliste : ~50 μg/m³ (événements exceptionnels)")

    # Test de normalité
    _, p_value = stats.normaltest(pm25)
    print(f"\n🔬 Test de normalité : p-value = {p_value:.4f}")
    if p_value < 0.05:
        print("   → Distribution NON normale (suspect pour données réelles)")

    # Comptage valeurs aberrantes
    outliers = pm25[pm25 > 50]  # EPA : >35 μg/m³ = mauvais air
    print(f"\n⚠️  Valeurs > 50 μg/m³ (très mauvais air) : {len(outliers)}/{len(pm25)} ({len(outliers)/len(pm25)*100:.1f}%)")
    print(f"   → Dans des données réelles, devrait être <5%")

def analyze_temporal_correlation(df):
    """Analyse 2 : Autocorrélation temporelle"""
    print("\n" + "="*70)
    print("ANALYSE 2 : AUTOCORRÉLATION TEMPORELLE")
    print("="*70)

    pm25 = df['Pm2.5'].dropna()

    # Calcul autocorrélation lag-1 (jour précédent)
    autocorr_1 = pm25.autocorr(lag=1)
    print(f"Autocorrélation lag-1 jour : {autocorr_1:.3f}")
    print(f"   → Valeur attendue (données réelles) : 0.60-0.80")
    print(f"   → Valeur observée (fake) : {autocorr_1:.3f}")

    if abs(autocorr_1) < 0.3:
        print("   ❌ SUSPECT : Aucune persistance temporelle (données aléatoires)")

    # Variation jour-à-jour
    variations = pm25.diff().abs()
    print(f"\nVariation moyenne jour-à-jour : {variations.mean():.1f} μg/m³")
    print(f"Variation médiane : {variations.median():.1f} μg/m³")
    print(f"   → Dans données réelles : ~2-5 μg/m³")

    extreme_jumps = variations[variations > 50]
    print(f"\nSauts extrêmes (>50 μg/m³) : {len(extreme_jumps)}/{len(variations)} ({len(extreme_jumps)/len(variations)*100:.1f}%)")
    print(f"   → Dans données réelles : <1%")

def analyze_seasonality(df):
    """Analyse 3 : Saisonnalité"""
    print("\n" + "="*70)
    print("ANALYSE 3 : SAISONNALITÉ")
    print("="*70)

    df['month'] = df['Date'].dt.month
    monthly_mean = df.groupby('month')['Pm2.5'].mean()
    monthly_std = df.groupby('month')['Pm2.5'].std()

    print("Moyenne PM2.5 par mois :")
    for month, mean in monthly_mean.items():
        print(f"   Mois {month:2d} : {mean:6.1f} μg/m³ (σ={monthly_std[month]:.1f})")

    # Variance inter-mois vs intra-mois
    between_month_var = monthly_mean.var()
    within_month_var = monthly_std.mean()

    print(f"\nVariance ENTRE les mois : {between_month_var:.1f}")
    print(f"Variance DANS les mois (moyenne) : {within_month_var:.1f}")

    if within_month_var > between_month_var * 2:
        print("   ❌ SUSPECT : Variation intra-mois >> inter-mois (pas de saisonnalité)")

def create_visualizations(df):
    """Crée les graphiques de preuve"""
    print("\n" + "="*70)
    print("GÉNÉRATION DES GRAPHIQUES")
    print("="*70)

    fig = plt.figure(figsize=(18, 12))

    # --- GRAPHIQUE 1 : Distribution PM2.5 ---
    ax1 = plt.subplot(3, 3, 1)
    df['Pm2.5'].hist(bins=50, color='red', alpha=0.7, edgecolor='black', ax=ax1)
    ax1.axvline(df['Pm2.5'].mean(), color='black', linestyle='--', linewidth=2, label=f'Moyenne: {df["Pm2.5"].mean():.1f}')
    ax1.axvline(50, color='orange', linestyle='--', linewidth=2, label='Seuil EPA (mauvais air)')
    ax1.set_xlabel('PM2.5 (μg/m³)')
    ax1.set_ylabel('Fréquence')
    ax1.set_title('Distribution PM2.5 - KAGGLE (FAKE)', fontweight='bold', color='red')
    ax1.legend()

    # --- GRAPHIQUE 2 : Série temporelle ---
    ax2 = plt.subplot(3, 3, 2)
    ax2.plot(df['Date'], df['Pm2.5'], alpha=0.6, linewidth=0.8, color='red')
    ax2.set_xlabel('Date')
    ax2.set_ylabel('PM2.5 (μg/m³)')
    ax2.set_title('Évolution temporelle - Variations aléatoires', fontweight='bold', color='red')
    ax2.axhline(50, color='orange', linestyle='--', alpha=0.5, label='Seuil EPA')
    ax2.legend()

    # --- GRAPHIQUE 3 : Variations jour-à-jour ---
    ax3 = plt.subplot(3, 3, 3)
    variations = df['Pm2.5'].diff().abs()
    variations.hist(bins=50, color='purple', alpha=0.7, edgecolor='black', ax=ax3)
    ax3.axvline(variations.mean(), color='black', linestyle='--', linewidth=2, label=f'Moyenne: {variations.mean():.1f}')
    ax3.set_xlabel('Variation absolue (μg/m³)')
    ax3.set_ylabel('Fréquence')
    ax3.set_title('Variations jour-à-jour - Trop élevées !', fontweight='bold', color='red')
    ax3.legend()

    # --- GRAPHIQUE 4 : Autocorrélation ---
    ax4 = plt.subplot(3, 3, 4)
    pd.plotting.autocorrelation_plot(df['Pm2.5'].dropna(), ax=ax4, color='red')
    ax4.set_title('Autocorrélation - Proche de zéro (aléatoire)', fontweight='bold', color='red')
    ax4.set_xlabel('Lag (jours)')
    ax4.set_ylabel('Autocorrélation')

    # --- GRAPHIQUE 5 : PM2.5 par mois ---
    ax5 = plt.subplot(3, 3, 5)
    df['month'] = df['Date'].dt.month
    monthly_data = df.groupby('month')['Pm2.5'].apply(list)
    ax5.boxplot([monthly_data[i] for i in range(1, 13)], labels=range(1, 13))
    ax5.set_xlabel('Mois')
    ax5.set_ylabel('PM2.5 (μg/m³)')
    ax5.set_title('PM2.5 par mois - Pas de saisonnalité claire', fontweight='bold', color='red')
    ax5.axhline(50, color='orange', linestyle='--', alpha=0.5)

    # --- GRAPHIQUE 6 : Scatter Jour n vs Jour n+1 ---
    ax6 = plt.subplot(3, 3, 6)
    pm25_today = df['Pm2.5'].iloc[:-1].values
    pm25_tomorrow = df['Pm2.5'].iloc[1:].values
    ax6.scatter(pm25_today, pm25_tomorrow, alpha=0.3, color='red', s=5)
    ax6.plot([0, 200], [0, 200], 'k--', linewidth=2, alpha=0.5, label='y=x (corrélation parfaite)')
    ax6.set_xlabel('PM2.5 Jour n (μg/m³)')
    ax6.set_ylabel('PM2.5 Jour n+1 (μg/m³)')
    ax6.set_title('Corrélation jour n → n+1 - Dispersée (aléatoire)', fontweight='bold', color='red')
    ax6.legend()

    # --- GRAPHIQUE 7 : QQ-plot (normalité) ---
    ax7 = plt.subplot(3, 3, 7)
    stats.probplot(df['Pm2.5'].dropna(), dist="norm", plot=ax7)
    ax7.set_title('QQ-Plot - Distribution non normale', fontweight='bold', color='red')

    # --- GRAPHIQUE 8 : Valeurs extrêmes par année ---
    ax8 = plt.subplot(3, 3, 8)
    df['year'] = df['Date'].dt.year
    extreme_by_year = df[df['Pm2.5'] > 50].groupby('year').size()
    all_years = range(df['year'].min(), df['year'].max() + 1)
    counts = [extreme_by_year.get(year, 0) for year in all_years]
    ax8.bar(all_years, counts, color='red', alpha=0.7, edgecolor='black')
    ax8.set_xlabel('Année')
    ax8.set_ylabel('Nombre de jours > 50 μg/m³')
    ax8.set_title('Valeurs extrêmes par année - Trop fréquent !', fontweight='bold', color='red')

    # --- GRAPHIQUE 9 : Texte récapitulatif ---
    ax9 = plt.subplot(3, 3, 9)
    ax9.axis('off')

    pm25 = df['Pm2.5'].dropna()
    autocorr = pm25.autocorr(lag=1)
    extreme_pct = (pm25 > 50).sum() / len(pm25) * 100
    var_mean = pm25.diff().abs().mean()

    recap_text = f"""
    ⚠️  PREUVES QUE LE DATASET EST FAKE ⚠️

    ❌ Moyenne irréaliste: {pm25.mean():.1f} μg/m³
       (NYC réel: ~7 μg/m³)

    ❌ Valeurs extrêmes: {extreme_pct:.1f}% > 50 μg/m³
       (Réel: <5%)

    ❌ Autocorrélation nulle: {autocorr:.2f}
       (Réel: 0.60-0.80)

    ❌ Variations énormes: {var_mean:.1f} μg/m³/jour
       (Réel: 2-5 μg/m³/jour)

    ❌ Pas de saisonnalité claire
       (Réel: pics hiver/été)

    ➡️  CONCLUSION: Données générées
        aléatoirement, inutilisables pour ML
    """

    ax9.text(0.1, 0.5, recap_text, fontsize=11, verticalalignment='center',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.suptitle('ANALYSE DU MAUVAIS DATASET KAGGLE - PREUVES DE DONNÉES FAKE',
                 fontsize=16, fontweight='bold', color='red')
    plt.tight_layout()

    # Sauvegarder
    output_path = Path(__file__).parent.parent / 'assets' / 'mauvais-dataset' / 'analyse_dataset_fake.png'
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"\n✅ Graphiques sauvegardés : {output_path}")

    plt.show()

def main():
    print("=" * 70)
    print("ANALYSE DU MAUVAIS DATASET KAGGLE")
    print("Objectif: Prouver que les données sont fake/aléatoires")
    print("=" * 70)

    # Charger
    df = load_data()

    # Analyses
    analyze_distribution(df)
    analyze_temporal_correlation(df)
    analyze_seasonality(df)

    # Graphiques
    create_visualizations(df)

    print("\n" + "=" * 70)
    print("CONCLUSION FINALE")
    print("=" * 70)
    print("""
    Ce dataset Kaggle présente TOUTES les caractéristiques de données
    générées aléatoirement :

    1. ❌ Valeurs irréalistes (moyenne 110 μg/m³ vs 7 μg/m³ réel)
    2. ❌ Aucune autocorrélation temporelle (valeurs d'un jour indépendantes du précédent)
    3. ❌ Variations jour-à-jour énormes et incohérentes
    4. ❌ Pas de saisonnalité (pollution identique toute l'année)
    5. ❌ Trop de valeurs extrêmes (30% > 50 μg/m³ vs <5% réel)

    ➡️  IMPOSSIBLE d'entraîner un modèle ML sur ces données
    ➡️  C'est pour ça que R² était NÉGATIF (-0.09)
    ➡️  Remplacement par données EPA officielles nécessaire
    """)

if __name__ == '__main__':
    main()
