"""Faz 5 (5E): Ağ 1 MLP'nin dış test katlarındaki sonucu, baseline'larla yan yana.
degerlendir_mlp_ag2.py'nin Ağ 1 karşılığı.

Çalıştırma: python kod/degerlendir_mlp_ag1.py          (tam; dış test burada bir kez kullanılır)
            python kod/degerlendir_mlp_ag1.py --hizli  (yalnız kodun çalıştığını dener;
                                                        etiketler KARIŞTIRILIR, skorlar anlamsızdır)

Ayarlar koşudan ÖNCE kilitlendi (5B-5D, yalnız iç doğrulamayla): tanh 8, Xavier, Adam,
η = 0,01, batch 16.
  MLP                 ANA SONUÇ. L2 1e-2, sabit 500 epoch. Doğrulama kümesi gerekmediği için
                      baseline'lar gibi dış eğitimin tamamıyla eğitilir.
  MLP_erken_durdurma  İKİNCİL. L2 yok, sabır 50. Dış eğitimin yaklaşık %80'iyle eğitilir,
                      kalanı (saha bazlı iç doğrulama) durma anını seçer.
İkisi de raporlanır; hangisinin ana sonuç olduğu teste bakılarak değiştirilmez.
Ölçekleyiciler yalnız ağın eğitildiği satırlardan öğrenilir. cu için hedef ln(cu),
metrikler kPa'dır. Baseline'lar aynı ortamda yeniden hesaplanır (baseline_ag1.csv
değiştirilmez). Görevler ve girdi setleri baseline_ag1.py ile aynıdır; B seti formülün
kendi girdileridir, yalnız üst sınır referansıdır.

Karşılaştırma: A setinde RMSE'si en düşük ML baseline'ı ile tohum başına RMSE farkı.
Fark (ortalama) tohumlar arası standart sapmasını aşıyorsa "std'yi aşıyor" yazılır.

Çıktı: sonuclar/mlp_ag1.csv, mlp_ag1_kat.csv, mlp_ag1_kiyas.csv, mlp_ag1_tahmin.csv,
       mlp_ag1_egri.csv.gz, mlp_ag1_dagilim.png, mlp_ag1_egriler.png,
       veri/islenmis/kontrol_mlp_ag1.md      (--hizli: /tmp/mlp_ag1_hizli altına)
"""
import platform
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import (GOREVLER, MODELLER, VERI, formul_denetle,  # noqa: E402
                          formul_tahmini, gorev_verisi, model_uret)
from degerlendirme import (TOHUMLAR, capraz_tahmin, ic_dogrulama_ayir,  # noqa: E402
                           kat_ayir, kaydet, metrikler, sonuc_satirlari)
from mlp_numpy import MLP  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
HIZLI = "--hizli" in sys.argv
KOK_CIKTI = Path("/tmp/mlp_ag1_hizli") if HIZLI else KOK
EPOCH, SABIR = (20, 5) if HIZLI else (500, 50)
ETA, BATCH, GIZLI = 1e-2, 16, [8]
ANA, IKINCIL = "MLP", "MLP_erken_durdurma"
L2 = {ANA: 1e-2, IKINCIL: 0.0}
BIRIM = {"phi_deg": "derece", "cu_kpa": "kPa"}


def egit(X, y, tohum, l2, X_dog=None, y_dog=None, sabir=None):
    """Ölçekleyip eğitir. Dönüş: (tahmin fonksiyonu, geçmiş)."""
    olcek = StandardScaler().fit(X)
    mu, sd = y.mean(), y.std()
    dog = () if X_dog is None else (olcek.transform(X_dog).T, ((y_dog - mu) / sd)[None])
    ag = MLP([X.shape[1], *GIZLI, 1], gizli="tanh", l2=l2, tohum=tohum)
    g = ag.egit(olcek.transform(X).T, ((y - mu) / sd)[None], *dog, optimizer="adam",
                eta=ETA, batch=BATCH, epoch=EPOCH, sabir=sabir)
    return (lambda Xg: ag.tahmin(olcek.transform(Xg).T)[0] * sd + mu), g


