"""Bir CSV'yi veri/ortak_sema.py'ye karsi denetler.

Kullanim:
  python veri/dogrula.py DOSYA.csv [--tablo TABLO] [--kaynak KAYNAK.csv] [--sentetik-izinli]

Denetler: sutun adlari ve sirasi, tipler, aralik, izinli degerler, bos orani,
id benzersizligi, sentetik = 0 (SENTETIK_TEMEL icin 1), ayni saha / yayinin tek katta
olmasi, test_mi ile fold uyumu, *_eksik bayraklarinin bos hucrelerle uyumu.
Faz 3 kurallari: sentetik satirda test_mi = 0, uretim_yontemi / tohum / kaynak_id dolu;
--kaynak ile kaynak_id'nin var olmasi, fold'un kaynak satirla ayni olmasi ve kaynagin
test_mi = 1 olmamasi; olcek_model <=> B_m <= 0,3; etiket_yontemi <=> phi_deg veya cu_kpa;
phi_aralik_disi <=> iri satirda phi 32-44,8 disinda.
HATA varsa cikis kodu 1, yalniz UYARI varsa 0.
"""

import argparse
import sys

import pandas as pd

from ortak_sema import BENZERSIZ, GRUP_SUTUNU, TABLOLAR


A_AILESI = ("A", "A_HAZIR", "A_ETIKETLI")   # Tablo A ile ayni ilk 21 sutun
SENTETIK_BEKLENEN = {"SENTETIK_TEMEL": 1}   # digerlerinde sentetik = 0 beklenir
PHI_ALT, PHI_UST = 32.0, 44.8               # 2. agin egitim araligi (derece)


def beklenen_sutunlar(sema, kolonlar):
    """Zorunlu olmayan sutunlar yalniz dosyada varsa beklenir."""
    return [c for c, k in sema.items() if k.get("zorunlu", True) or c in kolonlar]


def tablo_tahmin(kolonlar):
    kolonlar = list(kolonlar)
    for ad, sema in TABLOLAR.items():
        if beklenen_sutunlar(sema, kolonlar) == kolonlar:
            return ad
    return max(TABLOLAR, key=lambda a: len(set(TABLOLAR[a]) & set(kolonlar)))


def satirlar(idx):
    """DataFrame indeksini CSV satir numarasina cevirir (baslik = 1. satir)."""
    ilk = [str(i + 2) for i in list(idx)[:5]]
    return ", ".join(ilk) + (" ..." if len(idx) > 5 else "")


