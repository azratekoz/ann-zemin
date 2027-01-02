"""Görev 4: eğitim dışı durum kontrolü. A Ağı'nın tahmini bir SPT noktası için "kapsam içinde" mi?

Üç kontrol (Azra'nın belgesi):
 1. Aralık    : her sürekli girdi, sentetik eğitim verisinin 1. ve 99. yüzdelikleri arasında olmalı.
 2. Kapsam    : (ince/iri, N aralığı) hücresinde eğitimde en az HUCRE_EN_AZ örnek olmalı.
 3. Belirsizlik: topluluğun toplam std'si, sentetik doğrulamada noktaların %95'inin kaldığı eşiği aşmamalı.
Eşikler ve aralıklar sonuclar/a_agi_kapsam.json'dan (a_agi.py yazar).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a_agi import KAFALAR, OZ_AD  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
HUCRE_EN_AZ = 50
SUREKLI = ["ln_N", "er", "z", "ln_sv", "FC", "LL", "PL", "w", "gama"]
N_SINIR = [0, 5, 10, 20, 30, 40, 50.5]


def yukle(yol=KOK / "sonuclar" / "a_agi_kapsam.json"):
    return json.load(open(yol))


def kontrol(X, ince, n_ham, std, kap):
    """Her satır için (kapsam_ici, [neden]). X: a_agi.ozellik çıktısı; ince: bool dizisi; n_ham: ham N;
    std: {kafa adı: toplam std dizisi} (yalnız ilgili kafalar)."""
    X = np.asarray(X)
    sonuc = []
    for i in range(len(X)):
        neden = []
        for ad in SUREKLI:
            j = OZ_AD.index(ad)
            yok = ad + "_yok" in OZ_AD and X[i, OZ_AD.index(ad + "_yok")] > 0
            if ad == "er" and X[i, OZ_AD.index("er_yok")] > 0:
                yok = True
            if ad == "z" and X[i, OZ_AD.index("z_yok")] > 0:
                yok = True
            if not yok and not kap["p01"][j] <= X[i, j] <= kap["p99"][j]:
                neden.append(f"{ad} eğitim aralığının dışında")
        nb = int(np.digitize(min(n_ham[i], 50), N_SINIR[1:-1]))
        sinif = "ince" if ince[i] else "iri"
        if kap["hucre"].get(f"{sinif}|{nb}", 0) < HUCRE_EN_AZ:
            neden.append(f"{sinif} zeminde N ≈ {n_ham[i]:.0f} eğitimde yeterince temsil edilmiyor")
        for kafa, s in std.items():
            if s[i] > kap["std_esik"][kafa]:
                neden.append(f"{kafa} belirsizliği yüksek")
        sonuc.append((not neden, neden))
    return sonuc


__all__ = ["kontrol", "yukle", "KAFALAR"]
