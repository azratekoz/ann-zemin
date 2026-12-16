"""veri/islenmis/taipei_spt.csv dosyasini uretir ve dogrular.

derinlik = SPT araliginin BASLANGICI. Temizlik yalnizca sunlardir:
PI "NP" -> 0; N1-N3 ve N sayiya cevrilemiyorsa bos. Gerisi ham kalir.
"""

from pathlib import Path

import pandas as pd

from taipei_okuyucu import (
    blok_bul,
    gwl_bul,
    sayfa_ac,
    sayfa_listesi,
    veri_satirlari,
)

KOK = Path(__file__).resolve().parents[1]
HAM = KOK / "veri" / "ham" / "taipei"
CIKTI = KOK / "veri" / "islenmis" / "taipei_spt.csv"

# ankara_test.csv basligindaki sira (veri_sozlugu.md'nin 20 sutunu dahil).
# Ankara'ya ozgu w, cu_uu, phi_uu, lab_numune Taipei'de yok, alinmadi.
ORTAK_SUTUNLAR = [
    "kaynak", "saha", "sondaj", "derinlik", "spt_n",
    "darbe_1", "darbe_2", "darbe_3", "n60", "yasu_derinligi", "zemin_grubu",
    "iri_ince", "LL", "PL", "PI", "birim_hacim_agirlik", "temel_genislik",
    "temel_derinlik", "phi", "qu", "temel_tipi", "test_mi", "sentetik",
    "ince_yuzde",
]
TAIPEI_SUTUNLARI = [
    "derinlik_bitis", "darbe_ham", "cakil", "kum", "silt", "kil",
    "enerji_orani",
]
# satirlarda doldurulmayanlar (n60, LL, PL, qu vb.) bos yazilir
SUTUNLAR = ORTAK_SUTUNLAR + TAIPEI_SUTUNLARI
ANAHTAR = ["saha", "sondaj", "derinlik"]
IRI_INCE = {"G": "iri", "S": "iri", "M": "ince", "C": "ince"}
BEKLENEN_BOS = {
    "spt_n": 1, "zemin_grubu": 10, "birim_hacim_agirlik": 6,
    "kum": 10, "silt": 10, "kil": 10, "enerji_orani": 270,
}


def sayi(deger):
    """Sayi ya da sayiya cevrilebilen metin; degilse None."""
    if deger is None:
        return None
    if isinstance(deger, (int, float)):
        return deger
    try:
        return float(str(deger).strip())
    except ValueError:
        return None


def ham_sayi(deger, yer):
    """Temizlik kurali olmayan sayisal alan: beklenmedik metinde durur."""
    if deger is None or isinstance(deger, (int, float)):
        return deger
    raise ValueError(f"{yer}: sayi bekleniyordu: {deger!r}")


def darbe_metni(n1, n2, n3):
    """Ham N1|N2|N3. Bos hucre bos parca olur; ucu de bossa None."""
    parcalar = ["" if d is None else str(d) for d in (n1, n2, n3)]
    return "|".join(parcalar) if any(parcalar) else None


def satirlari_oku():
    satirlar, kitaplar = [], {}
    for dosya, ad in sayfa_listesi(HAM):
        if dosya not in kitaplar:
            kitaplar[dosya] = sayfa_ac(dosya)
        sayfa = kitaplar[dosya][ad]
        blok, gwl = blok_bul(sayfa), gwl_bul(sayfa)
        if blok.sorunlar or blok.eslenemeyen or gwl is None:
            raise ValueError(f"{ad}: blok ya da GWL okunamadi: {blok.sorunlar}")
        yasu = ham_sayi(gwl.deger, f"{ad} GWL")

        for no in veri_satirlari(sayfa, blok, gwl):
            h = {a: sayfa.cell(no, s).value for a, s in blok.sutunlar.items()}
            yer = f"{ad} satir {no}"

            def al(alan):
                return ham_sayi(h[alan], f"{yer} {alan}")

            pi = 0 if str(h["pi"]).strip() == "NP" else al("pi")
            silt, kil = al("silt"), al("kil")
            uscs = h["uscs"]
            satirlar.append({
                "kaynak": "taipei",
                "saha": dosya.stem,
                "sondaj": ad,
                "derinlik": al("derinlik_bas"),
                "derinlik_bitis": al("derinlik_bit"),
                "darbe_1": sayi(h["n1"]),
                "darbe_2": sayi(h["n2"]),
                "darbe_3": sayi(h["n3"]),
                "darbe_ham": darbe_metni(h["n1"], h["n2"], h["n3"]),
                "spt_n": sayi(h["n"]),
                "PI": pi,
                "birim_hacim_agirlik": al("birim_hacim_agirlik"),
                "zemin_grubu": uscs,
                "cakil": al("cakil"),
                "kum": al("kum"),
                "silt": silt,
                "kil": kil,
                # biri bossa toplam da bos (kayan nokta artigi yuvarlanir)
                "ince_yuzde": None if silt is None or kil is None
                else round(silt + kil, 6),
                "enerji_orani": al("enerji_orani"),
                "yasu_derinligi": yasu,
                "iri_ince": IRI_INCE.get(uscs[0]) if uscs else None,
                "test_mi": 0,
                "sentetik": 0,
            })
    return satirlar


