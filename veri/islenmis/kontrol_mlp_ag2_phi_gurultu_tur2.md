# Kontrol notu: Ağ 2, test φ'sine gürültü (MLP, Ridge, RF, Terzaghi)

Betik: `kod/karsilastir_phi_gurultu_ag2.py`. Eğitim ayarları `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok 500 epoch, erken durdurma sabır 50, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: phi, gama, ln B, D/B, L/B (ikinci tur).
Varsayım: plandaki "±1,5°" σ = 1,5° Gauss gürültüsü olarak alındı (plan metni repoda bulunamadı); bu yorum doğrulanmadı.
Yöntem: modeller temiz φ ile eğitildi; her model hem temiz hem φ + N(0, 1,5°) test satırlarında tahmin yaptı.
Gürültü yalnız test satırlarına eklendi, tohum başına bir kez çekildi, tüm modeller aynı gürültülü satırları gördü.
Terzaghi'de gürültülü φ formüle girdi. Ayrı eğitimde gürültü (5D) bu betikte yoktur.
Mimari seçimi (kat: mimari), yalnız iç doğrulama, temiz girdiyle: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 32-32', 3: 'tanh 32-32', 4: 'tanh 32-32'}.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.6.159+-x86_64-with-glibc2.39.
