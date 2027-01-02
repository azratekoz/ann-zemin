"""Sayfanın (demo/index.html) tablo ve log okuma kuralları genel mi?
Testlerde gerçek rapor yoktur: başlık yazımı, sütun sırası, birim ve log düzeni rastgele üretilir.
Çalıştırma: python kod/test_sayfa_okuma.py [index.html]   (node gerekir)
"""
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SAYFA = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].endswith(".html") else KOK / "demo" / "index.html"

JS = r"""
const fs=require('fs'),s=fs.readFileSync(process.argv[1],'utf8'),al=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b));
const F=new Function(al('/*OKU*/','/*OKU SON*/')+al('/*BELGE*/','/*BELGE SON*/')+
  ';return{rolleriKoy,satirlariOku,sptAdayi,sptMesaji,logOku,loglariBirlestir,logKatman}')();
const c=JSON.parse(fs.readFileSync(0,'utf8'));
const tablo=t=>({s:1,ad:'SK-1',basliklar:t.b,satirlar:t.v,rol:F.rolleriKoy(t.b,t.v),mer:[]});
process.stdout.write(JSON.stringify(c.map(x=>{
  if(x.is==='rol')return F.rolleriKoy(x.b,x.v);
  if(x.is==='oku')return F.satirlariOku([tablo(x)],()=>'x').sondaj;
  if(x.is==='aday')return F.sptAdayi(tablo(x));
  if(x.is==='mesaj')return F.sptMesaji(x.sayfalar);
  if(x.is==='katman')return F.logKatman(x.kat,y=>y/x.olcek,1);
  const L=x.sayfalar.map((p,i)=>{const l=F.logOku(p,[],i+1);return l&&{s:i+1,ad:l.ad,satir:l.satir,katman:[]}});
  return L.some(l=>!l)?null:F.loglariBirlestir(L).map(b=>({ad:b.ad,satir:b.sayfa.flatMap(l=>l.satir)}))})));
"""


def sayfada(isler):
    p = subprocess.run(["node", "-e", JS, str(SAYFA)], input=json.dumps(isler), capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-800:]
    return json.loads(p.stdout)


def tr(x, hane=2):
    return f"{x:.{hane}f}".replace(".", ",")


BASLIK = {
    "z": ["Derinlik (m)", "DERİNLİK", "Depth (m)", "Numune Derinliği"],
    "n": ["N", "N30", "SPT N", "SPT-N", "N değeri", "N value"],
    "d1": ["0-15", "0 - 15 cm"], "d2": ["15-30", "15 - 30 cm"], "d3": ["30-45", "30 - 45 cm"],
    "zemin": ["Zemin Sınıfı", "USCS", "Zemin Grubu", "Soil Class", "Sınıfı"],
    "ll": ["LL", "Likit Limit (%)", "Liquid Limit"], "pl": ["PL", "Plastik Limit (%)", "Plastic Limit"],
    "pi": ["PI", "Plastisite İndisi (%)", "Plasticity Index"],
}
BIRIM = [("Birim Hacim Ağırlık (kN/m³)", 1, 2), ("Unit Weight (kN/m3)", 1, 2), ("Birim Hacim Ağırlık (t/m³)", 9.81, 3),
         ("Birim Hacim Ağırlık (gr/cm³)", 9.81, 3), ("Birim Hacim Ağırlık (g/cm3)", 9.81, 3),
         ("Birim Hacim Ağırlık (kg/m³)", 0.00981, 0), ("Birim Hacim Ağırlık (kg/cm³)", 9810, 6)]


