# Parcel Quality Control / Contrôle qualité du parcellaire

🇬🇧 [English](#english) · 🇫🇷 [Français](#français)

![Map of detected anomalies](carte_anomalies.png)

---

## English

A Python tool that automatically checks a parcel dataset (shapefile) for common geometric and attribute errors, then produces a **CSV report** and a **GeoPackage** that opens directly in QGIS.

> The sample data in this repository is **entirely fictional**. It was created to demonstrate the tool, with four deliberate errors.

### Checks performed

| Check | What it detects | How |
|---|---|---|
| Area consistency | Declared area differs from the computed area | Compares `surf_decl` to the geometric area, with a tolerance |
| Overlaps | Two parcels sharing surface | Pairwise intersection area |
| Interior voids | Enclosed gaps between parcels | Interior rings of the merged geometry |
| Slivers / gaps | Narrow gaps open to the outside | Morphological closing (buffer, then negative buffer) |
| Irregular shapes | Parcels far from a rectangle | Area ÷ area of the minimum rotated rectangle |

All thresholds are defined at the top of `controle_parcelles.py`.

### Requirements

- Python 3.12
- GeoPandas, Shapely (installed with GeoPandas), Matplotlib (optional)

```bash
conda create -n sig python=3.12
conda activate sig
conda install -c conda-forge geopandas matplotlib
```

### Usage

```bash
# 1. Run the checks and print/export the report
python controle_parcelles.py        # writes rapport_controle.csv

# 2. Export the anomalies as a map layer
python carte_anomalies.py           # writes controle.gpkg (layers: parcelles, anomalies)
```

Open `controle.gpkg` in QGIS, style the `anomalies` layer by the `type` field, and label with `detail`.

### Expected output on the sample data

```
12 parcelles contrôlées, 5 anomalie(s)

- Surface incohérente    P009       écart -160.0 m²
- Chevauchement          P006/P007  160.0 m²
- Vide intérieur         -          250.0 m²
- Fente entre parcelles  -          200.0 m² vers (400102, 300100)
- Forme irrégulière      P003       rectangularité 0.875
```

### Input format

A polygon shapefile with at least these fields:

| Field | Description |
|---|---|
| `id_parc` | Parcel identifier |
| `surf_decl` | Declared area (m²), in the units of the coordinate system |

The sample data uses **Merchich / Nord Maroc (EPSG:26191)**, a metric projection, so areas are in square meters. Use a projected CRS: areas computed in degrees are meaningless.

### Troubleshooting

If you see a PROJ database warning on Windows (another PROJ installation, for example from PostgreSQL/PostGIS, is found first), point `PROJ_LIB` to your environment's own PROJ folder at the top of the script. This is already done in `controle_parcelles.py`; adjust the path to your machine.

### Project structure

```
controle_parcelles.py     # the four checks + CSV report
carte_anomalies.py        # GeoPackage export for QGIS
parcelles_fictives/       # fictional sample shapefile
carte_anomalies.png       # example map
```

### Possible improvements

- Read parcels directly from a PostGIS database
- Configurable thresholds through a command-line interface
- Detection of vertex-level errors (duplicate or spike points)

### License

MIT (to be confirmed by the author).

---

## Français

Un outil Python qui contrôle automatiquement un jeu de parcelles (shapefile) à la recherche d'erreurs géométriques et attributaires courantes, puis produit un **rapport CSV** et un **GeoPackage** qui s'ouvre directement dans QGIS.

> Les données d'exemple de ce dépôt sont **entièrement fictives**. Elles ont été créées pour démontrer l'outil, avec quatre erreurs volontaires.

### Contrôles effectués

| Contrôle | Ce qu'il détecte | Méthode |
|---|---|---|
| Cohérence des surfaces | Surface déclarée différente de la surface calculée | Compare `surf_decl` à l'aire géométrique, avec une tolérance |
| Chevauchements | Deux parcelles qui se recouvrent | Aire d'intersection deux à deux |
| Vides intérieurs | Trous entièrement entourés de parcelles | Anneaux intérieurs de la géométrie fusionnée |
| Fentes | Bandes étroites ouvertes vers l'extérieur | Fermeture morphologique (buffer, puis buffer négatif) |
| Formes irrégulières | Parcelles éloignées d'un rectangle | Aire ÷ aire du rectangle englobant minimal orienté |

Tous les seuils se règlent en haut du fichier `controle_parcelles.py`.

### Prérequis

- Python 3.12
- GeoPandas, Shapely (installé avec GeoPandas), Matplotlib (facultatif)

```bash
conda create -n sig python=3.12
conda activate sig
conda install -c conda-forge geopandas matplotlib
```

### Utilisation

```bash
# 1. Lancer les contrôles et exporter le rapport
python controle_parcelles.py        # écrit rapport_controle.csv

# 2. Exporter les anomalies en couche cartographique
python carte_anomalies.py           # écrit controle.gpkg (couches : parcelles, anomalies)
```

Ouvre `controle.gpkg` dans QGIS, symbolise la couche `anomalies` par le champ `type` et étiquette avec `detail`.

### Résultat attendu sur les données d'exemple

```
12 parcelles contrôlées, 5 anomalie(s)

- Surface incohérente    P009       écart -160.0 m²
- Chevauchement          P006/P007  160.0 m²
- Vide intérieur         -          250.0 m²
- Fente entre parcelles  -          200.0 m² vers (400102, 300100)
- Forme irrégulière      P003       rectangularité 0.875
```

### Format des données en entrée

Un shapefile de polygones avec au minimum ces champs :

| Champ | Description |
|---|---|
| `id_parc` | Identifiant de la parcelle |
| `surf_decl` | Surface déclarée (m²) |

Les données d'exemple utilisent **Merchich / Nord Maroc (EPSG:26191)**, une projection métrique : les surfaces sont donc en mètres carrés. Utilise toujours un système projeté, car des surfaces calculées en degrés n'ont aucun sens.

### Dépannage

Si un avertissement sur la base de données PROJ apparaît sous Windows (une autre installation de PROJ, par exemple celle de PostgreSQL/PostGIS, est trouvée en premier), fais pointer `PROJ_LIB` vers le dossier PROJ de ton environnement en haut du script. C'est déjà prévu dans `controle_parcelles.py` ; adapte le chemin à ta machine.

### Structure du projet

```
controle_parcelles.py     # les quatre contrôles + rapport CSV
carte_anomalies.py        # export GeoPackage pour QGIS
parcelles_fictives/       # shapefile d'exemple fictif
carte_anomalies.png       # carte d'exemple
```

### Améliorations possibles

- Lecture directe des parcelles depuis une base PostGIS
- Seuils configurables via une interface en ligne de commande
- Détection d'erreurs au niveau des sommets (points dupliqués ou en pointe)

### Licence

MIT
