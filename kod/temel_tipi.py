"""Karar 3: temel tipi kuralı (veri_sozlugu.md) ve sınıflandırma metrikleri."""
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

SINIFLAR = ("yeterli", "radye", "kazikli")
VERI_YETERSIZ = "veri yetersiz"
KESIN_YOK = "kesin öneri yok"  # yalnız gerekli bilgi eksikse (guvenli_karar)
B_HESAP, D_HESAP = 1.0, 0.5  # qa her zaman bu temel boyutuyla hesaplanır (kumda qa B ve D ile büyür)
KAT_YUKU = 12.5              # kPa / kat (bodrumlar dahil)
VARSAYILAN_KAT = 4
PENCERE = 6.0                # temel tabanından aşağı bakılan derinlik (m)

# Kat başına yük: 12,5 kPa varsayımdır, kaynağı bulunamadı. Aralık kullanılmaz (ekip kararı, 2027-01-02).
# BASTIM statik raporları yalnız testtir; bu değeri ayarlamak için kullanılmaz. Orada gerçek yük varsayımdan
# %20-63 fazla çıktı: varsayım güvensiz tarafta olabilir. Bu yüzden sonuçla birlikte kararın değiştiği yük
# yazılır (guvenli_karar "esikler", "esik_yazi"); kullanıcı kendi binasının yükünü onunla karşılaştırır.
# Bina türü (konut / avm) sorulur ama artık yükü değiştirmez.
KAT_YUKU_ARALIGI = {"konut": (12.5, 12.5), "avm": (12.5, 12.5)}
BODRUM_D = 3.0               # bodrumlu binada denenen en küçük temel derinliği (m)


def bina_yuku(rapor_kpa=None, rapor_t_m2=None, kat=None):
    """Bina taban basıncı q (kPa) ve kaynağı. Öncelik: rapordaki yük, kat sayısı, 4 kat varsayımı.

    kat: bodrumlar dahil toplam kat sayısı. rapor_t_m2: raporda t/m² yazıyorsa.
    """
    if rapor_kpa is not None:
        q, kaynak = float(rapor_kpa), "rapor"
    elif rapor_t_m2 is not None:
        q, kaynak = float(rapor_t_m2) * 9.81, "rapor"
    elif kat is not None:
        q, kaynak = float(kat) * KAT_YUKU, "kat"
    else:
        q, kaynak = VARSAYILAN_KAT * KAT_YUKU, "varsayim"
    if not q > 0:
        raise ValueError("bina yükü q pozitif olmalı")
    return q, kaynak


def yuk_araligi(rapor_kpa=None, rapor_t_m2=None, kat=None, tur=None):
    """Bina yükünün alt ve üst değeri (kPa) ve kaynağı: (alt, ust, kaynak).

    Raporda yük yazıyorsa alt = ust = o değer. Yoksa kat sayısı x 12,5 kPa (varsayım); bu durumda da alt = ust.
    tur yükü değiştirmez (KAT_YUKU_ARALIGI'nda bütün türler aynı). Yük de kat da yoksa (None, None, "eksik"):
    bu durumda 4 kat VARSAYILMAZ, karar "Kesin öneri yok" olur.
    """
    if tur is not None and tur not in KAT_YUKU_ARALIGI:
        raise ValueError(f"bilinmeyen bina türü: {tur}")
    if rapor_kpa is not None or rapor_t_m2 is not None:
        q, kaynak = bina_yuku(rapor_kpa, rapor_t_m2)
        return q, q, kaynak
    if kat is None:
        return None, None, "eksik"
    if not kat > 0:
        raise ValueError("kat sayısı pozitif olmalı")
    aralik = KAT_YUKU_ARALIGI.values() if tur is None else [KAT_YUKU_ARALIGI[tur]]
    return float(kat) * min(a for a, _ in aralik), float(kat) * max(u for _, u in aralik), "kat"