def test_baslik_sira_birim():
    """Başlık yazımı, sütun sırası ve birim ne olursa olsun aynı değerler okunur."""
    r, isler, bek = random.Random(1), [], []
    for _ in range(400):
        sut = ["z", "zemin", "ll", "pl", "pi", "g"] + r.choice([["n"], ["d1", "d2", "d3"], ["d1", "d2", "d3", "n"]])
        r.shuffle(sut)
        ad, carp, hane = r.choice(BIRIM)
        satir, b = [], []
        for i in range(r.randint(2, 12)):
            d = [r.randint(1, 24) for _ in range(3)]
            ll, pl = r.randint(300, 700) / 10, r.randint(120, 290) / 10
            g = round(r.uniform(15, 21) / carp, hane)
            sinif, t = r.choice([("CL", "ince"), ("CH", "ince"), ("SC", "iri"), ("SM", "iri"), ("Killi kum", "iri")])
            h = {"z": tr(1.5 * (i + 1)), "n": str(d[1] + d[2]), "d1": str(d[0]), "d2": str(d[1]), "d3": str(d[2]),
                 "zemin": sinif, "ll": tr(ll, 1), "pl": tr(pl, 1), "pi": tr(ll - pl, 1), "g": tr(g, hane)}
            satir.append([h[k] for k in sut])
            b.append((1.5 * (i + 1), d[1] + d[2], t, round(ll - pl, 1), g * carp))
        isler.append({"is": "oku", "b": [ad if k == "g" else r.choice(BASLIK[k]) for k in sut], "v": satir})
        bek.append(b)
    for x, o, b in zip(isler, sayfada(isler), bek):
        assert len(o) == 1 and len(o[0]["satir"]) == len(b), x["b"]
        for s, (z, n, t, pi, g) in zip(o[0]["satir"], b):
            assert (s["z"], s["n"], s["t"], s["pi"]) == (z, n, t, pi), (x["b"], s)
            assert s["g"] is not None and abs(s["g"] - g) < 0.011 and not s["uyari"], (x["b"], s)


def test_icerik_yanlis_eslemeyi_eler():
    """Başlığı benzeyen ama içeriği uymayan sütun eşlenmez; boş sütun başlığı çürütmez."""
    z = ["1,50", "3,00", "4,50", "6,00"]
    durum = [
        ("Kazı Sınıfı", ["Kolay", "Orta", "Kolay", "Zor"], None), ("Yapı Sınıfı", ["A", "B", "A", "B"], None),
        ("w (n)", ["14,5", "15,0", "13,9", "16,1"], None), ("N", ["0,31", "0,42", "0,28", "0,33"], None),
        ("N", ["12", "R", "50/7", "31"], "n"), ("N", ["", "", "", ""], "n"), ("USCS", ["CL", "", "Andezit", "SC"], "zemin"),
        ("PI", ["NP", "12", "18,5", "-"], "pi"), ("PI", ["düşük", "orta", "orta", "yüksek"], None),
    ]
    for (b, v, bek), o in zip(durum, sayfada([{"is": "rol", "b": ["Derinlik", b], "v": list(map(list, zip(z, v)))}
                                              for b, v, _ in durum])):
        assert o == ["z", bek], (b, v, o)
    # derinlik sondaj içinde artmalı; sondaj değişince baştan başlayabilir
    sk = ["SK-1", "SK-1", "SK-2", "SK-2", "SK-3", "SK-3"]
    a, b = sayfada([{"is": "rol", "b": ["Sondaj No", "Derinlik"], "v": [[s, x] for s, x in zip(sk, v)]}
                    for v in (["1,5", "3", "1,5", "3", "1,5", "3"], ["6", "6", "6", "6", "6", "6"])])
    assert a == ["sondaj", "z"] and b == ["sondaj", None]


def test_aday_tablo():
    """Eşleştirme ekranına yalnız SPT tablosu olabilecek tablolar çıkar."""
    z = ["1,5", "3,0", "4,5", "6,0"]
    durum = [
        (["Derinlik", "Vuruş"], [z, ["12", "15", "22", "31"]], True),                 # N başlığı tanınmıyor ama içerik uyuyor
        (["", "", ""], [["a", "b", "c", "d"], z, ["12", "9", "22", "31"]], True),     # başlıklar okunamamış
        (["15-30", "30-45"], [["4", "5", "9", "8"], ["6", "7", "9", "12"]], True),
        (["Tabaka", "Hız (m/sn)", "Modül"], [["1", "2", "1", "2"], ["615", "1254", "620", "1300"], ["3819", "26510", "3900", "27000"]], False),
        (["Derinlik", "Su içeriği", "Kohezyon"], [z, ["14,5", "15,1", "13,2", "16,0"], ["0,61", "0,72", "0,44", "0,40"]], False),
        (["No", "Derinlik"], [["1", "2", "3", "4"], z], False),                       # sıra numarası N değildir
        (["Kat", "Yük"], [["1", "2", "3", "4"], ["120", "130", "140", "150"]], False),
    ]
    for (b, k, bek), o in zip(durum, sayfada([{"is": "aday", "b": b, "v": list(map(list, zip(*k)))} for b, k, _ in durum])):
        assert o == bek, (b, o)


