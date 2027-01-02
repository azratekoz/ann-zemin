"""Görev 3 (B Ağı) ve kıyas tablosu. Uçtan uca: saha özetinden doğrudan temel sınıfı ve birim temel qa.

python kod/b_agi.py --egitim 30000 --test 2000      (Colab; hibrit.py --degerlendir 2000 ondan önce çalışmış olmalı)
Girdi (saha özeti, uygulamanın bilebileceği değerler): q, D, PGA, Mw, okunan su (+ yok/kuru bayrağı),
  tabandan 0-6 m ve 6-20 m için: en küçük ve ortalama N60 (ER bilinmiyorsa 60), ince oranı, refü oranı,
  ayrıca su altındaki iri noktaların en küçük N60'ı (sıvılaşma için).
Çıktı: paylaşımlı gizli katmanlar + iki başlık: 4 sınıf (sınıf ağırlıklı çapraz entropi) ve ln(qa_tekil).
Kıyas (aynı sentetik test sahaları: uret(test, 3, "dogrulama"), hibrit.py ile aynı):
  yedek formül kuralı, Random Forest (aynı özet), B Ağı, hibrit (A Ağı + mekanik + kural).
Çıktılar: sonuclar/b_agi_kiyas.md, sonuclar/b_agi_kiyas.csv
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import RandomForestClassifier
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from karar4 import SINIFLAR4  # noqa: E402
from sentetik_uret import uret  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
TOHUMLAR = [42, 43, 44, 45, 46]


def ozet(d):
    """Saha başına özellik satırı ve etiketler."""
    rows = []
    for sid, s in d.groupby("saha_id", sort=False):
        y = s.iloc[0]
        p = s[~s.dolgu & s.N_ham.notna()]
        n60 = p.N_ham * p.ER.fillna(60) / 60
        z = p.z - y.D
        su = y.su_okunan if pd.notna(y.su_okunan) else np.nan
        r = {"saha_id": sid, "q": y.q / 100, "D": y.D, "pga": y.pga, "Mw": y.Mw - 7,
             "su": 0 if np.isnan(su) else su / 10, "su_yok": float(np.isnan(su))}
        for ad, m in (("ust", (z >= 0) & (z <= 6)), ("alt", (z > 6) & (z <= 20))):
            v = n60[m]
            r[f"{ad}_nmin"] = np.log1p(v.min()) if len(v) else 0
            r[f"{ad}_nort"] = np.log1p(v.mean()) if len(v) else 0
            r[f"{ad}_ince"] = (p.sinif[m] == "ince").mean() if len(v) else 0
            r[f"{ad}_refu"] = p.refu[m].mean() if len(v) else 0
            r[f"{ad}_yok"] = float(len(v) == 0)
        alti = (p.sinif == "iri") & (p.z > (su if not np.isnan(su) else 1e9)) & (z <= 20) & (z >= 0)
        r["sivi_nmin"] = np.log1p(n60[alti].min()) if alti.any() else np.log1p(60)
        r["etiket"] = y.sinif4
        r["ln_qa"] = np.log(y.qa_tekil) if pd.notna(y.qa_tekil) else np.nan
        rows.append(r)
    t = pd.DataFrame(rows)
    return t[t.etiket.notna()].reset_index(drop=True)


OZ = None


class BAgi(nn.Module):
    def __init__(self, n):
        super().__init__()
        self.govde = nn.Sequential(nn.Linear(n, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU())
        self.sinif = nn.Linear(64, 4)
        self.qa = nn.Linear(64, 1)

    def forward(self, x):
        h = self.govde(x)
        return self.sinif(h), self.qa(h)[:, 0]


def egit(X, yc, yq, Xv, ycv, tohum, epoch):
    torch.manual_seed(tohum)
    m = BAgi(X.shape[1])
    say = np.bincount(yc, minlength=4)
    w = torch.tensor(len(yc) / (4 * np.maximum(say, 1)), dtype=torch.float32)
    opt = torch.optim.Adam(m.parameters(), lr=1e-3)
    X, yc, yq = torch.tensor(X), torch.tensor(yc), torch.tensor(yq)
    qm, qs = float(yq.mean()), float(yq.std())
    en, durum, bekle = np.inf, None, 0
    g = torch.Generator().manual_seed(tohum)
    for _ in range(epoch):
        m.train()
        for i in torch.randperm(len(X), generator=g).split(256):
            opt.zero_grad()
            lc, lq = m(X[i])
            (nn.functional.cross_entropy(lc, yc[i], weight=w) + ((lq - (yq[i] - qm) / qs) ** 2).mean()).backward()
            opt.step()
        m.eval()
        with torch.no_grad():
            v = float(nn.functional.cross_entropy(m(torch.tensor(Xv))[0], torch.tensor(ycv), weight=w))
        if v < en - 1e-4:
            en, durum, bekle = v, {k: t.clone() for k, t in m.state_dict().items()}, 0
        else:
            bekle += 1
            if bekle >= 8:
                break
    m.load_state_dict(durum)
    return m


def olc(etiket, tahmin):
    i = {c: j for j, c in enumerate(SINIFLAR4)}
    e, t = np.array([i[x] for x in etiket]), np.array([i[x] for x in tahmin])
    f1 = []
    for c in range(4):
        tp = ((t == c) & (e == c)).sum()
        p, r = tp / max((t == c).sum(), 1), tp / max((e == c).sum(), 1)
        f1.append(0 if p + r == 0 else 2 * p * r / (p + r))
    return {"n": len(e), "dogruluk": float((t == e).mean()), "makro_f1": float(np.mean(f1)),
            "guvensiz": float((t < e).mean())}


def main(n_eg, n_test, hizli):
    global OZ
    ep = 5 if hizli else 200
    tr, va, te = ozet(uret(n_eg, 1, "egitim")), ozet(uret(max(500, n_eg // 10), 4, "dogrulama")), \
        ozet(uret(n_test, 3, "dogrulama"))
    OZ = [c for c in tr.columns if c not in ("saha_id", "etiket", "ln_qa")]
    ix = {c: j for j, c in enumerate(SINIFLAR4)}
    X, Xv, Xt = (d[OZ].to_numpy(np.float32) for d in (tr, va, te))
    yc, ycv = tr.etiket.map(ix).to_numpy(), va.etiket.map(ix).to_numpy()
    ok = tr.ln_qa.notna().to_numpy()
    ms = [egit(X[ok], yc[ok], tr.ln_qa[ok].to_numpy(np.float32), Xv, ycv, s, ep) for s in (TOHUMLAR[:2] if hizli else TOHUMLAR)]
    with torch.no_grad():
        p = np.mean([torch.softmax(m(torch.tensor(Xt))[0], 1).numpy() for m in ms], 0)
    te["b_agi"] = [SINIFLAR4[j] for j in p.argmax(1)]
    rf = RandomForestClassifier(400, min_samples_leaf=3, class_weight="balanced", random_state=42, n_jobs=-1)
    te["rf"] = [SINIFLAR4[j] for j in rf.fit(X, yc).predict(Xt)]
    satir = [{"yontem": "Random Forest (saha özeti)", **olc(te.etiket, te.rf)},
             {"yontem": "B Ağı (uçtan uca)", **olc(te.etiket, te.b_agi)}]
    h = KOK / "sonuclar" / "hibrit_dogrulama.csv"
    if h.exists():
        hb = pd.read_csv(h).merge(te[["saha_id"]], on="saha_id")
        var = hb.hibrit != "karar verilemez"
        satir.insert(0, {"yontem": "Yedek formül kuralı (bütün sahalar)", **olc(hb.etiket, hb.yedek)})
        satir.append({"yontem": f"Hibrit, karar verilen sahalar (karar verilemez %{100 * (1 - var.mean()):.1f})",
                      **olc(hb.etiket[var], hb.hibrit[var])})
        ort = te.merge(hb[var][["saha_id"]], on="saha_id")
        satir.append({"yontem": "B Ağı, yalnız hibritin karar verdiği sahalar", **olc(ort.etiket, ort.b_agi)})
        satir.append({"yontem": "Yedek formül, yalnız hibritin karar verdiği sahalar",
                      **olc(hb.etiket[var], hb.yedek[var])})
    t = pd.DataFrame(satir)
    t.round(3).to_csv(KOK / "sonuclar" / "b_agi_kiyas.csv", index=False)
    md = ["# Kıyas tablosu: temel sınıfı (sentetik test sahaları, farklı korelasyon katsayıları)", "",
          f"Eğitim {n_eg} saha, test {len(te)} saha (uret(..., 3, 'dogrulama')). Güvensiz: gerçeğinden hafif temel.",
          "Etiket, gerçek parametrelerle karar4; hiçbir yöntem gerçek parametreyi görmez.", "",
          t.round(3).to_markdown(index=False), "", "HIZLI DENEME, sonuçlar geçerli değil." if hizli else ""]
    (KOK / "sonuclar" / "b_agi_kiyas.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--egitim", type=int, default=30000)
    p.add_argument("--test", type=int, default=2000)
    p.add_argument("--hizli", action="store_true")
    a = p.parse_args()
    if a.hizli:
        a.egitim, a.test = 1500, 300
    main(a.egitim, a.test, a.hizli)
