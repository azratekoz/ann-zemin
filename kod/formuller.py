"""Sığ temel taşıma gücü (qu) formülleri: Terzaghi, Meyerhof, Vesić.

Kohezyonsuz zemin (c = 0) için. Girdi: B, D, L_B (= L/B), gama, phi. Çıktı: kPa.

Genel denklem (c = 0):
    qu = gama*D*Nq*sq*dq + 0.5*gama*B*Ngama*sgama*dgama

KAYNAKLAR
- Ana kaynak: Sci. Rep. 15:40402 (2025), Tablo 3 ve denklem (1)-(2).
  https://doi.org/10.1038/s41598-025-22812-7  (veri/ham/s41598-025-22812-7.pdf)
  Bu makale 116 deneyin geldiği çalışmadır; formüller aynı tabloya uygulanmıştır.
- Terzaghi, K. (1943). Theoretical Soil Mechanics. Wiley.
- Meyerhof, G. G. (1963). Some recent research on the bearing capacity of
  foundations. Can. Geotech. J. 1(1), 16-26.
- Vesić, A. S. (1973). Analysis of ultimate loads of shallow foundations. J. Soil
  Mech. Found. Div., ASCE 99(SM1), 45-73.
- Terzaghi Nc, Nq, Ngama tablosu (ders notu kontrolü): NPTEL Module 2, Table 2.5,
  https://archive.nptel.ac.in/content/storage2/courses/105101083/Slides/Module%202/Lecture9/8.1_6.html

KARARLAR VE NOTLAR
- Makale B/L yazar; bizim sütunumuz L_B = L/B. Burada B/L = 1/L_B.
- Terzaghi: makalenin Tablo 3'ü gibi şekil ve derinlik faktörü YOK (sq = dq = 1).
  Nq makalede "a cos^2(...)" basılmış; doğrusu a^2 / (2 cos^2(45 + phi/2))
  (NPTEL tablosuyla uyuşur: phi = 30 için 22.46). Ngama kapalı formül değildir:
  Terzaghi'nin Kp_gama değeri grafikten gelir. Burada NPTEL tablosundaki Ngama
  değerlerinden Kp_gama geri hesaplanır, phi'ye göre doğrusal ara değerlenir ve
  Ngama = 0.5*tan(phi)*(Kp_gama/cos^2(phi) - 1) ile bulunur (Bowles'un yöntemi).
  Makaledeki Kp (Rankine, denklem 2) Terzaghi'nin Kp_gama'sı DEĞİLDİR.
- Meyerhof: Tablo 3'teki şekil/derinlik faktörleri (Rankine Kp ile).
- Vesić: Tablo 3'te şekil/derinlik hücresi Hansen'inkiyle birleşik; Vesić (1973)
  şekil ve derinlik faktörleri Hansen'inkiyle aynıdır, onlar kullanıldı.
"""
import numpy as np

# Terzaghi (NPTEL Tablo 2.5): phi (derece), Ngama
_TZ_PHI = np.array([5, 10, 15, 20, 25, 30, 35, 40, 45, 48, 50], dtype=float)
_TZ_NG = np.array([0.5, 1.2, 2.5, 5.0, 9.7, 19.7, 42.4, 100.4, 297.5, 780.1, 1153.2])
_p = np.radians(_TZ_PHI)
_TZ_KPG = np.cos(_p) ** 2 * (2 * _TZ_NG / np.tan(_p) + 1)


def _rad(phi_deg):
    return np.radians(np.asarray(phi_deg, dtype=float))


def faktor_terzaghi(phi_deg):
    """Terzaghi (Nc, Nq, Ngama)."""
    phi = _rad(phi_deg)
    a = np.exp((0.75 * np.pi - phi / 2) * np.tan(phi))
    nq = a ** 2 / (2 * np.cos(np.pi / 4 + phi / 2) ** 2)
    nc = (nq - 1) / np.tan(phi)
    kpg = np.interp(np.asarray(phi_deg, dtype=float), _TZ_PHI, _TZ_KPG)
    ng = 0.5 * np.tan(phi) * (kpg / np.cos(phi) ** 2 - 1)
    return nc, nq, ng


