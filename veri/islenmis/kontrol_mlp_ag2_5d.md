# Kontrol notu: Ağ 2 MLP, 5D düzenlileştirme

Betik: `kod/deney_5d_ag2.py`. tanh 8-8 ve tanh 32-32, Adam, η = 0.01, batch 16, en çok 500 epoch.
Her ayarda tek düzenlileştirme. φ gürültüsü: Gauss, std 1.5°. Tohumlar [42, 43, 44, 45, 46],
5 dış kat, yayın bazlı iç doğrulama. Dış test katı kullanılmadı. Değerler medyandır.
Erken durdurmanın doğrulama kaybı, durma anı aynı kümeden seçildiği için iyimserdir.
Batch normalization kullanılmadı (sığ ağ, küçük batch).

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Linux-6.6.159+-x86_64-with-glibc2.39.
Toplam süre: 473 s.
