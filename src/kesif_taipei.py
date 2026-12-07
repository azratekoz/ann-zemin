"""31 Taipei sondaj sayfasinin yapisini terminale yazar. Dosya uretmez."""

import re
from pathlib import Path

from openpyxl.utils import get_column_letter

from taipei_okuyucu import (
    BEKLENEN_SAYFA,
    ILK_VERI_SATIRI,
    blok_bul,
    gwl_bul,
    sayfa_ac,
    sayfa_listesi,
    veri_satirlari,
)

KLASOR = Path(__file__).resolve().parents[1] / "veri" / "ham" / "taipei"
BEKLENEN_SATIR = 580


def yapi_sorunlari(sayfa, blok, gwl, satirlar):
    """Satir sinirinin ve derinlik sutunlarinin supheli yerleri."""
    sorunlar = []
    if not satirlar:
        return ["veri satiri yok"]

    atlanan = set(range(ILK_VERI_SATIRI, satirlar[-1] + 1)) - set(satirlar)
    if atlanan:
        sorunlar.append(f"verinin icinde bos satir: {sorted(atlanan)}")

    onceki_no, onceki_bas = 0, None
    for satir in satirlar:
        ornek = sayfa.cell(satir, blok.sutunlar["sample"]).value
        bas = sayfa.cell(satir, blok.sutunlar["derinlik_bas"]).value
        bit = sayfa.cell(satir, blok.sutunlar["derinlik_bit"]).value

        eslesme = re.fullmatch(r"\s*S-(\d+)\s*", str(ornek))
        if not eslesme:
            sorunlar.append(f"{satir}. satir: Sample beklenmedik: {ornek!r}")
        else:
            no = int(eslesme.group(1))
            if no != onceki_no + 1:
                sorunlar.append(f"{satir}. satir: S-{onceki_no} sonrasi S-{no}")
            onceki_no = no

        if not all(isinstance(d, (int, float)) for d in (bas, bit)):
            sorunlar.append(f"{satir}. satir: derinlik sayi degil: {bas!r}, {bit!r}")
            continue
        if bit <= bas:
            sorunlar.append(f"{satir}. satir: bitis <= baslangic: {bas}, {bit}")
        if onceki_bas is not None and bas <= onceki_bas:
            sorunlar.append(f"{satir}. satir: derinlik artmiyor: {onceki_bas} -> {bas}")
        onceki_bas = bas

    # GWL degerinin altinda blokta baska veri kalmamali
    for satir in range(gwl.etiket_satiri + 2, sayfa.max_row + 1):
        for sutun in range(blok.ilk_sutun, blok.son_sutun + 1):
            hucre = sayfa.cell(satir, sutun)
            if hucre.value not in (None, ""):
                sorunlar.append(f"GWL altinda veri: {hucre.coordinate}={hucre.value!r}")

    if not isinstance(gwl.deger, (int, float)):
        sorunlar.append(f"GWL degeri sayi degil: {gwl.deger!r}")
    if gwl.etiket_sutunu != blok.sutunlar["sample"]:
        sorunlar.append(f"GWL Sample sutununda degil: {gwl.etiket_hucresi}")
    return sorunlar


def main():
    ciftler = sayfa_listesi(KLASOR)
    bicim = "{:<8} {:<7} {:<6} {:<6} {:<8} {:>3} {:>3} {:>5}  {:<10} {:<5} {}"
    print(bicim.format("dosya", "sayfa", "Sample", "baslik", "der.b/b",
                       "ilk", "son", "satir", "GWL hucre", "GWL", "eslenemeyen"))

    toplam, gwl_sayisi, sorunlu = 0, 0, {}
    kitaplar = {}
    for dosya, ad in ciftler:
        if dosya not in kitaplar:
            kitaplar[dosya] = sayfa_ac(dosya)
        sayfa = kitaplar[dosya][ad]

        try:
            blok = blok_bul(sayfa)
            gwl = gwl_bul(sayfa)
        except ValueError as hata:
            sorunlu[ad] = [str(hata)]
            continue
        if gwl is None:
            sorunlu[ad] = blok.sorunlar + ["GWL(m) bulunamadi, satir siniri yok"]
            continue
        gwl_sayisi += 1

        gerekli = {"sample", "derinlik_bas", "derinlik_bit"}
        if not gerekli <= set(blok.sutunlar):
            sorunlu[ad] = blok.sorunlar
            continue

        satirlar = veri_satirlari(sayfa, blok, gwl)
        toplam += len(satirlar)
        sorunlar = blok.sorunlar + yapi_sorunlari(sayfa, blok, gwl, satirlar)
        if sorunlar:
            sorunlu[ad] = sorunlar

        harf = get_column_letter
        print(bicim.format(
            dosya.name, ad, harf(blok.sutunlar["sample"]), blok.baslik_satiri,
            harf(blok.sutunlar["derinlik_bas"]) + "/"
            + harf(blok.sutunlar["derinlik_bit"]),
            satirlar[0] if satirlar else "-", satirlar[-1] if satirlar else "-",
            len(satirlar), f"{gwl.etiket_hucresi}>{gwl.deger_hucresi}",
            str(gwl.deger),
            ", ".join(f"{h}={m!r}" for h, m in blok.eslenemeyen) or "-",
        ))

    print()
    print(f"sondaj sayisi : {len(ciftler)} (beklenen {BEKLENEN_SAYFA})")
    print(f"veri satiri   : {toplam} (beklenen {BEKLENEN_SATIR}, "
          f"fark {toplam - BEKLENEN_SATIR:+d})")
    print(f"GWL bulunan   : {gwl_sayisi}/{len(ciftler)}")
    print(f"sorunlu sayfa : {len(sorunlu)}")
    for ad, sorunlar in sorunlu.items():
        for sorun in sorunlar:
            print(f"  {ad}: {sorun}")


if __name__ == "__main__":
    main()
