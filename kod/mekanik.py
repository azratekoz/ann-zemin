"""Faz 6 sentetik veri işi, Görev 3'teki mekanik hesap katmanı: taşıma gücü, oturma, sıvılaşma.

Hem sentetik etiket üretiminde (sentetik_uret.py) hem uygulamada aynı fonksiyonlar kullanılır.
Bütün birimler: m, kPa, kN/m³, derece. GS = 3.

Taşıma gücü (genel bağıntı, Vesić katsayıları; formuller.faktor_vesic):
  kil (drenajsız, phi = 0): qu = cu Nc sc dc + q,   Nc = 5,14, sc = 1 + (Nq/Nc)(B/L) = 1 + 0,195 B/L,
                              dc = 1 + 0,4 k  (k = D/B, D > B ise atan(D/B))
  kum (drenajlı, c = 0)    : qu = q Nq sq dq + 0,5 γ_B B Nγ sγ   (Vesić; formuller.qu_vesic ile aynı faktörler)
  q    : temel tabanındaki efektif örtü gerilmesi.
  γ_B  : Nγ terimindeki birim hacim ağırlık; su D'nin üstündeyse γ', D ile D + B arasındaysa doğrusal geçiş.
Oturma (ön değer, 2:1 yayılım, katman ortasında Δp):
  kil : Δs = mv Δp H   (oturma.py, mv m²/kN)
  kum : Δs = Δp H / Es (tek boyutlu, elastik; Es kPa)
Sıvılaşma: Idriss ve Boulanger (2008), SPT yöntemi.
  CSR = 0,65 (amax/g)(σv/σ'v) rd,  rd = exp(α + β M)
  (N1)60 = CN N60, CN = (Pa/σ'v)^m ≤ 1,7, m = 0,784 − 0,0768 √(N1)60cs   (yinelemeli)
  (N1)60cs = (N1)60 + exp(1,63 + 9,7/(FC + 0,01) − (15,7/(FC + 0,01))²)
  CRR7.5 = exp(N/14,1 + (N/126)² − (N/23,6)³ + (N/25,4)⁴ − 2,8),  N = (N1)60cs
  MSF = 6,9 exp(−M/4) − 0,058 ≤ 1,8;  Kσ = 1 − Cσ ln(σ'v/Pa) ≤ 1,1,  Cσ = 1/(18,9 − 2,55 √N) ≤ 0,3
  FS = CRR7.5 MSF Kσ / CSR. Kil ve PI > 7 olan zeminlerde hesaplanmaz (sıvılaşmaz kabul).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from formuller import _rad, faktor_vesic  # noqa: E402

GS = 3.0
GW = 9.81
PA = 101.325   # atmosfer basıncı, kPa


# ---------------------------------------------------------------- gerilmeler
def gerilme(z, katman_alt, gama, yasu=None):
    """(σv, σ'v) kPa, z derinliğinde. katman_alt: katmanların alt derinlikleri (artan), gama: katman γ'ları.

    Son katman z'yi kapsamıyorsa son γ ile devam edilir. yasu None: su yok.
    """
    sv, ust = 0.0, 0.0
    for alt, g in zip(katman_alt, gama):
        h = min(z, alt) - ust
        if h <= 0:
            break
        sv += g * h
        ust = alt
    if z > ust:
        sv += gama[-1] * (z - ust)
    u = GW * max(0.0, z - yasu) if yasu is not None else 0.0
    return sv, sv - u


# ---------------------------------------------------------------- taşıma gücü
def _gama_B(gama, D, B, yasu):
    if yasu is None or yasu >= D + B:
        return gama
    if yasu <= D:
        return gama - GW
    return gama - GW + (yasu - D) / B * GW


def _q_taban(gama, D, yasu):
    if yasu is None or yasu >= D:
        return gama * D
    return gama * yasu + (gama - GW) * (D - yasu)


def _k(D, B):
    d_b = D / B
    return d_b if d_b <= 1 else float(np.arctan(d_b))


def qu_kil(cu, B, L, D, gama, yasu=None):
    """Drenajsız taşıma gücü (kPa). Vesić: Nc = 5,14."""
    nc = 2 + np.pi
    return cu * nc * (1 + (1.0 / nc) * B / L) * (1 + 0.4 * _k(D, B)) + _q_taban(gama, D, yasu)


def qu_kum(phi, B, L, D, gama, yasu=None):
    """Drenajlı taşıma gücü (kPa), c = 0, Vesić katsayıları ve şekil/derinlik faktörleri."""
    phi_r = float(_rad(phi))
    _, nq, ng = (float(x) for x in faktor_vesic(phi))
    sq, sg = 1 + B / L * np.tan(phi_r), max(0.6, 1 - 0.4 * B / L)
    dq = 1 + 2 * np.tan(phi_r) * (1 - np.sin(phi_r)) ** 2 * _k(D, B)
    return _q_taban(gama, D, yasu) * nq * sq * dq + 0.5 * _gama_B(gama, D, B, yasu) * B * ng * sg


def qa(B, L, D, gama, yasu=None, cu=None, phi=None, gs=GS):
    """Emniyetli taşıma gücü (kPa). cu verilirse kil, yoksa phi ile kum."""
    if (cu is None) == (phi is None):
        raise ValueError("cu veya phi'den yalnız biri verilmeli")
    if not (B > 0 and L >= B and D >= 0):
        raise ValueError("B > 0, L ≥ B, D ≥ 0 olmalı")
    return (qu_kil(cu, B, L, D, gama, yasu) if cu is not None else qu_kum(phi, B, L, D, gama, yasu)) / gs


# ---------------------------------------------------------------- oturma
def basinc_artisi(q, B, L, z):
    """2:1 yayılım, temel tabanından z derinliğinde ortalama Δp (kPa)."""
    return q * B * L / ((B + z) * (L + z))


def oturma_mm(q_net, B, L, katmanlar):
    """Toplam oturma (mm). katmanlar: [(üst, alt, tür, değer)], derinlikler temel tabanından (m);
    tür "kil" ise değer mv (m²/kN), "kum" ise Es (kPa). Temel genişliğinin 2 katına kadar ya da
    Δp, q_net'in %10'unun altına düşene kadar toplanır. q_net ≤ 0 ise oturma 0.
    """
    if q_net <= 0:
        return 0.0
    s, sinir = 0.0, 2 * B
    for ust, alt, tur, deger in katmanlar:
        alt = min(alt, sinir)
        if alt <= ust:
            continue
        H = alt - ust
        dp = basinc_artisi(q_net, B, L, (ust + alt) / 2)
        if dp < 0.1 * q_net:
            break
        s += (deger * dp * H) if tur == "kil" else (dp * H / deger)
    return s * 1000


# Skempton ve MacDonald (1956): izin verilen en büyük toplam oturma (mm)
OTURMA_SINIR_MM = {("tekil", "kil"): 65, ("radye", "kil"): 100, ("tekil", "kum"): 40, ("radye", "kum"): 50}


# ---------------------------------------------------------------- sıvılaşma
def rd(z, M):
    a = -1.012 - 1.126 * np.sin(z / 11.73 + 5.133)
    b = 0.106 + 0.118 * np.sin(z / 11.28 + 5.142)
    return float(np.exp(a + b * M))


def msf(M):
    return float(min(1.8, 6.9 * np.exp(-M / 4) - 0.058))


def dn_ince(FC):
    return float(np.exp(1.63 + 9.7 / (FC + 0.01) - (15.7 / (FC + 0.01)) ** 2))


def crr75(n1cs):
    n = n1cs
    return float(np.exp(n / 14.1 + (n / 126) ** 2 - (n / 23.6) ** 3 + (n / 25.4) ** 4 - 2.8))


def n1_60cs(N60, sv_eff, FC):
    """((N1)60, (N1)60cs, CN), yinelemeli."""
    dn = dn_ince(FC)
    n1cs = N60 + dn
    for _ in range(50):
        m = 0.784 - 0.0768 * np.sqrt(min(max(n1cs, 0.0), 46.0))
        cn = min(1.7, (PA / sv_eff) ** m)
        yeni = cn * N60 + dn
        if abs(yeni - n1cs) < 1e-6:
            break
        n1cs = yeni
    return cn * N60, yeni, cn


def sivilasma_fs(z, N60, FC, sv, sv_eff, amax_g, M):
    """{"fs", "csr", "crr", "n1_60cs", ...}. Sıvılaşma güvenlik sayısı (Idriss ve Boulanger 2008)."""
    if sv_eff <= 0:
        raise ValueError("σ'v pozitif olmalı")
    n1, n1cs, cn = n1_60cs(N60, sv_eff, FC)
    csr = 0.65 * amax_g * sv / sv_eff * rd(z, M)
    n_s = min(n1cs, 37.5)   # CRR eğrisi (N1)60cs ≈ 37,5'te çok büyür; sınırlandırılır (sıvılaşmaz)
    c_sig = min(0.3, 1 / (18.9 - 2.55 * np.sqrt(min(n1cs, 37.0))))
    k_sig = min(1.1, 1 - c_sig * np.log(sv_eff / PA))
    crr = crr75(n_s) * msf(M) * k_sig
    return {"fs": crr / csr, "csr": csr, "crr": crr, "n1_60": n1, "n1_60cs": n1cs, "cn": cn,
            "msf": msf(M), "k_sigma": k_sig, "rd": rd(z, M)}


def sivilasabilir(tur, pi=None, yasu=None, z=None):
    """Hesaba girecek mi: su altında ve iri/silt (PI ≤ 7) zemin."""
    if yasu is None or z is None or z <= yasu:
        return False
    if tur == "iri":
        return True
    return pi is not None and pi <= 7
