"""Taipei SPT xlsx dosyalarinin yapisini okur (salt okunur).

Sutun harfleri sabit degildir: her sey baslik metnine gore bulunur.
Degerler temizlenmez, donusturulmez; ham halleriyle kalir.
"""

from dataclasses import dataclass
from pathlib import Path

import openpyxl

BEKLENEN_DOSYA = 13
BEKLENEN_SAYFA = 31

BASLIK_SATIRI = 2
ILK_VERI_SATIRI = 3

# alan adi -> kabul edilen basliklar (normalize edilmis halde)
BASLIKLAR = {
    "sample": ("sample",),
    "derinlik": ("rangofdepth(m)", "rangeofdepth(m)"),
    "n1": ("n1",),
    "n2": ("n2",),
    "n3": ("n3",),
    "n": ("n",),
    "pi": ("pi",),
    "birim_hacim_agirlik": ("unitweight(kn/m3)",),
    "uscs": ("uscs",),
    "cakil": ("grav.",),
    "kum": ("sand",),
    "silt": ("silt",),
    "kil": ("clay",),
    "enerji_orani": ("energyratio", "energyratio(%)"),
}


@dataclass
class Blok:
    """Bir sayfadaki SPT blogu. Sutunlar 1 tabanli numaradir."""

    baslik_satiri: int
    ilk_sutun: int
    son_sutun: int
    sutunlar: dict  # alan -> sutun no; derinlik: derinlik_bas, derinlik_bit
    eslenemeyen: list  # (hucre, baslik metni)
    sorunlar: list


@dataclass
class Gwl:
    etiket_hucresi: str
    etiket_satiri: int
    etiket_sutunu: int
    deger_hucresi: str
    deger: object  # hucredeki ham deger


def normalize(metin):
    """Buyuk/kucuk harf, bosluk ve satir sonu farklarini yok sayar."""
    if metin is None:
        return ""
    return "".join(str(metin).split()).casefold()


def sayfa_ac(dosya):
    """Calisma kitabini acar. Birlesik hucreler icin read_only kullanilmaz."""
    return openpyxl.load_workbook(dosya, data_only=True)


def sayfa_listesi(klasor):
    """(dosya yolu, sayfa adi) ciftleri. Sayilar tutmazsa ValueError."""
    dosyalar = sorted(Path(klasor).glob("*.xlsx"))
    dosyalar = [d for d in dosyalar if not d.name.startswith("~$")]  # Excel kilidi

    ciftler = []
    for dosya in dosyalar:
        kitap = openpyxl.load_workbook(dosya, read_only=True)
        ciftler.extend((dosya, ad) for ad in kitap.sheetnames)
        kitap.close()

    if len(dosyalar) != BEKLENEN_DOSYA or len(ciftler) != BEKLENEN_SAYFA:
        raise ValueError(
            f"{BEKLENEN_DOSYA} dosya / {BEKLENEN_SAYFA} sayfa bekleniyordu, "
            f"{len(dosyalar)} dosya / {len(ciftler)} sayfa bulundu: {klasor}"
        )
    return ciftler


def _birlesik_aralik(sayfa, satir, sutun):
    """Hucreyi kapsayan birlesik araligin (ilk, son) sutunu; yoksa kendisi."""
    for aralik in sayfa.merged_cells.ranges:
        if (aralik.min_row <= satir <= aralik.max_row
                and aralik.min_col <= sutun <= aralik.max_col):
            return aralik.min_col, aralik.max_col
    return sutun, sutun


def blok_bul(sayfa):
    """SPT blogunu "Sample" basligindan baslayarak bulur.

    Blok, basliksiz ve birlesik olmayan ilk sutunda biter.
    """
    ornek_sutunlari = [
        h.column for h in sayfa[BASLIK_SATIRI]
        if normalize(h.value) in BASLIKLAR["sample"]
    ]
    if len(ornek_sutunlari) != 1:
        raise ValueError(
            f"{sayfa.title}: {BASLIK_SATIRI}. satirda tek 'Sample' basligi "
            f"bekleniyordu, {len(ornek_sutunlari)} bulundu"
        )

    ilk = ornek_sutunlari[0]
    sutunlar, eslenemeyen, sorunlar = {}, [], []
    sutun = ilk
    while True:
        hucre = sayfa.cell(BASLIK_SATIRI, sutun)
        if not normalize(hucre.value):
            break
        sol, sag = _birlesik_aralik(sayfa, BASLIK_SATIRI, sutun)
        alan = next(
            (a for a, adlar in BASLIKLAR.items() if normalize(hucre.value) in adlar),
            None,
        )
        if alan is None:
            eslenemeyen.append((hucre.coordinate, str(hucre.value)))
        elif alan == "derinlik":
            if sag - sol != 1:
                sorunlar.append(
                    f"derinlik basligi {hucre.coordinate} iki sutunu kapsamiyor"
                )
            else:
                sutunlar["derinlik_bas"], sutunlar["derinlik_bit"] = sol, sag
        elif alan in sutunlar:
            sorunlar.append(f"'{alan}' basligi birden fazla: {hucre.coordinate}")
        else:
            sutunlar[alan] = sutun
        sutun = sag + 1
    son = sutun - 1

    beklenen = (set(BASLIKLAR) - {"derinlik"}) | {"derinlik_bas", "derinlik_bit"}
    eksik = sorted(beklenen - set(sutunlar))
    if eksik:
        sorunlar.append("eksik alan: " + ", ".join(eksik))

    # 1. satirdaki birlesik "SPT" basligi ile capraz kontrol
    if normalize(sayfa.cell(1, ilk).value) != "spt":
        sorunlar.append("1. satirda Sample sutununun ustunde 'SPT' yok")
    elif _birlesik_aralik(sayfa, 1, ilk) != (ilk, son):
        sorunlar.append("1. satirdaki 'SPT' araligi bulunan blokla ayni degil")

    return Blok(BASLIK_SATIRI, ilk, son, sutunlar, eslenemeyen, sorunlar)


def gwl_bul(sayfa):
    """"GWL(m)" yazan hucreyi metne gore arar; deger bir alt hucrededir.

    Bulunamazsa None; birden fazlaysa ValueError.
    """
    etiketler = [
        h for satir in sayfa.iter_rows() for h in satir
        if normalize(h.value) == "gwl(m)"
    ]
    if not etiketler:
        return None
    if len(etiketler) > 1:
        adresler = ", ".join(h.coordinate for h in etiketler)
        raise ValueError(f"{sayfa.title}: birden fazla GWL(m): {adresler}")

    etiket = etiketler[0]
    deger = sayfa.cell(etiket.row + 1, etiket.column)
    return Gwl(etiket.coordinate, etiket.row, etiket.column,
               deger.coordinate, deger.value)


def veri_satirlari(sayfa, blok, gwl):
    """3. satirdan GWL yazisina kadar, SPT blogu bos olmayan satir numaralari."""
    return [
        satir for satir in range(ILK_VERI_SATIRI, gwl.etiket_satiri)
        if any(
            normalize(sayfa.cell(satir, s).value)
            for s in range(blok.ilk_sutun, blok.son_sutun + 1)
        )
    ]
