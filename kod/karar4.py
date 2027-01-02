"""Dört sınıflı temel kararı (öneri; ekip onayı gerekir). Hem sentetik etiketlerde hem uygulamada kullanılır.

Sınıflar: yuzeysel (tekil/sürekli), radye, radye+iyilestirme, kazikli.
Sıra (Azra'nın görev belgesi, 2027-01-02):
 1. Sıvılaşma: temel tabanının altındaki ilk 20 m'de, su altındaki iri veya düşük plastisiteli (PI ≤ 7)
    bir noktada FS < 1,10 (TBDY 2018) ise: sıvılaşan en derin nokta tabandan İYILESTIRME_SINIR metreden
    sığsa "radye+iyilestirme", daha derinse "kazikli".
 2. Tekil temel: q ≤ qa_tekil / 2 (temel alanı oturum alanının %50'sini geçmez; Karar 3'teki "qa ≥ 2q" ile aynı)
    ve tekil temel oturması ≤ sınır.
 3. Radye: q ≤ qa_radye ve radye oturması ≤ sınır.
 4. Hiçbiri olmazsa kazıklı.
Taşıma gücü: tabandan aşağı ETKI_B × B derinliğe kadar (en az 2 m, en çok PENCERE = 6 m; Karar 3'teki aralık)
en zayıf noktanın parametresiyle (mekanik.qa). Daha derindeki zayıf katmanlar oturmayla ele alınır.
Oturma: 2:1 yayılım, noktaların orta derinliklerinden katmanlar (mekanik.oturma_mm); q_net = q − γ D.
Oturma sınırı: Skempton ve MacDonald (1956); tabanın altındaki ilk 2B'de kil ağırlıklıysa kil sınırı.
Varsayılanlar (ekip değiştirebilir): tekil temel B = 2 m, radye boyutu verilmezse 15 × 20 m,
İYILESTIRME_SINIR = 15 m (kaynak yok; zemin iyileştirmesinin ulaşabileceği derinlik, ekip belirlemeli).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mekanik import OTURMA_SINIR_MM, gerilme, oturma_mm, qa, sivilasabilir, sivilasma_fs  # noqa: E402

SINIFLAR4 = ["yuzeysel", "radye", "radye+iyilestirme", "kazikli"]
FS_SINIR = 1.10
SIVI_DERINLIK = 20.0
IYILESTIRME_SINIR = 15.0
ETKI_B = 1.5
PENCERE = 6.0
B_TEKIL = 2.0
RADYE = (15.0, 20.0)


def _katman_alt(noktalar):
    z = [p["z"] for p in noktalar]
    return [(a + b) / 2 for a, b in zip(z, z[1:])] + [z[-1] + 0.75]


def _qa_min(noktalar, B, L, D, yasu):
    """Tabandan ETKI_B × B (2-6 m) içindeki noktaların en küçük qa'sı ve o noktanın derinliği."""
    alt = D + min(PENCERE, max(2.0, ETKI_B * B))
    aday = [p for p in noktalar if D <= p["z"] <= alt] or [p for p in noktalar if p["z"] >= D][:1]
    if not aday:
        return None, None
    v = [(qa(B, L, D, p["gama"], yasu, cu=p.get("cu") if p["tur"] == "ince" else None,
             phi=p.get("phi") if p["tur"] == "iri" else None), p["z"]) for p in aday]
    return min(v)


def _oturma(noktalar, q_net, B, L, D):
    alt = _katman_alt(noktalar)
    kat, ust = [], D
    for p, a in zip(noktalar, alt):
        if a <= D:
            continue
        deger = p["mv"] if p["tur"] == "ince" else p["Es"]
        kat.append((max(ust, D) - D, a - D, "kil" if p["tur"] == "ince" else "kum", deger))
        ust = a
    s = oturma_mm(q_net, B, L, kat)
    kil_kal = sum(min(a, 2 * B) - min(u, 2 * B) for u, a, t, _ in kat if t == "kil")
    toplam = sum(min(a, 2 * B) - min(u, 2 * B) for u, a, _, _ in kat)
    return s, ("kil" if toplam and kil_kal >= toplam / 2 else "kum")


