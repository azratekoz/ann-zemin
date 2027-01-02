"""Sayfadaki (demo/index.html, HESAP bloğu) karar kuralı Python ile aynı sonucu veriyor mu?
Çalıştırma: python kod/test_sayfa_karari.py   (node gerekir)
"""
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))
from kil_hesabi import kil_qa, satir_hesabi  # noqa: E402
from temel_tipi import bina_sonucu, guvenli_karar, temel_derinlikleri, yuk_araligi  # noqa: E402
from test_temel_tipi import KONTROL  # noqa: E402

JS = r"""
const fs=require('fs'),s=fs.readFileSync(process.argv[1],'utf8');
const M=JSON.parse(/<script id="model" type="application\/json">([\s\S]*?)<\/script>/.exec(s)[1]);
const H=new Function(s.slice(s.indexOf('function hesapla(M)'),s.indexOf('/*HESAP SON*/'))+';return hesapla')()(M);
const c=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify({
  satir:c.satir.map(a=>H.satirHesabi(...a)),
  karar:c.karar.map(k=>H.guvenliKarar(k.satirlar,H.yukAraligi(k.kpa,k.kat,k.tur),H.temelDerinlikleri(k.D,k.bodrum)[0],k.yasu,k.dolgu,k.rapor)),
  bina:c.bina.map(k=>H.binaSonucu(k)),
  // kontrol örneğinde ağ değerlerini sayfanın kendi ağı üretir
  ag:c.ag.map(([z,n])=>H.katman({z,n,t:'ince',g:18.84,pi:16,uyari:[],k:{}},{su:6,D:1,q:125}).qa)}));
"""


def rastgele_satir(r):
    z = r.choice([None] + [round(r.uniform(0, 15) * 2) / 2 for _ in range(30)])
    n = r.choice([None] + [r.randint(0, 60) for _ in range(20)])
    tur = r.choice(["ince", "ince", "iri"])
    pi = r.choice([None, 10, 16, 33.5, 55])
    g = r.choice([None, 17.5, 18.84, 21])
    su = r.choice([None, 0.5, 1.5, 2, 6])
    ag = round(r.uniform(20, 700), r.choice([0, 1, 2]))
    return [z, n, tur, pi, g, su, ag]


def main():
    if shutil.which("node") is None:
        print("ATLANDI: node yok")
        return
    r = random.Random(0)
    satirlar, kararlar, beklenen_satir, beklenen_karar = [], [], [], []

    def ekle_satir(a):
        z, n, tur, pi, g, su, ag = a
        h = satir_hesabi(z, n, tur, pi, g, su=su, ag_qa=ag)
        satirlar.append(a)
        beklenen_satir.append({"z": h["z"], "qa": h["qa"], "disi": sorted(h["karar_disi"])})
        return beklenen_satir[-1]

    def ekle_karar(rows, kpa, kat, tur, D, bodrum, yasu, dolgu, rapor):
        derin = temel_derinlikleri(D, bodrum)[0]
        py = guvenli_karar([{**x, "karar_disi": set(x["disi"])} for x in rows], yuk_araligi(kpa, kat=kat, tur=tur),
                           derin, yasu=yasu, dolgu=dolgu, rapor_qa=rapor)
        kararlar.append(dict(satirlar=rows, kpa=kpa, kat=kat, tur=tur, D=D, bodrum=bodrum, yasu=yasu, dolgu=dolgu,
                             rapor=rapor))
        beklenen_karar.append(json.loads(json.dumps(py)))
        return py

    # ekip kontrol örneği: 10 kat konut, D = 1 m, bodrumlu, su 6 m, rapor qa 167 kPa
    for z, n, ag, lo, hi in KONTROL.values():
        ekle_karar([ekle_satir([z, n, "ince", 16, 18.84, 6, ag])], None, 10, "konut", 1, True, 6, 0, 167)
    for _ in range(3000):
        rows = [ekle_satir(rastgele_satir(r)) for _ in range(r.randint(1, 6))]
        ekle_karar(rows, r.choice([None, None, None, 98.1, 250]), r.choice([None] + list(range(1, 15))),
                   r.choice([None, "konut", "avm"]), r.choice([0, 0.5, 1, 2.5, 3, 6]), r.random() < .5,
                   r.choice([None, 0.5, 2, 5]), r.choice([0, 1.5]), r.choice([None, None, 60, 112.8, 167, 400]))
    binalar = [r.sample(beklenen_karar, r.randint(0, 4)) for _ in range(500)]
    ag = [[z, n] for z, n, *_ in KONTROL.values()]

    girdi = json.dumps(dict(satir=satirlar, karar=kararlar, bina=binalar, ag=ag))
    cikti = subprocess.run(["node", "-e", JS, str(KOK / "demo" / "index.html")], input=girdi, capture_output=True,
                           text=True, check=True).stdout
    js = json.loads(cikti)

    def esit(a, b, yol):
        if isinstance(a, float) or isinstance(b, float):
            assert a is not None and b is not None and abs(a - b) < 1e-9, (yol, a, b)
        elif isinstance(a, dict):
            assert a.keys() == b.keys(), (yol, a, b)
            for k in a:
                esit(a[k], b[k], f"{yol}.{k}")
        elif isinstance(a, list):
            assert len(a) == len(b), (yol, a, b)
            for i, (x, y) in enumerate(zip(a, b)):
                esit(x, y, f"{yol}[{i}]")
        else:
            assert a == b, (yol, a, b)

    for i, (p, j) in enumerate(zip(beklenen_satir, js["satir"])):
        esit(p, j, f"satir{i}")
    for i, (p, j) in enumerate(zip(beklenen_karar, js["karar"])):
        esit(p, j, f"karar{i}")
    for i, (k, j) in enumerate(zip(binalar, js["bina"])):
        esit(list(bina_sonucu(k)), j, f"bina{i}")
    assert [round(v) for v in js["ag"]] == [a for _, _, a, _, _ in KONTROL.values()], js["ag"]
    sayim = {}
    for c in beklenen_karar:
        sayim[c["sonuc"]] = sayim.get(c["sonuc"], 0) + 1
    print(f"OK {len(beklenen_satir)} satır, {len(beklenen_karar)} karar, {len(binalar)} bina sonucu aynı; {sayim}")


if __name__ == "__main__":
    main()
