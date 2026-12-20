"""Contrôle qualité du parcellaire avec PostGIS / Parcel quality control with PostGIS.

1. Charge le shapefile dans PostGIS (table `parcelles`).
2. Exécute les contrôles SQL de `controle_postgis.sql`.
3. Affiche les anomalies et écrit `rapport_controle_postgis.csv`.

Connexion via variables d'environnement (jamais de mot de passe dans le code) :
    PG_PASSWORD (obligatoire), PG_USER, PG_HOST, PG_PORT, PG_DB (facultatifs).
"""
import os
import sys

# Utilise la base PROJ de l'environnement Python courant (évite les conflits
# avec une autre installation, par exemple celle de PostgreSQL/PostGIS).
for sous_dossier in (("Library", "share", "proj"), ("share", "proj")):
    dossier_proj = os.path.join(sys.prefix, *sous_dossier)
    if os.path.isdir(dossier_proj):
        os.environ["PROJ_LIB"] = dossier_proj
        os.environ["PROJ_DATA"] = dossier_proj
        break

import csv
from pathlib import Path

import geopandas as gpd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

DOSSIER = Path(__file__).resolve().parent
CHEMIN_SHP = DOSSIER / "parcelles_fictives" / "parcelles_fictives.shp"
CHEMIN_SQL = DOSSIER / "controle_postgis.sql"
CHEMIN_RAPPORT = DOSSIER / "rapport_controle_postgis.csv"
EPSG = 26191  # Merchich / Nord Maroc (données d'exemple)


def creer_moteur():
    """Crée la connexion à PostgreSQL à partir des variables d'environnement."""
    if "PG_PASSWORD" not in os.environ:
        sys.exit("Variable d'environnement PG_PASSWORD manquante.")
    url = URL.create(
        "postgresql+psycopg2",
        username=os.environ.get("PG_USER", "postgres"),
        password=os.environ["PG_PASSWORD"],
        host=os.environ.get("PG_HOST", "localhost"),
        port=int(os.environ.get("PG_PORT", "5432")),
        database=os.environ.get("PG_DB", "parcellaire"),
    )
    return create_engine(url)


def charger_parcelles(engine):
    """Charge le shapefile dans la table `parcelles` (remplacée à chaque exécution)."""
    gdf = gpd.read_file(CHEMIN_SHP)
    # Données fictives en EPSG:26191. Avec des données réelles, vérifier le
    # système d'origine avant de forcer un code EPSG.
    gdf = gdf.set_crs(epsg=EPSG, allow_override=True)
    gdf.to_postgis("parcelles", engine, if_exists="replace", index=False)
    return len(gdf)


def controler(engine):
    """Exécute le fichier SQL et renvoie la liste des anomalies."""
    requete = CHEMIN_SQL.read_text(encoding="utf-8")
    with engine.connect() as conn:
        return [tuple(ligne) for ligne in conn.execute(text(requete)).fetchall()]


def ecrire_rapport(anomalies):
    with open(CHEMIN_RAPPORT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Type", "Parcelle(s)", "Détail"])
        w.writerows(anomalies)


if __name__ == "__main__":
    engine = creer_moteur()
    n = charger_parcelles(engine)
    anomalies = controler(engine)

    print(f"{n} parcelles contrôlées, {len(anomalies)} anomalie(s)\n")
    for type_, cible, detail in anomalies:
        print(f"- {type_:<22} {cible:<10} {detail}")

    ecrire_rapport(anomalies)
    print(f"\nRapport enregistré : {CHEMIN_RAPPORT.name}")
