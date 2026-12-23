"""SPT korelasyonlari: phi (Hatanaka-Uchida) ve cu (Stroud). Faz 3, S2 ve S3.

Kaynaklar:
- Hatanaka ve Uchida (1996), Soils and Foundations 36(4), 1-9, DOI 10.3208/sandf.36.4_1:
  phi = sqrt(20 * N1) + 20 (derece). N1: 98 kPa etkin gerilmeye normalize SPT degeri.
  Burada N1 yerine Kisi 1'in uretttigi n1_70 (enerji orani %70, Pref 98 kPa) kullanilir.
  Yalniz iri daneli zeminler icin gecerlidir.
- Stroud (1974): cu = f1 * N60 (kPa). f1 plastisite indeksine (PI) baglidir.
  f1 uc degerleri Stroud (1989) onerisinden ikincil bir kaynaktan (ders notu) alindi:
  PI = %15 icin 5,5 ve PI = %50 icin 4,5 kN/m2. ORIJINAL GRAFIK DOGRULANMADI.
  Ara degerler bu iki nokta arasinda dogrusal interpolasyonla verilir, disinda uc
  degerde sabit tutulur (PI < 15 -> 5,5; PI > 50 -> 4,5). Bu bir karar, kaynaktan
  okunmus bir grafik degildir; kontrol_s2_s3.md'de de yazilidir.
  Sinirlama: Stroud'un baginti sert, asiri konsolide killer icin gelistirildi;
  Taipei yumusak alluviyal kil agirlikli oldugu icin sonuclar zayif etikettir.
"""

import numpy as np

# f1(PI) uc noktalari: (PI, f1 kPa)
STROUD_PI = (15.0, 50.0)
STROUD_F1 = (5.5, 4.5)


def phi_hatanaka_uchida(n1_70):
    """Ic surtunme acisi (derece). n1_70 >= 0; NaN girerse NaN doner."""
    n1_70 = np.asarray(n1_70, dtype=float)
    return np.sqrt(20.0 * n1_70) + 20.0


def f1_stroud(pi):
    """f1 katsayisi (kPa): PI'ya gore uc nokta arasi dogrusal, disinda sabit."""
    return np.interp(np.asarray(pi, dtype=float), STROUD_PI, STROUD_F1)


def cu_stroud(n60, pi):
    """Drenajsiz kayma dayanimi cu (kPa) = f1(PI) * N60."""
    return f1_stroud(pi) * np.asarray(n60, dtype=float)