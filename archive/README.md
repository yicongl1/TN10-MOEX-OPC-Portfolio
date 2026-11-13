# Archive — matériel confidentiel

**Ce dossier ne doit pas être publié sur GitHub.**

Il contient les versions originales et les données de terrain du stage TN10 :

- rapport, mémoire et annexes ;
- supports de soutenance, discours et poster ;
- évaluation du stage et documents scolaires ;
- plans, CCTP, photos et données client ;
- notes de travail internes et code original.

Ces éléments contiennent des noms de personnes, d'entreprises, des informations client ou des éléments de conception. Ils sont conservés localement pour garder une trace du travail, mais exclus du dépôt par `.gitignore`.

## Organisation

```text
archive/
├─ 01_report/            # rapport original (docx + pdf)
├─ 02_defense/           # soutenance, slides, discours
├─ 03_poster/            # poster
├─ 04_evaluation/        # évaluation du stage
├─ 05_school/            # guide de stage, jury
├─ 06_source-material/   # CCTP, plans, photos, sorties d'expérience
├─ 07_working-notes/     # notes internes, bilan, introduction
└─ 08_original-code/     # notebook d'origine
```

## Avant toute publication

1. Vérifier que le fichier ne contient plus de donnée client, personnelle ou confidentielle.
2. Anonymiser les noms, plans, captures et volumes.
3. Déplacer le fichier hors de `archive/`.
4. Relire le diff avant commit.

En cas de doute, laisser le fichier dans `archive/`.
