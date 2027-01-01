"""Demo sayfası için ağları eğitir ve ağırlıkları demo/index.html içine yazar.

Çalıştırma: python kod/demo_disa_aktar.py
Ayarlar deney_ankara.py ile aynıdır (Ağ 1: tanh 8, L2 1e-2, tüm Taipei; Ağ 2: 116 deney, mimari iç
doğrulamayla). Zemin sınıfı ağı deney_zemin_sinifi.py'nin 'saha_pi' ayarıdır; burada kat ayrılmaz,
tüm sahaların yaklaşık %80'iyle eğitilir, kalanı erken durdurma içindir. Yeni deney veya skor üretmez.
Örnek sondajlar: Ankara SK-1 ve SK-2 (test verisi), Taipei'den iki sondaj (eğitim verisi).
Zemin sınıfı ağı PI'li settir ('saha_pi'): sayfa tahmini yalnız PI o satıra özel ölçülmüş veya elle girilmişse gösterir.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
import degerlendir_mlp_ag1 as d1  # noqa: E402
import zincir_ag1_ag2 as z  # noqa: E402
from baseline_ag1 import SET_A, VERI, gorev_verisi  # noqa: E402
from baseline_ag2 import GIRDILER  # noqa: E402
from deney_ankara import ankara_hazirla  # noqa: E402
from deney_zemin_sinifi import SETLER  # noqa: E402
from degerlendirme import TOHUMLAR, ic_dogrulama_ayir  # noqa: E402
from formuller import _TZ_KPG, _TZ_PHI  # noqa: E402
from mlp_sinif import IkiliMLP, sinif_agirligi  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
ORNEK_TAIPEI = ("YP0001", "MT0001")  # radye ve kazıklı örneği göstermek için seçildi


def paket(ag, olcek, mu=0.0, sd=1.0):
    return {"W": [np.asarray(w).T.tolist() for w in ag.W], "b": [np.asarray(b).ravel().tolist() for b in ag.b],
            "ort": olcek.mean_.tolist(), "std": olcek.scale_.tolist(), "mu": float(mu), "sd": float(sd)}


def kapanis(f):
    """Tahmin fonksiyonunun kapanışındaki ağ ve ölçekleyici (egit / ag2_modelleri bunları döndürmez)."""
    h = dict(zip(f.__code__.co_freevars, (c.cell_contents for c in f.__closure__ or ())))
    v = dict(zip(f.__code__.co_varnames[-len(f.__defaults__):], f.__defaults__)) if f.__defaults__ else {}
    h.update(v)
    return paket(h["ag"], h.get("olcek", h.get("o")), h["mu"], h["sd"])


def aralik(df, sutunlar):
    return {s: [float(df[s].min()), float(df[s].max())] for s in sutunlar}


def satirlar(df):
    return [{"z": float(r.derinlik_m), "n": float(r.spt_n), "g": round(float(r.gama_kullanilan), 2), "pi": round(float(r.pi), 1),
             "t": r.iri_ince, "u": r.uscs, "gd": int(r.gd), "pd": int(r.pd_)} for r in df.itertuples()]


def main():
    taipei = pd.read_csv(VERI)
    m = {"ag1": {}, "aralik": {}, "terzaghi": {"phi": _TZ_PHI.tolist(), "kpg": _TZ_KPG.tolist()}}
    for ad, gorev, hedef, f in (("phi", "phi_tumu", "phi_deg", np.asarray), ("cu", "cu", "cu_kpa", np.log)):
        d = gorev_verisi(taipei, gorev)
        m["ag1"][ad] = [kapanis(d1.egit(d[SET_A].to_numpy(float), f(d[hedef].to_numpy(float)), t, d1.L2[d1.ANA])[0])
                        for t in TOHUMLAR]
        m["aralik"][ad] = aralik(d, SET_A)
    df2 = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    aglar, m["ag2_mimari"] = z.ag2_modelleri(df2)
    m["ag2"] = [kapanis(f) for f in aglar]
    m["aralik"]["ag2"] = aralik(df2, GIRDILER)

    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama1_hazir.csv")
    s = df[df.iri_ince.notna()].dropna(subset=SETLER["saha_pi"]).reset_index(drop=True)
    X, y = s[SETLER["saha_pi"]].to_numpy(float), (s.iri_ince == "ince").to_numpy(int)
    m["sinif"] = []
    for t in TOHUMLAR:
        ie, iv = ic_dogrulama_ayir(s["saha"], np.arange(len(y)), t)
        o = StandardScaler().fit(X[ie])
        ag = IkiliMLP([X.shape[1], 8, 1], w=sinif_agirligi(y[ie], 2), gizli="tanh", tohum=t)
        ag.egit(o.transform(X[ie]).T, y[ie][None], o.transform(X[iv]).T, y[iv][None],
                optimizer="adam", eta=1e-2, batch=16, epoch=500, sabir=50)
        m["sinif"].append(paket(ag, o))

    a = ankara_hazirla().assign(gd=lambda x: x.gama_dolduruldu, pd_=lambda x: x.pi_dolduruldu)
    ornek = [{"ad": f"Ankara {k}", "tur": "test", "yasu": float(g.yasu_derinligi_m.iloc[0]), "satir": satirlar(g)}
             for k, g in a.groupby("sondaj")]
    s = s.assign(gd=lambda x: x.birim_hacim_agirlik.isna().astype(int), pd_=0)
    for k in ORNEK_TAIPEI:
        g = s[s.sondaj == k].sort_values("derinlik_m")
        ornek.append({"ad": f"Taipei {k}", "tur": "egitim", "yasu": float(g.yasu_derinligi_m.iloc[0]), "satir": satirlar(g)})
    m["ornek"] = ornek
    m["medyan"] = {k: {"g": float(g.gama_kullanilan.median()), "pi": float(g.pi.median())} for k, g in s.groupby("iri_ince")}

    def yuvarla(x):
        if isinstance(x, dict):
            return {k: yuvarla(v) for k, v in x.items()}
        if isinstance(x, list):
            return [yuvarla(v) for v in x]
        return float(f"{x:.9g}") if isinstance(x, float) else x

    metin = json.dumps(yuvarla(m), ensure_ascii=False, separators=(",", ":"))
    sayfa = KOK / "demo" / "index.html"
    html = sayfa.read_text(encoding="utf-8")
    yeni, n = re.subn(r'(<script id="model" type="application/json">).*?(</script>)',
                      lambda e: e[1] + metin + e[2], html, flags=re.S)
    assert n == 1, "model alanı bulunamadı"
    sayfa.write_text(yeni, encoding="utf-8")
    print("Ağ 2 mimarisi:", m["ag2_mimari"], "| model boyu:", len(metin) // 1024, "KB | örnek:", [o["ad"] for o in ornek])


if __name__ == "__main__":
    main()
