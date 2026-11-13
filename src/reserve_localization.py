"""Localisation expérimentale de réserves répétitives sur photos de chantier.

Ce module reprend l'expérimentation présentée dans le rapport TN10. Il contient
deux pipelines indépendants :

1. ``rosace`` : détection d'une annotation rouge manuelle (proxy de zone à
   reprendre) par segmentation HSV, nettoyage morphologique et contours.
2. ``plenum`` : détection d'ouvertures de plafond par analyse de la trame
   (Canny + Hough), sélection de cellules atypiques et extraction de contours.

Le code est volontairement conservateur : il produit des zones *candidates*,
jamais une décision de réserve. Sur un chantier, la validation reste humaine.

Exemples :
    python src/reserve_localization.py rosace examples/sample_rosace.png
    python src/reserve_localization.py plenum examples/sample_plenum.png

Dépendances : numpy, opencv-python-headless.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np

Box = tuple[int, int, int, int]


def _read_image(path: Path) -> np.ndarray:
    """Lit une image BGR, y compris si le chemin contient des accents."""
    try:
        data = np.fromfile(str(path), dtype=np.uint8)
    except OSError as exc:
        raise FileNotFoundError(f"Image introuvable ou illisible : {path}") from exc

    image = cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None
    if image is None:
        raise FileNotFoundError(f"Image introuvable ou illisible : {path}")
    return image


# ---------------------------------------------------------------------------
# Cas A — annotation rouge (rosace manquante)
# ---------------------------------------------------------------------------


def detect_red_annotation_regions(
    img_bgr: np.ndarray,
    min_area: int = 300,
    kernel_size: int = 5,
) -> tuple[np.ndarray, list[Box]]:
    """Détecte les zones entourées en rouge sur une photo.

    Args:
        img_bgr: image BGR.
        min_area: aire minimale d'un contour, en pixels².
        kernel_size: taille du noyau morphologique (impair).

    Returns:
        Le masque binaire des pixels rouges et une liste de boîtes ``(x, y, w, h)``.

    Note:
        Il s'agit d'un proof of concept : en production, le défaut n'est pas
        forcément annoté en rouge. Cette étape valide la chaîne
        « segmentation -> contour -> boîte » avant de passer à un modèle.
    """
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

    # Le rouge est réparti sur deux plages de teinte dans l'espace HSV.
    lower_red_1 = np.array([0, 80, 80])
    upper_red_1 = np.array([10, 255, 255])
    lower_red_2 = np.array([170, 80, 80])
    upper_red_2 = np.array([180, 255, 255])

    mask_1 = cv2.inRange(hsv, lower_red_1, upper_red_1)
    mask_2 = cv2.inRange(hsv, lower_red_2, upper_red_2)
    mask = cv2.bitwise_or(mask_1, mask_2)

    kernel = np.ones((kernel_size, kernel_size), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    boxes: list[Box] = []
    for contour in contours:
        if cv2.contourArea(contour) < min_area:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        boxes.append((x, y, w, h))

    return mask, boxes


# ---------------------------------------------------------------------------
# Cas B — ouverture de plénum (plafond à trame)
# ---------------------------------------------------------------------------


def unique_positions(values: list[float], tol: int = 18) -> list[int]:
    """Trie et fusionne des positions proches pour stabiliser la trame détectée."""
    positions = sorted(int(v) for v in values)
    merged: list[int] = []
    for value in positions:
        if not merged or abs(value - merged[-1]) > tol:
            merged.append(value)
    return merged


def detect_grid_lines(
    img_bgr: np.ndarray,
    debug: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[int], list[int]] | tuple[list[int], list[int]]:
    """Détecte approximativement la trame horizontale/verticale du plafond.

    Pipeline : blackhat (renforcement des joints sombres) -> Canny ->
    HoughLinesP -> fusion des positions proches. Les bords de l'image sont
    ajoutés pour fermer la grille si nécessaire.
    """
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    kernel_blackhat = cv2.getStructuringElement(cv2.MORPH_RECT, (41, 9))
    blackhat = cv2.morphologyEx(blur, cv2.MORPH_BLACKHAT, kernel_blackhat)

    edges = cv2.Canny(blackhat, 40, 120)
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=120,
        minLineLength=180,
        maxLineGap=25,
    )

    horizontal: list[tuple[int, int, int, int]] = []
    vertical: list[tuple[int, int, int, int]] = []
    line_img = img_bgr.copy()

    if lines is not None:
        # OpenCV 4 renvoie (N, 1, 4), OpenCV 5 peut renvoyer (N, 4).
        for x1, y1, x2, y2 in lines.reshape(-1, 4):
            angle = abs(np.arctan2(y2 - y1, x2 - x1))
            if angle < np.pi / 6:
                horizontal.append((x1, y1, x2, y2))
                cv2.line(line_img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            elif angle > np.pi * 5 / 12:
                vertical.append((x1, y1, x2, y2))
                cv2.line(line_img, (x1, y1), (x2, y2), (255, 0, 0), 2)

    xs = unique_positions([(x1 + x2) / 2 for x1, _, x2, _ in vertical], tol=18)
    ys = unique_positions([(y1 + y2) / 2 for _, y1, _, y2 in horizontal], tol=18)

    height, width = gray.shape[:2]
    if not xs or xs[0] > 30:
        xs = [0] + xs
    if not xs or xs[-1] < width - 30:
        xs = xs + [width - 1]
    if not ys or ys[0] > 30:
        ys = [0] + ys
    if not ys or ys[-1] < height - 30:
        ys = ys + [height - 1]

    if debug:
        return gray, blackhat, edges, line_img, xs, ys
    return xs, ys


def is_abnormal_cell(roi_gray: np.ndarray) -> bool:
    """Heuristique de sélection d'une cellule atypique de plafond.

    Deux signaux sont utilisés : une énergie de texture trop faible (zone
    uniforme, trou) ou une variance élevée dans une zone plutôt sombre
    (objets, gaines, cavité). Les seuils sont empiriques et doivent être
    recalibrés par site.
    """
    mean = float(np.mean(roi_gray))
    std = float(np.std(roi_gray))
    laplacian = cv2.Laplacian(roi_gray, cv2.CV_64F)
    energy = float(np.mean(np.abs(laplacian)))

    if energy < 6.0:
        return True
    if std > 35.0 and mean < 210:
        return True
    return False


def detect_plenum_openings_in_roi(roi_gray: np.ndarray) -> list[Box]:
    """Détecte des fentes sombres allongées dans une cellule de plafond."""
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (51, 9))
    blackhat = cv2.morphologyEx(roi_gray, cv2.MORPH_BLACKHAT, kernel)

    _, threshold = cv2.threshold(blackhat, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    threshold = cv2.morphologyEx(threshold, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8), iterations=1)
    threshold = cv2.morphologyEx(threshold, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8), iterations=2)

    contours, _ = cv2.findContours(threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    boxes: list[Box] = []
    height, width = roi_gray.shape[:2]

    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w * h < 1500:
            continue

        long_side = max(w, h)
        short_side = max(1, min(w, h))
        if long_side / short_side < 6.0 or long_side < 120:
            continue

        pad = 10
        x1, y1 = max(0, x - pad), max(0, y - pad)
        x2, y2 = min(width, x + w + pad), min(height, y + h + pad)
        inside = roi_gray[y : y + h, x : x + w]
        around = roi_gray[y1:y2, x1:x2]
        if inside.size == 0 or around.size == 0:
            continue
        if (float(np.mean(around)) - float(np.mean(inside))) < 12:
            continue

        boxes.append((x, y, w, h))

    return boxes


def localize_plenum_openings(img_bgr: np.ndarray, debug: bool = True) -> dict[str, Any]:
    """Pipeline complet de localisation d'ouvertures de plénum.

    Étapes : détection de la trame -> découpage en cellules -> sélection des
    cellules atypiques -> détection de fentes -> remise en coordonnées image.
    """
    gray, blackhat, edges, line_img, xs, ys = detect_grid_lines(img_bgr, debug=True)

    out = img_bgr.copy()
    abnormal_cells_img = img_bgr.copy()
    all_boxes: list[Box] = []

    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x1, x2 = xs[i], xs[i + 1]
            y1, y2 = ys[j], ys[j + 1]

            if (x2 - x1) * (y2 - y1) < 1500:
                continue

            roi = gray[y1:y2, x1:x2]
            if roi.size < 500 or not is_abnormal_cell(roi):
                continue

            cv2.rectangle(abnormal_cells_img, (x1, y1), (x2, y2), (0, 0, 255), 2)

            for x, y, w, h in detect_plenum_openings_in_roi(roi):
                all_boxes.append((x1 + x, y1 + y, w, h))

    for x, y, w, h in all_boxes:
        cv2.rectangle(out, (x, y), (x + w, y + h), (0, 255, 0), 3)
        cv2.putText(
            out,
            "plenum opening?",
            (x, max(15, y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2,
        )

    if not debug:
        return {"boxes": all_boxes}

    return {
        "gray": gray,
        "blackhat_global": blackhat,
        "edges": edges,
        "grid_lines_vis": line_img,
        "abnormal_cells_vis": abnormal_cells_img,
        "final_vis": out,
        "grid_x": xs,
        "grid_y": ys,
        "boxes": all_boxes,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _write_image(path: Path, image: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    extension = path.suffix or ".png"
    ok, encoded = cv2.imencode(extension, image)
    if not ok:
        raise OSError(f"Impossible d'encoder l'image : {path}")
    encoded.tofile(str(path))


def _add_common_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("image", type=Path, help="photo d'entrée (jpg/png)")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("examples/output"),
        help="dossier de sortie (défaut : examples/output)",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    subparsers = parser.add_subparsers(dest="command", required=True)

    rosace = subparsers.add_parser("rosace", help="cas A : annotation rouge")
    _add_common_arguments(rosace)
    rosace.add_argument("--min-area", type=int, default=300, help="aire minimale d'un contour")

    plenum = subparsers.add_parser("plenum", help="cas B : ouverture de plafond")
    _add_common_arguments(plenum)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    image = _read_image(args.image)
    args.out.mkdir(parents=True, exist_ok=True)

    if args.command == "rosace":
        mask, boxes = detect_red_annotation_regions(image, min_area=args.min_area)
        annotated = image.copy()
        for x, y, w, h in boxes:
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 0), 3)
            cv2.putText(
                annotated,
                "candidate region",
                (x, max(15, y - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )
        _write_image(args.out / "rosace_mask.png", mask)
        _write_image(args.out / "rosace_detected.png", annotated)
        print(json.dumps({"mode": "rosace", "boxes": boxes}, ensure_ascii=False))
        return 0

    result = localize_plenum_openings(image, debug=True)
    _write_image(args.out / "plenum_grid_lines.png", result["grid_lines_vis"])
    _write_image(args.out / "plenum_abnormal_cells.png", result["abnormal_cells_vis"])
    _write_image(args.out / "plenum_detected.png", result["final_vis"])
    print(json.dumps({"mode": "plenum", "boxes": result["boxes"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
