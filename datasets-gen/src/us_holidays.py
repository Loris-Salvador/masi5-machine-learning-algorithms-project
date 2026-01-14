"""
Jours fériés fédéraux américains pour 2016-2022
Source: https://www.federalpay.org/holidays
"""

from datetime import datetime

# Jours fériés fixes
FIXED_HOLIDAYS = {
    # New Year's Day (1er janvier)
    "2016-01-01", "2017-01-01", "2018-01-01", "2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01",

    # Independence Day (4 juillet)
    "2016-07-04", "2017-07-04", "2018-07-04", "2019-07-04", "2020-07-04", "2021-07-04", "2022-07-04",

    # Veterans Day (11 novembre)
    "2016-11-11", "2017-11-11", "2018-11-11", "2019-11-11", "2020-11-11", "2021-11-11", "2022-11-11",

    # Christmas Day (25 décembre)
    "2016-12-25", "2017-12-25", "2018-12-25", "2019-12-25", "2020-12-25", "2021-12-25", "2022-12-25",
}

# Jours fériés variables (calculés selon les règles US)
VARIABLE_HOLIDAYS = {
    # Martin Luther King Jr. Day (3ème lundi de janvier)
    "2016-01-18", "2017-01-16", "2018-01-15", "2019-01-21", "2020-01-20", "2021-01-18", "2022-01-17",

    # Presidents' Day (3ème lundi de février)
    "2016-02-15", "2017-02-20", "2018-02-19", "2019-02-18", "2020-02-17", "2021-02-15", "2022-02-21",

    # Memorial Day (dernier lundi de mai)
    "2016-05-30", "2017-05-29", "2018-05-28", "2019-05-27", "2020-05-25", "2021-05-31", "2022-05-30",

    # Labor Day (1er lundi de septembre)
    "2016-09-05", "2017-09-04", "2018-09-03", "2019-09-02", "2020-09-07", "2021-09-06", "2022-09-05",

    # Columbus Day (2ème lundi d'octobre)
    "2016-10-10", "2017-10-09", "2018-10-08", "2019-10-14", "2020-10-12", "2021-10-11", "2022-10-10",

    # Thanksgiving Day (4ème jeudi de novembre)
    "2016-11-24", "2017-11-23", "2018-11-22", "2019-11-28", "2020-11-26", "2021-11-25", "2022-11-24",
}

# Combinaison de tous les jours fériés
US_FEDERAL_HOLIDAYS = FIXED_HOLIDAYS | VARIABLE_HOLIDAYS


def is_us_holiday(date_str: str) -> bool:
    """
    Vérifie si une date est un jour férié fédéral américain.

    Args:
        date_str: Date au format YYYY-MM-DD

    Returns:
        True si c'est un jour férié, False sinon
    """
    return date_str in US_FEDERAL_HOLIDAYS


def get_all_holidays():
    """Retourne l'ensemble de tous les jours fériés."""
    return sorted(US_FEDERAL_HOLIDAYS)


if __name__ == "__main__":
    print("Jours fériés fédéraux US 2016-2022:")
    print(f"Total: {len(US_FEDERAL_HOLIDAYS)} jours\n")

    for year in range(2016, 2023):
        year_holidays = [d for d in sorted(US_FEDERAL_HOLIDAYS) if d.startswith(str(year))]
        print(f"{year}: {len(year_holidays)} jours fériés")
        for holiday in year_holidays:
            print(f"  - {holiday}")
