# Kontrol notu: Ağ 2 MLP, 5C mimari ve ilklendirme

Betik: `kod/deney_5c_ag2.py`. Adam, η = 0.01, batch 16, 500 epoch, erken durdurma yok.
Rastgele arama: 24 adaydan 12'si (tohum 42) ve iki referans mimari; ayrıca sıfır ilklendirme.
Tohumlar [42, 43, 44, 45, 46], 5 dış kat, yayın bazlı iç doğrulama. Dış test katı kullanılmadı.
Ölçüt: son 50 epoch'un ortalama iç doğrulama kaybı, kat ve tohumlar üzerinden medyan.
`parametre_orani` = parametre sayısı / iç eğitim satırı (medyan).

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Linux-6.6.159+-x86_64-with-glibc2.39.
Toplam süre: 260 s.
