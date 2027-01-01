"""Faz 5 Kisi 3 (5E): Ag 1 ve Ag 2 ogrenme egrilerinin ortak tanisi (eksik / asiri / iyi / kararsiz).

Calistirma: python kod/tani_egriler.py [--ag1 KLASOR]
Girdi: Ag 2: sonuclar/mlp_ag2_{5b,5c,5d}_kayip.csv.gz (Kisi 1).
       Ag 1: <KLASOR>/mlp_ag1_{5b,5c,5d}_{phi_tumu,cu}_kayip.csv.gz (Kisi 2, torch). Varsayilan
       KLASOR sonuclar/. Dosya yoksa o kaynak atlanir. Yeni egitim yok.
Cikti: sonuclar/mlp_tani.csv

Kurallar (her ayar, kat, tohum egrisi icin sirayla; esikler Ag 2 ozet tablolari gorulduKTEN sonra
secildi, onceden kilitlenmedi, Ag 1'e ayni sekilde uygulanir):
  1. kararsiz: kayip sonsuz/NaN ya da egitim kaybi bir epoch'ta hem >1,5 kat hem >0,1 mutlak
     artmis olan epoch sayisi >= 3 (1,5: deney_5b_ag2.py SIGRAMA; mutlak 0,1: normal tanh 32-32
     kosularinin en buyuk artisi 0,056 oldugu gorulduktan sonra eklendi).
  2. eksik:    son epoch egitim kaybi > 0,25 (kayip olceklenmis 1/2 MSE, ortalamayi tahmin eden = 0,5)
  3. asiri:    son dogrulama kaybi > 1,25 x en iyi dogrulama kaybi
  4. iyi:      digerleri
Atlanan: 5B "aralik" deneyi (ogrenme orani her epoch artar, egitim kosusu degil), iki agda da.
Ek sutun taban_alti (yalniz Ag 1): son egitim kaybi etiket gurultusu tabaninin altinda kalan kosu
sayisi. Taban, kosunun kendi ic egitim satirlarindan hesaplanir: 0,5 x sigma^2 / var(hedef); sigma,
s2_s3_etiket.py'de etikete eklenen gurultu (phi 1,5 derece; ln(cu) 0,15). Etiket degildir.
5B/5C/5D'de erken durdurma yok (500 epoch); "asiri" tam egri icindir.
"""
import argparse
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import GOREVLER, VERI, gorev_verisi  # noqa: E402
from degerlendirme import TOHUMLAR, ic_dogrulama_ayir, kat_ayir  # noqa: E402
SIGRAMA, SICRAMA_ADET, SICRAMA_MUTLAK = 1.5, 3, 0.1
EKSIK_ESIK, ASIRI_ORAN = 0.25, 1.25
SIRA = ["iyi", "asiri", "eksik", "kararsiz"]
SIGMA = {"phi_tumu": 1.5, "cu": 0.15}  # s2_s3_etiket.py: SIGMA_PHI, SIGMA_LN_CU


def gurultu_tabanlari():
    """{(gorev, kat, tohum): olcekli 1/2 MSE biriminde beklenen gurultu tabani}.
    Bolme ve olcekleme deney_5b_ag1.py ile aynidir."""
    veri = pd.read_csv(VERI)
    taban = {}
    for gorev, sigma in SIGMA.items():
        d = gorev_verisi(veri, gorev)
        y = d[GOREVLER[gorev]["hedef"]].to_numpy(float)
        if gorev == "cu":
            y = np.log(y)
        for tohum in TOHUMLAR:
            for kat, egitim, _ in kat_ayir(d["fold"]):
                ie, _ = ic_dogrulama_ayir(d["saha"], egitim, tohum)
                taban[(gorev, int(kat), int(tohum))] = 0.5 * sigma ** 2 / y[ie].var()
    return taban

# (ag, gorev, kaynak, dosya, ayar kimligi sutunlari)
KAYNAKLAR = [
    ("ag2", "qu", "5b", "mlp_ag2_5b_kayip.csv.gz", ["deney", "ayar"]),
    ("ag2", "qu", "5c", "mlp_ag2_5c_kayip.csv.gz", ["ayar"]),
    ("ag2", "qu", "5d", "mlp_ag2_5d_kayip.csv.gz", ["mimari", "ayar"]),
    ("ag1", "phi_tumu", "5b", "mlp_ag1_5b_phi_tumu_kayip.csv.gz", ["deney", "ayar"]),
    ("ag1", "cu", "5b", "mlp_ag1_5b_cu_kayip.csv.gz", ["deney", "ayar"]),
    ("ag1", "phi_tumu", "5c", "mlp_ag1_5c_phi_tumu_kayip.csv.gz", ["ayar", "girdi_seti"]),
    ("ag1", "cu", "5c", "mlp_ag1_5c_cu_kayip.csv.gz", ["ayar", "girdi_seti"]),
    ("ag1", "phi_tumu", "5d", "mlp_ag1_5d_phi_tumu_kayip.csv.gz", ["mimari", "ayar"]),
    ("ag1", "cu", "5d", "mlp_ag1_5d_cu_kayip.csv.gz", ["mimari", "ayar"]),
]
ON = ["ag", "gorev", "kaynak", "deney", "mimari", "ayar", "girdi_seti"]