def test_mesaj():
    a, b, c = sayfada([{"is": "mesaj", "sayfalar": s} for s in
                       ([["Arazi deneyi yapılmamıştır."]], [["Giriş"], ["SPT deneyleri yapılmıştır."]], [["Standart Penetrasyon Deneyi"]])])
    assert a == "Bu belgede SPT verisi bulunamadı."
    assert b == c and b.startswith("SPT'den söz ediliyor ama değerler okunamadı.")


def test_satir_denetimi():
    """PI = LL - PL ve aralık denetimi; aralık dışı değer boş kalır ve okunan değer uyarıda görünür."""
    b = ["Derinlik", "N", "LL", "PL", "PI", "Birim Hacim Ağırlık (kN/m³)"]
    v = [["1,5", "10", "35,2", "16,3", "18,9", "18,5"], ["3,0", "12", "35,2", "16,3", "13,9", "18,5"],
         ["4,5", "14", "45", "20", "24", "18,5"], ["6,0", "15", "35,2", "16,3", "189", "185"]]
    s = sayfada([{"is": "oku", "b": b, "v": v}])[0][0]["satir"]
    tutmuyor = [any("PI tutmuyor" in u for u in x["uyari"]) for x in s]
    assert tutmuyor == [False, True, False, False]          # tam sayılarda 1 farkı yuvarlamadır
    assert s[3]["pi"] is None and s[3]["g"] is None
    assert any("PI" in u and '"189"' in u for u in s[3]["uyari"]) and any("γ" in u and '"185"' in u for u in s[3]["uyari"])


def log_sayfasi(r, ad, satirlar, olcek, dik, aralik, eksen=True):
    """Rastgele yerleşimli sondaj logu: parçalar {s,x,y,w,h,dik}."""
    P, h = [], 9 * olcek

    def yaz(s, merkez, y, d=False):
        w = len(s) * 5 * olcek
        P.append({"s": s, "x": merkez + h / 2 if d else merkez - w / 2, "y": y, "w": w, "h": h, "dik": d})

    x0, ar, yb = r.uniform(230, 330) * olcek, r.uniform(36, 60) * olcek, 200 * olcek
    yaz("Sondaj No", 300 * olcek, 40 * olcek)
    if ad:
        yaz(ad, 380 * olcek, 40 * olcek)
    for i, b in enumerate(["0-15", "15-30", "30-45", r.choice(["N", "N30"])]):
        yaz(b, x0 + i * ar, yb + r.uniform(-4, 4) * olcek, dik)
    bas = int(satirlar[0][0]) - 1
    ym = lambda z: yb + 40 * olcek + (z - bas) * 46 * olcek
    if eksen:
        for m in range(max(bas, 1), int(satirlar[-1][0]) + 8):
            yaz(str(m), 30 * olcek, ym(m))
    for z, d, n in satirlar:
        y = ym(z)
        yaz("SPT", 110 * olcek, y)
        yaz(f"{z:.2f}-{z + .45:.2f}" if aralik else f"{z:.2f}", 165 * olcek, y + r.uniform(-1, 1) * olcek)
        for i, v in enumerate([*d, n]):
            if v:
                yaz(v, x0 + i * ar + r.uniform(-3, 3) * olcek, y + r.uniform(-1, 1) * olcek)
    yaz("SPT", 400 * olcek, ym(satirlar[-1][0] + 12))         # alttaki kısaltma listesi satır sayılmaz
    yaz("Standart Penetrasyon Testi", 520 * olcek, ym(satirlar[-1][0] + 12))
    return P