def uret():
    df = pd.DataFrame(satirlari_oku(), columns=SUTUNLAR)
    for sutun in ("darbe_1", "darbe_2", "darbe_3"):
        df[sutun] = df[sutun].astype("Int64")  # tam sayi degilse hata verir
    df.to_csv(CIKTI, index=False, encoding="utf-8", lineterminator="\n")


def dogrula():
    """Yazilan CSV'yi geri okuyup kontrol eder."""
    df = pd.read_csv(CIKTI, encoding="utf-8")
    print(f"satir {len(df)} (580), sondaj {df.sondaj.nunique()} (31), "
          f"saha {df.saha.nunique()} (13)")

    print("\nbos sayilari (bulunan / beklenen):")
    for sutun in df.columns:
        bos = int(df[sutun].isna().sum())
        beklenen = BEKLENEN_BOS.get(sutun)
        if beklenen is not None:
            durum = "tamam" if bos == beklenen else "TUTMUYOR"
            print(f"  {sutun:<20} {bos:>4} / {beklenen:<4} {durum}")
        elif bos:
            print(f"  {sutun:<20} {bos:>4} / -")
    tek = df.silt.isna() != df.kil.isna()
    print(f"silt/kil'den yalnizca biri bos: {int(tek.sum())}")

    uzunluk = df.derinlik_bitis - df.derinlik
    print(f"\nderinlik_bitis <= derinlik: {int((uzunluk <= 0).sum())}")
    print(f"aralik uzunlugu (m): ortalama {uzunluk.mean():.4f}, "
          f"en kisa {uzunluk.min():.2f}, en uzun {uzunluk.max():.2f}")

    tam = df.dropna(subset=["spt_n", "darbe_2", "darbe_3"])
    fark = tam[tam.spt_n != tam.darbe_2 + tam.darbe_3]
    print(f"\nspt_n = darbe_2 + darbe_3: karsilastirilan {len(tam)}, "
          f"uyusmayan {len(fark)}, karsilastirilamayan {len(df) - len(tam)}")
    sutunlar = ANAHTAR + ["darbe_1", "darbe_2", "darbe_3", "spt_n"]
    if len(fark):
        print(fark[sutunlar].to_string(index=False))

    cok = df.groupby("sondaj").yasu_derinligi.nunique(dropna=False)
    print(f"\nyasu_derinligi tek deger olmayan sondaj: {int((cok != 1).sum())}")
    print(f"(saha, sondaj, derinlik) tekrari: {int(df.duplicated(ANAHTAR).sum())}")

    print(f"\nzemin_grubu: {df.zemin_grubu.value_counts().to_dict()}")
    harf = df.zemin_grubu.dropna().str[0]
    print(f"G/S/M/C disinda ilk harf: {sorted(set(harf) - set(IRI_INCE)) or 'yok'}")
    print(f"iri_ince: {df.iri_ince.value_counts(dropna=False).to_dict()}")
    print(f"PI = 0 satir: {int((df.PI == 0).sum())}, PI bos: {int(df.PI.isna().sum())}")
    print(f"enerji_orani araligi: {df.enerji_orani.min()} - {df.enerji_orani.max()}")
    bos_er = df[df.enerji_orani.isna()].sondaj.nunique()
    print(f"enerji_orani bos olan sondaj sayisi: {bos_er}")


if __name__ == "__main__":
    uret()
    dogrula()
