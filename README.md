![TN10 MOEX / OPC — Construction Site Coordination](assets/moex-opc-banner.svg)

# TN10 — Construction Defect Tracking and Assisted Localization

**Graduation internship · UTC Urban Engineering × ARTXBAT · Sep. 2025 – Feb. 2026**

[English](README.md) · [中文](README.zh.md)

> How can construction defects become more **actionable** during OPR while retaining the precise **location** needed for inspection?

## Project snapshot

| 3 operations | Levels 34–39 | 3-step validation | 2 OpenCV pipelines |
|:---:|:---:|:---:|:---:|
| New build, urban renovation and high-rise refurbishment | Main case-study floors | Contractor → MOE → Client (MOA) | Sprinkler trim and ceiling-plenum candidate localization |

<sub>These figures describe the internship context and documented experiments; they do not imply sole responsibility for all operations or production-ready computer vision.</sub>

---

This repository presents my site-work approach, computer-vision experiments and skills developed during my graduation internship in **MOEX / OPC** (construction-stage project management, planning, scheduling and coordination).

The main case study concerns the refurbishment of office floors in a **high-rise building in Paris La Défense** (levels 34 to 39). The project name, client, companies and site data have been anonymized in the public materials.

→ **[Read the detailed case study](docs/case-study.en.md)**

---

## The challenge

During the OPR phase (pre-handover inspections), the number of construction defects (*réserves*) can increase rapidly. On repetitive office floors, similar issues recur in different areas: missing sprinkler trim rings, ceiling-plenum openings left unclosed, finishes requiring rework, and so on.

A useful defect record needs to answer four questions:

- **Where?** floor, zone, plan and reference point;
- **What?** technical description of the issue;
- **Who?** responsible trade and contractor;
- **When?** deadline or target date.

A **general defect record** (*réserve générale*) groups several similar occurrences into one entry to reduce data entry. However, it can remove precise location information. A contractor may address some occurrences and miss others, while the MOE team has difficulty verifying completeness.

**The observed paradox:** creating records becomes faster, but the workload shifts to inspection, follow-up and repeated coordination.

---

## Approach

```mermaid
flowchart LR
    A[Site observation<br/>photo + zone] --> B[Structured defect record<br/>location · trade · description · deadline]
    B --> C[Contractor rework]
    C --> D[MOE inspection]
    D -->|compliant| E[Clear / close]
    D -->|not compliant| B
```

1. **MOEX / OPC site follow-up**: meetings, site observations, photographs, workforce checks, access, badges, logistics, and progress by floor and zone.
2. **Structured defect tracking**: sessions, plans, trades, contractors, statuses and statistics in a mobile tracking platform.
3. **Tool deployment**: user accounts, plans divided by zone, a three-level validation workflow, tracking sessions and contractor training.
4. **Computer-vision experiments**: two OpenCV pipelines to test the localization of candidate areas.
5. **Critical assessment**: identify where automation can help and what still requires human judgement.

### Workflow at a glance

![MOEX OPC workflow](assets/moex-workflow-en.svg)

---

## OpenCV proof of concept

Two use cases were used for experimentation.

### Case A — Missing sprinkler trim ring

The test image contains a manually drawn red annotation. The pipeline:

1. converts the image to **HSV**;
2. isolates two red hue ranges;
3. cleans the mask using morphological operations;
4. extracts contours;
5. converts the main contour into a **bounding box**.

This validates the “segmentation → contour → localization” sequence. It does **not** detect the defect itself: the red annotation is a proxy used to test the processing pipeline.

### Case B — Ceiling-plenum opening

This pipeline is closer to a real-world situation and does not rely on a manual annotation:

1. enhances dark joints using **blackhat**;
2. detects edges with **Canny**;
3. extracts horizontal and vertical lines with **HoughLinesP**;
4. reconstructs a ceiling grid;
5. evaluates each cell (intensity, variance and texture energy);
6. searches atypical cells for elongated dark gaps.

### What the experiments show

- In the simple case, localization is **stable** when the visual signal is strong and unambiguous.
- In the plenum case, **candidate areas** emerge, but detections remain **fragmented** and sensitive to shadows, ducts and lighting variations.
- A construction defect is a **trade and contract-related concept**: a visual anomaly is not necessarily a contractual non-compliance.
- A relevant automation approach is **assistive**: suggest a location, pre-fill a record, then let the MOE team validate it.

> This prototype is not a product. There is no annotated dataset, supervised training or precision/recall evaluation. The repository documents a **proof of concept** and its limitations.

### Synthetic-data preview

The images below are generated by `examples/make_samples.py`. **No real construction-site photographs are published.**

| Case A — red annotation | Case B — ceiling opening |
|---|---|
| ![Sprinkler trim localization](examples/output/rosace_detected.png) | ![Plenum opening candidate](examples/output/plenum_detected.png) |

---

## Public deliverables

The public presentation and poster are currently provided in their original French versions:

- **[Public presentation — PPTX](deliverables/soutenance-publique/soutenance-publique.pptx)**: 15 anonymized slides.
- **[Public presentation — PDF](deliverables/soutenance-publique/soutenance-publique.pdf)**: printable version.
- **[Presentation script](deliverables/soutenance-publique/discours-public.md)**: 6–7 minute version.
- **[Public poster — PDF](deliverables/poster-public/poster-public.pdf)**: anonymized A3 poster.

[![Public poster preview](deliverables/poster-public/poster-public.png)](deliverables/poster-public/poster-public.pdf)

---

## Run the code

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

python examples/make_samples.py
python src/reserve_localization.py rosace examples/sample_rosace.png
python src/reserve_localization.py plenum examples/sample_plenum.png
```

Outputs are written to `examples/output/`. Run the smoke tests with:

```bash
python -m unittest discover -s tests -v
```

---

## Repository structure

```text
.
├─ README.md                     # English overview
├─ README.zh.md                  # Chinese overview
├─ docs/
│  ├─ case-study.en.md           # detailed case study (EN)
│  └─ case-study.zh.md           # detailed case study (ZH)
├─ deliverables/
│  ├─ soutenance-publique/       # original French presentation and script
│  └─ poster-public/             # original French A3 poster
├─ src/
│  └─ reserve_localization.py    # OpenCV pipelines + CLI
├─ examples/
│  ├─ make_samples.py            # synthetic image generation
│  ├─ sample_*.png               # demo inputs
│  └─ output/                    # demo outputs
├─ tests/
│  └─ test_smoke.py
├─ requirements.txt
├─ .gitignore
└─ archive/                      # private materials, excluded from Git
```

---

## Confidentiality

The following materials are **not published**:

- internship report, thesis and appendices;
- original presentation materials and internal documents;
- internship evaluation and academic records;
- plans, CCTP specifications, site photographs and client data;
- work notes containing company or individual names.

Private materials are kept in `archive/`, which is excluded from Git through `.gitignore`. This preserves local working records without exposing client or company information.

---

## Skills demonstrated

- **MOEX / OPC site follow-up**: access, logistics, co-activity, progress, meetings and site observations.
- **Quality follow-up**: defect records, OPR, statuses, evidence of rework and inspection.
- **Data organization**: plans, trades, contractors, sessions and dashboards.
- **Tool deployment**: accounts, workflows, training and coordination.
- **Python / OpenCV**: segmentation, morphology, contours, line detection and heuristics.
- **Technical communication**: meeting notes, clarification emails, written and oral reporting.

---

## Author

**Yicong LI** — Urban Engineering, Université de Technologie de Compiègne (UTC).

Project carried out at **ARTXBAT** as part of the TN10 graduation internship. Public content is an anonymized, educational adaptation of the work.
