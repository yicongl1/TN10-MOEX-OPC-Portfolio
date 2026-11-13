# Exemples synthétiques

Ce dossier ne contient **aucune donnée de chantier**.

- `make_samples.py` génère deux images de démonstration ;
- `sample_rosace.png` : plafond synthétique + annotation rouge ;
- `sample_plenum.png` : plafond synthétique + ouverture sombre ;
- `output/` : résultats produits par le module.

## Régénérer les images

```bash
python examples/make_samples.py
```

## Lancer les pipelines

```bash
python src/reserve_localization.py rosace examples/sample_rosace.png
python src/reserve_localization.py plenum examples/sample_plenum.png
```

Les images sont volontairement simples. Elles servent à vérifier que le code s'exécute et à illustrer la chaîne de traitement ; elles ne constituent pas une évaluation de performance.