def mlp_tahminleri(X, y, d, gorev, girdi_seti):
    """Her satırın, sahasını görmeyen ağlardan tahmini (tohum x satır) ve iç eğriler."""
    tahmin = {m: np.full((len(TOHUMLAR), len(y)), np.nan) for m in (ANA, IKINCIL)}
    egriler, epochlar = [], []
    for s, tohum in enumerate(TOHUMLAR):
        for kat, egitim, test in kat_ayir(d["fold"]):
            ie, iv = ic_dogrulama_ayir(d["saha"], egitim, tohum)
            sahalar = [set(d["saha"].iloc[i]) for i in (ie, iv, test)]
            assert not (sahalar[0] & sahalar[1] or sahalar[0] & sahalar[2]
                        or sahalar[1] & sahalar[2]), "saha sızıntısı"
            f, _ = egit(X[egitim], y[egitim], tohum, L2[ANA])
            tahmin[ANA][s, test] = f(X[test])
            f, g_ik = egit(X[ie], y[ie], tohum, L2[IKINCIL], X[iv], y[iv], SABIR)
            tahmin[IKINCIL][s, test] = f(X[test])
            epochlar.append(g_ik["en_iyi_epoch"] + 1)
            _, g_ana = egit(X[ie], y[ie], tohum, L2[ANA], X[iv], y[iv])  # yalnız öğrenme eğrisi
            for ad, g in ((ANA, g_ana), (IKINCIL, g_ik)):
                n = len(g["egitim"])
                egriler.append(pd.DataFrame({
                    "gorev": gorev, "girdi_seti": girdi_seti, "model": ad, "kat": kat,
                    "tohum": tohum, "epoch": np.arange(1, n + 1),
                    "egitim": g["egitim"], "dogrulama": g["dogrulama"]}))
    return tahmin, pd.concat(egriler, ignore_index=True), float(np.median(epochlar))


def kiyasla(y, tahminler, fold, gorev, girdi_seti):
    """MLP'ler ile en iyi ML baseline'ı: tohum başına RMSE farkı ve kazanılan kat sayısı."""
    def rmse(t, i=slice(None)):
        return np.array([metrikler(y[i], np.asarray(x)[i])["rmse"] for x in t])
    en_iyi = min(MODELLER, key=lambda ad: rmse(tahminler[ad]).mean())
    satirlar = []
    for ad in (ANA, IKINCIL):
        fark = rmse(tahminler[ad]) - rmse(tahminler[en_iyi])
        katlar = [rmse(tahminler[ad], test).mean() < rmse(tahminler[en_iyi], test).mean()
                  for _, _, test in kat_ayir(fold)]
        std = fark.std(ddof=1)
        yon = "MLP iyi" if fark.mean() < 0 else "baseline iyi"
        satirlar.append({"gorev": gorev, "girdi_seti": girdi_seti, "model": ad,
                         "en_iyi_baseline": en_iyi, "rmse_mlp": rmse(tahminler[ad]).mean(),
                         "rmse_baseline": rmse(tahminler[en_iyi]).mean(),
                         "fark_ort": fark.mean(), "fark_std": std,
                         "mlp_iyi_kat": f"{sum(katlar)}/{len(katlar)}",
                         "sonuc": yon + (", std'yi aşıyor" if abs(fark.mean()) > std
                                         else ", std içinde")})
    return satirlar