def temel_derinlikleri(D, bodrum=False):
    """Denenecek temel derinlikleri ve uyarılar: ([D, ...], [uyarı, ...]).

    Bodrum varken D < 3 m gerçekçi değildir: D değiştirilmez, 3 m ile ikinci bir hesap eklenir.
    """
    if not D >= 0:
        raise ValueError("temel derinliği negatif olamaz")
    D = float(D)
    if bodrum and D < BODRUM_D:
        yazi = f"{D:g}".replace(".", ",")
        return [D, BODRUM_D], [f"Bina bodrumlu, ama temel derinliği {yazi} m görünüyor. "
                               f"Hesap {BODRUM_D:g} m ile de yapıldı."]
    return [D], []


def bina_karari(z, qa, D, yasu, q=VARSAYILAN_KAT * KAT_YUKU, dolgu=0.0):
    """Bir sondajın kararı: (sınıf adı veya VERI_YETERSIZ, en zayıf qa, derinliği).

    z, qa : SPT satırlarının derinliği (m) ve B_HESAP, D_HESAP ile bulunan qa'sı (kPa).
            SPT'siz satır qa = NaN verilir veya hiç verilmez.
    D     : gerçek temel derinliği; yalnız pencereyi (D ... D + 6 m) ve su kontrolünü belirler.
    dolgu : dolgunun alt derinliği; daha sığ satırlar doğal zemin sayılmaz.
    """
    z, qa = np.asarray(z, dtype=float), np.asarray(qa, dtype=float)
    al = (z >= max(D, dolgu)) & (z <= D + PENCERE) & ~np.isnan(qa)
    if not al.any():
        return VERI_YETERSIZ, None, None
    i = np.flatnonzero(al)[np.argmin(qa[al])]
    sinif = int(temel_tipi(3 * qa[i], D, yasu, q))
    return SINIFLAR[sinif], float(qa[i]), float(z[i])


def _yaz(x):
    return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def _var(x):
    return x is not None and not np.isnan(x)


