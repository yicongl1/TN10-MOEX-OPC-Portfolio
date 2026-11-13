"""Génère deux images synthétiques pour tester les pipelines sans données de chantier.

Les images sont volontairement simples et ne représentent aucun projet réel.
Elles servent uniquement à vérifier que le code s'exécute et à illustrer la
chaîne de traitement dans le README.

Usage :
    python examples/make_samples.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent


def _ceiling_background(width: int, height: int) -> Image.Image:
    """Fond gris clair avec un léger dégradé et une trame de dalles."""
    yy, xx = np.mgrid[0:height, 0:width]
    base = 205 - 18 * (yy / height) + 6 * (xx / width)
    pixels = np.clip(base, 0, 255).astype(np.uint8)
    image = Image.fromarray(pixels, mode="L").convert("RGB")
    draw = ImageDraw.Draw(image)

    for x in range(0, width, 300):
        draw.line((x, 0, x, height), fill=(168, 168, 168), width=3)
    for y in range(0, height, 200):
        draw.line((0, y, width, y), fill=(168, 168, 168), width=3)

    # Petites perforations régulières pour imiter un plafond acoustique.
    for y in range(12, height, 24):
        for x in range(12, width, 24):
            draw.ellipse((x, y, x + 2, y + 2), fill=(185, 185, 185))

    draw.text((24, 20), "SYNTHETIC DEMO - NO SITE DATA", fill=(90, 90, 90))
    return image


def make_rosace_sample(path: Path) -> None:
    image = _ceiling_background(1200, 800)
    draw = ImageDraw.Draw(image)
    cx, cy, radius = 600, 420, 82

    # Petit sprinkler stylisé.
    draw.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(95, 95, 95))
    draw.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(170, 170, 170))

    # Annotation rouge, utilisée comme proxy de zone à reprendre.
    draw.ellipse(
        (cx - radius, cy - radius, cx + radius, cy + radius),
        outline=(220, 30, 30),
        width=8,
    )
    image.save(path)


def make_plenum_sample(path: Path) -> None:
    image = _ceiling_background(1200, 800)
    draw = ImageDraw.Draw(image)

    # Dalle ouverte : zone sombre irrégulière, puis fente allongée.
    draw.rectangle((650, 430, 790, 480), fill=(60, 60, 60))
    draw.rectangle((665, 440, 720, 470), fill=(35, 35, 35))
    draw.rectangle((650, 510, 800, 532), fill=(42, 42, 42))
    draw.rectangle((650, 510, 800, 515), fill=(28, 28, 28))

    # Quelques câbles visibles dans l'ouverture.
    draw.line((660, 520, 750, 530), fill=(110, 110, 110), width=3)
    draw.line((690, 515, 790, 528), fill=(90, 90, 90), width=2)

    image.save(path)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    make_rosace_sample(OUT / "sample_rosace.png")
    make_plenum_sample(OUT / "sample_plenum.png")
    print(f"Images générées dans {OUT}")
