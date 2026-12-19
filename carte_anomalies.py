from controle_parcelles import (CHEMIN, TOLERANCE_SURFACE,
                                SEUIL_CHEVAUCHEMENT, SEUIL_RECTANGULARITE)
from itertools import combinations
import geopandas as gpd
from shapely.geometry import Polygon

gdf = gpd.read_file(CHEMIN)
lignes = []

def ajouter(type_, cible, detail, geom):
    lignes.append({"type": type_, "parcelles": cible, "detail": detail, "geometry": geom})

# 1. Surfaces incohérentes
ecart = gdf.area.round(1) - gdf["surf_decl"]
for i, r in gdf[ecart.abs() > TOLERANCE_SURFACE].iterrows():
    ajouter("Surface incohérente", r["id_parc"], f"écart {ecart[i]:.1f} m²", r.geometry)

# 2. Chevauchements
for (_, a), (_, b) in combinations(gdf.iterrows(), 2):
    inter = a.geometry.intersection(b.geometry)
    if inter.area > SEUIL_CHEVAUCHEMENT:
        ajouter("Chevauchement", f"{a['id_parc']}/{b['id_parc']}", f"{inter.area:.1f} m²", inter)

# 3. Vides intérieurs et fentes
union = gdf.union_all()
polys = [union] if union.geom_type == "Polygon" else list(union.geoms)
for p in polys:
    for ring in p.interiors:
        v = Polygon(ring)
        ajouter("Vide intérieur", "-", f"{v.area:.1f} m²", v)

ferme = union.buffer(3, join_style=2).buffer(-3, join_style=2)
fentes = ferme.difference(union)
for g in (fentes.geoms if hasattr(fentes, "geoms") else [fentes]):
    if g.area > 1:
        ajouter("Fente entre parcelles", "-", f"{g.area:.1f} m²", g)

# 4. Formes irrégulières
ratio = gdf.area / gdf.geometry.apply(lambda g: g.minimum_rotated_rectangle.area)
for i, r in gdf[ratio < SEUIL_RECTANGULARITE].iterrows():
    ajouter("Forme irrégulière", r["id_parc"], f"rectangularité {ratio[i]:.3f}", r.geometry)

anomalies = gpd.GeoDataFrame(lignes, crs=gdf.crs)

gdf.to_file("controle.gpkg", layer="parcelles", driver="GPKG")
anomalies.to_file("controle.gpkg", layer="anomalies", driver="GPKG")
print(len(anomalies), "anomalies exportées dans controle.gpkg")