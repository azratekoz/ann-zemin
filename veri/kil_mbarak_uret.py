"""Mbarak vd. kil veri seti: Mendeley PDF'i -> veri/islenmis/kil_mbarak.csv.

Kaynak: Khalid, Cinicioglu, Cinicioglu (2018), Mendeley Data yhg2zmxyzm v1, CC BY 4.0 (ATIF.md).
PDF repoya girmez; https://data.mendeley.com/datasets/yhg2zmxyzm/1 adresinden indirilir.
Çalıştırma: python veri/kil_mbarak_uret.py Khalid-Cinicioglu-Cinicioglu-dataset.pdf  (pdftotext gerekir)
Sütunlar PDF'teki sırayla: N60, wn (%), LL, PL, PI, Cu (ölçülmüş, kPa). Değerler değiştirilmez.
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

CIKTI = Path(__file__).resolve().parent / "islenmis" / "kil_mbarak.csv"
SUTUN = ["id", "pdf_sayfa", "sayfa_satir", "n60", "w_pct", "ll", "pl", "pi", "cu_kpa"]


def oku(pdf):
    satirlar = []
    for p in range(1, 100):
        r = subprocess.run(["pdftotext", "-layout", "-f", str(p), "-l", str(p), str(pdf), "-"],
                           capture_output=True, text=True)
        if r.returncode:
            break
        k = 0
        for l in r.stdout.splitlines():
            x = l.split()
            if not x or not x[0][0].isdigit():
                continue
            if len(x) != 6 or not all(re.fullmatch(r"\d+", v) for v in x):
                raise ValueError(f"sayfa {p}: beklenmeyen satır: {l!r}")
            k += 1
            satirlar.append([p, k, *map(int, x)])
    return satirlar


def main(pdf):
    s = oku(pdf)
    assert len(s) == 230, len(s)
    assert all(r[4] - r[5] == r[6] for r in s), "PI = LL - PL tutmuyor"
    with open(CIKTI, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(SUTUN)
        for i, r in enumerate(s, 1):
            w.writerow([f"mbarak_{i:03d}", *r])
    print(len(s), "satır ->", CIKTI)


if __name__ == "__main__":
    main(sys.argv[1])
