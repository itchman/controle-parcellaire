import os
import sys

# Utilise la base PROJ de l'environnement Python courant (évite les conflits
# avec une autre installation, par exemple celle de PostgreSQL/PostGIS).
for sous_dossier in (("Library", "share", "proj"), ("share", "proj")):
    dossier_proj = os.path.join(sys.prefix, *sous_dossier)
    if os.path.isdir(dossier_proj):
        os.environ["PROJ_LIB"] = dossier_proj
        break

from itertools import combinations
import geopandas as gpd
from shapely.geometry import Polygon

CHEMIN = "parcelles_fictives/parcelles_fictives.shp"
TOLERANCE_SURFACE = 0.5      # m²
SEUIL_CHEVAUCHEMENT = 0.01   # m²
SEUIL_RECTANGULARITE = 0.95


def controle_surfaces(gdf):
    ecart = gdf.area.round(1) - gdf["surf_decl"]
    suspectes = gdf[ecart.abs() > TOLERANCE_SURFACE]
    return [("Surface incohérente", r["id_parc"], f"écart {ecart[i]:.1f} m²")
            for i, r in suspectes.iterrows()]


def controle_chevauchements(gdf):
    anomalies = []
    for (_, a), (_, b) in combinations(gdf.iterrows(), 2):
        aire = a.geometry.intersection(b.geometry).area
        if aire > SEUIL_CHEVAUCHEMENT:
            anomalies.append(("Chevauchement", f"{a['id_parc']}/{b['id_parc']}", f"{aire:.1f} m²"))
    return anomalies


def controle_vides(gdf):
    anomalies = []
    union = gdf.union_all()
    polys = [union] if union.geom_type == "Polygon" else list(union.geoms)
    for p in polys:
        for ring in p.interiors:
            anomalies.append(("Vide intérieur", "-", f"{Polygon(ring).area:.1f} m²"))
    ferme = union.buffer(3, join_style=2).buffer(-3, join_style=2)
    vides = ferme.difference(union)
    for g in (vides.geoms if hasattr(vides, "geoms") else [vides]):
        if g.area > 1:
            x, y = g.centroid.coords[0]
            anomalies.append(("Fente entre parcelles", "-", f"{g.area:.1f} m² vers ({x:.0f}, {y:.0f})"))
    return anomalies


def controle_formes(gdf):
    rect = gdf.geometry.apply(lambda g: g.minimum_rotated_rectangle.area)
    ratio = gdf.area / rect
    return [("Forme irrégulière", r["id_parc"], f"rectangularité {ratio[i]:.3f}")
            for i, r in gdf[ratio < SEUIL_RECTANGULARITE].iterrows()]


if __name__ == "__main__":
    gdf = gpd.read_file(CHEMIN)
    anomalies = (controle_surfaces(gdf) + controle_chevauchements(gdf)
                 + controle_vides(gdf) + controle_formes(gdf))

    print(f"{len(gdf)} parcelles contrôlées, {len(anomalies)} anomalie(s)\n")
    for type_, cible, detail in anomalies:
        print(f"- {type_:<22} {cible:<10} {detail}")

    import csv
    with open("rapport_controle.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Type", "Parcelle(s)", "Détail"])
        w.writerows(anomalies)
    print("\nRapport enregistré : rapport_controle.csv")