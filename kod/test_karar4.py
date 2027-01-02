"""karar4 testleri. python kod/test_karar4.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from karar4 import SINIFLAR4, karar4  # noqa: E402


def kil(z, cu, mv=1e-4, gama=19.0, N=20):
    return {"z": z, "tur": "ince", "gama": gama, "cu": cu, "mv": mv, "N60": N, "FC": 80, "pi": 25}


def kum(z, phi, N, Es=30000, gama=19.0, FC=5):
    return {"z": z, "tur": "iri", "gama": gama, "phi": phi, "Es": Es, "N60": N, "FC": FC, "pi": 0}


SERT = [kil(z, 150, mv=3e-5) for z in (1.5, 3, 4.5, 6, 7.5, 9, 10.5)]


def test_siniflar_sirali():
    assert SINIFLAR4 == ["yuzeysel", "radye", "radye+iyilestirme", "kazikli"]


def test_sert_kil_yuzeysel():
    c = karar4(SERT, q=60, D=1.0, yasu=None)
    assert c["sinif"] == "yuzeysel" and c["qa_tekil"] > 120, c


def test_yuk_artinca_radye_sonra_kazikli():
    # qa_tekil/2 < q <= qa_radye -> radye; q > qa_radye -> kazıklı
    c = karar4(SERT, q=60, D=1.0)
    q_r = (c["qa_tekil"] / 2 + c["qa_radye"]) / 2
    assert karar4(SERT, q=q_r, D=1.0)["sinif"] == "radye"
    assert karar4(SERT, q=c["qa_radye"] * 1.05, D=1.0)["sinif"] == "kazikli"


def test_oturma_sinirlar():
    # taşıma gücü yeterli ama çok sıkışabilir kil: oturma belirler
    yumusak = [kil(z, 150, mv=2e-3) for z in (1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 15, 20, 25, 30, 35)]
    c = karar4(yumusak, q=60, D=1.0)
    assert c["sinif"] == "kazikli" and any("oturması" in n for n in c["nedenler"]), c


def test_sivilasma():
    # su 1,5 m, gevşek temiz kum 3-9 m, altı sert kil: iyileştirme
    prof = [kil(1.5, 80)] + [kum(z, 30, 6) for z in (3, 4.5, 6, 7.5, 9)] + [kil(z, 150) for z in (10.5, 12, 15, 18, 21)]
    c = karar4(prof, q=50, D=1.0, yasu=1.5, amax_g=0.4, M=7.5)
    assert c["sinif"] == "radye+iyilestirme" and c["fs_min"] < 1.1 and c["sivi_derin"] == 9, c
    # aynı gevşek kum 18 m'ye iniyor: iyileştirme sınırının (15 m) altında -> kazıklı
    derin = [kil(1.5, 80)] + [kum(z, 30, 6) for z in (3, 6, 9, 12, 15, 18)] + [kil(21, 150)]
    assert karar4(derin, q=50, D=1.0, yasu=1.5, amax_g=0.4, M=7.5)["sinif"] == "kazikli"
    # deprem yoksa veya kum sıkıysa sıvılaşma yok
    assert karar4(prof, q=50, D=1.0, yasu=1.5)["fs_min"] is None
    siki = [kil(1.5, 80)] + [kum(z, 38, 40) for z in (3, 4.5, 6, 7.5, 9)] + [kil(z, 150) for z in (10.5, 12, 15)]
    c = karar4(siki, q=50, D=1.0, yasu=1.5, amax_g=0.4, M=7.5)
    assert c["fs_min"] > 1.1 and c["sinif"] != "radye+iyilestirme"
    # kil sıvılaşmaz
    assert karar4(SERT, q=60, D=1.0, yasu=0.5, amax_g=0.5, M=7.5)["fs_min"] is None


def test_karar3_ile_uyum():
    # sıvılaşma ve oturma sorun değilken sınıflar Karar 3 ile aynı eşiklere bağlıdır: yuzeysel <=> q <= qa_tekil / 2
    c = karar4(SERT, q=10, D=1.0)
    qa_t = c["qa_tekil"]
    assert karar4(SERT, q=qa_t / 2 - 1, D=1.0)["sinif"] == "yuzeysel"
    assert karar4(SERT, q=qa_t / 2 + 1, D=1.0)["sinif"] == "radye"


def test_hata():
    try:
        karar4([kil(1, 50)], q=50, D=3)
    except ValueError:
        return
    raise AssertionError


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f()
            print("OK", ad)
