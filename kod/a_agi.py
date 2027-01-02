"""Görev 3: A Ağı. Her SPT noktası için zemin parametresi ve belirsizliği (Colab'da çalıştırılır, PyTorch).

python kod/a_agi.py --saha 50000 --dogrulama 5000 --ingiltere veri/islenmis/ortak_ingiltere.csv
python kod/a_agi.py --hizli      (kod denemesi; sonuçlar geçersiz)

Çıktılar (kafa başına ortalama ve log-varyans, Gauss olabilirlik kaybı, maske ile yalnız ilgili kafa):
  ince: ln(cu), ln(M) (M = 1/mv, ödometre modülü);  iri: φ′, ln(Es)
Girdiler (ozellik): ln(1 + N_ham), refü ve penetrasyon, ER/60 (+ bilinmiyor bayrağı), derinlik (+ eksik), tahmini
  σ′v0 (okunan γ ve su ile; γ yoksa 19, su yoksa yok), ince/iri, FC, LL, PL, w, γ (+ her biri için eksik bayrağı).
  Eksik değer 0 yazılır ve bayrağı 1 olur; medyanla doldurulmaz.
Eğitim:
  1) ön eğitim: yalnız sentetik (eğitim kümesi); erken durdurma sentetik doğrulama kümesinde (farklı korelasyon
     katsayılarıyla üretilir, formül ezberleme burada görünür)
  2) ince ayar: Mbarak (ölçülmüş cu), 10 kat küçük öğrenme hızı; ilk katmanı dondurma da denenir
  3) test: Mbarak'ta 5 katlı çapraz doğrulama (saha bilgisi yok, aynı satırlar aynı katta; kil_agi.katlar),
     dış test İngiltere (135) ve Ankara (4), ikisi de hiç eğitime girmez.
Karşılaştırma: yalnız sentetik, yalnız gerçek, sentetik + gerçek (iki ince ayar türü); Stroud, yeniden
  uydurulan doğrusal, Random Forest (N60, PI, w). 5 tohumlu topluluk; belirsizlik = ağların kendi varyansı +
  ağlar arası yayılım. Metrikler: log RMSE, R² (log), 1,5 kat içinde kalan oran, %80 aralığın kapsama oranı.
Çıktı dosyaları: sonuclar/a_agi_karsilastirma.csv, a_agi_ozet.md, a_agi_kapsam.json (Görev 4 için eğitim
  aralıkları), a_agi_model.pt (ön eğitilmiş + ince ayarlı topluluk).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from korelasyon import cu_stroud  # noqa: E402
from mekanik import GW  # noqa: E402
from sentetik_uret import uret  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
SONUC = KOK / "sonuclar"
TOHUMLAR = [42, 43, 44, 45, 46]
KAFALAR = ["ln_cu", "ln_M", "phi", "ln_Es"]
KAT = 5


# ---------------------------------------------------------------- özellikler
LAB = ["FC", "LL", "PL", "w", "gama"]
OZ_AD = (["ln_N", "refu", "refu_cm", "er", "er_yok", "z", "z_yok", "ln_sv", "ince"] + LAB + [c + "_yok" for c in LAB])


def ozellik(d):
    """Şema satırları -> özellik matrisi (np.float32). Uygulama ile aynı bilgiyi kullanır (gerçek γ veya su değil)."""
    n = d.N_ham.to_numpy(float)
    er = d.ER.to_numpy(float)
    er_yok = d.ER_bilinmiyor.astype(bool).to_numpy() | np.isnan(er)
    z = d.z.to_numpy(float)
    z_yok = np.isnan(z)
    g = d.gama.to_numpy(float)
    g_k = np.where(np.isnan(g), 19.0, g)
    su = pd.to_numeric(d.su_okunan, errors="coerce").to_numpy(float)
    zz = np.where(z_yok, 0.0, z)
    sv = g_k * zz - GW * np.clip(zz - np.where(np.isnan(su), 1e9, su), 0, None)
    X = [np.log1p(n), d.refu.astype(float).to_numpy(), np.nan_to_num(d.get("refu_cm", pd.Series(np.nan, d.index))
         .to_numpy(float)) / 45, np.where(er_yok, 1.0, er / 60), er_yok.astype(float), zz / 10, z_yok.astype(float),
         np.log1p(np.clip(sv, 0, None)) / 5, (d.sinif == "ince").to_numpy(float)]
    for c in LAB:
        v = d[c].to_numpy(float)
        X.append(np.nan_to_num(v) / {"FC": 100, "LL": 100, "PL": 50, "w": 50, "gama": 20}[c])
    for c in LAB:
        X.append(np.isnan(d[c].to_numpy(float)).astype(float))
    return np.column_stack(X).astype(np.float32)


def hedef(d):
    """(Y, maske), sütunlar KAFALAR sırasında."""
    cu, mv, phi, es = (d.get(c, pd.Series(np.nan, d.index)).to_numpy(float)
                       for c in ("cu_gercek", "mv_gercek", "phi_gercek", "Es_gercek"))
    Y = np.column_stack([np.log(cu), np.log(1 / mv), phi / 10, np.log(es)])
    return np.nan_to_num(Y).astype(np.float32), (~np.isnan(Y)).astype(np.float32)


# ---------------------------------------------------------------- ağ
class AAgi(nn.Module):
    """Çıktılar ölçeklenmiş: hedef = (y - ym) / ys (ym, ys sentetik eğitim verisinden, ağla birlikte saklanır)."""

    def __init__(self, n_girdi, ym, ys, gizli=(64, 64)):
        super().__init__()
        self.register_buffer("ym", torch.tensor(ym, dtype=torch.float32))
        self.register_buffer("ys", torch.tensor(ys, dtype=torch.float32))
        k, boy = [], n_girdi
        for h in gizli:
            k += [nn.Linear(boy, h), nn.ReLU()]
            boy = h
        self.govde = nn.Sequential(*k)
        self.ort = nn.Linear(boy, len(KAFALAR))
        self.logvar = nn.Linear(boy, len(KAFALAR))

    def forward(self, x):
        h = self.govde(x)
        return self.ort(h), self.logvar(h).clamp(-8, 4)


def olcek(Y, M):
    """Kafa başına ortalama ve std (maskeli)."""
    ym = np.array([Y[M[:, k] > 0, k].mean() for k in range(Y.shape[1])])
    ys = np.array([Y[M[:, k] > 0, k].std() for k in range(Y.shape[1])])
    return ym, np.where(ys > 0, ys, 1.0)


def kayip(ort, logvar, y, m):
    nll = 0.5 * (logvar + (y - ort) ** 2 / logvar.exp())
    return (nll * m).sum() / m.sum().clamp(min=1)


def egit(model, X, Y, M, Xv=None, Yv=None, Mv=None, lr=1e-3, epoch=40, batch=1024, sabir=6, tohum=42,
         dondur=False, kafa=None):
    torch.manual_seed(tohum)
    if dondur:
        for p in model.govde[0].parameters():
            p.requires_grad = False
    if kafa is not None:   # yalnız bir kafa öğrenilir (ince ayar: ln_cu)
        M = M * (np.arange(M.shape[1]) == kafa)
        Mv = None if Mv is None else Mv * (np.arange(Mv.shape[1]) == kafa)
    opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=lr)
    X, M = torch.tensor(X), torch.tensor(M)
    Y = (torch.tensor(Y) - model.ym) / model.ys
    if Xv is not None:
        Yv = ((torch.tensor(Yv) - model.ym) / model.ys).numpy()
    en_iyi, durum, bekle = np.inf, None, 0
    g = torch.Generator().manual_seed(tohum)
    for _ in range(epoch):
        model.train()
        for i in torch.randperm(len(X), generator=g).split(batch):
            opt.zero_grad()
            kayip(*model(X[i]), Y[i], M[i]).backward()
            opt.step()
        if Xv is not None:
            model.eval()
            with torch.no_grad():
                v = float(kayip(*model(torch.tensor(Xv)), torch.tensor(Yv), torch.tensor(Mv.astype(np.float32))))
            if v < en_iyi - 1e-4:
                en_iyi, durum, bekle = v, {k: t.clone() for k, t in model.state_dict().items()}, 0
            else:
                bekle += 1
                if bekle >= sabir:
                    break
    if durum is not None:
        model.load_state_dict(durum)
    for p in model.parameters():
        p.requires_grad = True
    return model


def tahmin(modeller, X, kafa):
    """Topluluk: (ortalama, toplam std) kafa ölçeğinde. Toplam varyans = ağların varyans ortalaması + ortalamaların varyansı."""
    o, v = [], []
    with torch.no_grad():
        for m in modeller:
            m.eval()
            a, lv = m(torch.tensor(X))
            sk = float(m.ys[kafa])
            o.append(a[:, kafa].numpy() * sk + float(m.ym[kafa])); v.append(lv[:, kafa].exp().numpy() * sk ** 2)
    o, v = np.array(o), np.array(v)
    return o.mean(0), np.sqrt(v.mean(0) + o.var(0))


# ---------------------------------------------------------------- metrikler
def metrik(y, t, s=None):
    ly, lt = np.log(y), np.log(t)
    r = {"n": len(y), "log_rmse": float(np.sqrt(np.mean((ly - lt) ** 2))),
         "r2_log": float(1 - np.sum((ly - lt) ** 2) / np.sum((ly - ly.mean()) ** 2)),
         "rmse_kpa": float(np.sqrt(np.mean((y - t) ** 2))), "kat_1_5": float(np.mean(np.abs(ly - lt) <= np.log(1.5))),
         "ort_oran": float(np.mean(t / y))}
    if s is not None:
        r["kapsama_80"] = float(np.mean(np.abs(ly - lt) <= 1.2816 * s))
    return r


def katlar(d):
    anahtar = d[["N_ham", "w", "LL", "PL", "cu_gercek"]].astype(str).agg("|".join, axis=1)
    g = anahtar.unique()
    sira = np.random.default_rng(481).permutation(len(g))
    return anahtar.map(dict(zip(g[sira], np.arange(len(g)) % KAT))).to_numpy()


# ---------------------------------------------------------------- deney
def main(n_saha, n_dog, ingiltere, hizli):
    ep_on, ep_ince = (3, 20) if hizli else (40, 200)
    tohumlar = TOHUMLAR[:2] if hizli else TOHUMLAR
    print("sentetik üretiliyor...", flush=True)
    tr = uret(n_saha, 1, "egitim"); va = uret(n_dog, 2, "dogrulama")
    tr, va = tr[~tr.dolgu & tr.N_ham.notna()], va[~va.dolgu & va.N_ham.notna()]
    Xs, (Ys, Ms) = ozellik(tr), hedef(tr)
    Xv, (Yv, Mv) = ozellik(va), hedef(va)
    ym, ys = olcek(Ys, Ms)

    ortak = pd.read_csv(KOK / "veri" / "islenmis" / "ortak_gercek.csv")
    mb = ortak[ortak.kaynak == "mbarak"].reset_index(drop=True)
    an = ortak[ortak.kaynak == "ankara"].reset_index(drop=True)
    dis = {"Ankara (4)": an}
    if ingiltere and Path(ingiltere).exists():
        dis["İngiltere (135)"] = pd.read_csv(ingiltere)
    Xm, (Ym, Mm) = ozellik(mb), hedef(mb)
    fold = katlar(mb)
    y_mb = mb.cu_gercek.to_numpy(float)

    # 1) ön eğitim
    on = []
    for s in tohumlar:
        torch.manual_seed(s)
        on.append(egit(AAgi(Xs.shape[1], ym, ys), Xs, Ys, Ms, Xv, Yv, Mv, lr=1e-3, epoch=ep_on, tohum=s))
        print("ön eğitim bitti, tohum", s, flush=True)
    torch.save([m.state_dict() for m in on], SONUC / "a_agi_on_egitim.pt")

    # sentetik doğrulamada kafa başına başarı (formül ezberleme kontrolü: farklı katsayı aralığı)
    sent = []
    for k, ad in enumerate(KAFALAR):
        mk = Mv[:, k] > 0
        o, s_ = tahmin(on, Xv[mk], k)
        y = Yv[mk, k]
        if ad == "phi":
            sent.append({"kafa": ad, "n": int(mk.sum()), "mae": float(np.mean(np.abs(o - y)) * 10),
                         "kapsama_80": float(np.mean(np.abs(o - y) <= 1.2816 * s_))})
        else:
            r = metrik(np.exp(y), np.exp(o), s_); r["kafa"] = ad; sent.append(r)

    # 2-3) Mbarak çapraz doğrulama
    import copy

    def ince_ayar(baz, X, Y, M, dondur, s):
        m = copy.deepcopy(baz)
        return egit(m, X, Y, M, lr=1e-4, epoch=ep_ince, batch=32, tohum=s, dondur=dondur, kafa=0)

    def sifirdan(X, Y, M, s):
        torch.manual_seed(s)
        return egit(AAgi(X.shape[1], ym, ys), X, Y, M, lr=1e-3, epoch=ep_ince, batch=32, tohum=s, kafa=0)

    yontemler = {"Yalnız sentetik": lambda tri: on,
                 "Yalnız gerçek": lambda tri: [sifirdan(Xm[tri], Ym[tri], Mm[tri], s) for s in tohumlar],
                 "Sentetik + gerçek": lambda tri: [ince_ayar(b, Xm[tri], Ym[tri], Mm[tri], False, s)
                                                   for b, s in zip(on, tohumlar)],
                 "Sentetik + gerçek, ilk katman donuk": lambda tri: [ince_ayar(b, Xm[tri], Ym[tri], Mm[tri], True, s)
                                                                    for b, s in zip(on, tohumlar)]}
    satir = []
    for ad, f in yontemler.items():
        t, sd = np.empty(len(mb)), np.empty(len(mb))
        for k in range(KAT):
            te, tri = fold == k, fold != k
            o, s_ = tahmin(f(tri), Xm[te], 0)
            t[te], sd[te] = np.exp(o), s_
        satir.append({"veri": "Mbarak (5 kat)", "yontem": ad, **metrik(y_mb, t, sd)})
        print("bitti:", ad, flush=True)
    n60 = np.minimum(mb.N_ham.to_numpy(float), 50)
    pi = (mb.LL - mb.PL).to_numpy(float)
    satir.append({"veri": "Mbarak (5 kat)", "yontem": "Stroud (formül)", **metrik(y_mb, np.asarray(cu_stroud(n60, pi)))})
    t_lin, t_rf = np.empty(len(mb)), np.empty(len(mb))
    Xrf = np.column_stack([n60, pi, mb.w])
    for k in range(KAT):
        te, tri = fold == k, fold != k
        t_lin[te] = LinearRegression().fit(n60[tri, None], y_mb[tri]).predict(n60[te, None])
        t_rf[te] = RandomForestRegressor(300, min_samples_leaf=3, random_state=42).fit(Xrf[tri], y_mb[tri]).predict(Xrf[te])
    satir.append({"veri": "Mbarak (5 kat)", "yontem": "Doğrusal, yeniden uydurulan", **metrik(y_mb, np.clip(t_lin, 1, None))})
    satir.append({"veri": "Mbarak (5 kat)", "yontem": "Random Forest (N60, PI, w)", **metrik(y_mb, t_rf)})

    # son modeller: Mbarak'ın tamamıyla
    tum = np.ones(len(mb), bool)
    son = {"Yalnız sentetik": on, "Yalnız gerçek": yontemler["Yalnız gerçek"](tum),
           "Sentetik + gerçek": yontemler["Sentetik + gerçek"](tum)}
    torch.save([m.state_dict() for m in son["Sentetik + gerçek"]], SONUC / "a_agi_model.pt")
    lin = LinearRegression().fit(n60[:, None], y_mb)
    for dad, d in dis.items():
        X = ozellik(d)
        y = d.cu_gercek.to_numpy(float)
        for ad, ms in son.items():
            o, s_ = tahmin(ms, X, 0)
            satir.append({"veri": dad, "yontem": ad, **metrik(y, np.exp(o), s_)})
        n = np.minimum(d.N_ham.to_numpy(float), 50)
        pi_d = (d.LL - d.PL).to_numpy(float)
        if not np.isnan(pi_d).all():
            satir.append({"veri": dad, "yontem": "Stroud (formül)", **metrik(y, np.asarray(cu_stroud(n, pi_d)))})
        satir.append({"veri": dad, "yontem": "Doğrusal (Mbarak ile)", **metrik(y, np.clip(lin.predict(n[:, None]), 1, None))})

    t = pd.DataFrame(satir)
    t.round(4).to_csv(SONUC / "a_agi_karsilastirma.csv", index=False)
    kap = {"ozellik": OZ_AD, "p01": np.nanpercentile(Xs, 1, axis=0).tolist(),
           "p99": np.nanpercentile(Xs, 99, axis=0).tolist(),
           "hucre": tr.assign(nb=pd.cut(tr.N_ham, [0, 5, 10, 20, 30, 40, 50.5], labels=False))
           .groupby(["sinif", "nb"]).size().to_dict()}
    kap["hucre"] = {f"{a}|{b}": int(v) for (a, b), v in kap["hucre"].items()}
    # belirsizlik eşiği: sentetik doğrulama noktalarının %95'inin altında kaldığı toplam std (kafa başına)
    kap["std_esik"] = {}
    for k, ad in enumerate(KAFALAR):
        mk = Mv[:, k] > 0
        kap["std_esik"][ad] = float(np.percentile(tahmin(son["Sentetik + gerçek"], Xv[mk], k)[1], 95))
    json.dump([{k: v.tolist() for k, v in m.state_dict().items()} for m in son["Sentetik + gerçek"]],
              open(SONUC / "a_agi_agirlik.json", "w"))
    json.dump(kap, open(SONUC / "a_agi_kapsam.json", "w"), ensure_ascii=False)
    g = t.copy()
    for c in ("log_rmse", "r2_log", "kat_1_5", "ort_oran", "kapsama_80"):
        if c in g:
            g[c] = g[c].map(lambda v: "" if pd.isna(v) else f"{v:.2f}")
    g["rmse_kpa"] = g.rmse_kpa.map("{:.1f}".format)
    md = ["# A Ağı: sentetik ön eğitim ve gerçek ince ayar", "",
          f"Sentetik: {n_saha} eğitim sahası ({len(tr)} nokta), {n_dog} doğrulama sahası (farklı korelasyon katsayıları). "
          f"{len(tohumlar)} tohumlu topluluk. Gerçek: Mbarak 230 ölçülmüş cu, 5 katlı çapraz doğrulama; "
          "İngiltere ve Ankara hiç eğitime girmedi.", "",
          "kat_1_5: tahmini ölçülenin 1,5 katı içinde kalan oran. kapsama_80: %80 aralığın ölçüleni kapsama oranı "
          "(hedef 0,80). ort_oran > 1: fazla tahmin (güvensiz yön).", "",
          g.drop(columns=["n"]).to_markdown(index=False), "",
          "## Sentetik doğrulama kümesinde kafa başına (formül ezberleme kontrolü)", "",
          pd.DataFrame(sent).round(3).to_markdown(index=False), "",
          "HIZLI DENEME, sonuçlar geçerli değil." if hizli else ""]
    (SONUC / "a_agi_ozet.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--saha", type=int, default=50000)
    p.add_argument("--dogrulama", type=int, default=5000)
    p.add_argument("--ingiltere")
    p.add_argument("--hizli", action="store_true")
    a = p.parse_args()
    if a.hizli:
        a.saha, a.dogrulama = 600, 200
    main(a.saha, a.dogrulama, a.ingiltere, a.hizli)
