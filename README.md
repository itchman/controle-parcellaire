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

If you see a PROJ database warning on Windows (another PROJ installation, for example from PostgreSQL/PostGIS, is found first), the scripts already point `PROJ_LIB` and `PROJ_DATA` to the PROJ folder of the active Python environment, before `geopandas` is imported. No path needs to be adapted.

### Project structure

```
controle_parcelles.py     # the four checks + CSV report
carte_anomalies.py        # GeoPackage export for QGIS
controle_postgis.py       # PostGIS version: load, run SQL checks, CSV report
controle_postgis.sql      # the same five checks in spatial SQL
parcelles_fictives/       # fictional sample shapefile
carte_anomalies.png       # example map
```

### PostGIS version

The same five checks are also available as spatial SQL (`controle_postgis.sql`), which scales to much larger datasets thanks to spatial indexes. `controle_postgis.py` loads the shapefile into a `parcelles` table, runs the SQL file and writes `rapport_controle_postgis.csv`, with the same results as the pure Python version.

Requirements: PostgreSQL with the PostGIS extension, and a database (here `parcellaire`) where `CREATE EXTENSION postgis;` has been run.

```bash
conda install -c conda-forge sqlalchemy geoalchemy2 psycopg2

# Windows: set the password once as an environment variable (never in the code)
setx PG_PASSWORD "your_password"
# optional: PG_USER (default postgres), PG_HOST (localhost), PG_PORT (5432), PG_DB (parcellaire)

python controle_postgis.py
```

Close and reopen your terminal or editor after `setx`, so the variable is visible. The script replaces the `parcelles` table at each run.

### Possible improvements

- A command-line option to skip the reload when the table already exists
- Configurable thresholds through a command-line interface
- Detection of vertex-level errors (duplicate or spike points)

### License

MIT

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

Si un avertissement sur la base de données PROJ apparaît sous Windows (une autre installation de PROJ, par exemple celle de PostgreSQL/PostGIS, est trouvée en premier), les scripts font déjà pointer `PROJ_LIB` et `PROJ_DATA` vers le dossier PROJ de l'environnement Python actif, avant l'import de `geopandas`. Aucun chemin n'est à adapter.

### Structure du projet

```
controle_parcelles.py     # les quatre contrôles + rapport CSV
carte_anomalies.py        # export GeoPackage pour QGIS
controle_postgis.py       # version PostGIS : chargement, contrôles SQL, rapport CSV
controle_postgis.sql      # les mêmes cinq contrôles en SQL spatial
parcelles_fictives/       # shapefile d'exemple fictif
carte_anomalies.png       # carte d'exemple
```

### Version PostGIS

Les cinq mêmes contrôles existent aussi en SQL spatial (`controle_postgis.sql`), ce qui passe bien mieux à l'échelle sur de gros volumes grâce aux index spatiaux. `controle_postgis.py` charge le shapefile dans une table `parcelles`, exécute le fichier SQL et écrit `rapport_controle_postgis.csv`, avec les mêmes résultats que la version Python seule.

Prérequis : PostgreSQL avec l'extension PostGIS, et une base (ici `parcellaire`) dans laquelle `CREATE EXTENSION postgis;` a été exécuté.

```bash
conda install -c conda-forge sqlalchemy geoalchemy2 psycopg2

# Windows : définir le mot de passe une fois comme variable d'environnement (jamais dans le code)
setx PG_PASSWORD "ton_mot_de_passe"
# facultatif : PG_USER (postgres par défaut), PG_HOST (localhost), PG_PORT (5432), PG_DB (parcellaire)

python controle_postgis.py
```

Ferme et rouvre le terminal ou l'éditeur après `setx`, pour que la variable soit visible. Le script remplace la table `parcelles` à chaque exécution.

### Améliorations possibles

- Une option en ligne de commande pour éviter le rechargement si la table existe déjà
- Seuils configurables via une interface en ligne de commande
- Détection d'erreurs au niveau des sommets (points dupliqués ou en pointe)

### Licence

MIT
