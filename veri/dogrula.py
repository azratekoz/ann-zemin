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
SENTETIK_TEMEL: --kaynak zorunlu; saha / sondaj / iri_ince / gama / yeralti suyu / phi / cu
kaynak satirla ayni; iri satirda yalniz phi, ince satirda yalniz cu; uretim_yontemi S1+S4
(tohum != 42 UYARI); kaynak satir S4'e uygun (derinlik_m <= 6, cu > 0, 15 <= phi <= 50).
A_ETIKETLI: etiket_yontemi S2 <=> iri satirda phi, S3 <=> ince satirda cu; USCS bos
satirda phi, cu ve etiket bos.
HATA varsa cikis kodu 1, yalniz UYARI varsa 0.
"""

import argparse
import sys

import pandas as pd

from ortak_sema import BENZERSIZ, GRUP_SUTUNU, TABLOLAR


A_AILESI = ("A", "A_HAZIR", "A_ETIKETLI")   # Tablo A ile ayni ilk 21 sutun
SENTETIK_BEKLENEN = {"SENTETIK_TEMEL": 1}   # digerlerinde sentetik = 0 beklenir
PHI_ALT, PHI_UST = 32.0, 44.8               # 2. agin egitim araligi (derece)
TOHUM = 42
URETIM_YONTEMLERI = ("S1+S4",)
S4_DERINLIK_MAX = 6.0                       # m
S4_PHI_ALT, S4_PHI_UST = 15.0, 50.0         # derece
TOL = 1e-6
# sentetik sutun -> kaynak (asama1_etiketli) sutunu
AYNI_METIN = {"saha": "saha", "sondaj": "sondaj", "iri_ince": "iri_ince"}
AYNI_SAYI = {"gama_kNm3": "gama_kullanilan", "yasu_derinligi_m": "yasu_derinligi_m",
             "phi_deg": "phi_deg", "cu_kpa": "cu_kpa"}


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

    # 8. tabloya ozgu kurallar
    if tablo == "SENTETIK_TEMEL":
        h, u = sentetik_temel_kurallari(df, kaynak_df)
        hatalar += h
        uyarilar += u
    elif tablo == "A_ETIKETLI":
        hatalar += etiket_kurallari(df)

    return hatalar, uyarilar


def _say(df, maske, mesaj):
    """maske dogru olan satir varsa tek elemanli hata listesi dondurur."""
    if not maske.any():
        return []
    return [f"{mesaj}, {int(maske.sum())} satir (satir {satirlar(df.index[maske])})"]


def sentetik_temel_kurallari(df, kaynak_df=None):
    hatalar, uyarilar = [], []
    cols = set(df.columns)

    if "uretim_yontemi" in cols:
        kotu = df["uretim_yontemi"].notna() & ~df["uretim_yontemi"].isin(URETIM_YONTEMLERI)
        hatalar += _say(df, kotu, f"uretim_yontemi: izinli {list(URETIM_YONTEMLERI)} disinda")
    if "tohum" in cols:
        kotu = df["tohum"].notna() & (pd.to_numeric(df["tohum"], errors="coerce") != TOHUM)
        uyarilar += _say(df, kotu, f"tohum: {TOHUM} degil")

    # iri satirda yalniz phi, ince satirda yalniz cu
    if {"iri_ince", "phi_deg", "cu_kpa"} <= cols:
        iri, ince = df["iri_ince"] == "iri", df["iri_ince"] == "ince"
        hatalar += _say(df, iri & df["phi_deg"].isna(), "phi_deg: iri satirda bos")
        hatalar += _say(df, iri & df["cu_kpa"].notna(), "cu_kpa: iri satirda dolu (bos olmali)")
        hatalar += _say(df, ince & df["cu_kpa"].isna(), "cu_kpa: ince satirda bos")
        hatalar += _say(df, ince & df["phi_deg"].notna(), "phi_deg: ince satirda dolu (bos olmali)")

    if kaynak_df is None:
        hatalar.append("SENTETIK_TEMEL için --kaynak gerekli")
        return hatalar, uyarilar
    if "kaynak_id" not in cols:
        return hatalar, uyarilar

    gerekli = ["id", "derinlik_m", *AYNI_METIN.values(), *AYNI_SAYI.values()]
    eksik = [c for c in gerekli if c not in kaynak_df.columns]
    if eksik:
        hatalar.append(f"kaynak dosyada eksik sutun: {eksik}")
        return hatalar, uyarilar

    # kaynak satirlarini sentetik satirlarla hizala (bulunamayanlar ayrica raporlanir)
    kd = kaynak_df.drop_duplicates("id").set_index("id")
    var = df["kaynak_id"].isin(kd.index)
    k = kd.reindex(df["kaynak_id"])
    k.index = df.index

    for sut, ksut in AYNI_METIN.items():
        if sut in cols:
            a, b = df[sut], k[ksut]
            ayni = (a == b) | (a.isna() & b.isna())
            hatalar += _say(df, var & ~ayni, f"{sut}: kaynak satirdaki {ksut} ile ayni degil")
    for sut, ksut in AYNI_SAYI.items():
        if sut in cols:
            a = pd.to_numeric(df[sut], errors="coerce")
            b = pd.to_numeric(k[ksut], errors="coerce")
            ayni = ((a - b).abs() <= TOL) | (a.isna() & b.isna())
            hatalar += _say(df, var & ~ayni, f"{sut}: kaynak satirdaki {ksut} ile ayni degil")

    # kaynak satir S4'e uygun mu
    derin = pd.to_numeric(k["derinlik_m"], errors="coerce")
    cu = pd.to_numeric(k["cu_kpa"], errors="coerce")
    phi = pd.to_numeric(k["phi_deg"], errors="coerce")
    hatalar += _say(df, var & ~(derin <= S4_DERINLIK_MAX), f"kaynak satir S4'e uygun degil: derinlik_m > {S4_DERINLIK_MAX:g}")
    hatalar += _say(df, var & (k["iri_ince"] == "ince") & ~(cu > 0), "kaynak satir S4'e uygun degil: ince satirda cu_kpa > 0 degil")
    hatalar += _say(df, var & (k["iri_ince"] == "iri") & ~phi.between(S4_PHI_ALT, S4_PHI_UST),
                    f"kaynak satir S4'e uygun degil: iri satirda phi_deg {S4_PHI_ALT:g}-{S4_PHI_UST:g} disinda")
    return hatalar, uyarilar


def etiket_kurallari(df):
    """A_ETIKETLI: etiket_yontemi, phi_deg / cu_kpa ve iri_ince tutarliligi."""
    hatalar = []
    if not {"etiket_yontemi", "phi_deg", "cu_kpa", "iri_ince", "uscs"} <= set(df.columns):
        return hatalar  # eksik sutun zaten raporlandi
    iri, ince = df["iri_ince"] == "iri", df["iri_ince"] == "ince"
    phi, cu = df["phi_deg"].notna(), df["cu_kpa"].notna()
    s2, s3 = df["etiket_yontemi"] == "S2", df["etiket_yontemi"] == "S3"

    hatalar += _say(df, s2 != (iri & phi), "etiket_yontemi: S2 <=> iri satirda phi_deg dolu kurali bozuk")
    hatalar += _say(df, s3 != (ince & cu), "etiket_yontemi: S3 <=> ince satirda cu_kpa dolu kurali bozuk")
    hatalar += _say(df, (iri | ince) & ~phi & ~cu, "phi_deg ve cu_kpa: USCS'i bilinen satirda ikisi de bos")
    hatalar += _say(df, iri & cu, "cu_kpa: iri satirda dolu (bos olmali)")
    hatalar += _say(df, ince & phi, "phi_deg: ince satirda dolu (bos olmali)")
    hatalar += _say(df, df["uscs"].isna() & (phi | cu), "uscs bos satirda phi_deg / cu_kpa dolu (bos olmali)")
    return hatalar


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