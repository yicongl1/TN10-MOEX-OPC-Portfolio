# Code — localisation de réserves

Le module `reserve_localization.py` reprend les deux pipelines de l'expérimentation TN10 et les expose via une CLI.

## Installation

Depuis la racine du dépôt :

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

```bash
python src/reserve_localization.py rosace examples/sample_rosace.png
python src/reserve_localization.py plenum examples/sample_plenum.png
```

Options :

- `--out` : dossier de sortie (défaut : `examples/output`) ;
- `--min-area` : aire minimale d'un contour pour le cas `rosace`.

Sorties :

- `rosace_mask.png`, `rosace_detected.png` ;
- `plenum_grid_lines.png`, `plenum_abnormal_cells.png`, `plenum_detected.png`.

## Principe

### Cas `rosace`

Segmentation HSV du rouge → morphologie → contours → boîtes englobantes.

Cette partie détecte une **annotation rouge manuelle**. Elle sert de proxy pour valider la chaîne de localisation, pas de détecteur de défaut.

### Cas `plenum`

Blackhat → Canny → HoughLinesP → trame → cellules → indicateurs de texture → fentes sombres.

Les seuils sont empiriques. Ils doivent être recalibrés par site, par appareil photo et par type de plafond.

## Limites

- Pas de dataset annoté, pas d'entraînement, pas de métriques quantitatives.
- Les résultats sont des **zones candidates**, pas des réserves validées.
- Les règles fixes sont sensibles aux ombres, gaines, câbles et variations d'éclairage.
- Le code est un support pédagogique et expérimental, pas un outil de production.

## Tests

```bash
python -m unittest discover -s tests -v
```

Les tests utilisent uniquement les images synthétiques de `examples/`.
