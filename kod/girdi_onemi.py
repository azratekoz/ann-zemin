"""Faz 6: girdi önemi (permütasyon). Modeller hangi girdiye dayanıyor?

Çalıştırma: python kod/girdi_onemi.py

Modeller dış test sonucundaki ayarlarla (degerlendir_mlp_ag1.py / ag2.py) yeniden
eğitilir. Her test katında tek bir girdi sütunu satırlar arasında karıştırılır
(TEKRAR kez) ve kat dışı tahminlerin tamamındaki hata yeniden hesaplanır.
Önem = karıştırılmış hata - asıl hata (tohum ortalaması ve std). Ayar seçiminde
kullanılmaz; dış test görüldükten sonra yapılan açıklayıcı bir analizdir.

Ağ 1: A seti, RMSE; MLP ve RMSE'de en iyi baseline (phi: GB, cu: RF).
Ağ 2: MdAPE (CSV'de RMSE de var); Terzaghi, Random Forest, MLP.

Çıktı: sonuclar/girdi_onemi.csv, girdi_onemi.png, veri/islenmis/kontrol_girdi_onemi.md
"""
import platform
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import GOREVLER, SET_A, VERI, gorev_verisi, model_uret  # noqa: E402
from baseline_ag2 import GIRDILER, MODELLER  # noqa: E402
from degerlendir_mlp_ag1 import ANA, L2, egit  # noqa: E402
from degerlendir_mlp_ag2 import EPOCH, MIMARILER, SABIR  # noqa: E402
from degerlendirme import TOHUMLAR, ic_dogrulama_ayir, kat_ayir, metrikler  # noqa: E402
from formuller import FORMULLER  # noqa: E402
from mlp_numpy import MLP  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
TEKRAR = 20
ADLAR = {"spt_n": "SPT N", "derinlik_m": "derinlik", "yasu_derinligi_m": "yeraltı suyu derinliği",
         "gama_kullanilan": "γ", "pi": "PI", "phi_deg": "φ", "gama_kNm3": "γ",
         "B_m": "B", "D_m": "D", "L_B": "L/B"}


def onem(X, y, fold, modeller, sutunlar, **etiket):
    """modeller: {(tohum, kat): tahmin fonksiyonu}. Dönüş: (satırlar, asıl tahminler)."""
    satirlar, asil_tahmin = [], []
    for tohum in TOHUMLAR:
        rng = np.random.default_rng(tohum)
        asil = np.full(len(y), np.nan)
        karisik = np.full((X.shape[1], TEKRAR, len(y)), np.nan)
        for kat, _, test in kat_ayir(fold):
            f = modeller[tohum, kat]
            asil[test] = f(X[test])
            for j in range(X.shape[1]):
                for r in range(TEKRAR):
                    Xk = X[test].copy()
                    Xk[:, j] = rng.permutation(Xk[:, j])
                    karisik[j, r, test] = f(Xk)
        asil_tahmin.append(asil)
        m0 = metrikler(y, asil)
        for j, sutun in enumerate(sutunlar):
            m = pd.DataFrame([metrikler(y, t) for t in karisik[j]]).mean()
            satirlar.append({**etiket, "girdi": sutun, "tohum": tohum,
                             "asil_mdape": m0["mdape"], "asil_rmse": m0["rmse"],
                             "artis_mdape": m.mdape - m0["mdape"],
                             "artis_rmse": m.rmse - m0["rmse"]})
    return satirlar, np.array(asil_tahmin)