def tani(egitim, dogrulama):
    with np.errstate(invalid="ignore", over="ignore"):
        artis = egitim[1:] - egitim[:-1]
        sicrama = int(((egitim[1:] > SIGRAMA * egitim[:-1]) & (artis > SICRAMA_MUTLAK)).sum())
    if not (np.isfinite(egitim).all() and np.isfinite(dogrulama).all()) or sicrama >= SICRAMA_ADET:
        return "kararsiz"
    if egitim[-1] > EKSIK_ESIK:
        return "eksik"
    if dogrulama[-1] > ASIRI_ORAN * dogrulama.min():
        return "asiri"
    return "iyi"


def kaynak_tablosu(df, ag, gorev, kaynak, anahtar, taban):
    if "deney" in df.columns:
        df = df[df.deney != "aralik"]
    satirlar = []
    for k, g in df.groupby(anahtar + ["kat", "tohum"], sort=False):
        g = g.sort_values("epoch")
        e, d = g.egitim.to_numpy(float), g.dogrulama.to_numpy(float)
        satirlar.append({**dict(zip(anahtar, k[:len(anahtar)])), "tani": tani(e, d), "epoch": len(g),
                         "son_egitim": e[-1], "son_dogrulama": d[-1],
                         "en_iyi_dogrulama": np.nanmin(d), "en_iyi_epoch": int(np.nanargmin(d)) + 1,
                         "taban_alti": (float(e[-1] < taban[(gorev, int(k[-2]), int(k[-1]))])
                                        if ag == "ag1" else np.nan)})
    r = pd.DataFrame(satirlar)
    ozet = r.groupby(anahtar, sort=False).agg(
        n_calisma=("tani", "size"), epoch_maks=("epoch", "max"),
        son_egitim=("son_egitim", "median"), son_dogrulama=("son_dogrulama", "median"),
        en_iyi_dogrulama=("en_iyi_dogrulama", "median"), en_iyi_epoch=("en_iyi_epoch", "median"),
        taban_alti=("taban_alti", lambda s: s.sum(min_count=1)))
    for t in SIRA:
        ozet[t] = r[r.tani == t].groupby(anahtar, sort=False).size().reindex(ozet.index).fillna(0).astype(int)
    ozet = ozet.reset_index()
    ozet.insert(0, "kaynak", kaynak)
    ozet.insert(0, "gorev", gorev)
    ozet.insert(0, "ag", ag)
    return ozet


def eski_ile_karsilastir(yeni):
    yol = KOK / "sonuclar" / "mlp_ag2_tani.csv"
    if not yol.exists():
        print("Eski mlp_ag2_tani.csv yok, karsilastirma atlandi.")
        return
    eski = pd.read_csv(yol)
    eski = eski[eski.deney != "aralik"]
    anahtar = ["kaynak", "deney", "mimari", "ayar"]
    sutun = ["n_calisma"] + SIRA

    def hazirla(t):
        t = t.copy()
        for c in anahtar:
            t[c] = t[c].fillna("")
        return t.set_index(anahtar)[sutun].astype(int).sort_index()

    a, b = hazirla(eski), hazirla(yeni[yeni.ag == "ag2"])
    print("Ag 2: eski tabloyla (aralik haric) ayni mi:", a.equals(b), "| satir", len(a), len(b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ag1", default=str(KOK / "sonuclar"))
    ag1_klasor = Path(ap.parse_args().ag1)
    parcalar = []
    taban = gurultu_tabanlari()
    for g in SIGMA:
        v = [t for (gorev, _, _), t in taban.items() if gorev == g]
        print(f"Gurultu tabani {g}: ortalama {np.mean(v):.4f} (en az {min(v):.4f}, en cok {max(v):.4f})")
    for ag, gorev, kaynak, dosya, anahtar in KAYNAKLAR:
        yol = (ag1_klasor if ag == "ag1" else KOK / "sonuclar") / dosya
        if not yol.exists():
            print("ATLANDI (dosya yok):", yol)
            continue
        parcalar.append(kaynak_tablosu(pd.read_csv(yol), ag, gorev, kaynak, anahtar, taban))
    tablo = pd.concat(parcalar, ignore_index=True)
    on = [c for c in ON if c in tablo.columns]
    tablo = tablo[on + [c for c in tablo.columns if c not in on]]
    tablo.round(5).to_csv(KOK / "sonuclar" / "mlp_tani.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 300, "display.max_columns", 30):
        print(tablo[tablo.ag == "ag1"].round(4).to_string(index=False))
    print("\nEgri sayisi:", tablo.groupby(["ag", "gorev", "kaynak"]).n_calisma.sum().to_dict())
    eski_ile_karsilastir(tablo)
    print("Python", platform.python_version(), "| numpy", np.__version__, "| pandas", pd.__version__)


if __name__ == "__main__":
    main()
