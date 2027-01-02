"""'Karar verilemez' oranının ayarı (ekip isteği, 2027-01-02).

Yalnız sentetik doğrulama verisi kullanılır (tohum 7, eğitimden farklı korelasyon katsayıları). 014-017 test
raporlarına ve Ankara'ya bakılmaz. Seçilen ayar sonra ayrı bir doğrulama kümesinde (tohum 3) raporlanır.

Denenen iki düğme:
  yuzdelik     : belirsizlik eşiği, doğrulama noktalarının yüzde kaçının altında kaldığı std (önce 95)
  belirsiz_pay : karar penceresinde yalnız belirsizlik yüzünden kapsam dışı kalan noktaların en çok payı (önce 0)
Seçim kuralı (önceden yazıldı): güvensiz hata, yedek formül kuralınınkini (aynı sahalarda) aşmayacak ve
  hibritin önceki ayardaki güvensiz hatasından en çok 1 puan fazla olacak; bunu sağlayanlar içinde karar
  verilemez oranı en düşük olan.

Çalıştırma: python kod/kapsam_ayar.py --saha 600
"""
import argparse
import copy
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hibrit as H  # noqa: E402
import kapsam as KP  # noqa: E402
from a_agi import KAFALAR, ozellik, tahmin  # noqa: E402
from sentetik_uret import uret  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
AYAR_TOHUM = 7


def std_yuzdelikleri(ms, n_saha, yuzdelikler):
    d = uret(n_saha, AYAR_TOHUM, "dogrulama")
    r = d[(~d.dolgu.astype(bool)) & d.N_ham.notna()]
    X = ozellik(r)
    ince = (r.sinif == "ince").to_numpy()
    out = {}
    for ad, mk in (("ln_cu", ince), ("phi", ~ince)):
        s = tahmin(ms, X[mk], KAFALAR.index(ad))[1]
        out[ad] = {p: float(np.percentile(s, p)) for p in yuzdelikler}
    return out


def main(n_saha):
    ms, kap0 = H.modelleri_yukle(), KP.yukle()
    yuzd = [95, 97.5, 99, 99.5]
    sy = std_yuzdelikleri(ms, n_saha, yuzd)
    satir = []
    for p in yuzd:
        for pay in (0.0, 0.25, 0.5):
            kap = copy.deepcopy(kap0)
            kap["std_esik"].update({k: sy[k][p] for k in sy})
            kap["belirsiz_pay"] = pay
            s, _, _ = H.degerlendir(n_saha, AYAR_TOHUM, ms, kap)
            h, y = s["hibrit (karar verilen sahalar)"], s["yedek formül (karar verilen sahalar)"]
            satir.append({"yuzdelik": p, "belirsiz_pay": pay, "karar_verilemez": s["karar_verilemez_orani"],
                          "dogruluk": h["dogruluk"], "makro_f1": h["makro_f1"], "guvensiz": h["guvensiz"],
                          "yedek_guvensiz_ayni_saha": y["guvensiz"],
                          "std_esik_cu": sy["ln_cu"][p], "std_esik_phi": sy["phi"][p]})
            print(satir[-1], flush=True)
    t = pd.DataFrame(satir)
    taban = t[(t.yuzdelik == 95) & (t.belirsiz_pay == 0)].iloc[0]
    uygun = t[(t.guvensiz <= t.yedek_guvensiz_ayni_saha) & (t.guvensiz <= taban.guvensiz + 0.01)]
    sec = uygun.sort_values(["karar_verilemez", "guvensiz"]).iloc[0]
    t.round(4).to_csv(KOK / "sonuclar" / "kapsam_ayar.csv", index=False)
    md = ["# 'Karar verilemez' oranının ayarı (sentetik doğrulama, tohum 7)", "",
          f"{n_saha} saha. Test raporlarına bakılmadı. Seçim kuralı kodun başında.", "",
          t.round(3).to_markdown(index=False), "",
          f"Seçilen: yüzdelik {sec.yuzdelik:g}, belirsiz_pay {sec.belirsiz_pay:g} "
          f"(karar verilemez %{100 * sec.karar_verilemez:.1f}, güvensiz %{100 * sec.guvensiz:.1f})."]
    (KOK / "sonuclar" / "kapsam_ayar.md").write_text("\n".join(md) + "\n")
    kap = copy.deepcopy(kap0)
    kap["std_esik"].update({k: sy[k][sec.yuzdelik] for k in sy})
    kap["belirsiz_pay"] = float(sec.belirsiz_pay)
    kap["ayar"] = {"yuzdelik": float(sec.yuzdelik), "belirsiz_pay": float(sec.belirsiz_pay), "tohum": AYAR_TOHUM}
    json.dump(kap, open(KOK / "sonuclar" / "a_agi_kapsam.json", "w"), ensure_ascii=False)
    print("\n".join(md))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--saha", type=int, default=600)
    main(a.parse_args().saha)
