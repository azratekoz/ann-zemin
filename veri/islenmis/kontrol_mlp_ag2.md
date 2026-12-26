# Kontrol notu: Ağ 2 MLP, dış test sonucu

Betik: `kod/degerlendir_mlp_ag2.py`. Ayarlar koşudan önce kilitlendi: Adam, η = 0,01, batch 16,
en çok 500 epoch, erken durdurma sabır 50, tanh + Xavier. Tohumlar 42-46, yayın bazlı katlar.
`mlp`: mimari her dış katta yalnız o katın iç doğrulamasıyla seçildi: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 8-8', 3: 'tanh 8-8', 4: 'tanh 8-8'}.
`mlp_tanh_8_8`: sabit 8-8. Medyan en iyi epoch: 48.

Sınırlılıklar: optimizer, η ve aday mimariler tüm katların iç doğrulama sonuçlarıyla seçildi; bir
katın test satırları diğer katların eğitiminde olduğundan seçim tam iç içe (nested) değildir.
MLP dış eğitimin yaklaşık %80'iyle, baseline'lar tamamıyla eğitildi.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Linux-6.6.159+-x86_64-with-glibc2.39.
