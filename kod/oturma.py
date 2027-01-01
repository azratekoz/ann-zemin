"""Faz 6 iş 8: killi katman için basit oturma kontrolü (ön değer).

Yöntem (Ankara raporunun da kullandığı tek boyutlu bağıntı): ΔH = mv × Δp × H
  mv : hacimsel sıkışma katsayısı (m²/kN). Raporda konsolidasyon deneyinden varsa o kullanılır.
       Yoksa SPT'den kaba tahmin: mv = 1 / (f2 × N60), f2 = 440 kPa (Stroud 1974; Stroud ve Butler 1975,
       aşırı konsolide killer için "en iyi uyum"; PI'ya bağlılığı burada alınmadı).
  Δp : sıkışabilir katmanın ortasında bina yükünden gelen basınç artışı (kPa). Temel altında 2:1 yayılım:
       Δp = q × B × L / ((B + z)(L + z)), z = temel tabanından katman ortasına derinlik.
  H  : sıkışabilir katman kalınlığı (m).
İzin verilen toplam oturma (Ankara raporu Çizelge 3; Şekercioğlu 1993, s. 187):
  münferit temel: kil 7,5 cm, kum 5 cm; radye: kil 12,5 cm, kum 7,5 cm.
Sınırlılık: ani oturma, ikincil sıkışma ve farklı oturma hesaplanmaz. Sonuç yalnız uyarı içindir.
"""
import numpy as np

F2 = 440.0                  # kPa
KG_CM2 = 98.07              # 1 kg/cm² = 98,07 kPa
SINIR_CM = {("munferit", "kil"): 7.5, ("munferit", "kum"): 5.0, ("radye", "kil"): 12.5, ("radye", "kum"): 7.5}


def mv_rapordan(mv_cm2_kg):
    """Raporlardaki birimden (cm²/kg, yani 1 / (kg/cm²)) m²/kN'a."""
    return mv_cm2_kg / KG_CM2


def mv_spt(n60, f2=F2):
    """SPT'den mv (m²/kN). Birden çok N verilirse mv'lerin ortalaması (her SPT katmanın eşit bir parçası)."""
    n = np.minimum(np.asarray(n60, float), 50)
    if np.any(~(n > 0)):
        raise ValueError("N60 pozitif olmalı")
    return float(np.mean(1.0 / (f2 * n)))


def basinc_artisi(q, B, L, z):
    """2:1 yayılımla z derinliğinde (temel tabanından) ortalama basınç artışı (kPa)."""
    return q * B * L / ((B + z) * (L + z))


def oturma_cm(mv, dp, H):
    """ΔH (cm) = mv (m²/kN) × Δp (kPa) × H (m) × 100."""
    if not (mv > 0 and dp >= 0 and H > 0):
        raise ValueError("mv ve H pozitif, Δp negatif olmamalı")
    return mv * dp * H * 100


def oturma_kontrolu(q, B, L, H, mv, temel="radye", zemin="kil"):
    """{"dp", "oturma_cm", "sinir_cm", "asiyor"}. q: net temel basıncı (kPa); katman temel tabanından başlar."""
    dp = basinc_artisi(q, B, L, H / 2)
    s = oturma_cm(mv, dp, H)
    sinir = SINIR_CM[temel, zemin]
    return {"dp": dp, "oturma_cm": s, "sinir_cm": sinir, "asiyor": s > sinir}