def karar4(noktalar, q, D, yasu=None, amax_g=None, M=None, B_tekil=B_TEKIL, radye=RADYE,
           iyilestirme_sinir=IYILESTIRME_SINIR):
    """Dört sınıflı karar. noktalar: derinliğe göre sıralı SPT noktaları, her biri
    {"z", "tur": "ince"/"iri", "gama", "cu" (ince), "phi" (iri), "mv" (ince, m²/kN), "Es" (iri, kPa),
     "N60", "FC" (ince dane %), "pi"}. q: bina yükü (kPa). amax_g, M: deprem (None: sıvılaşma bakılmaz).
    Dönen: {"sinif", "nedenler", "qa_tekil", "qa_radye", "s_tekil", "s_radye", "fs_min", "sivi_derin"}.
    """
    noktalar = sorted(noktalar, key=lambda p: p["z"])
    if not noktalar or not any(p["z"] >= D for p in noktalar):
        raise ValueError("temel tabanının altında nokta yok")
    c = {"nedenler": [], "fs_min": None, "sivi_derin": None}

    # 1. sıvılaşma
    if amax_g is not None and M is not None and yasu is not None:
        alt = _katman_alt(noktalar)
        g_alt, g = alt, [p["gama"] for p in noktalar]
        fs = []
        for p in noktalar:
            if D <= p["z"] <= D + SIVI_DERINLIK and sivilasabilir(p["tur"], p.get("pi"), yasu, p["z"]):
                sv, se = gerilme(p["z"], g_alt, g, yasu)
                fs.append((sivilasma_fs(p["z"], p["N60"], p.get("FC", 5.0), sv, se, amax_g, M)["fs"], p["z"]))
        if fs:
            c["fs_min"] = min(f for f, _ in fs)
            sivi = [z for f, z in fs if f < FS_SINIR]
            if sivi:
                c["sivi_derin"] = max(sivi)
                if max(sivi) - D <= iyilestirme_sinir:
                    c["sinif"] = "radye+iyilestirme"
                    c["nedenler"].append(f"Sıvılaşma: FS < {FS_SINIR} ({min(sivi):g}-{max(sivi):g} m), "
                                         f"iyileştirme sınırı {iyilestirme_sinir:g} m içinde.")
                else:
                    c["sinif"] = "kazikli"
                    c["nedenler"].append(f"Sıvılaşma {max(sivi):g} m'ye iniyor, iyileştirme sınırının altında.")

    # 2-4. taşıma gücü ve oturma
    q_net = max(0.0, q - noktalar[0]["gama"] * D)
    c["qa_tekil"], z_t = _qa_min(noktalar, B_tekil, B_tekil, D, yasu)
    c["qa_radye"], z_r = _qa_min(noktalar, radye[0], radye[1], D, yasu)
    c["s_tekil"], zt_t = _oturma(noktalar, q_net, B_tekil, B_tekil, D)
    c["s_radye"], zt_r = _oturma(noktalar, q_net, *radye, D)
    if "sinif" in c:
        return c
    lim_t, lim_r = OTURMA_SINIR_MM["tekil", zt_t], OTURMA_SINIR_MM["radye", zt_r]
    if q <= c["qa_tekil"] / 2 and c["s_tekil"] <= lim_t:
        c["sinif"] = "yuzeysel"
        return c
    if q > c["qa_tekil"] / 2:
        c["nedenler"].append(f"Tekil temel: yük {q:.0f} kPa, qa/2 = {c['qa_tekil'] / 2:.0f} kPa ({z_t:g} m).")
    else:
        c["nedenler"].append(f"Tekil temel oturması {c['s_tekil']:.0f} mm > {lim_t} mm.")
    if q <= c["qa_radye"] and c["s_radye"] <= lim_r:
        c["sinif"] = "radye"
        return c
    if q > c["qa_radye"]:
        c["nedenler"].append(f"Radye: yük {q:.0f} kPa > qa {c['qa_radye']:.0f} kPa ({z_r:g} m).")
    else:
        c["nedenler"].append(f"Radye oturması {c['s_radye']:.0f} mm > {lim_r} mm.")
    c["sinif"] = "kazikli"
    return c