def guvenli_karar(satirlar, yuk, derinlikler, yasu=None, dolgu=0.0, rapor_qa=None, kat=None):
    """Bir sondajın kararı: bütün yöntem, yük ve temel derinliği denemelerinin EN TEMKİNLİ sonucu.

    Bilgi tamsa her zaman tek bir sınıf önerilir. Denemeler aynı sonucu vermiyorsa kesin = False olur ve
    "aciklama" öteki sonucu da yazar (ör. "Bazı hesaplarda yeterli çıkıyor.").

    satirlar    : SPT satırları, her biri {"z": m, "qa": {yöntem: kPa}, "karar_disi": {yöntem, ...}}.
                  N'si okunamayan satırın qa'sı boş verilir. karar_disi'ndeki yöntem yalnız bilgidir.
                  SPT yapılmamış numune (UD, karot) satırı verilmez.
    yuk         : yuk_araligi(...) çıktısı. derinlikler: temel_derinlikleri(...)[0].
    yasu        : yeraltı suyu derinliği (m), None = su yok. rapor_qa: raporun kendi qa'sı (kPa).
    Her denemede bugünkü kural (temel_tipi) uygulanır; qa = D ... D + 6 m arasındaki en zayıf satır.
    kat         : verilirse eşikler kat başına yük olarak da yazılır.
    Dönen sözlük: sonuc, kesin, aciklama, esikler ({"radye": q, "kazikli": q}, kPa; bina yükü bunları
                  geçerse sonuç o sınıfa döner; su nedeniyle her yükte en az radye ise "radye": 0), esik_yazi,
                  olasi (çıkan sınıflar), nedenler, qa (en düşük, en yüksek), yuk, uyarilar,
    yontem_qa ({yöntem: en zayıf katman qa'sı}, ilk derinlik için).
    """
    alt, ust, kaynak = yuk
    c = {"sonuc": KESIN_YOK, "kesin": False, "aciklama": "", "esikler": None, "esik_yazi": "", "olasi": [], "nedenler": [], "qa": None, "yuk": (alt, ust, kaynak),
         "uyarilar": [], "yontem_qa": {}}
    eksik = []
    if alt is None:
        eksik.append("Kat sayısı ve bina yükü okunamadı.")
    if any(not _var(r.get("z")) for r in satirlar):
        eksik.append("En az bir SPT satırının derinliği okunamadı.")

    pencere = {}
    for D in derinlikler:
        al = []
        for r in satirlar:
            if not _var(r.get("z")) or not max(D, dolgu) <= r["z"] <= D + PENCERE:
                continue
            disi = set(r.get("karar_disi") or ())
            qa = {ad: float(v) for ad, v in (r.get("qa") or {}).items() if _var(v) and ad not in disi}
            if qa:
                al.append(qa)
            elif f"{_yaz(r['z'])} m derinlikte SPT N okunamadı." not in eksik:
                eksik.append(f"{_yaz(r['z'])} m derinlikte SPT N okunamadı.")
            for ad in sorted(disi):
                u = f"{ad}: {_yaz(r['z'])} m derinlikteki değer eğitim aralığının dışında, karara girmedi."
                if u not in c["uyarilar"]:
                    c["uyarilar"].append(u)
        pencere[D] = al
        if not al:
            eksik.append(f"Temel derinliği {_yaz(D)} m iken tabanın altındaki {_yaz(PENCERE)} m içinde "
                         "kullanılabilir SPT yok.")
    if eksik:
        c["nedenler"] = eksik
        return c

    # Her yöntem bütün satırlara uygulanır. Yöntemin olmadığı satırda (ör. kum) o satırın kendi
    # değerlerinin hem en küçüğü hem en büyüğü denenir.
    qa = {}
    for D, al in pencere.items():
        for ad in dict.fromkeys(a for r in al for a in r):
            for uc in (min, max):
                qa[D, ad, uc] = min(r.get(ad, uc(r.values())) for r in al)
    yukler = list(dict.fromkeys((alt, ust)))
    tip = {(*k, q): int(temel_tipi(3 * v, k[0], yasu, q)) for k, v in qa.items() for q in yukler}
    olasi = sorted(set(tip.values()))
    c["qa"] = (min(qa.values()), max(qa.values()))
    c["yontem_qa"] = {ad: v for (D, ad, uc), v in qa.items() if D == derinlikler[0] and uc is min}

    # Nedenler: diğerleri sabitken tek başına sonucu değiştiren etkenler
    for D in derinlikler:
        for q in yukler:
            d = sorted((v, ad, tip[D, ad, uc, q]) for (D_, ad, uc), v in qa.items() if D_ == D)
            (v1, a1, t1), (v2, a2, t2) = d[0], d[-1]
            if t1 != t2 and not any(n.startswith("Hesap yöntemi") for n in c["nedenler"]):
                c["nedenler"].append(f"Hesap yöntemi sonucu değiştiriyor: {a1} {_yaz(v1)} kPa ile {SINIFLAR[t1]}, "
                                     f"{a2} {_yaz(v2)} kPa ile {SINIFLAR[t2]} (yük {_yaz(q)} kPa).")
    if len(yukler) == 2 and any(tip[(*k, alt)] != tip[(*k, ust)] for k in qa):
        c["nedenler"].append(f"Yük {_yaz(alt)} yerine {_yaz(ust)} kPa olursa sonuç değişiyor.")
    for D in derinlikler[1:]:
        D0 = derinlikler[0]
        # iki derinlikte yöntem kümesi farklı olabilir; ortak yöntemlere, yoksa uç değerlere bakılır
        ortak = [(ad, uc) for (d, ad, uc) in qa if d == D and (D0, ad, uc) in qa]
        farkli = any(tip[D, *o, q] != tip[D0, *o, q] for o in ortak for q in yukler) or (
            {t for k, t in tip.items() if k[0] == D} != {t for k, t in tip.items() if k[0] == D0})
        if farkli:
            c["nedenler"].append(f"Temel derinliği {_yaz(D0)} yerine {_yaz(D)} m olursa sonuç değişiyor.")

    if _var(rapor_qa):
        if not rapor_qa > 0:
            raise ValueError("raporun qa değeri pozitif olmalı")
        r = sorted({int(temel_tipi(3 * rapor_qa, D, yasu, q)) for D in derinlikler for q in yukler})
        if r != olasi:
            olasi = sorted({*olasi, *r})
            c["nedenler"].append(f"Raporun kendi qa değeri {_yaz(rapor_qa)} kPa; aynı kuralla "
                                 f"{' veya '.join(SINIFLAR[i] for i in r)} çıkıyor.")
    # Kararın değiştiği bina yükü: en temkinli kural, bütün denemelerin en küçük qa'sına bağlıdır.
    v_min = min([*qa.values(), *([rapor_qa] if _var(rapor_qa) else [])])
    su_radye = yasu is not None and any(yasu < D for D in derinlikler)
    c["esikler"] = {"radye": 0.0 if su_radye else v_min / 2, "kazikli": v_min}
    parca = [] if su_radye else [f"{_yaz(v_min / 2)} kPa'yı geçerse radye"]
    parca.append(f"{_yaz(v_min)} kPa'yı geçerse kazıklı")
    c["esik_yazi"] = "Bina yükü " + ", ".join(parca) + " olur"
    if kat:
        kb = ([] if su_radye else [_yaz(v_min / 2 / kat)]) + [_yaz(v_min / kat)]
        c["esik_yazi"] += f" (kat başına {' ve '.join(kb)} kPa)"
    c["esik_yazi"] += "." + (" Su temel tabanının üstünde: her yükte en az radye." if su_radye else "")
    c["olasi"] = [SINIFLAR[i] for i in olasi]
    c["sonuc"], c["kesin"] = SINIFLAR[olasi[-1]], len(olasi) == 1
    if not c["kesin"]:
        c["aciklama"] = f"Bazı hesaplarda {' veya '.join(SINIFLAR[i] for i in olasi[:-1])} çıkıyor."
    return c


