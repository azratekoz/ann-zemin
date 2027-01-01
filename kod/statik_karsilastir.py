"""Faz 6 iş 6 (Ceren kuralları yazar, Azra sayfada gösterir): zemin raporu ile statik raporu karşılaştırma.

Statik rapor (ör. STA4-CAD) binanın gerçek yükünü ve temel tipini verir; zemin raporu zeminin taşıma gücünü.
İkisi çelişiyorsa kullanıcı uyarılır. Bu bir denetim listesidir, hesap değildir: karar mühendisindir.

Kurallar (her biri "uyumlu", "çelişki" veya "bilgi" döner):
 1. qa farkı     : statikte kullanılan qa ile zemin raporunun qa'sı %QA_TOLERANS'tan çok farklıysa çelişki.
                   Statik, zemin raporundakinden BÜYÜK qa kullanıyorsa ayrıca belirtilir (güvensiz yön).
 2. Gerilme      : statikteki en yüksek zemin gerilmesi, iki qa'dan küçüğünü aşıyorsa çelişki.
                   (Hangi yük birleşiminde olduğu ve yönetmeliğin izin verdiği artış statik raporda kontrol edilmeli.)
 3. Ortalama     : ortalama taban basıncı qa'yı aşıyorsa çelişki.
 4. Kat yükü     : ortalama basınç / kat, sayfanın varsaydığı aralığın (temel_tipi.KAT_YUKU_ARALIGI) dışındaysa
                   bilgi: bizim yük varsayımımız bu binaya uymuyor.
 5. Temel tipi   : statikteki temel tipi bizim önerimizden daha hafifse (ör. biz radye, statik tekil) çelişki;
                   daha ağırsa bilgi.
 6. Yatak katsayısı: statikteki ks, zemin raporunun verdiği aralığın dışındaysa çelişki.
QA_TOLERANS = %10 bir ekip seçimidir, kaynağı yoktur.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from temel_tipi import KAT_YUKU_ARALIGI, SINIFLAR  # noqa: E402

QA_TOLERANS = 0.10
TEMEL_AD = {"tekil": "yeterli", "münferit": "yeterli", "munferit": "yeterli", "sürekli": "yeterli",
            "yeterli": "yeterli", "radye": "radye", "kazık": "kazikli", "kazikli": "kazikli", "kazıklı": "kazikli"}


def _y(x):
    return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def karsilastir(statik, zemin, oneri=None, tur=None):
    """Denetim listesi: [{"konu", "durum", "aciklama"}].

    statik: {"qa", "ort_basinc", "max_gerilme", "kat", "temel", "ks_t_m3"} (kPa, t/m³); eksik anahtar atlanır.
    zemin : {"qa", "ks_aralik": (alt, ust)} zemin raporundan. oneri: bizim önerimiz ("yeterli", "radye", "kazikli").
    tur   : "konut" / "avm"; None ise bütün türlerin aralığı.
    """
    s, z, out = statik, zemin, []

    def ekle(konu, durum, aciklama):
        out.append({"konu": konu, "durum": durum, "aciklama": aciklama})

    qas = [v for v in (s.get("qa"), z.get("qa")) if v is not None]
    if s.get("qa") is not None and z.get("qa") is not None:
        fark = (s["qa"] - z["qa"]) / z["qa"]
        if abs(fark) > QA_TOLERANS:
            yon = " Statik daha büyük qa kullanıyor (güvensiz yön)." if fark > 0 else ""
            ekle("qa", "çelişki", f"Statik qa {_y(s['qa'])} kPa, zemin raporu {_y(z['qa'])} kPa "
                                  f"(fark %{_y(100 * fark)}).{yon}")
        else:
            ekle("qa", "uyumlu", f"Statik qa {_y(s['qa'])} kPa, zemin raporu {_y(z['qa'])} kPa.")
    if qas:
        q_min = min(qas)
        for anahtar, konu, ad in (("max_gerilme", "gerilme", "En yüksek zemin gerilmesi"),
                                  ("ort_basinc", "ortalama", "Ortalama taban basıncı")):
            if s.get(anahtar) is not None:
                v = s[anahtar]
                if v > q_min:
                    ekle(konu, "çelişki", f"{ad} {_y(v)} kPa, qa {_y(q_min)} kPa'yı aşıyor.")
                else:
                    ekle(konu, "uyumlu", f"{ad} {_y(v)} kPa, qa {_y(q_min)} kPa'nın altında (qa'nın %{_y(100 * v / q_min)}'i).")
    if s.get("ort_basinc") is not None and s.get("kat"):
        kb = s["ort_basinc"] / s["kat"]
        ar = KAT_YUKU_ARALIGI.values() if tur is None else [KAT_YUKU_ARALIGI[tur]]
        alt, ust = min(a for a, _ in ar), max(u for _, u in ar)
        var = f"varsayılan {_y(alt)}" if alt == ust else f"varsayılan aralık {_y(alt)}-{_y(ust)}"
        if alt - 1e-9 <= kb <= ust + 1e-9:
            ekle("kat yükü", "uyumlu", f"Kat başına {_y(kb)} kPa, {var} ile uyumlu.")
        else:
            ekle("kat yükü", "bilgi", f"Kat başına {_y(kb)} kPa, {var} kPa'dan farklı; "
                                      "bu bina için statikteki yük kullanılmalı.")
    if s.get("temel") and oneri in SINIFLAR:
        t = TEMEL_AD.get(str(s["temel"]).strip().lower())
        if t is None:
            ekle("temel tipi", "bilgi", f"Statikteki temel tipi tanınmadı: {s['temel']}.")
        elif SINIFLAR.index(t) < SINIFLAR.index(oneri):
            ekle("temel tipi", "çelişki", f"Statikte {s['temel']}, bizim önerimiz {oneri}: statik daha hafif temel seçmiş.")
        elif t != oneri:
            ekle("temel tipi", "bilgi", f"Statikte {s['temel']}, bizim önerimiz {oneri}: statik daha ağır temel seçmiş.")
        else:
            ekle("temel tipi", "uyumlu", f"Statikte de {s['temel']}.")
    if s.get("ks_t_m3") is not None and z.get("ks_aralik"):
        a, u = z["ks_aralik"]
        if a <= s["ks_t_m3"] <= u:
            ekle("yatak katsayısı", "uyumlu", f"Statik {_y(s['ks_t_m3'])} t/m³, zemin raporu {_y(a)}-{_y(u)}.")
        else:
            ekle("yatak katsayısı", "çelişki", f"Statik {_y(s['ks_t_m3'])} t/m³, zemin raporunun {_y(a)}-{_y(u)} "
                                                "aralığı dışında.")
    return out
