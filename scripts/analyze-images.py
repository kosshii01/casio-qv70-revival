#!/usr/bin/env python3
"""Compare QV-LINK exports without modifying the source images."""
import argparse
import csv
import io
import re
import zipfile
from contextlib import ExitStack
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

PATTERN = re.compile(r'(QV70_\d+)\.(cam|bmp|tiff?|jpe?g)$', re.I)
FIELDS = ["image", "width", "height", "cam_bytes", "bmp_bytes", "tiff_bytes",
          "jpeg_bytes", "bmp_tiff_pixel_equal", "jpeg_exif_entries",
          "tiff_tag_count", "jpeg_mae_r", "jpeg_mae_g", "jpeg_mae_b", "cam_header_hex"]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="Directory or ZIP of QV70_### exports")
    p.add_argument("output", type=Path, help="New CSV output path")
    args = p.parse_args()
    with ExitStack() as stack:
        if args.source.is_dir():
            files = [(f.name, f.read_bytes) for f in args.source.rglob("*") if f.is_file()]
        elif zipfile.is_zipfile(args.source):
            archive = stack.enter_context(zipfile.ZipFile(args.source))
            files = [(Path(n.filename).name, lambda n=n: archive.read(n))
                     for n in archive.infolist() if not n.is_dir()]
        else:
            p.error("Source must be a directory or a ZIP archive")
        groups = {}
        for name, read in files:
            match = PATTERN.fullmatch(name)
            if not match:
                continue
            key, ext = match.group(1).upper(), match.group(2).lower()
            ext = {"tif": "tiff", "jpg": "jpeg"}.get(ext, ext)
            group = groups.setdefault(key, {})
            if ext in group:
                p.error(f"Duplicate image/format: {key}.{ext}")
            group[ext] = read()
        if not groups:
            p.error("No QV70_### images found")
        rows = []
        for key, data in sorted(groups.items()):
            if set(data) != {"cam", "bmp", "tiff", "jpeg"}:
                p.error(f"Incomplete set: {key}: {sorted(data)}")
            with Image.open(io.BytesIO(data["bmp"])) as bmp, Image.open(io.BytesIO(data["tiff"])) as tif, Image.open(io.BytesIO(data["jpeg"])) as jpg:
                if bmp.size != tif.size or bmp.size != jpg.size:
                    p.error(f"Different image dimensions: {key}")
                b, t, j = (im.convert("RGB") for im in (bmp, tif, jpg))
                mae = ImageStat.Stat(ImageChops.difference(b, j)).mean
                rows.append(dict(image=key, width=b.width, height=b.height,
                    **{f"{ext}_bytes": len(data[ext]) for ext in data},
                    bmp_tiff_pixel_equal=str(b.tobytes() == t.tobytes()).lower(),
                    jpeg_exif_entries=len(jpg.getexif()), tiff_tag_count=len(tif.tag_v2),
                    **{f"jpeg_mae_{c}": f"{v:.2f}" for c, v in zip("rgb", mae)},
                    cam_header_hex=data["cam"][:4].hex(" ")))
        with args.output.open("x", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    print(f"Wrote {len(rows)} image sets to {args.output}")

if __name__ == "__main__":
    main()
