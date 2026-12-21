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
  - N en cok 50 alinir (refu): N_kullanilan = min(spt_n, 50). Orijinal spt_n degismez.

Adim 5-6:
  n60 = min(spt_n, 50) * enerji_orani_kullanilan / 60
  sigma_v_kpa: etkin dusey gerilme, z = derinlik_m (SPT araliginin baslangici).
      Her sondajda numuneler derinlige gore siralanir. Yuzeyden ilk numuneye kadar ilk
      numunenin gama_kullanilan degeri, sonraki her katman icin USTTEKI numunenin degeri
      kullanilir; toplam gerilme katman katman toplanir. Yeralti suyunun altinda
      9,81 * (z - yasu_derinligi_m) cikarilir (yasu sondaj basina tek deger, hic bos degil).
Adim 7:
  n1_70 = CN * min(spt_n, 50) * enerji_orani_kullanilan / 70, CN = min(sqrt(98 / sigma_v_kpa), 1,7).
      Referans gerilme 98 kPa: Hatanaka-Uchida (1996) N1'i 98 kPa (1 kgf/cm2) icin Liao-Whitman
      denklemiyle normalize eder (yol haritasindaki 100 kPa onerisi buna gore duzeltildi, fark ~%1).
      1,7 tavani ve ER/70 yol haritasi onerisidir; Hatanaka-Uchida ozetinde yer almaz.
Adim 8:
  Cikti: veri/islenmis/asama1_hazir.csv (580 satir; Tablo A'nin 21 sutunu birebir + 5 yeni sutun:
  enerji_orani_kullanilan, gama_kullanilan, n60, sigma_v_kpa, n1_70). Yeni sutunlar 6 ondalik
  basamaga yuvarlanir (dosya platformdan bagimsiz ayni cikar). Betik iki kez calisinca ayni dosyayi verir.
