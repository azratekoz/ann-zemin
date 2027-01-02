"""Görev 4-5: 014-017 test raporlarıyla DOĞRULAMA (son test değil; doğru cevaplar Azra'nın belgesinde biliniyor).

Önceden yazılan protokol (sonuçlara bakmadan, 2027-01-02):
 - Model: sonuclar/a_agi_model.pt ve sonuclar/a_agi_kapsam.json (kapsam_ayar.py ile ayarlandı, yalnız sentetik
   doğrulama verisiyle). Bu çalıştırmadan sonra model değiştirilirse 014-017 artık ayar verisi sayılır.
 - Girdi yalnız raporların Bölüm I'i (veri raporu): ham SPT tablosu, sondaj loglarındaki katman sınırları (elle
   yazıldı, aşağıda), laboratuvar sınıflandırma tablosu (ince dane = silt + kil, LL, PL, wn), su seviyesinin son
   ölçümü (kuyu başına), tokmak enerji oranı (yalnız 017'de ölçülmüş, %72), temel derinliği Df ve öngörülen taban
   basıncı (Tablo 1). 014'ün Bölüm II'si (geoteknik değerlendirme, tasarım suyu, PGA) KULLANILMAZ.
 - Veri raporlarında deprem ivmesi yok. Sıvılaşma için varsayım: PGA 0,40 g, Mw 7,0 (esas); duyarlılık için
   PGA 0,20 ve 0,60 g. Bu bir varsayımdır, rapordan okunmuş bir değer değildir.
 - Sınıf: laboratuvarda USCS varsa C/M ile başlayan ince, S/G iri; yoksa logdaki katmanın ana ismi (KİL, SİLT:
   ince; KUM, ÇAKIL: iri); dolgu hesaba girmez.
 - Karar kuyu başına hibrit.karar ile verilir (sentetik doğrulama da tek kuyulu sahalarla yapıldı). Saha sonucu:
   bir kuyu bile "karar verilemez" ise karar verilemez; yoksa kuyuların en ağır (en temkinli) sınıfı.
 - Radye boyutu karar4 varsayılanı (15 × 20 m), sentetik doğrulamadakiyle aynı.

Çalıştırma: python kod/dogrulama_014_017.py <014.pdf> <015.pdf> <016.pdf> <017.pdf>
PDF'ler repoda değil (Azra'nın test dosyaları); çıkarılan tablo veri/dogrulama/test_014_017.csv'ye yazılır.
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hibrit as H  # noqa: E402
import kapsam as KP  # noqa: E402
from karar4 import SINIFLAR4  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
PGA_ESAS, MW = 0.40, 7.0
PGA_DUYARLILIK = [0.20, 0.40, 0.60]

# Sondaj loglarından katmanlar (üst, alt, sınıf); d: dolgu, i: ince, r: iri.
KATMAN = {
    "014": {"SK-1": [(0, 1.1, "d"), (1.1, 6.8, "i"), (6.8, 10.6, "r"), (10.6, 16.2, "r"), (16.2, 25, "i")],
            "SK-2": [(0, 0.9, "d"), (0.9, 7.4, "i"), (7.4, 11.7, "r"), (11.7, 16.9, "r"), (16.9, 25, "i")],
            "SK-3": [(0, 1.6, "d"), (1.6, 7.9, "i"), (7.9, 12.3, "r"), (12.3, 17.4, "r"), (17.4, 20, "i")],
            "SK-4": [(0, 1.2, "d"), (1.2, 6.5, "i"), (6.5, 10.1, "r"), (10.1, 15.6, "r"), (15.6, 20, "i")]},
    "015": {"SK-1": [(0, 1.5, "d"), (1.5, 13.0, "i"), (13.0, 25, "r")],
            "SK-2": [(0, 1.1, "d"), (1.1, 13.5, "i"), (13.5, 25, "r")],
            "SK-3": [(0, 1.0, "d"), (1.0, 14.2, "i"), (14.2, 25, "r")],
            "SK-4": [(0, 1.1, "d"), (1.1, 12.5, "i"), (12.5, 25, "r")]},
    "016": {"SK-1": [(0, 1.3, "d"), (1.3, 20, "i")], "SK-2": [(0, 1.0, "d"), (1.0, 20, "i")],
            "SK-3": [(0, 0.8, "d"), (0.8, 20, "i")]},
    "017": {"SK-1": [(0, 0.9, "d"), (0.9, 11.3, "r"), (11.3, 14.5, "i"), (14.5, 20, "r")],
            "SK-2": [(0, 1.0, "d"), (1.0, 13.3, "r"), (13.3, 14.5, "i"), (14.5, 20, "r")],
            "SK-3": [(0, 1.0, "d"), (1.0, 11.7, "r"), (11.7, 13.7, "i"), (13.7, 25, "r")]},
}
# Tablo 1 (Df, taban basıncı) ve enerji oranı (Bölüm 3.3)
YAPI = {"014": (3.5, 135.0, None), "015": (2.0, 60.0, None), "016": (3.5, 90.0, None), "017": (3.5, 150.0, 72.0)}
# Azra'nın görev belgesindeki doğru öneriler; çıktılar yazıldıktan sonra karşılaştırılır.
CEVAP = {"014": "radye+iyilestirme", "015": "radye+iyilestirme", "016": "yuzeysel", "017": "radye+iyilestirme"}

f = lambda s: float(s.replace(",", "."))  # noqa: E731


def oku(no, pdf):
    t = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
    spt = re.findall(r"(SK-\d)\s+(\d+,\d+)–\d+,\d+\s+(–|\d+)\s+(–|\d+)\s+(–|\d+(?:/(\d+) cm)?)\s+(\d+|R|\*)", t)
    lab = {(k, f(z)): (f(wn), int(si) + int(ki), ll, pl, u) for k, _, z, wn, _, _, _, si, ki, ll, pl, _, u in
           re.findall(r"(SK-\d)\s+(SPT-\d+|UD-\d+)\s+(\d+,\d+)–\d+,\d+\s+(\d+,\d)\s+(\d,\d+)\s+(\d+)\s+(\d+)\s+"
                      r"(\d+)\s+(\d+)\s+(\d+|NP)\s+(\d+|NP)\s+(\d+|NP)\s+(\S+)", t)}
    su = {}
    for k, a, b, c in re.findall(r"^\s*(SK-\d)\s+(\d+,\d+|Ölçülemedi|Kuru)\s+(\d+,\d+|Kuru)\s+(\d+,\d+|Kuru)\s",
                                 t, re.M):
        su[k] = None if c == "Kuru" else f(c)
    D, q, er = YAPI[no]
    rows = []
    for k, z, n1, n2, n3, pen, n in spt:
        z = f(z)
        sin = next(s for u, a, s in KATMAN[no][k] if u <= z < a)
        wn = fc = ll = pl = np.nan
        if (k, z) in lab:
            wn, fc, ll, pl, u = lab[(k, z)]
            ll, pl = (np.nan, np.nan) if ll == "NP" else (float(ll), float(pl))
            if sin != "d":
                sin = "i" if u[0] in "CM" else "r"
        rows.append({"rapor": no, "saha_id": no, "kuyu_id": f"{no}-{k}", "z": z,
                     "N_ham": np.nan if n == "*" else (50.0 if n == "R" else float(n)),
                     "refu": n == "R", "refu_cm": float(pen) if pen else np.nan,
                     "ER": er if er else np.nan, "ER_bilinmiyor": er is None,
                     "dolgu": sin == "d", "sinif": {"d": "dolgu", "i": "ince", "r": "iri"}[sin],
                     "su_okunan": su.get(k), "kuru": k in su and su[k] is None,
                     "gama": np.nan, "FC": fc, "LL": ll, "PL": pl, "w": wn, "D": D, "q": q})
    d = pd.DataFrame(rows)
    assert len(d) == len(spt) and set(d.kuyu_id.str[4:]) == set(KATMAN[no]), no
    return d


def calistir(d, pga, ms, kap):
    out = []
    for no, s in d.groupby("rapor"):
        kuyular = []
        for kid, r in s.groupby("kuyu_id"):
            y = r.iloc[0]
            yasu = None if pd.isna(y.su_okunan) else float(y.su_okunan)
            k = H.karar(r, y.q, y.D, yasu, pga, MW, ms, kap)
            a = k.get("ayrinti") or k["yedek_ayrinti"]
            kuyular.append({"rapor": no, "kuyu": kid[4:], "pga": pga, "hibrit": k["sonuc"], "yedek": k["yedek"],
                            "qa_tekil": a["qa_tekil"], "qa_radye": a["qa_radye"], "s_radye": a["s_radye"],
                            "fs_min": a["fs_min"], "sivi_derin": a["sivi_derin"],
                            "neden": " | ".join(k["nedenler"])[:300]})
        out += kuyular
    return pd.DataFrame(out)


def saha(t):
    i = {c: j for j, c in enumerate(SINIFLAR4)}
    r = []
    for (no, pga), s in t.groupby(["rapor", "pga"]):
        h = H.KARAR_YOK if (s.hibrit == H.KARAR_YOK).any() else max(s.hibrit, key=i.get)
        r.append({"rapor": no, "pga": pga, "hibrit": h, "yedek": max(s.yedek, key=i.get)})
    return pd.DataFrame(r)


def main(pdfler):
    d = pd.concat([oku(no, p) for no, p in zip(["014", "015", "016", "017"], pdfler)], ignore_index=True)
    (KOK / "veri" / "dogrulama").mkdir(parents=True, exist_ok=True)
    d.to_csv(KOK / "veri" / "dogrulama" / "test_014_017.csv", index=False)
    ms, kap = H.modelleri_yukle(), KP.yukle()
    t = pd.concat([calistir(d, p, ms, kap) for p in PGA_DUYARLILIK], ignore_index=True)
    s = saha(t)
    # Önce çıktılar kaydedilir, sonra cevaplarla karşılaştırılır.
    t.to_csv(KOK / "sonuclar" / "dogrulama_014_017_kuyu.csv", index=False)
    s.to_csv(KOK / "sonuclar" / "dogrulama_014_017.csv", index=False)
    i = {c: j for j, c in enumerate(SINIFLAR4)}

    def yorum(h, c):
        if h == H.KARAR_YOK:
            return "karar verilemez"
        return "doğru" if h == c else ("GÜVENSİZ (hafif)" if i[h] < i[c] else "temkinli (ağır)")
    s["dogru_cevap"] = s.rapor.map(CEVAP)
    s["hibrit_sonuc"] = [yorum(h, c) for h, c in zip(s.hibrit, s.dogru_cevap)]
    s["yedek_sonuc"] = [yorum(h, c) for h, c in zip(s.yedek, s.dogru_cevap)]
    es = t[t.pga == PGA_ESAS]
    md = ["# 014-017 test raporlarıyla doğrulama (son test değil)", "",
          "Protokol ve varsayımlar `kod/dogrulama_014_017.py` başında. Deprem ivmesi raporlarda yok: "
          f"esas PGA {PGA_ESAS} g, Mw {MW} (varsayım); 0,20 ve 0,60 g duyarlılık için.", "",
          f"SPT satırı: {len(d)} ({d.N_ham.isna().sum()} deney yapılamamış, {int(d.refu.sum())} refü).", "",
          "## Saha sonucu", "", s.to_markdown(index=False), "",
          f"## Kuyu ayrıntısı (PGA {PGA_ESAS} g)", "",
          es.drop(columns=["pga"]).round(1).to_markdown(index=False), ""]
    (KOK / "sonuclar" / "dogrulama_014_017.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1:5])
