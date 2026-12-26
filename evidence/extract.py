"""Render PDF excerpts in regions.csv. Arguments: source directory, output directory."""
import csv, sys
from pathlib import Path
import fitz

def extract(sources, target):
    target.mkdir(exist_ok=True, parents=True)
    with Path(__file__).with_name('regions.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            with fitz.open(sources / row['pdf']) as doc:
                page=doc[int(row['page'])-1]
                rect=fitz.Rect(*(float(row[k]) for k in ['x0','y0','x1','y1']))
                assert page.rect.contains(rect)
                scale=float(row['scale'])
                page.get_pixmap(clip=rect,matrix=fitz.Matrix(scale,scale)).save(target / row['image'])
if __name__ == '__main__':
    extract(Path(sys.argv[1]),Path(sys.argv[2]))