def ag1():
    df = pd.read_csv(VERI)
    kayit = pd.read_csv(KOK / "sonuclar" / "mlp_ag1_tahmin.csv")
    satirlar, farklar = [], {}
    for gorev, baseline in (("phi_tumu", "GB"), ("cu", "RF")):
        d = gorev_verisi(df, gorev)
        X = d[SET_A].to_numpy(float)
        y = d[GOREVLER[gorev]["hedef"]].to_numpy(float)
        ln = gorev == "cu"
        mlp, ml = {}, {}
        for tohum in TOHUMLAR:
            for kat, egitim, _ in kat_ayir(d["fold"]):
                f, _g = egit(X[egitim], np.log(y[egitim]) if ln else y[egitim], tohum, L2[ANA])
                mlp[tohum, kat] = (lambda Xg, f=f: np.exp(f(Xg))) if ln else f
                olcek = StandardScaler().fit(X[egitim])
                model = model_uret(baseline, tohum, gorev)
                model.fit(olcek.transform(X[egitim]), y[egitim])
                ml[tohum, kat] = lambda Xg, o=olcek, m=model: m.predict(o.transform(Xg))
        for ad, modeller in (("MLP", mlp), (baseline, ml)):
            s, t = onem(X, y, d["fold"], modeller, SET_A, ag="Ağ 1", gorev=gorev, model=ad)
            satirlar += s
            if ad == "MLP":
                kayitli = kayit.loc[kayit.gorev == gorev,
                                    [f"MLP_A_{t_}" for t_ in TOHUMLAR]].to_numpy().T
                farklar[gorev] = float(np.nanmax(np.abs(t - kayitli)))
    return satirlar, farklar


def ag2():
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    X, qu = df[GIRDILER].to_numpy(float), df["qu_kPa"].to_numpy(float)
    y = np.log(qu)

    aglar, ic = {m: {} for m in MIMARILER}, []
    for tohum in TOHUMLAR:
        for kat, egitim, _ in kat_ayir(df["fold"]):
            ie, iv = ic_dogrulama_ayir(df["kaynak_yayin"], egitim, tohum)
            olcek = StandardScaler().fit(X[ie])
            mu, sd = y[ie].mean(), y[ie].std()
            for ad, katmanlar in MIMARILER.items():
                ag = MLP(katmanlar, gizli="tanh", tohum=tohum)
                g = ag.egit(olcek.transform(X[ie]).T, ((y[ie] - mu) / sd)[None],
                            olcek.transform(X[iv]).T, ((y[iv] - mu) / sd)[None],
                            optimizer="adam", eta=1e-2, batch=16, epoch=EPOCH, sabir=SABIR)
                aglar[ad][tohum, kat] = lambda Xg, a=ag, o=olcek, mu=mu, sd=sd: np.exp(
                    a.tahmin(o.transform(Xg).T)[0] * sd + mu)
                ic.append({"kat": kat, "mimari": ad, "kayip": min(g["dogrulama"])})
    medyan = pd.DataFrame(ic).groupby(["kat", "mimari"])["kayip"].median()
    mlp = {(t, k): aglar[medyan[k].idxmin()][t, k]
           for t, k in next(iter(aglar.values()))}

    rf, terzaghi = {}, {}
    for tohum in TOHUMLAR:
        for kat, egitim, _ in kat_ayir(df["fold"]):
            olcek = StandardScaler().fit(X[egitim])
            model = MODELLER["random_forest"](tohum)
            model.fit(olcek.transform(X[egitim]), y[egitim])
            rf[tohum, kat] = lambda Xg, o=olcek, m=model: np.exp(m.predict(o.transform(Xg)))
            # GIRDILER sırası phi, gama, B, D, L_B
            terzaghi[tohum, kat] = lambda Xg: FORMULLER["terzaghi"](
                Xg[:, 2], Xg[:, 3], Xg[:, 4], Xg[:, 1], Xg[:, 0])

    satirlar = []
    for ad, modeller in (("Terzaghi", terzaghi), ("RF", rf), ("MLP", mlp)):
        s, t = onem(X, qu, df["fold"], modeller, GIRDILER, ag="Ağ 2", gorev="qu", model=ad)
        satirlar += s
        if ad == "MLP":
            kayitli = pd.read_csv(KOK / "sonuclar" / "mlp_ag2_tahmin.csv")
            kayitli = kayitli[[f"mlp_{t_}" for t_ in TOHUMLAR]].to_numpy().T
            fark = float(np.max(np.abs(t - kayitli) / kayitli))
    return satirlar, fark


