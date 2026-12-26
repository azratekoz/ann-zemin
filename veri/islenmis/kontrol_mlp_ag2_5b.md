# Kontrol notu: Ağ 2 MLP, 5B optimizasyon

Betik: `kod/deney_5b_ag2.py`. Ağ [5, 16, 16, 1], ReLU, He. Tohumlar [42, 43, 44, 45, 46], 5 dış kat,
her dış eğitim katından yayın bazlı yaklaşık %20 iç doğrulama. Dış test katı kullanılmadı.
Girdiler ve ln(qu) iç eğitim satırlarından ölçeklendi; kayıplar ölçekli birimdedir.
Özet değerler kat ve tohumlar üzerinden medyandır. Epoch: 500. Gradyan kırpma uygulanmadı.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Linux-6.6.159+-x86_64-with-glibc2.39.
Toplam süre: 259 s.