def denetle(df, tablo, sentetik_izinli=False, kaynak_df=None):
    sema = TABLOLAR[tablo]
    hatalar, uyarilar = [], []
    n = len(df)

    # 1. sutun adlari ve sirasi
    eksik = [c for c, k in sema.items() if k.get("zorunlu", True) and c not in df.columns]
    fazla = [c for c in df.columns if c not in sema]
    if eksik:
        hatalar.append(f"eksik sutun: {eksik}")
    if fazla:
        hatalar.append(f"semada olmayan sutun: {fazla}")
    if not eksik and not fazla and list(df.columns) != beklenen_sutunlar(sema, df.columns):
        uyarilar.append("sutun sirasi semadakinden farkli")

    # 2. sutun sutun: bos orani, tip, aralik, izinli degerler
    for ad, k in sema.items():
        if ad not in df.columns:
            continue
        s = df[ad]
        bos = int(s.isna().sum())
        oran = bos / n if n else 0.0
        if oran > k["bos_max"] + 1e-12:
            hatalar.append(f"{ad}: bos orani {oran:.1%} (izin {k['bos_max']:.0%}), {bos}/{n} satir")
        dolu = s.dropna()

        if k["tip"] in ("float", "int"):
            sayi = pd.to_numeric(dolu, errors="coerce")
            sayi_degil = dolu[sayi.isna()]
            if len(sayi_degil):
                hatalar.append(f"{ad}: sayi olmayan deger {list(sayi_degil.unique()[:3])} (satir {satirlar(sayi_degil.index)})")
            sayi = sayi.dropna()
            if k["tip"] == "int" and ((sayi % 1) != 0).any():
                hatalar.append(f"{ad}: tam sayi olmayan deger var")
            if k["min"] is not None:
                alt = sayi[sayi < k["min"]]
                if len(alt):
                    hatalar.append(f"{ad}: {len(alt)} deger < {k['min']} (en kucuk {alt.min()}, satir {satirlar(alt.index)})")
            if k["max"] is not None:
                ust = sayi[sayi > k["max"]]
                if len(ust):
                    hatalar.append(f"{ad}: {len(ust)} deger > {k['max']} (en buyuk {ust.max()}, satir {satirlar(ust.index)})")
            if k["izinli"] is not None:
                kotu = sayi[~sayi.isin(k["izinli"])]
                if len(kotu):
                    hatalar.append(f"{ad}: izinli olmayan deger {list(kotu.unique()[:3])} (izinli {k['izinli']})")
        else:
            if k["izinli"] is not None:
                kotu = dolu[~dolu.isin(k["izinli"])]
                if len(kotu):
                    sayim = kotu.value_counts().to_dict()
                    hatalar.append(f"{ad}: izinli olmayan deger {sayim} (satir {satirlar(kotu.index)})")

    # 3. id benzersizligi
    for c in BENZERSIZ.get(tablo, []):
        if c in df.columns:
            tekrar = int(df[c].dropna().duplicated().sum())
            if tekrar:
                hatalar.append(f"{c}: {tekrar} tekrarlanan deger")

    # 4. sentetik: SENTETIK_TEMEL'de hep 1 (semada izinli=[1]), digerlerinde 0
    if "sentetik" in df.columns and not sentetik_izinli and tablo not in SENTETIK_BEKLENEN:
        sayi = pd.to_numeric(df["sentetik"], errors="coerce")
        if (sayi != 0).any():
            hatalar.append(f"sentetik: {int((sayi != 0).sum())} satir 0 degil (gercek satirlarda 0 olmali)")

    # 5. ayni saha / yayin tek katta
    g = GRUP_SUTUNU.get(tablo)
    if g and g in df.columns and "fold" in df.columns:
        kat = df.dropna(subset=["fold"]).groupby(g)["fold"].nunique()
        bolunen = kat[kat > 1]
        if len(bolunen):
            hatalar.append(f"{g}: birden cok kata dagilan grup {list(bolunen.index)}")

    # 6. Tablo A ailesi: test_mi ile fold uyumu, *_eksik bayraklari
    if tablo in A_AILESI and {"test_mi", "fold"} <= set(df.columns):
        test = pd.to_numeric(df["test_mi"], errors="coerce") == 1
        a = int(df.loc[test, "fold"].notna().sum())
        b = int(df.loc[~test, "fold"].isna().sum())
        if a:
            hatalar.append(f"fold: test_mi=1 olan {a} satirda fold dolu (bos olmali)")
        if b:
            hatalar.append(f"fold: test_mi=0 olan {b} satirda fold bos (dolu olmali)")
        if "kaynak" in df.columns:
            uyumsuz = int(((df["kaynak"] == "ankara") != test).sum())
            if uyumsuz:
                uyarilar.append(f"kaynak=ankara ile test_mi=1 uyusmuyor ({uyumsuz} satir)")
        for bayrak, sut in [("pi_eksik", "pi"), ("e_eksik", "enerji_orani_pct"),
                            ("gama_eksik", "birim_hacim_agirlik")]:
            if bayrak in df.columns and sut in df.columns:
                uyumsuz = int(((df[bayrak] == 1) != df[sut].isna()).sum())
                if uyumsuz:
                    uyarilar.append(f"{bayrak} ile {sut} bos hucreleri {uyumsuz} satirda uyusmuyor")

    # 7. Faz 3 kurallari
    h, u = sentetik_kurallari(df, kaynak_df)
    hatalar += h
    uyarilar += u

    return hatalar, uyarilar


