"""Faz 5 Kisi 3 (5G-4): uctan uca zincir, SPT -> Ag 1 -> phi -> Ag 2 -> qu.

Calistirma: python kod/zincir_ag1_ag2.py           (tam)
            python kod/zincir_ag1_ag2.py --hizli   (yalniz kod denemesi, /tmp/mlp_hizli)

DOGRULUK OLCULMEZ. Ayni yerde hem SPT hem olculmus qu bulunan veri yok. Yalniz iki sey gosterilir:
  tutarlilik : zincirin qu'su, ayni girdilerle Terzaghi formulunun qu'suna ne kadar yakin
  duyarlilik : girdiler tek tek degisince qu ne kadar ve hangi yonde degisiyor

Satirlar: Taipei'nin iri daneli ve derinlik <= 6 m numuneleri (sentetik_temel.csv'nin iri satirlari).
Varsayimlar:
  - B, D, L/B sondajdan gelmez; S1'in rastgele geometrisi (sentetik_temel.csv, tohum 42) kullanilir.
    Bu dosyadaki qu etiketi KULLANILMAZ.
  - gama: gama_kullanilan; yeralti suyu temel tabanindan B derinlige kadar ise gama - 9,81
    (S4 ile ayni kural).
  - Numunenin phi degeri temel altinin tamami icin gecerli sayilir.
Ag 1: ana model (A seti, tanh 8, L2 1e-2, 500 epoch); her numune, sahasini gormeyen agdan phi alir.
Ag 2: 116 gercek deneyin tamami (yayin bazli %20 ic dogrulama, erken durdurma); mimari ic
dogrulama medyaniyla secilir. Tohum s'nin Ag 1'i tohum s'nin Ag 2'siyle eslesir.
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
from baseline_ag1 import SET_A, VERI, gorev_verisi  # noqa: E402
from baseline_ag2 import GIRDILER  # noqa: E402
from degerlendir_mlp_ag1 import ANA, L2, egit  # noqa: E402
from degerlendir_mlp_ag2 import EPOCH, HIZLI, KOK_CIKTI, MIMARILER, SABIR  # noqa: E402
from degerlendirme import TOHUMLAR, ic_dogrulama_ayir, kat_ayir  # noqa: E402
from formuller import qu_terzaghi  # noqa: E402
from mlp_numpy import MLP  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
GAMA_SU = 9.81


def ag1_modelleri(d):
    """modeller[s][kat]: tohum s, kat'in sahalarini gormeyen Ag 1 (tahmin fonksiyonu)."""
    X, y = d[SET_A].to_numpy(float), d["phi_deg"].to_numpy(float)
    return [{kat: egit(X[eg], y[eg], t, L2[ANA])[0] for kat, eg, _ in kat_ayir(d["fold"])}
            for t in TOHUMLAR]


def ag1_phi(modeller, satirlar):
    """(tohum x satir) phi tahmini; her satir kendi katinin modelinden."""
    X, fold = satirlar[SET_A].to_numpy(float), satirlar["fold"].to_numpy(int)
    phi = np.full((len(modeller), len(X)), np.nan)
    for s, m in enumerate(modeller):
        for kat in np.unique(fold):
            i = fold == kat
            phi[s, i] = m[kat](X[i])
    return phi


def ag2_modelleri(df):
    """116 gercek deneyle Ag 2: tohum basina tahmin fonksiyonu ve secilen mimari."""
    X, y = df[GIRDILER].to_numpy(float), np.log(df["qu_kPa"].to_numpy(float))
    aglar, ic = {ad: [] for ad in MIMARILER}, {ad: [] for ad in MIMARILER}
    for t in TOHUMLAR:
        ie, iv = ic_dogrulama_ayir(df["kaynak_yayin"], np.arange(len(y)), t)
        olcek = StandardScaler().fit(X[ie])
        mu, sd = y[ie].mean(), y[ie].std()
        for ad, katmanlar in MIMARILER.items():
            ag = MLP(katmanlar, gizli="tanh", tohum=t)
            g = ag.egit(olcek.transform(X[ie]).T, ((y[ie] - mu) / sd)[None],
                        olcek.transform(X[iv]).T, ((y[iv] - mu) / sd)[None],
                        optimizer="adam", eta=1e-2, batch=16, epoch=EPOCH, sabir=SABIR)
            aglar[ad].append(lambda Z, ag=ag, o=olcek, mu=mu, sd=sd:
                             np.exp(ag.tahmin(o.transform(Z).T)[0] * sd + mu))
            ic[ad].append(min(g["dogrulama"]))
    secilen = min(ic, key=lambda ad: np.median(ic[ad]))
    return aglar[secilen], secilen


