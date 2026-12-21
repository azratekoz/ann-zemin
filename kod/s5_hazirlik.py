"""S5: asama1_taipei.csv -> eksik enerji orani ve gamma doldurma (Faz 3, Kisi 1).

Bu adimda uretilenler (Adim 3-4):
  enerji_orani_kullanilan: olculmusse kendisi, degilse ayni sahanin olculmus satirlarinin medyani.
  gama_kullanilan: sirayla (1) olculmusse kendisi, (2) ayni USCS kodunun olculmus
      satirlarinin medyani, (3) USCS de bossa ayni sahanin olculmus satirlarinin medyani.
      3. kural yol haritasina ek bir yedektir (USCS bos 6 satirda 2. kural calismaz).

Kurallar:
  - Medyanlar yalnizca OLCULMUS degerlerden hesaplanir (doldurulan deger medyana girmez).
  - Orijinal sutunlar degismez; doldurulan hucreler e_eksik ve gama_eksik bayraklarindan gorulur.
  - PI doldurulmaz. 580 satir korunur, siralama degismez.
Sonraki adimlar (n60, sigma_v_kpa, n1_70, cikti dosyasi) ayni betige eklenecek.
"""

from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parents[1]
GIRDI = KOK / "veri" / "islenmis" / "asama1_taipei.csv"


def oku(yol=GIRDI):
    return pd.read_csv(yol)


def enerji_doldur(df):
    """enerji_orani_kullanilan ekler. Sahanin olculmus satirlarinin medyani yedek."""
    saha_medyan = df.groupby("saha")["enerji_orani_pct"].median()
    if saha_medyan.isna().any():
        bos = list(saha_medyan[saha_medyan.isna()].index)
        raise ValueError(f"saha tamamen bos, enerji orani doldurulamaz: {bos}")
    yedek = df["saha"].map(saha_medyan)
    kullanilan = df["enerji_orani_pct"].where(df["enerji_orani_pct"].notna(), yedek)
    return kullanilan, df["enerji_orani_pct"].isna()


def gama_doldur(df):
    """gama_kullanilan ekler. Donus: (deger, hangi kural) ; kural: olculmus / uscs / saha."""
    olculen = df["birim_hacim_agirlik"]
    uscs_medyan = df.groupby("uscs")["birim_hacim_agirlik"].median()  # NaN uscs gruplanmaz
    saha_medyan = df.groupby("saha")["birim_hacim_agirlik"].median()
    if saha_medyan.isna().any():
        raise ValueError("saha tamamen bos, gama yedegi hesaplanamaz")
    uscs_yedek = df["uscs"].map(uscs_medyan)
    saha_yedek = df["saha"].map(saha_medyan)

    deger = olculen.copy()
    kural = pd.Series("olculmus", index=df.index)
    bos = olculen.isna()

    k2 = bos & uscs_yedek.notna()
    deger[k2] = uscs_yedek[k2]
    kural[k2] = "uscs"

    k3 = bos & ~k2
    deger[k3] = saha_yedek[k3]
    kural[k3] = "saha"
    return deger, kural


def hazirla(df):
    cikti = df.copy()
    cikti["enerji_orani_kullanilan"], e_bos = enerji_doldur(df)
    cikti["gama_kullanilan"], gama_kural = gama_doldur(df)
    return cikti, e_bos, gama_kural


def rapor(df, cikti, e_bos, gama_kural):
    print(f"satir: {len(cikti)} (girdi {len(df)})")
    print(f"enerji orani: olculmus {int((~e_bos).sum())}, doldurulan {int(e_bos.sum())} "
          f"(e_eksik toplami {int(df['e_eksik'].sum())}), kalan bos {int(cikti['enerji_orani_kullanilan'].isna().sum())}")
    print("gama kurali:", gama_kural.value_counts().to_dict(),
          f"(gama_eksik toplami {int(df['gama_eksik'].sum())}), kalan bos {int(cikti['gama_kullanilan'].isna().sum())}")
    print("e_eksik ile doldurulan ayni mi:", bool((df["e_eksik"].eq(1) == e_bos).all()))
    print("gama_eksik ile doldurulan ayni mi:", bool((df["gama_eksik"].eq(1) == (gama_kural != "olculmus")).all()))
    print("olculen degerler degisti mi:",
          bool((cikti.loc[~e_bos, "enerji_orani_kullanilan"] != df.loc[~e_bos, "enerji_orani_pct"]).any()))


if __name__ == "__main__":
    df = oku()
    cikti, e_bos, gama_kural = hazirla(df)
    rapor(df, cikti, e_bos, gama_kural)
