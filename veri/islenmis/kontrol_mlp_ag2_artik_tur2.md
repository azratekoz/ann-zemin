# Kontrol notu: Ağ 2, doğrudan ln(qu) ve formül + artık öğrenme (MLP, Ridge, RF)

Betik: `kod/karsilastir_artik_ag2.py`. Ayarlar `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok 500 epoch, erken durdurma sabır 50, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: phi, gama, ln B, D/B, L/B (ikinci tur).
Doğrudan: hedef ln(qu). Formül + artık: hedef ln(qu) - ln(qu_Terzaghi); tahmin qu_Terzaghi * exp(artık tahmini).
Terzaghi satır bazında hesaplanan bir formüldür, öğrenilen parametresi yoktur; hedef için sızıntı olmaz.
Mimari seçimi (kat: mimari), doğrudan: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 32-32', 3: 'tanh 32-32', 4: 'tanh 32-32'}; formül + artık: {0: 'tanh 32-32', 1: 'tanh 8-8', 2: 'tanh 32-32', 3: 'tanh 32-32', 4: 'tanh 32-32'}.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.6.159+-x86_64-with-glibc2.39.
