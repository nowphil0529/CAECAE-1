"""Remove the date/time line from Mechanical images (Korean Windows renders "오후" as boxes).

Copies go to ./wb_clean; originals stay untouched. Each line is painted with the background,
interpolated across the row between a point left of the text and a point right of it.

    python clean_wb_images.py
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "wb_clean"
E09 = ROOT / "Experiment_09_Workbench_Cyclic" / "images"
E07 = ROOT / "Experiment_07_Thermal_Stress" / "images"

# image -> list of (x0, x1, y0, y1) boxes holding the date line (found from the header text bands)
BOXES = {
    E09 / "wb_cad_360.png": [(25, 280, 66, 88)],
    E09 / "wb_cyclic_region.png": [(25, 280, 66, 90), (825, 1080, 66, 90)],
    E09 / "wb_sector_fixed_support.png": [(25, 280, 128, 150)],
    E09 / "wb_sector_mesh_front.png": [(25, 280, 66, 88)],
    E09 / "wb_sector_mode_lowest.png": [(25, 280, 252, 274)],
    E07 / "wb_equivalent_stress.png": [(25, 270, 190, 212)],
    E07 / "wb_total_deformation.png": [(25, 270, 190, 212)],
}


def clean(src, boxes):
    im = Image.open(src).convert("RGB")
    px = im.load()
    for x0, x1, y0, y1 in boxes:
        for y in range(y0, y1):
            a, b = px[max(x0 - 12, 0), y], px[x1 + 12, y]
            for x in range(x0, x1):
                f = (x - x0) / (x1 - x0)
                px[x, y] = tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))
    OUT.mkdir(exist_ok=True)
    im.save(OUT / src.name)
    print("cleaned", src.name)


if __name__ == "__main__":
    for src, boxes in BOXES.items():
        clean(src, boxes)
