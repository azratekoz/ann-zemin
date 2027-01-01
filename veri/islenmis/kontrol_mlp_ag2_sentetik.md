# Kontrol notu: Ağ 2, gerçek ve gerçek + sentetik eğitim (MLP, Ridge, RF)

Betik: `kod/karsilastir_sentetik_ag2.py`. Ayarlar `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok 500 epoch, erken durdurma sabır 50, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: phi, gama, B, D, L/B (ilk tur).
Eklenen sentetik satırlar: 13 (sentetik_temel.csv, iri, phi_aralik_disi = 0). Yalnız iç eğitim kümesine
eklendi; iç doğrulama ve dış test yalnız gerçek satırlar. Ölçekleyici eğitim kümesinden öğrenildi.
Mimari seçimi (kat: mimari), gerçek: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 8-8', 3: 'tanh 8-8', 4: 'tanh 8-8'}; gerçek + sentetik: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 32-32', 3: 'tanh 32-32', 4: 'tanh 32-32'}.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.6.159+-x86_64-with-glibc2.39.

## Sonuç (ilk tur: ham girdiler)

Tohumlar üzerinden ortalama. Gerçek ve gerçek + sentetik, MdAPE % (R²):

| model, alt küme | gerçek | gerçek + sentetik |
|---|---|---|
| MLP, tümü | 34,17 (0,68) | 31,20 (0,41) |
| MLP, B <= 0,3 | 34,64 (0,29) | 45,86 (-6,52) |
| MLP, B > 0,3 | 33,28 (0,55) | 25,38 (0,34) |
| Ridge, tümü | 25,19 (0,36) | 38,68 (-1,07) |
| Random Forest, tümü | 24,25 (0,60) | 33,57 (0,25) |

Okuma: 13 sentetik satır küçük ölçekli deneylerde (B <= 0,3 m) her modeli kötüleştirdi. Tek iyileşme
MLP'nin B > 0,3 MdAPE'si (fark tohum std'sinin üstünde), ancak aynı alt kümede R² ve RMSE kötüleşti.
Genel olarak tutarlı bir kazanç yok. Bulgu Faz 4'teki Ridge/RF sonucuyla uyumlu.

## İkinci tur (girdiler: phi, gama, ln B, D/B, L/B)

İkinci tur ilk tur görüldükten sonra, `degerlendir_mlp_ag2.py --donusum` ile aynı düzende koşuldu.
MLP, tümü: MdAPE 40,70 -> 34,79 (std 16,9 ve 9,1), R² 0,48 -> 0,59. Ridge: 33,86 -> 32,06.
Random Forest, tümü: 64,60 -> 63,34; B <= 0,3'te hata ikinci turda zaten çok büyük (601,7 -> 412,7).
MLP'deki iyileşme tohum std'sinin altında kaldığından anlamlı sayılmaz. Girdi gösterimine göre yön
değişiyor (ilk turda kötüleşme, ikinci turda hafif iyileşme), bu da sonucun kırılgan olduğunu gösterir.

## Doğrulama ve sınırlılıklar

- Betiğin "gerçek" MLP satırları `sonuclar/mlp_ag2.csv` ve `mlp_ag2_tur2.csv` ile birebir aynı çıktı.
- Yalnız 13 sentetik satır var (B 0,74-2,60 m). Bu satırlarda ln(qu/Terzaghi) ortalaması -0,155,
  gerçek B > 0,3 satırlarda +0,087 (Faz 4 tanısı).
- Mimari seçimi gerçek + sentetikte farklı çıktı (3 katta 32-32); bu da karşılaştırmayı etkileyen bir etken.
- Koşu Colab'da yapıldı (33 sn); dosyalar indirilip yerel depodan commit'lendi.
