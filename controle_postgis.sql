-- Contrôle qualité du parcellaire (PostGIS) / Parcel quality control (PostGIS)
--
-- Table attendue / expected table : parcelles(id_parc, surf_decl, geometry)
-- Système de coordonnées projeté (mètres) obligatoire / metric projected CRS required.
--
-- Seuils / thresholds (à adapter / adjust as needed) :
--   surfaces : 0.5 m²   chevauchement : 0.01 m²   fentes : 3 m (demi-largeur)
--   rectangularité : 0.95
--
-- Résultat : une ligne par anomalie (type, parcelles, detail).

WITH
-- 1. Surfaces déclarées incohérentes
surfaces AS (
    SELECT 'Surface incohérente' AS type,
           id_parc::text AS parcelles,
           'écart ' || ROUND((ST_Area(geometry) - surf_decl)::numeric, 1)::text || ' m²' AS detail
    FROM parcelles
    WHERE ABS(ST_Area(geometry) - surf_decl) > 0.5
),

-- 2. Chevauchements entre parcelles
chevauchements AS (
    SELECT 'Chevauchement' AS type,
           a.id_parc || '/' || b.id_parc AS parcelles,
           ROUND(ST_Area(ST_Intersection(a.geometry, b.geometry))::numeric, 1)::text || ' m²' AS detail
    FROM parcelles a
    JOIN parcelles b
      ON a.id_parc < b.id_parc
     AND ST_Intersects(a.geometry, b.geometry)
    WHERE ST_Area(ST_Intersection(a.geometry, b.geometry)) > 0.01
),

-- 3. Vides intérieurs (anneaux intérieurs de l'union des parcelles)
unions AS (
    SELECT (ST_Dump(ST_Union(geometry))).geom AS g
    FROM parcelles
),
anneaux AS (
    SELECT (ST_DumpRings(g)).* FROM unions
),
vides AS (
    SELECT 'Vide intérieur' AS type,
           '-' AS parcelles,
           ROUND(ST_Area(geom)::numeric, 1)::text || ' m²' AS detail
    FROM anneaux
    WHERE path[1] > 0
),

-- 4. Fentes étroites ouvertes vers l'extérieur (fermeture morphologique)
ensemble AS (
    SELECT ST_Union(geometry) AS g FROM parcelles
),
ferme AS (
    SELECT g,
           ST_Buffer(ST_Buffer(g, 3, 'join=mitre'), -3, 'join=mitre') AS c
    FROM ensemble
),
fentes AS (
    SELECT 'Fente entre parcelles' AS type,
           '-' AS parcelles,
           ROUND(ST_Area(d.geom)::numeric, 1)::text || ' m² vers ('
             || ROUND(ST_X(ST_Centroid(d.geom))::numeric, 0)::bigint::text || ', '
             || ROUND(ST_Y(ST_Centroid(d.geom))::numeric, 0)::bigint::text || ')' AS detail
    FROM ferme, LATERAL ST_Dump(ST_Difference(ferme.c, ferme.g)) AS d
    WHERE ST_Area(d.geom) > 1
),

-- 5. Formes irrégulières (aire / aire du rectangle englobant orienté)
formes AS (
    SELECT 'Forme irrégulière' AS type,
           id_parc::text AS parcelles,
           'rectangularité ' || ROUND(ratio::numeric, 3)::text AS detail
    FROM (
        SELECT id_parc,
               ST_Area(geometry) / ST_Area(ST_OrientedEnvelope(geometry)) AS ratio
        FROM parcelles
    ) t
    WHERE ratio < 0.95
)

SELECT * FROM surfaces
UNION ALL SELECT * FROM chevauchements
UNION ALL SELECT * FROM vides
UNION ALL SELECT * FROM fentes
UNION ALL SELECT * FROM formes
ORDER BY type, parcelles;