def main():
    (KOK_CIKTI / "sonuclar").mkdir(parents=True, exist_ok=True)
    (KOK_CIKTI / "veri" / "islenmis").mkdir(parents=True, exist_ok=True)
    basla = time.perf_counter()
    if HIZLI:
        print("HIZLI MOD: etiketler karıştırıldı, skorlar anlamsızdır.\n")
    df = pd.read_csv(VERI)
    satirlar, katlar, kiyas, egriler, tahmin_tablolari = [], [], [], [], []
    cizim, durma = {}, {}
    for gorev, tanim in GOREVLER.items():
        d = gorev_verisi(df, gorev)
        formul_denetle(d, gorev)
        hedef = tanim["hedef"]
        y_ham = d[hedef].to_numpy(float)
        if HIZLI:
            y_ham = np.random.default_rng(0).permutation(y_ham)
        ileri, geri = (np.log, np.exp) if gorev == "cu" else (np.asarray, np.asarray)
        formul = np.asarray(formul_tahmini(d, gorev), dtype=float)
        satirlar += sonuc_satirlari("Ağ 1", hedef, gorev, "Formül", y_ham, [formul])
        satir = d[["saha", "fold"]].copy()
        satir.insert(0, "gorev", gorev)
        satir["gercek"], satir["formul"] = y_ham, formul

        for s_ad, sutunlar in tanim["setler"].items():
            X = d[sutunlar].to_numpy(float)
            tahminler = {ad: [capraz_tahmin(lambda: model_uret(ad, t, gorev), X, y_ham, d["fold"])
                              for t in TOHUMLAR] for ad in MODELLER}
            mlp, egri, durma[f"{gorev}_{s_ad}"] = mlp_tahminleri(X, ileri(y_ham), d, gorev, s_ad)
            egriler.append(egri)
            for ad, t in mlp.items():
                assert np.isfinite(t).all()
                tahminler[ad] = list(geri(t))
                for i, tohum in enumerate(TOHUMLAR):
                    satir[f"{ad}_{s_ad}_{tohum}"] = tahminler[ad][i]
            for ad, t in tahminler.items():
                satirlar += sonuc_satirlari("Ağ 1", hedef, f"{gorev}_{s_ad}", ad, y_ham, t)
                for kat, _, test in kat_ayir(d["fold"]):
                    m = pd.DataFrame([metrikler(y_ham[test], x[test]) for x in t]).mean()
                    katlar.append({"gorev": gorev, "girdi_seti": s_ad, "model": ad, "kat": kat,
                                   "n": len(test), **m.to_dict()})
            kiyas += kiyasla(y_ham, tahminler, d["fold"], gorev, s_ad)
            if s_ad == "A":
                cizim[gorev] = (y_ham, formul, tahminler, kiyas[-1]["en_iyi_baseline"], hedef)
            print(f"{gorev} {s_ad} bitti ({time.perf_counter() - basla:.0f} s)", flush=True)
        tahmin_tablolari.append(satir)

    sonuclar = KOK_CIKTI / "sonuclar"
    tablo = kaydet(satirlar, sonuclar / "mlp_ag1.csv")
    kiyas, egri = pd.DataFrame(kiyas), pd.concat(egriler, ignore_index=True)
    pd.DataFrame(katlar).round(4).to_csv(sonuclar / "mlp_ag1_kat.csv", index=False)
    kiyas.round(4).to_csv(sonuclar / "mlp_ag1_kiyas.csv", index=False)
    pd.concat(tahmin_tablolari, ignore_index=True).round(3).to_csv(
        sonuclar / "mlp_ag1_tahmin.csv", index=False)
    egri.to_csv(sonuclar / "mlp_ag1_egri.csv.gz", index=False, float_format="%.5g")

    fig, eksenler = plt.subplots(len(cizim), 3, figsize=(12, 4 * len(cizim)))
    for sira, (gorev, (y, formul, t, en_iyi, hedef)) in zip(eksenler, cizim.items()):
        for eksen, (baslik, x) in zip(sira, (("Formül", formul), (en_iyi, t[en_iyi][0]),
                                             (ANA, t[ANA][0]))):
            eksen.scatter(y, x, s=14, alpha=0.6)
            sinir = [min(y.min(), x.min()), max(y.max(), x.max())]
            eksen.plot(sinir, sinir, "k--", lw=1)
            eksen.set(title=f"{gorev}: {baslik}", xlabel=f"etiket {hedef} ({BIRIM[hedef]})",
                      ylabel="tahmin")
    fig.suptitle("Ağ 1, dış test tahminleri (A seti, tohum 42)")
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(sonuclar / "mlp_ag1_dagilim.png", dpi=150)
    plt.close(fig)

    fig, eksenler = plt.subplots(1, len(cizim), figsize=(5 * len(cizim), 4))
    for eksen, gorev in zip(eksenler, cizim):
        t = egri[(egri.gorev == gorev) & (egri.girdi_seti == "A") & (egri.model == ANA)]
        med = t.groupby("epoch")[["egitim", "dogrulama"]].median()
        eksen.plot(med.index, med.egitim, label="iç eğitim")
        eksen.plot(med.index, med.dogrulama, label="iç doğrulama")
        eksen.set(title=f"{gorev} (A seti)", xlabel="epoch", yscale="log")
    eksenler[0].set_ylabel("kayıp (ölçekli, 1/2 MSE, medyan)")
    eksenler[0].legend()
    fig.suptitle(f"Ağ 1, {ANA}: öğrenme eğrileri")
    fig.tight_layout()
    fig.savefig(sonuclar / "mlp_ag1_egriler.png", dpi=150)
    plt.close(fig)

    md = ["| Görev | Girdi | Model | n | MdAPE % | RMSE | R² | MAE |", "|---|---|---|---|---|---|---|---|"]
    for r in tablo.itertuples():
        g, s = (r.veri, "–") if r.model == "Formül" else r.veri.rsplit("_", 1)
        md.append(f"| {g} | {s} | {r.model} | {r.n} | {r.mdape_ort:.2f} ± {r.mdape_std:.2f} | "
                  f"{r.rmse_ort:.2f} ± {r.rmse_std:.2f} | {r.r2_ort:.3f} ± {r.r2_std:.3f} | "
                  f"{r.mae_ort:.2f} ± {r.mae_std:.2f} |")
    km = ["| Görev | Girdi | Model | En iyi baseline | RMSE farkı (MLP − baseline) | İyi kat | Sonuç |",
          "|---|---|---|---|---|---|---|"]
    for r in kiyas.itertuples():
        km.append(f"| {r.gorev} | {r.girdi_seti} | {r.model} | {r.en_iyi_baseline} | "
                  f"{r.fark_ort:+.3f} ± {r.fark_std:.3f} | {r.mlp_iyi_kat} | {r.sonuc} |")
    nl = "\n"
    (KOK_CIKTI / "veri" / "islenmis" / "kontrol_mlp_ag1.md").write_text(f"""# Kontrol notu: Ağ 1 MLP, dış test sonucu (5E)
{"**HIZLI MOD: etiketler karıştırıldı, skorlar anlamsızdır.**" if HIZLI else ""}
Betik: `kod/degerlendir_mlp_ag1.py`. Ayarlar koşudan önce, yalnız iç doğrulamayla kilitlendi (5B-5D):
tanh 8, Xavier, Adam, η = {ETA}, batch {BATCH}. Tohumlar {list(TOHUMLAR)}, saha bazlı 5 dış kat.

- `{ANA}` (ana sonuç): L2 {L2[ANA]}, sabit {EPOCH} epoch, dış eğitimin tamamı.
- `{IKINCIL}` (ikincil): L2 yok, sabır {SABIR}, dış eğitimin yaklaşık %80'i. Medyan en iyi epoch: {durma}.

## Sonuçlar (tohum ortalaması ± std)

RMSE ve MAE birimi φ için derece, cu için kPa.

{nl.join(md)}

## En iyi ML baseline ile kıyas

En iyi baseline, dış testteki RMSE'ye göre seçildi (MLP'nin aleyhine, temkinli bir kıyas).
Negatif fark MLP'nin daha iyi olduğunu gösterir. "Std", farkın tohumlar arası standart sapmasıdır; yalnız
model rastgeleliğini ölçer, saha veya veri belirsizliğini ölçmez.

{nl.join(km)}

## Sınırlılıklar

- Etiketler ölçüm değil, korelasyon + gürültüyle üretilmiş zayıf etiketlerdir; skorlar formülün geri öğrenilmesini gösterir. B seti üst sınır referansıdır.
- Ayarlar tüm katların iç doğrulama sonuçlarıyla seçildi; bir katın test satırları diğer katların eğitiminde olduğundan seçim tam iç içe (nested) değildir.
- Ayar araması phi_tumu ve cu için A setinde yapıldı; phi_aralik_ici ve B setine aynı ayarlar uygulandı.
- Baseline'larda hiperparametre ayarı yok (scikit-learn varsayılanları).

Ortam: Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, \
scikit-learn {sklearn.__version__}, matplotlib {matplotlib.__version__}, {platform.platform()}.
Toplam süre: {time.perf_counter() - basla:.0f} s.
""", encoding="utf-8")

    print()
    print(tablo[["veri", "model", "n", "mdape_ort", "rmse_ort", "rmse_std", "r2_ort", "mae_ort"]]
          .to_string(index=False))
    print()
    print(kiyas.round(3).to_string(index=False))
    print(f"\nBitti: {KOK_CIKTI}  ({time.perf_counter() - basla:.0f} s)")


if __name__ == "__main__":
    main()
