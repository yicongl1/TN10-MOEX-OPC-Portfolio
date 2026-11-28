# Case Study — Construction Defect Tracking and Assisted Localization

**TN10 graduation internship · UTC Urban Engineering × ARTXBAT · Sep. 2025 – Feb. 2026**

> Public, anonymized version. The original report, presentation materials, plans and site photographs are kept outside the public repository.

---

## 1. Context

The internship took place at ARTXBAT, supporting **construction-stage project management (MOEX)** and **planning, scheduling and coordination (OPC)**. Three operations with different contexts were followed:

- a new-build project;
- a renovation project in a dense urban environment;
- a major refurbishment in an occupied **high-rise building (IGH)** in Paris La Défense.

The main case study concerns the refurbishment of office floors on **levels 34 to 39**. Site constraints included:

- controlled access and badge management;
- managed logistics and a shared delivery bay;
- intensive co-activity between trades;
- repetitive spaces with recurring ceiling grids and technical equipment;
- short deadlines and concentrated OPR phases.

In this context, MOEX/OPC work goes beyond observing progress. Information must be made **actionable**: located, described, assigned, tracked and validated.

---

## 2. Role and responsibilities

The work was organized around three areas.

### 2.1 Site operations follow-up

- attending coordination meetings, taking notes and clarifying technical points;
- checking workforce numbers by trade against expected progress;
- carrying out site observations, photographs and surveys;
- following access, badges, authorizations and technical areas;
- coordinating logistics: delivery bay, deliveries, storage, waste skips and circulation;
- tracking progress by floor and zone using summary tables;
- drafting clarification, follow-up and traceability emails.

### 2.2 Quality and construction defects

- identifying and consolidating defects by trade;
- structuring records in a mobile tracking platform;
- updating statuses: to be cleared, contractor-cleared, MOE-cleared, disputed and rejected;
- using filters and statistics to prepare follow-ups;
- participating in OPR inspections and distributing consolidated versions;
- setting up a dispute form to organize a traceable review process.

### 2.3 Deployment of the tracking tool

- reviewing stakeholders and trades to be onboarded;
- completing and checking the user register;
- preparing cleaned PDF plans split by zone;
- defining a three-level validation workflow: contractor, MOE and client (MOA);
- configuring sessions for site follow-up, OPR and handover;
- coordinating with the tool provider;
- presenting the tool to contractors, sharing tutorials and organizing training.

---

## 3. The problem: a defect record without a precise location loses value

A construction defect (*réserve*) is a **gap between the observed condition and the expected condition**: a missing item, finish to be redone, incomplete work or adjustment still required.

For a record to be actionable, it should include:

1. **Location**: floor, zone, plan and reference point;
2. **Technical description**;
3. **Responsible party**: trade and contractor;
4. **Deadline** or target date;
5. **Evidence**: photograph, history and status.

During OPR, the volume of defects rises sharply. In repetitive office floors, the same issue can occur dozens of times. A common shortcut is to create a **general defect record** (*réserve générale*) grouping several occurrences into one entry.

### The paradox

A general record reduces data-entry time but often removes the individual location of each occurrence. A contractor may fix some locations and miss others. The MOE team then has difficulty knowing how many points were originally involved and which ones have actually been cleared.

The workload is shifted:

- less time spent creating records;
- more time spent checking, following up and discussing;
- greater risk of omissions, duplicates and unresolved items.

The central question becomes:

> **How can repetitive construction defects be tracked more efficiently during OPR, reducing data-entry and inspection workload while retaining sufficiently precise locations to verify that every occurrence has been addressed?**

---

## 4. Experiment: automatically locating candidate areas

The goal was not to replace human inspection, but to test whether a photograph could be converted into **usable location information**.

Two OpenCV pipelines were developed.

### 4.1 Case A — missing sprinkler trim ring

The test image contains a manually drawn red annotation around the area of interest. The pipeline:

1. converts the image from BGR to **HSV**;
2. defines two red ranges around 0° and 180°;
3. combines the two masks;
4. applies morphological closing and opening;
5. extracts external contours;
6. filters out small areas;
7. converts each contour into a **bounding box**.

**Result:** when the visual signal is strong, the bounding box is stable and can be used as a candidate location.

**Limitation:** the pipeline detects the red annotation, not the defect itself. It validates the chain “segmentation → contour → localization”; it is not a production-ready detector for missing sprinkler trim rings.

### 4.2 Case B — ceiling plenum opening

The second case is closer to a real-world situation and does not rely on a manual annotation.

Pipeline:

1. convert the image to grayscale and apply Gaussian blur;
2. use a large rectangular **blackhat** kernel to enhance dark joints;
3. use **Canny** to extract edges;
4. use **HoughLinesP** to detect horizontal and vertical line segments;
5. merge nearby positions to reconstruct a ceiling grid;
6. divide the image into cells;
7. calculate cell-level indicators: mean, standard deviation and Laplacian energy;
8. select atypical cells;
9. search those cells for elongated dark gaps using blackhat, Otsu thresholding, morphology, and filters based on area, aspect ratio and local contrast.

**Result:** candidate areas emerge, but detections are fragmented. Several rectangles may correspond to one opening. Shadows, ducts, cables and lighting variations can produce false positives.

**Interpretation:** visual variability on construction sites is too high for fixed rules to be fully reliable. A construction defect is a **trade and contract-related concept**; a dark visual contrast is not necessarily a non-compliance.

---

## 5. What the experiment demonstrates

### 5.1 Methodological contribution

The prototype shows that a photograph can be transformed into a **geometric entity**: a mask, contour, bounding box or grid cell. This is a first building block for assisted defect reporting.

### 5.2 Operational limitations

A detection result alone is not enough. A useful operational solution would require:

- a representative **annotated dataset**;
- a defect taxonomy by trade;
- a validation protocol;
- integration into the tracking tool;
- human validation before any contractual assignment.

### 5.3 Future direction: supervised learning

A learning-based approach could better handle variations in camera angle, lighting and site context. A realistic process would be:

1. collect OPR photographs linked to labels, trades and statuses;
2. annotate bounding boxes or segmentation masks;
3. train an object-detection model (YOLO, RetinaNet or equivalent);
4. validate it on an independent sample;
5. integrate it as a **suggestion** in the tracking tool, subject to MOE validation.

This work was not completed during the internship because of time constraints and the absence of a structured dataset. It is presented as a future direction, not as an achieved result.

---

## 6. Operational recommendations

1. **Keep an individual location** for every occurrence, even when similar defects are grouped.
2. **Standardize descriptions** by defect type and trade.
3. **Separate record creation from validation**: a tool may pre-fill information, but a person confirms it.
4. **Measure validated clearances**, not only contractor-declared completion.
5. **Use statistics** to identify trades, floors and zones with concentrated issues.
6. **Pilot automation on visually repetitive cases**, using an independent validation set.
7. **Keep human accountability**: a construction defect can involve contractual responsibilities.

---

## 7. Skills applied

- **Construction site coordination**: access, logistics, co-activity, planning and OPR.
- **Quality follow-up**: defect records, statuses, evidence and inspection.
- **Data organization**: plans, trades, contractors, sessions and dashboards.
- **Tool deployment**: user accounts, workflows, training and coordination.
- **Python / OpenCV**: segmentation, morphology, contours, Hough transform and heuristics.
- **Communication**: meetings, emails, written reporting and oral presentations.

---

## 8. Confidentiality

This case study is a **public, anonymized adaptation**. It contains no:

- client or project names;
- company or individual names;
- plans, CCTP documents or site photographs;
- exact defect counts or commercial data.

Original deliverables and site materials are kept outside the public Git repository.
