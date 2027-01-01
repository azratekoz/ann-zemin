"""Faz 6 iş 14: Ankara vakası (SK-1, SK-2) Aşama 1 kuralıyla (temel_tipi.guvenli_karar).

Çalıştırma: python kod/deney_ankara_yeni.py
Eski sonuçlar (kod/deney_ankara.py, sonuclar/ankara_*.csv) eski kuralla üretildi ve değiştirilmez.

Her SPT satırı için yöntemler (kil_hesabi.satir_hesabi):
  ince (kil): dört kil formülü + Ağ 1 (cu -> qa). Ağ 1 kilde N > 21'de karara girmez.
  iri        : Ağ 1 (phi) -> Terzaghi. qa hep B = 1 m, D = 0,5 m ile (Karar 3).
Ağ 1, deney_ankara.py ile aynı biçimde Taipei'de 5 tohumla eğitilir; tohum ortalaması alınır.

Raporda kat sayısı ve temel derinliği YOK. Bu yüzden duyarlılık tablosu üretilir:
  kat 1-12, iki temel derinliği: dolgunun altı (bodrumsuz) ve 3 m (bodrumlu), iki yük kabulü:
  12,5 kPa/kat (varsayım, kaynağı yok; ekip kararı 2027-01-02) ve karşılaştırma için eski 12,5-15 (15'in kaynağı yok).
  Ayrıca her sondaj için kararın değiştiği bina yükü (esikler) yazılır.
Rapor qa'sı: raporun qem değerlerinden, bakılan aralığa (D ... D + 6 m) düşenlerin en küçüğü.
Yeraltı suyu 5 m (ankara_test.csv; raporun metni "5 m'de rastlanılmamıştır" diyor, loglarla çelişkili,
Faz 1'deki karar korunur).
Çıktılar: sonuclar/ankara_yeni_satir.csv, sonuclar/ankara_yeni_karar.csv, sonuclar/ankara_yeni.md
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_ag1 import SET_A, VERI, gorev_verisi  # noqa: E402
from deney_ankara import ankara_hazirla  # noqa: E402
from degerlendir_mlp_ag1 import ANA, L2, egit  # noqa: E402
from degerlendirme import TOHUMLAR  # noqa: E402
from formuller import qu_terzaghi, qu_terzaghi_ince  # noqa: E402
from kil_hesabi import satir_hesabi  # noqa: E402
from temel_tipi import bina_sonucu, guvenli_karar, temel_derinlikleri, yuk_araligi  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
B, D_HESAP, L_B = 1.0, 0.5, 1.0
DOLGU = {"SK-1": 1.5, "SK-2": 1.0}                       # rapor s. 2-3
QEM = [("SK-1", 3.0, 1.04), ("SK-1", 6.0, 1.33), ("SK-2", 5.0, 1.15), ("SK-2", 10.0, 1.57)]  # kg/cm², UD başı
KG_KPA = 98.07
KATLAR = range(1, 13)


def ag1_qa(a):
    """Ağ 1 + formül: her satırın qa'sı (kPa), B = 1 m, D = 0,5 m, tohum ortalaması."""
    taipei = pd.read_csv(VERI)
    X = a[SET_A].to_numpy(float)
    t = {}
    for ad, gorev, hedef, ileri, geri in (("phi", "phi_tumu", "phi_deg", np.asarray, np.asarray),
                                          ("cu", "cu", "cu_kpa", np.log, np.exp)):
        d = gorev_verisi(taipei, gorev)
        t[ad] = np.array([geri(egit(d[SET_A].to_numpy(float), ileri(d[hedef].to_numpy(float)), s, L2[ANA])[0](X))
                          for s in TOHUMLAR]).mean(0)
    g = a.gama_kullanilan.to_numpy(float) - 9.81 * (a.yasu_derinligi_m.to_numpy(float) <= D_HESAP + B)
    qu = np.where(a.iri_ince == "iri", qu_terzaghi(B, D_HESAP, L_B, g, t["phi"]),
                  qu_terzaghi_ince(t["cu"], B, D_HESAP, L_B, g))
    return qu / 3


def satirlar(a, qa_ag):
    out = {}
    for i, r in a.reset_index(drop=True).iterrows():
        s = satir_hesabi(r.derinlik_m, r.spt_n, r.iri_ince, r.pi, r.gama_kullanilan, su=r.yasu_derinligi_m,
                         ag_qa=qa_ag[i])
        out.setdefault(r.sondaj, []).append(s)
    return out