def faktor_meyerhof(phi_deg):
    """Meyerhof (Nc, Nq, Ngama)."""
    phi = _rad(phi_deg)
    nq = np.exp(np.pi * np.tan(phi)) * np.tan(np.pi / 4 + phi / 2) ** 2
    nc = (nq - 1) / np.tan(phi)
    ng = (nq - 1) * np.tan(1.4 * phi)
    return nc, nq, ng


def faktor_vesic(phi_deg):
    """Vesić (Nc, Nq, Ngama)."""
    phi = _rad(phi_deg)
    nq = np.exp(np.pi * np.tan(phi)) * np.tan(np.pi / 4 + phi / 2) ** 2
    nc = (nq - 1) / np.tan(phi)
    ng = 2 * (nq + 1) * np.tan(phi)
    return nc, nq, ng


def qu_terzaghi(B, D, L_B, gama, phi):
    """Terzaghi qu (kPa), c = 0, şekil/derinlik faktörü yok (makale Tablo 3)."""
    _, nq, ng = faktor_terzaghi(phi)
    return gama * D * nq + 0.5 * gama * B * ng


def qu_meyerhof(B, D, L_B, gama, phi):
    """Meyerhof qu (kPa), c = 0 (makale Tablo 3 şekil/derinlik faktörleri)."""
    _, nq, ng = faktor_meyerhof(phi)
    kp = np.tan(np.pi / 4 + _rad(phi) / 2) ** 2
    b_l = 1.0 / np.asarray(L_B, dtype=float)
    s = 1 + 0.1 * kp * b_l                 # sq = sgama (phi >= 10)
    d = 1 + 0.1 * np.sqrt(kp) * D / B      # dq = dgama (phi >= 10)
    return gama * D * nq * s * d + 0.5 * gama * B * ng * s * d


def qu_vesic(B, D, L_B, gama, phi):
    """Vesić qu (kPa), c = 0. Şekil/derinlik faktörleri Hansen/Vesić (makale Tablo 3)."""
    phi_r = _rad(phi)
    _, nq, ng = faktor_vesic(phi)
    b_l = 1.0 / np.asarray(L_B, dtype=float)
    d_b = np.asarray(D, dtype=float) / B
    sq = 1 + b_l * np.tan(phi_r)
    sg = 1 - 0.4 * b_l
    k = np.where(d_b <= 1, d_b, np.arctan(d_b))   # D<=B: D/B, D>B: atan(D/B) (rad)
    dq = 1 + 2 * np.tan(phi_r) * (1 - np.sin(phi_r)) ** 2 * k
    return gama * D * nq * sq * dq + 0.5 * gama * B * ng * sg   # dgama = 1


# Kaynak: Terzaghi (1943). Varsayim: phi = 0 (drenajsiz), Nc = 5,7, sekil faktoru 1 + 0,3*B/L, derinlik faktoru yok.
def qu_terzaghi_ince(cu, B, D, L_B, gama):
    """Ince zemin qu (kPa). cu kPa, B ve D m, gama kN/m3. B formulde kullanilmaz (imza uyumu)."""
    return cu * 5.7 * (1 + 0.3 / L_B) + gama * D


FORMULLER = {"terzaghi": qu_terzaghi, "meyerhof": qu_meyerhof, "vesic": qu_vesic}


if __name__ == "__main__":
    # Kendi kendine kontrol: phi = 30 icin bilinen degerler
    for ad, f in (("Terzaghi", faktor_terzaghi), ("Meyerhof", faktor_meyerhof),
                  ("Vesic", faktor_vesic)):
        nc, nq, ng = f(30.0)
        print(f"{ad:9s} phi=30  Nc={nc:6.2f}  Nq={nq:6.2f}  Ngama={ng:6.2f}")