def rastgele_spt(r, adet, ilk=1.5):
    o = []
    for i in range(adet):
        d = [r.randint(2, 24) for _ in range(3)]
        o.append((ilk + 1.5 * i, [str(x) for x in d], str(d[1] + d[2])))
    if r.random() < .5:                                       # sondaj refü ile bitebilir
        o[-1] = (o[-1][0], r.choice([["50/5", "", ""], ["21", "50/9", ""], ["18", "30", "50/12"]]), "R")
    return o


def test_loglar():
    """Kaç sayfa, kaç SPT, hangi yerleşim olursa olsun bütün sondajlar ve satırlar okunur."""
    r, isler, bek = random.Random(2), [], []
    for _ in range(300):
        on, olcek, dik, aralik = r.choice(["SK-", "BH-", "S-"]), r.uniform(.8, 3), r.random() < .5, r.random() < .5
        sayfa, b = [], []
        for k in range(r.randint(1, 20)):
            ad = ("EK " if r.random() < .15 else "") + f"{on}{k + 1}"
            s = rastgele_spt(r, r.randint(1, 8))
            sayfa.append(log_sayfasi(r, ad, s, olcek, dik, aralik))
            b.append((ad, s))
        isler.append({"is": "log", "sayfalar": sayfa})
        bek.append(b)
    for o, b in zip(sayfada(isler), bek):
        assert o is not None and [x["ad"] for x in o] == [ad for ad, _ in b]
        for x, (ad, s) in zip(o, b):
            assert [(q["z"], q["d"], q["n"]) for q in x["satir"]] == [(z, d, n) for z, d, n in s], (ad, s, x["satir"])
            assert not any(q["uyari"] for q in x["satir"]), x["satir"]


def test_log_birlestirme():
    r = random.Random(3)
    a, devam = rastgele_spt(r, 5), [(z, ["5", "6", "7"], "13") for z in (16.5, 18.0)]
    bas = [(z, d, n) for z, d, n in a]
    log = lambda ad, s: log_sayfasi(r, ad, s, 2, True, False)
    baska = [(z, ["1", "2", "2"], "4") for z, *_ in bas]
    o = sayfada([{"is": "log", "sayfalar": p} for p in (
        [log("SK-1", bas), log("", devam)],                   # adsız devam sayfası
        [log("SK-1", bas), log("SK-1", devam)],               # aynı adla devam
        [log("SK-1", bas), log("SK-1", baska)],               # aynı ad, farklı değerler: karıştırılmaz
        [log("SK-1", bas), log("", baska)])])                 # adı okunamayan başka sondaj
    assert [[(x["ad"], len(x["satir"])) for x in k] for k in o] == [
        [("SK-1", 7)], [("SK-1", 7)], [("SK-1", 5), ("SK-1 (s.2)", 5)], [("SK-1", 5), ("Adsız 1", 5)]]


def test_log_derinligi_dogrulanamazsa():
    """Ne 45 cm aralığı ne derinlik ekseni varsa değer okunur ama işaretlenir."""
    o = sayfada([{"is": "log", "sayfalar": [log_sayfasi(random.Random(4), "SK-1", rastgele_spt(random.Random(4), 4), 2, True, False, eksen=False)]}])
    assert all(len(q["uyari"]) == 1 and "doğrulanamadı" in q["uyari"][0] for q in o[0][0]["satir"])


def test_log_katmani():
    """Ortak sınır tek sayıdır; sıfır kalınlıklı katman kalmaz."""
    k = lambda a, b, t: {"hy0": a * 40, "hy1": b * 40, "tarif": t, "t": t}
    o = sayfada([{"is": "katman", "olcek": 40, "kat": [k(.2, .74, "dolgu"), k(.76, 5.1, "iri"), k(5.14, 9.9, "ince")]}])[0]
    assert [(x["ust"], x["alt"], x["t"]) for x in o] == [(0, 1, "dolgu"), (1, 5, "iri"), (5, 10, "ince")]


def main():
    if shutil.which("node") is None:
        print("ATLANDI: node yok")
        return
    testler = [v for k, v in globals().items() if k.startswith("test_")]
    for t in testler:
        t()
        print("tamam:", t.__name__)
    print(f"{len(testler)} test geçti")


if __name__ == "__main__":
    main()