def rapor_qa(sondaj, D):
    v = [kg * KG_KPA for s, z, kg in QEM if s == sondaj and D <= z <= D + 6]
    return min(v) if v else None


def main():
    a = ankara_hazirla()
    qa_ag = ag1_qa(a)
    S = satirlar(a, qa_ag)
    yasu = float(a.yasu_derinligi_m.iloc[0])

    tablo = []
    for s, rs in S.items():
        for r in rs:
            tablo.append({"sondaj": s, "z": r["z"], **{k: round(v, 1) for k, v in r["qa"].items()},
                          "karar_disi": ",".join(sorted(r["karar_disi"]))})
    pd.DataFrame(tablo).to_csv(KOK / "sonuclar" / "ankara_yeni_satir.csv", index=False)

    YUKLER = {"12,5 (varsayım)": (12.5, 12.5), "12,5-15 (eski, 15 kaynaksız)": (12.5, 15.0)}
    karar = []
    for yad, (a1, a2) in YUKLER.items():
        for kat in KATLAR:
            for bodrum in (False, True):
                ks = []
                for s, rs in S.items():
                    D0 = DOLGU[s] if not bodrum else 3.0
                    Ds, uyari = temel_derinlikleri(D0, bodrum=bodrum)
                    c = guvenli_karar(rs, (kat * a1, kat * a2, "kat"), Ds, yasu=yasu, dolgu=DOLGU[s],
                                      rapor_qa=rapor_qa(s, D0), kat=kat)
                    ks.append(c)
                    karar.append({"yuk": yad, "kat": kat, "bodrum": bodrum, "sondaj": s, "D": D0,
                                  "sonuc": c["sonuc"], "kesin": c["kesin"], "qa_min": round(c["qa"][0], 1),
                                  "qa_max": round(c["qa"][1], 1),
                                  "rapor_qa": rapor_qa(s, D0) and round(rapor_qa(s, D0), 1),
                                  "esik_radye": round(c["esikler"]["radye"], 1),
                                  "esik_kazikli": round(c["esikler"]["kazikli"], 1),
                                  "nedenler": " | ".join(c["nedenler"])})
                b, k = bina_sonucu(ks)
                karar.append({"yuk": yad, "kat": kat, "bodrum": bodrum, "sondaj": "BİNA", "sonuc": b, "kesin": k})
    karar = pd.DataFrame(karar)
    karar.to_csv(KOK / "sonuclar" / "ankara_yeni_karar.csv", index=False)

    bina = karar[karar.sondaj == "BİNA"].assign(
        s=lambda d: np.where(d.kesin.fillna(False).astype(bool), d.sonuc, d.sonuc + "*"))
    piv = bina.pivot_table(index="kat", columns=["bodrum", "yuk"], values="s", aggfunc="first")
    piv = piv[[(b, y) for b in (False, True) for y in YUKLER]]
    piv.columns = [f"{'bodrumlu' if b else 'bodrumsuz'}, {y}" for b, y in piv.columns]
    es = karar[(karar.sondaj != "BİNA") & (karar.kat == 1) & (karar.yuk == next(iter(YUKLER)))]
    es = es.assign(kat_radye=es.esik_radye / 12.5, kat_kazikli=es.esik_kazikli / 12.5)[
        ["sondaj", "bodrum", "D", "qa_min", "rapor_qa", "esik_radye", "esik_kazikli", "kat_radye", "kat_kazikli"]]
    md = ["# Ankara vakası, Aşama 1 kuralıyla", "",
          "Bina sonucu (iki sondajın en olumsuzu). Kat başına yük 12,5 kPa (varsayım, kaynağı yok). "
          "Raporda kat sayısı ve temel derinliği yok. "
          "`*` = hesaplar aynı sonucu vermiyor (en temkinli olanı yazıldı).", "",
          piv.to_markdown(), "",
          "## Kararın değiştiği bina yükü (kPa)", "",
          "Bina yükü esik_radye'yi geçerse radye, esik_kazikli'yi geçerse kazıklı. kat_* = 12,5 kPa/kat ile "
          "karşılık gelen kat sayısı (yalnız varsayım altında).", "",
          es.round(1).to_markdown(index=False), ""]
    (KOK / "sonuclar" / "ankara_yeni.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