def sentetik_kurallari(df, kaynak_df=None):
    """Faz 3: sentetik satir kurallari ve olcek_model / etiket_yontemi / phi_aralik_disi tutarliligi."""
    hatalar, uyarilar = [], []
    cols = set(df.columns)

    # a) sentetik = 1 satirlar
    if "sentetik" in cols:
        sent = pd.to_numeric(df["sentetik"], errors="coerce") == 1
        if sent.any():
            if "test_mi" in cols:
                kotu = sent & (pd.to_numeric(df["test_mi"], errors="coerce") == 1)
                if kotu.any():
                    hatalar.append(f"sentetik = 1 olan {int(kotu.sum())} satirda test_mi = 1 (satir {satirlar(df.index[kotu])})")
            for c in ("uretim_yontemi", "tohum", "kaynak_id"):
                if c in cols:
                    bos = sent & df[c].isna()
                    if bos.any():
                        hatalar.append(f"{c}: sentetik satirlarda bos {int(bos.sum())} satir (satir {satirlar(df.index[bos])})")
            if "kaynak_id" in cols:
                if kaynak_df is None:
                    uyarilar.append("--kaynak verilmedi: kaynak_id, fold ve test_mi uyumu denetlenmedi")
                else:
                    kd = kaynak_df.drop_duplicates("id").set_index("id")
                    yok = sent & ~df["kaynak_id"].isin(kd.index)
                    if yok.any():
                        hatalar.append(f"kaynak_id: kaynak dosyada olmayan {int(yok.sum())} satir (satir {satirlar(df.index[yok])})")
                    if "fold" in cols and "fold" in kd.columns:
                        uyumsuz = sent & ~yok & (df["kaynak_id"].map(kd["fold"]) != df["fold"])
                        if uyumsuz.any():
                            hatalar.append(f"fold: kaynak satirin katiyla ayni degil, {int(uyumsuz.sum())} satir (satir {satirlar(df.index[uyumsuz])})")
                    if "test_mi" in kd.columns:
                        teste = sent & ~yok & (pd.to_numeric(df["kaynak_id"].map(kd["test_mi"]), errors="coerce") == 1)
                        if teste.any():
                            hatalar.append(f"kaynak_id: test_mi = 1 olan bir satira isaret ediyor, {int(teste.sum())} satir (satir {satirlar(df.index[teste])})")

    # b) olcek_model <=> B_m <= 0,3
    if {"olcek_model", "B_m"} <= cols:
        bekle = (pd.to_numeric(df["B_m"], errors="coerce") <= 0.3).astype(int)
        uyumsuz = df["olcek_model"].notna() & (pd.to_numeric(df["olcek_model"], errors="coerce") != bekle)
        if uyumsuz.any():
            hatalar.append(f"olcek_model: B_m <= 0,3 ile uyusmuyor, {int(uyumsuz.sum())} satir (satir {satirlar(df.index[uyumsuz])})")

    # c) etiket_yontemi dolu <=> phi_deg veya cu_kpa dolu
    if {"etiket_yontemi", "phi_deg", "cu_kpa"} <= cols:
        etiketli = df["phi_deg"].notna() | df["cu_kpa"].notna()
        uyumsuz = etiketli != df["etiket_yontemi"].notna()
        if uyumsuz.any():
            hatalar.append(f"etiket_yontemi: phi_deg / cu_kpa doluluguyla uyusmuyor, {int(uyumsuz.sum())} satir (satir {satirlar(df.index[uyumsuz])})")

    # d) phi_aralik_disi <=> iri satirda phi 32-44,8 disinda
    if {"phi_deg", "phi_aralik_disi", "iri_ince"} <= cols:
        phi = pd.to_numeric(df["phi_deg"], errors="coerce")
        disi = (df["iri_ince"] == "iri") & phi.notna() & ((phi < PHI_ALT) | (phi > PHI_UST))
        bayrak = pd.to_numeric(df["phi_aralik_disi"], errors="coerce") == 1
        uyumsuz = bayrak != disi
        if uyumsuz.any():
            hatalar.append(f"phi_aralik_disi: iri satirda phi {PHI_ALT}-{PHI_UST} disi kuraliyla uyusmuyor, {int(uyumsuz.sum())} satir (satir {satirlar(df.index[uyumsuz])})")

    return hatalar, uyarilar


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dosya")
    ap.add_argument("--tablo", choices=list(TABLOLAR))
    ap.add_argument("--sentetik-izinli", action="store_true",
                    help="sentetik=1 satirlara izin ver (Faz 2 tablolarinda sentetik=0 kuralini kapatir)")
    ap.add_argument("--kaynak", metavar="CSV",
                    help="sentetik satirlarin turedigi gercek dosya (kaynak_id, fold, test_mi denetimi), orn. asama1_etiketli.csv")
    a = ap.parse_args()

    df = pd.read_csv(a.dosya)
    tablo = a.tablo or tablo_tahmin(df.columns)
    kaynak_df = pd.read_csv(a.kaynak) if a.kaynak else None
    hatalar, uyarilar = denetle(df, tablo, a.sentetik_izinli, kaynak_df)

    print(f"== {a.dosya} | Tablo {tablo} | {len(df)} satir, {df.shape[1]} sutun")
    for h in hatalar:
        print("  HATA  :", h)
    for u in uyarilar:
        print("  UYARI :", u)
    print(f"  SONUC : {'GECTI' if not hatalar else 'KALDI'} ({len(hatalar)} hata, {len(uyarilar)} uyari)")
    sys.exit(1 if hatalar else 0)


if __name__ == "__main__":
    main()