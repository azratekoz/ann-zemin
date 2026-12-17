"""taipei_spt.csv -> asama1_taipei.csv (ortak sema, Tablo A).

Yalnizca sema donusumu: sutun adlari, id, sabit bayraklar. Satir silinmez,
bos deger doldurulmaz. Tek istisna: KL0001 1.05 m satirinda spt_n bos ama
olculen darbeler (16|16|9) var; kural spt_n = darbe_2 + darbe_3 tum
karsilastirilabilir satirlarda tuttugu icin spt_n = 25 yazilir.
Eksiklik bayraklari (Adim 3) ve saha bazli fold (Adim 4, taipei_bolme.py).
"""

from pathlib import Path

import pandas as pd

import taipei_bolme

KOK = Path(__file__).resolve().parents[1]
GIRDI = KOK / "veri" / "islenmis" / "taipei_spt.csv"
CIKTI = KOK / "veri" / "islenmis" / "asama1_taipei.csv"

# hedef sutun -> kaynak sutun
ESLEME = {
    "saha": "saha",
    "sondaj": "sondaj",
    "derinlik_m": "derinlik",
    "spt_n": "spt_n",
    "yasu_derinligi_m": "yasu_derinligi",
    "birim_hacim_agirlik": "birim_hacim_agirlik",
    "pi": "PI",
    "kum_pct": "kum",
    "silt_pct": "silt",
    "kil_pct": "kil",
    "enerji_orani_pct": "enerji_orani",
    "uscs": "zemin_grubu",
    "iri_ince": "iri_ince",
}
SUTUNLAR = [
    "id", "kaynak", "saha", "sondaj", "derinlik_m", "spt_n",
    "yasu_derinligi_m", "birim_hacim_agirlik", "pi", "kum_pct", "silt_pct",
    "kil_pct", "enerji_orani_pct", "uscs", "iri_ince", "pi_eksik", "e_eksik",
    "gama_eksik", "sentetik", "test_mi", "fold",
]
BEKLENEN_BOS = {
    "spt_n": 0, "pi": 10, "enerji_orani_pct": 270, "birim_hacim_agirlik": 6,
    "uscs": 10, "iri_ince": 10, "kum_pct": 10, "silt_pct": 10, "kil_pct": 10,
}


def donustur():
    kaynak = pd.read_csv(GIRDI, encoding="utf-8")

    # spt_n kurali: karsilastirilabilir satirlarin hepsinde tutmali
    tam = kaynak.dropna(subset=["spt_n", "darbe_2", "darbe_3"])
    uyusmayan = tam[tam.spt_n != tam.darbe_2 + tam.darbe_3]
    assert len(uyusmayan) == 0, f"spt_n kurali tutmuyor: {len(uyusmayan)} satir"
    print(f"spt_n = darbe_2 + darbe_3: karsilastirilan {len(tam)}, "
          f"uyusmayan {len(uyusmayan)}")

    df = pd.DataFrame({hedef: kaynak[kay] for hedef, kay in ESLEME.items()})

    # tek istisna: KL0001 1.05 m
    m = (kaynak.sondaj == "KL0001") & (kaynak.derinlik == 1.05) \
        & kaynak.spt_n.isna()
    assert m.sum() == 1 and kaynak.loc[m, "darbe_ham"].iloc[0] == "16|16|9"
    df.loc[m, "spt_n"] = kaynak.loc[m, "darbe_2"] + kaynak.loc[m, "darbe_3"]

    # sira: sondaj icinde derinlige gore 1, 2, 3, ...
    sira = df.groupby("sondaj").derinlik_m.rank(method="first").astype(int)
    df["id"] = "TPE_" + df.saha + "_" + df.sondaj + "_" + sira.astype(str)
    df["kaynak"] = "taipei"
    df["sentetik"] = 0
    df["test_mi"] = 0
    # eksiklik bayraklari (deger doldurulmaz). PI = 0 ("NP") eksik sayilmaz.
    df["pi_eksik"] = df.pi.isna().astype(int)
    df["e_eksik"] = df.enerji_orani_pct.isna().astype(int)
    df["gama_eksik"] = df.birim_hacim_agirlik.isna().astype(int)
    # saha bazli 5 katli bolme (seed 42), ayrinti: taipei_bolme.py
    (skor1, atama1), (skor2, atama2) = taipei_bolme.bolme_bul(df)
    df["fold"] = df.saha.map(atama1).astype(int)
    taipei_bolme.bolme_yaz(df, atama1)
    print(f"secilen skor {skor1:.5f}, ikinci en iyi {skor2:.5f}")
    print(taipei_bolme.kat_tablosu(df, atama1).to_string())
    print("ikinci en iyi:")
    print(taipei_bolme.kat_tablosu(df, atama2).to_string())
    df = df[SUTUNLAR]
    df.to_csv(CIKTI, index=False, encoding="utf-8", lineterminator="\n")
    return df


def dogrula():
    df = pd.read_csv(CIKTI, encoding="utf-8")
    assert len(df) == 580, len(df)
    assert df.sondaj.nunique() == 31
    assert df.saha.nunique() == 13
    assert df.id.is_unique
    assert list(df.columns) == SUTUNLAR
    print(f"satir {len(df)}, sondaj {df.sondaj.nunique()}, "
          f"saha {df.saha.nunique()}, id benzersiz, sutun sirasi Tablo A")
    print("\nbos sayilari (bulunan / beklenen):")
    for s in df.columns:
        bos = int(df[s].isna().sum())
        b = BEKLENEN_BOS.get(s)
        if b is not None:
            assert bos == b, f"{s}: {bos} != {b}"
            print(f"  {s:<20} {bos:>4} / {b:<4} tamam")
        elif bos:
            print(f"  {s:<20} {bos:>4} / -")
    for s, b in (("pi_eksik", 10), ("e_eksik", 270), ("gama_eksik", 6)):
        assert set(df[s].unique()) <= {0, 1}, s
        assert int(df[s].sum()) == b, f"{s}: {int(df[s].sum())} != {b}"
        print(f"  {s} toplami {int(df[s].sum())} / {b} tamam")
    assert df.fold.notna().all() and set(df.fold) <= {0, 1, 2, 3, 4}
    assert (df.groupby("saha").fold.nunique() == 1).all()
    assert (df.groupby("sondaj").fold.nunique() == 1).all()
    assert set(df.groupby("fold").saha.nunique()) <= {2, 3}
    assert df.fold.nunique() == 5 and (df.test_mi == 0).all()
    print(f"\nPI = 0 satir: {int((df.pi == 0).sum())}")
    print(f"KL0001 1.05 m spt_n: "
          f"{df[(df.sondaj == 'KL0001') & (df.derinlik_m == 1.05)].spt_n.iloc[0]}")
    print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    donustur()
    dogrula()