def main():
    s1, fark1 = ag1()
    s2, fark2 = ag2()
    print("Kayıtlı tahminlerle en büyük fark. Ağ 1 (mutlak):", fark1, " Ağ 2 (oransal):", fark2)
    assert max(fark1.values()) < 0.01 and fark2 < 0.001, "kayıtlı modeller yeniden üretilemedi"

    ham = pd.DataFrame(s1 + s2)
    tablo = ham.groupby(["ag", "gorev", "model", "girdi"], sort=False).agg(
        asil_mdape=("asil_mdape", "mean"), asil_rmse=("asil_rmse", "mean"),
        artis_mdape=("artis_mdape", "mean"), artis_mdape_std=("artis_mdape", "std"),
        artis_rmse=("artis_rmse", "mean"), artis_rmse_std=("artis_rmse", "std")).reset_index()
    tablo.round(4).to_csv(KOK / "sonuclar" / "girdi_onemi.csv", index=False)

    paneller = (("phi_tumu", "artis_rmse", "Ağ 1: φ (iri zemin)", "RMSE artışı (derece)"),
                ("cu", "artis_rmse", "Ağ 1: cu (ince zemin)", "RMSE artışı (kPa)"),
                ("qu", "artis_mdape", "Ağ 2: qu", "MdAPE artışı (puan)"))
    fig, eksenler = plt.subplots(1, 3, figsize=(14, 4.5))
    for eksen, (gorev, olcu, baslik, x_ad) in zip(eksenler, paneller):
        t = tablo[tablo.gorev == gorev]
        sira = t[t.model == "MLP"].sort_values(olcu).girdi.tolist()
        modeller = t.model.unique()
        h = 0.8 / len(modeller)
        for i, ad in enumerate(modeller):
            m = t[t.model == ad].set_index("girdi").loc[sira]
            eksen.barh(np.arange(len(sira)) + (i - (len(modeller) - 1) / 2) * h, m[olcu], h,
                       xerr=m[olcu + "_std"], label=ad)
        eksen.set_yticks(range(len(sira)), [ADLAR[g] for g in sira])
        eksen.set(title=baslik, xlabel=x_ad)
        eksen.legend()
    fig.suptitle("Girdi karıştırılınca hata ne kadar artıyor? (uzun çubuk = model ona daha çok dayanıyor)")
    fig.tight_layout()
    fig.savefig(KOK / "sonuclar" / "girdi_onemi.png", dpi=150)
    plt.close(fig)

    md = ["| Görev | Model | Girdi | Asıl hata | Artış (± tohum std) |", "|---|---|---|---|---|"]
    for gorev, olcu, *_ in paneller:
        for r in tablo[tablo.gorev == gorev].sort_values(["model", "artis_" + olcu.split("_")[1]],
                                                         ascending=[True, False]).to_dict("records"):
            birim = "RMSE" if olcu == "artis_rmse" else "MdAPE"
            md.append(f"| {gorev} | {r['model']} | {ADLAR[r['girdi']]} | "
                      f"{birim} {r['asil_' + birim.lower()]:.2f} | "
                      f"{r[olcu]:+.2f} ± {r[olcu + '_std']:.2f} |")
    nl = "\n"
    (KOK / "veri" / "islenmis" / "kontrol_girdi_onemi.md").write_text(f"""# Kontrol notu: girdi önemi (permütasyon)

Betik: `kod/girdi_onemi.py`. Her test katında tek girdi {TEKRAR} kez karıştırıldı; tohumlar {list(TOHUMLAR)}.
MLP tahminleri kayıtlı dış test tahminleriyle aynı çıktı (betik bunu denetler).

{nl.join(md)}

## Sınırlılıklar

- Dış test görüldükten sonra yapılan açıklayıcı analizdir; model veya ayar seçiminde kullanılmadı.
- Önem, modelin girdiye ne kadar dayandığını gösterir; fiziksel nedensellik göstermez.
- İlişkili girdiler (ör. B ve D, derinlik ve SPT N) karıştırılınca gerçekte olmayan birleşimler
  oluşur ve önem paylaşılır.
- Buradaki Terzaghi'de şekil faktörü yoktur (`formuller.py`), bu yüzden L/B önemi tanım gereği sıfırdır.
- Ağ 1 etiketleri korelasyondan üretildi: sonuç kısmen formülün yapısını yansıtır.

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, matplotlib {matplotlib.__version__}, {platform.platform()}.
""", encoding="utf-8")
    print(tablo.to_string(index=False))


if __name__ == "__main__":
    main()