def qu_ag2(aglar, g, phi):
    """phi: (tohum x satir); g: gama, B, D, L_B sozlugu. Donus (tohum x satir) kPa."""
    return np.array([f(np.column_stack([p, g["gama"], g["B"], g["D"], g["L_B"]]))
                     for f, p in zip(aglar, phi)])


def qu_formul(g, phi):
    return np.array([qu_terzaghi(g["B"], g["D"], g["L_B"], g["gama"], p) for p in phi])


def main():
    assert GIRDILER == ["phi_deg", "gama_kNm3", "B_m", "D_m", "L_B"], GIRDILER
    for alt in ("sonuclar", "veri/islenmis"):
        (KOK_CIKTI / alt).mkdir(parents=True, exist_ok=True)
    d1 = gorev_verisi(pd.read_csv(VERI), "phi_tumu")
    df = pd.read_csv(KOK / "veri" / "islenmis" / "asama2_sig_temel.csv")
    st = pd.read_csv(KOK / "veri" / "islenmis" / "sentetik_temel.csv")
    st = st[st.iri_ince == "iri"].reset_index(drop=True)
    sat = d1.set_index("id").loc[st.kaynak_id].reset_index()
    assert (sat.fold.to_numpy() == st.fold.to_numpy()).all()

    su = (st.yasu_derinligi_m <= st.D_m + st.B_m).to_numpy()
    geo = {"gama": st.gama_kNm3.to_numpy(float) - GAMA_SU * su, "B": st.B_m.to_numpy(float),
           "D": st.D_m.to_numpy(float), "L_B": st.L_B.to_numpy(float)}

    m1 = ag1_modelleri(d1)
    m2, mimari = ag2_modelleri(df)
    phi = ag1_phi(m1, sat)
    phi_et = np.tile(sat.phi_deg.to_numpy(float), (len(TOHUMLAR), 1))

    # Ag 1 kontrolu: Kisi 2'nin kayitli kat disi tahminleriyle ayni mi
    kayit = pd.read_csv(KOK / "sonuclar" / "mlp_ag1_tahmin.csv")
    kayit = kayit[kayit.gorev == "phi_tumu"].reset_index(drop=True)
    assert np.allclose(kayit.gercek, d1.phi_deg, atol=1e-2), "satir sirasi farkli"
    fark = np.abs(ag1_phi(m1, d1) - kayit[[f"MLP_A_{t}" for t in TOHUMLAR]].to_numpy().T).max()

    # egitim araligi: 116 deneyin en kucuk ve en buyuk degerleri
    sinir = {k: (df[s].min(), df[s].max()) for k, s in
             (("phi", "phi_deg"), ("gama", "gama_kNm3"), ("B", "B_m"), ("D", "D_m"), ("L_B", "L_B"))}
    deger = {"phi": phi.mean(0), **geo}
    dis = {k: (deger[k] < a) | (deger[k] > b) for k, (a, b) in sinir.items()}
    icinde = ~np.any(list(dis.values()), axis=0)

    zincir, formul = qu_ag2(m2, geo, phi), qu_formul(geo, phi)
    ag2_et, formul_et = qu_ag2(m2, geo, phi_et), qu_formul(geo, phi_et)

    satir = pd.DataFrame({"kaynak_id": st.kaynak_id, "saha": st.saha, "fold": st.fold,
                          "spt_n": sat.spt_n, **{k: v for k, v in geo.items()}, "su_duzeltmesi": su.astype(int),
                          "phi_etiket": sat.phi_deg, "phi_ag1": phi.mean(0), "phi_ag1_std": phi.std(0, ddof=1),
                          "qu_zincir": zincir.mean(0), "qu_zincir_std": zincir.std(0, ddof=1),
                          "qu_terzaghi_phi_ag1": formul.mean(0), "qu_terzaghi_phi_etiket": formul_et[0],
                          **{f"{k}_aralik_disi": v.astype(int) for k, v in dis.items()},
                          "aralik_ici": icinde.astype(int)})
    satir.round(3).to_csv(KOK_CIKTI / "sonuclar" / "zincir_satir.csv", index=False)

    # tutarlilik: ortanca mutlak fark (%), ortanca oran; tohum basina, sonra ortalama
    ciftler = {"zincir / Terzaghi (ikisi de Ağ 1 φ'si)": (zincir, formul),
               "Ağ 2 / Terzaghi (ikisi de etiket φ'si)": (ag2_et, formul_et),
               "zincir / Ağ 2 (etiket φ'si), Ağ 1 hatasının etkisi": (zincir, ag2_et),
               "Terzaghi (Ağ 1 φ'si) / Terzaghi (etiket φ'si)": (formul, formul_et)}
    gruplar = {"tümü": np.ones(len(st), bool), "aralık içi": icinde, "aralık dışı": ~icinde}
    tut = []
    for ad, (a, b) in ciftler.items():
        for gr, i in gruplar.items():
            o = a[:, i] / b[:, i]
            f = np.median(np.abs(o - 1), axis=1) * 100
            tut.append({"karsilastirma": ad, "grup": gr, "n": int(i.sum()),
                        "ortanca_mutlak_fark_yuzde": f.mean(), "std": f.std(ddof=1),
                        "ortanca_oran": np.median(o, axis=1).mean()})
    tut = pd.DataFrame(tut)
    tut.round(3).to_csv(KOK_CIKTI / "sonuclar" / "zincir_tutarlilik.csv", index=False)

    # duyarlilik: tek girdi degisir, digerleri sabit
    def carp(k, c):
        return {**geo, k: geo[k] * c}, phi

    def n_carp(c):
        s2 = sat.copy()
        s2["spt_n"] = sat.spt_n * c
        return geo, ag1_phi(m1, s2)

    denemeler = [("SPT N", "−%20", *n_carp(0.8)), ("SPT N", "+%20", *n_carp(1.2)),
                 ("φ", "−1,5°", geo, phi - 1.5), ("φ", "+1,5°", geo, phi + 1.5)]
    for k, ad in (("gama", "γ"), ("B", "B"), ("D", "D"), ("L_B", "L/B")):
        denemeler += [(ad, "−%20", *carp(k, 0.8)), (ad, "+%20", *carp(k, 1.2))]
    duy = []
    for ad, degisim, g, p in denemeler:
        z, f = qu_ag2(m2, g, p) / zincir - 1, qu_formul(g, p) / formul - 1
        for gr, i in gruplar.items():
            m = np.median(z[:, i], axis=1) * 100
            beklenen = np.sign(z[:, i]) == np.sign(f[:, i])
            duy.append({"girdi": ad, "degisim": degisim, "grup": gr, "n": int(i.sum()),
                        "zincir_ortanca_yuzde": m.mean(), "zincir_std": m.std(ddof=1),
                        "terzaghi_ortanca_yuzde": np.median(f[:, i], axis=1).mean() * 100,
                        "ayni_yon_yuzde": np.nan if ad == "L/B" else beklenen.mean() * 100})
    duy = pd.DataFrame(duy)
    duy.round(3).to_csv(KOK_CIKTI / "sonuclar" / "zincir_duyarlilik.csv", index=False)

    fig, (e1, e2) = plt.subplots(1, 2, figsize=(12, 4.8))
    for i, ad, renk in ((icinde, "aralık içi", "tab:blue"), (~icinde, "aralık dışı", "tab:orange")):
        e1.errorbar(formul.mean(0)[i], zincir.mean(0)[i], yerr=zincir.std(0, ddof=1)[i], fmt="o",
                    ms=5, alpha=0.8, color=renk, label=f"{ad} (n = {int(i.sum())})")
    u = [min(formul.min(), zincir.min()) * 0.8, max(formul.max(), zincir.max()) * 1.2]
    e1.plot(u, u, "k--", lw=1)
    e1.set(xscale="log", yscale="log", xlabel="Terzaghi, Ağ 1 φ'siyle (kPa)", ylabel="Zincir qu (kPa)",
           title="Tutarlılık (doğruluk değil)")
    e1.legend()
    t = duy[duy.grup == "tümü"]
    yer = np.arange(len(t))[::-1]
    e2.barh(yer + 0.2, t.zincir_ortanca_yuzde, 0.4, xerr=t.zincir_std, color="tab:blue", label="zincir")
    e2.barh(yer - 0.2, t.terzaghi_ortanca_yuzde, 0.4, color="0.6", label="Terzaghi")
    e2.set_yticks(yer, t.girdi + " " + t.degisim)
    e2.axvline(0, color="k", lw=0.8)
    e2.set(xlabel="qu'da ortanca değişim (%)", title=f"Duyarlılık (tümü, n = {len(st)})")
    e2.legend()
    fig.tight_layout()
    fig.savefig(KOK_CIKTI / "sonuclar" / "zincir.png", dpi=150)

    def v(x, nd=1):
        return f"{x:.{nd}f}".replace(".", ",").replace("-", "−")

    t1 = "\n".join(f"| {r.karsilastirma} | {r.grup} | {r.n} | {v(r.ortanca_mutlak_fark_yuzde)} ± {v(r['std'])} | "
                   f"{v(r.ortanca_oran, 2)} |" for _, r in tut.iterrows())
    t2 = "\n".join(f"| {r.girdi} {r.degisim} | {r.grup} | {v(r.zincir_ortanca_yuzde)} ± {v(r.zincir_std)} | "
                   f"{v(r.terzaghi_ortanca_yuzde)} | {'—' if np.isnan(r.ayni_yon_yuzde) else v(r.ayni_yon_yuzde, 0)} |"
                   for _, r in duy[duy.grup != "aralık dışı"].iterrows())
    t3 = "\n".join(f"| {k} | {v(a, 2)}–{v(b, 2)} | {v(deger[k].min(), 2)}–{v(deger[k].max(), 2)} | {int(dis[k].sum())} |"
                   for k, (a, b) in sinir.items())
    (KOK_CIKTI / "veri" / "islenmis" / "kontrol_zincir.md").write_text(f"""# Kontrol notu: uçtan uca zincir, SPT → Ağ 1 → φ → Ağ 2 → qu (5G-4)

**Bu not doğruluk ölçmez.** Aynı yerde hem SPT hem ölçülmüş qu bulunan veri yok. Gösterilen yalnız zincirin
Terzaghi ile tutarlılığı ve girdilere duyarlılığıdır. Terzaghi burada gerçek değer değil, karşılaştırma noktasıdır.

Betik: `kod/zincir_ag1_ag2.py`. Çıktılar: `sonuclar/zincir_satir.csv`, `zincir_tutarlilik.csv`,
`zincir_duyarlilik.csv`, `zincir.png`. Tohumlar 42–46; ± tohumlar arası standart sapmadır.

## Kurulum ve varsayımlar

- Satırlar: Taipei'nin {len(st)} iri daneli numunesi, derinlik ≤ 6 m. İnce daneli satırlar kapsam dışı (Ağ 2 yalnız φ alır).
- **B, D, L/B sondajdan gelmez.** S1'in rastgele geometrisi (`sentetik_temel.csv`) kullanıldı; gerçek temel değildir.
- γ: `gama_kullanilan`; yeraltı suyu temel tabanından B derinliğe kadar olan {int(su.sum())} satırda γ − 9,81 (S4 ile aynı kural).
- Numunenin φ'si temel altının tamamı için geçerli sayıldı.
- Ağ 1: ana model (A seti). Her numune φ'yi, sahasını eğitimde görmeyen ağdan aldı. φ etiketi ölçüm değil, korelasyon + gürültüdür.
- Kişi 2'nin kayıtlı φ tahminleriyle (`mlp_ag1_tahmin.csv`) en büyük fark: {fark:.4f}°.
- Ağ 2: 116 gerçek deneyin tamamıyla, ilk tur girdileriyle eğitildi. İç doğrulamayla seçilen mimari: {mimari}.

## Ağ 2'nin eğitim aralığı

| girdi | 116 deney | zincir satırları | aralık dışı satır |
|---|---|---|---|
{t3}

En az bir girdisi aralık dışında olan satır: **{int((~icinde).sum())} / {len(st)}**. φ için 5 tohumun ortalamasına bakıldı.
Bu satırlarda Ağ 2 dışa değer biçer (ekstrapolasyon); sonuçları güvenilir sayılmaz.

## Tutarlılık

Ortanca mutlak fark (%) ve ortanca oran, ilk büyüklüğün ikinciye göre değeridir.

| karşılaştırma | grup | n | ortanca mutlak fark % | ortanca oran |
|---|---|---|---|---|
{t1}

## Duyarlılık

Her satırda yalnız bir girdi değişti. SPT N değişikliği Ağ 1'den geçer, diğerleri doğrudan Ağ 2'ye girer.
"Aynı yön": zincirin Terzaghi ile aynı yönde değiştiği satır × tohum oranı. L/B Terzaghi sürümünde yer almadığı için yazılmadı.

| değişen girdi | grup | zincir, qu değişimi % | Terzaghi % | aynı yön % |
|---|---|---|---|---|
{t2}

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, {platform.platform()}.
""", encoding="utf-8")
    print("Ag 2 mimari:", mimari, "| Ag 1 kayitli tahminle en buyuk fark:", round(float(fark), 4), "derece")
    print("aralik disi:", {k: int(x.sum()) for k, x in dis.items()}, "| aralik ici satir:", int(icinde.sum()), "/", len(st))
    print(tut.round(2).to_string(index=False))
    print(duy.round(1).to_string(index=False))
    print("Bitti:", KOK_CIKTI, "(HIZLI: skorlar anlamsiz)" if HIZLI else "")


if __name__ == "__main__":
    main()
