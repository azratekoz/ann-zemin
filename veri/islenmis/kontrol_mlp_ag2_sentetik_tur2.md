# Kontrol notu: Ağ 2, gerçek ve gerçek + sentetik eğitim (MLP, Ridge, RF)

Betik: `kod/karsilastir_sentetik_ag2.py`. Ayarlar `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok 500 epoch, erken durdurma sabır 50, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: phi, gama, ln B, D/B, L/B (ikinci tur).
Eklenen sentetik satırlar: 13 (sentetik_temel.csv, iri, phi_aralik_disi = 0). Yalnız iç eğitim kümesine
eklendi; iç doğrulama ve dış test yalnız gerçek satırlar. Ölçekleyici eğitim kümesinden öğrenildi.
Mimari seçimi (kat: mimari), gerçek: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 32-32', 3: 'tanh 32-32', 4: 'tanh 32-32'}; gerçek + sentetik: {0: 'tanh 8-8', 1: 'tanh 8-8', 2: 'tanh 32-32', 3: 'tanh 32-32', 4: 'tanh 32-32'}.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.6.159+-x86_64-with-glibc2.39.