def bina_sonucu(kararlar):
    """Bina sonucu (sonuc, kesin): bir sondajda bilgi eksikse KESIN_YOK, yoksa en olumsuz sondaj.

    kesin: en olumsuz sınıf en az bir sondajda bütün hesaplarda çıkıyorsa True.
    """
    s = [k["sonuc"] for k in kararlar]
    if not s or KESIN_YOK in s:
        return KESIN_YOK, False
    en = max(s, key=SINIFLAR.index)
    return en, any(k["kesin"] for k in kararlar if k["sonuc"] == en)


def temel_tipi(qu, D=None, yasu=None, q=50.0):
    """0: yeterli, 1: radye, 2: kazıklı. qa = qu/3, q: binanın taban basıncı (kPa).

    qa >= 2q yeterli, q <= qa < 2q radye, qa < q kazıklı. Varsayılan q = 50 kPa
    (4 kat x 12,5) Karar 3'ün 100 / 50 eşiklerini aynen verir.
    Su tabanın üstündeyse en az radye.
    """
    qa = np.asarray(qu, dtype=float) / 3
    q = np.asarray(q, dtype=float)
    if np.any(~(q > 0)):
        raise ValueError("bina yükü q pozitif olmalı")
    s = np.where(qa >= 2 * q, 0, np.where(qa >= q, 1, 2))
    if D is not None and yasu is not None:
        s = np.where(np.asarray(yasu) < np.asarray(D), np.maximum(s, 1), s)
    return s


def sinif_metrikleri(gercek, tahmin, adlar):
    """Doğruluk, makro precision/recall/F1, sınıf başına skorlar ve karışıklık matrisi."""
    k = np.arange(len(adlar))
    p, r, f, n = precision_recall_fscore_support(gercek, tahmin, labels=k, zero_division=0)
    var = n > 0  # alt kümede hiç olmayan sınıf makro ortalamaya girmez
    m = {"dogruluk": accuracy_score(gercek, tahmin), "makro_precision": p[var].mean(),
         "makro_recall": r[var].mean(), "makro_f1": f[var].mean()}
    for i, ad in enumerate(adlar):
        m.update({f"precision_{ad}": p[i], f"recall_{ad}": r[i], f"f1_{ad}": f[i], f"n_{ad}": n[i]})
    return m, confusion_matrix(gercek, tahmin, labels=k)