"""

from pathlib import Path

import numpy as np
import pandas as pd

GAMA_SU = 9.81   # kN/m3, suyun birim hacim agirligi
N_UST = 50       # refu siniri
P_REF = 98.0     # kPa (1 kgf/cm2): Hatanaka-Uchida 1996, N1 bu gerilmeye normalize edilir (Liao-Whitman 1986)
CN_UST = 1.7     # CN tavani (NCEER/Youd vd. 2001 uygulamasi; Hatanaka-Uchida ozetinde yok)
ER_REF = 70.0    # enerji orani referansi, yuzde (yol haritasi onerisi)

KOK = Path(__file__).resolve().parents[1]
GIRDI = KOK / "veri" / "islenmis" / "asama1_taipei.csv"
CIKTI = KOK / "veri" / "islenmis" / "asama1_hazir.csv"
YENI_SUTUNLAR = ["enerji_orani_kullanilan", "gama_kullanilan", "n60", "sigma_v_kpa", "n1_70"]
ONDALIK = 6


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


def n60_hesapla(df, enerji):
    return np.minimum(df["spt_n"], N_UST) * enerji / 60.0


def sigma_v_hesapla(df, gama):
    """Katman katman etkin dusey gerilme (kPa). Satir sirasi korunur."""
    sonuc = pd.Series(np.nan, index=df.index)
    for _, g in df.groupby("sondaj"):
        g = g.sort_values("derinlik_m")
        z = g["derinlik_m"].to_numpy()
        gm = gama.loc[g.index].to_numpy()
        zw = g["yasu_derinligi_m"].to_numpy()[0]
        # katman i: (z[i-1], z[i]); gama: ilk katman icin gm[0], sonrasi icin ustteki numune gm[i-1]
        katman_gama = np.concatenate(([gm[0]], gm[:-1]))
        katman_ust = np.concatenate(([0.0], z[:-1]))
        toplam = np.cumsum(katman_gama * (z - katman_ust))
        su_basinci = GAMA_SU * np.maximum(z - zw, 0.0)
        sonuc.loc[g.index] = toplam - su_basinci
    return sonuc


def n1_70_hesapla(df, enerji, sigma_v):
    """n1_70 = CN * min(N,50) * ER / 70 ; CN = min(sqrt(P_REF / sigma_v), CN_UST)."""
    cn = np.minimum(np.sqrt(P_REF / sigma_v), CN_UST)
    return cn * np.minimum(df["spt_n"], N_UST) * enerji / ER_REF, cn


def hazirla(df):
    cikti = df.copy()
    cikti["enerji_orani_kullanilan"], e_bos = enerji_doldur(df)
    cikti["gama_kullanilan"], gama_kural = gama_doldur(df)
    cikti["n60"] = n60_hesapla(cikti, cikti["enerji_orani_kullanilan"])
    cikti["sigma_v_kpa"] = sigma_v_hesapla(cikti, cikti["gama_kullanilan"])
    cikti["n1_70"], _ = n1_70_hesapla(cikti, cikti["enerji_orani_kullanilan"], cikti["sigma_v_kpa"])
    return cikti, e_bos, gama_kural


def yaz(df, cikti, yol=CIKTI):
    """Orijinal 21 sutun + 5 yeni sutun. Satir sirasi ve orijinal sutunlar degismez.

    Orijinal sutunlar girdi dosyasindan METIN olarak alinip aynen yazilir (sayiya cevrilmez);
    boylece pandas surumunun ondalik okuma/yazma farki orijinal hucreleri degistiremez.
    Yeni sutunlar 6 ondalik basamaga yuvarlanip repr ile yazilir.
    """
    assert len(cikti) == len(df) == 580, f"satir sayisi beklenen 580 degil: {len(cikti)}"
    assert list(cikti.columns) == list(df.columns) + YENI_SUTUNLAR, "sutun sirasi beklenenden farkli"
    son = pd.read_csv(GIRDI, dtype=str, keep_default_na=False)
    assert list(son.columns) == list(df.columns) and len(son) == len(df)
    for c in YENI_SUTUNLAR:
        son[c] = cikti[c].round(ONDALIK).map(lambda x: repr(float(x)))
    son.to_csv(yol, index=False, lineterminator="\n")
    return son


def rapor(df, cikti, e_bos, gama_kural):
    print(f"satir: {len(cikti)} (girdi {len(df)})")
    print(f"enerji orani: olculmus {int((~e_bos).sum())}, doldurulan {int(e_bos.sum())} "
          f"(e_eksik toplami {int(df['e_eksik'].sum())}), kalan bos {int(cikti['enerji_orani_kullanilan'].isna().sum())}")
    print("gama kurali:", gama_kural.value_counts().to_dict(),
          f"(gama_eksik toplami {int(df['gama_eksik'].sum())}), kalan bos {int(cikti['gama_kullanilan'].isna().sum())}")
    print("e_eksik ile doldurulan ayni mi:", bool((df["e_eksik"].eq(1) == e_bos).all()))
    print("gama_eksik ile doldurulan ayni mi:", bool((df["gama_eksik"].eq(1) == (gama_kural != "olculmus")).all()))
    print(f"n60: min {cikti['n60'].min():.2f}, medyan {cikti['n60'].median():.2f}, maks {cikti['n60'].max():.2f}, bos {int(cikti['n60'].isna().sum())}")
    sv = cikti["sigma_v_kpa"]
    print(f"sigma_v_kpa: min {sv.min():.2f}, medyan {sv.median():.2f}, maks {sv.max():.2f}, bos {int(sv.isna().sum())}, <=0: {int((sv <= 0).sum())}")
    artan = all(g.sort_values("derinlik_m")["sigma_v_kpa"].is_monotonic_increasing for _, g in cikti.groupby("sondaj"))
    print("her sondajda sigma_v derinlikle artiyor mu:", artan)
    n1 = cikti["n1_70"]
    _, cn = n1_70_hesapla(cikti, cikti["enerji_orani_kullanilan"], sv)
    print(f"n1_70: min {n1.min():.2f}, medyan {n1.median():.2f}, maks {n1.max():.2f}, bos {int(n1.isna().sum())}; CN tavana takilan satir: {int((cn >= CN_UST).sum())}")
    print("olculen degerler degisti mi:",
          bool((cikti.loc[~e_bos, "enerji_orani_kullanilan"] != df.loc[~e_bos, "enerji_orani_pct"]).any()))


if __name__ == "__main__":
    df = oku()
    cikti, e_bos, gama_kural = hazirla(df)
    rapor(df, cikti, e_bos, gama_kural)
    yaz(df, cikti)
    print(f"yazildi: {CIKTI.relative_to(KOK)} ({len(cikti)} satir, {len(cikti.columns)} sutun)")
