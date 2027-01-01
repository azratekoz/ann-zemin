# Kontrol notu: Ağ 2, doğrudan ln(qu) ve formül + artık öğrenme (MLP, Ridge, RF)

Betik: `kod/karsilastir_artik_ag2.py`. Ayarlar `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok 500 epoch, erken durdurma sabır 50, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: phi, gama, B, D, L/B (ilk tur).
Doğrudan: hedef ln(qu). Formül + artık: hedef ln(qu) - ln(qu_Terzaghi); tahmin qu_Terzaghi * exp(artık tahmini).
Terzaghi satır bazında hesaplanan bir formüldür, öğrenilen parametresi yoktur; hedef için sızıntı olmaz.
Mimari seçimi (kat: mimari), doğrudan: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 8-8', 3: 'tanh 8-8', 4: 'tanh 8-8'}; formül + artık: {0: 'tanh 32-32', 1: 'tanh 8-8', 2: 'tanh 32-32', 3: 'tanh 32-32', 4: 'tanh 8-8'}.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.6.159+-x86_64-with-glibc2.39.

## Sonuç (ilk tur: ham girdiler)

Tümü (116 deney), MdAPE % / R² / RMSE (kPa):

| model | doğrudan | formül + artık |
|---|---|---|
| MLP | 34,17 / 0,68 / 296 | 23,39 / 0,77 / 249 |
| Ridge | 25,19 / 0,36 / 416 | 23,00 / 0,80 / 236 |
| Random Forest | 24,25 / 0,60 / 330 | 18,75 / 0,85 / 203 |
| Terzaghi (öğrenme yok) | 16,39 / 0,78 / 247 | |

Okuma: Hedefi ln(qu / qu_Terzaghi) yapmak üç modeli de doğrudan öğrenmeden belirgin iyileştiriyor.
MLP'de MdAPE farkı (34,17 -> 23,39) tohum std'lerinin (1,9 ve 5,6) çok üstünde. Ancak hiçbir model
Terzaghi'nin tek başına MdAPE'sini (16,39) geçemedi: MLP yaklaşık 7 puan geride, RF yaklaşık 2 puan
geride. R² ve RMSE'de MLP Terzaghi ile aynı düzeyde (0,77 ve 249, Terzaghi 0,78 ve 247); yalnız Ridge ve
RF bu iki ölçütte Terzaghi'yi biraz geçiyor. Yani artık öğrenme MLP'yi Terzaghi düzeyine getiriyor, üstüne
belirgin bir şey eklemiyor. B <= 0,3'te MLP artık 23,89 (Terzaghi 14,16), B > 0,3'te 24,33 (Terzaghi 18,44).

## İkinci tur (girdiler: phi, gama, ln B, D/B, L/B)

İkinci tur ilk tur görüldükten sonra koşuldu. Tümü, MdAPE % / R²: MLP doğrudan 40,70 / 0,48 -> artık
24,87 / 0,75; Ridge 33,86 / 0,53 -> 28,29 / 0,65; Random Forest 64,60 / -2,11 -> 28,60 / 0,80.
Doğrudan RF'nin B <= 0,3'teki büyük hatası (601,7 %) artıkla 45,8 %'e düştü; Terzaghi yine en düşük
MdAPE'yi veriyor (16,39). Sonuç ilk turla aynı yönde: artık öğrenme doğrudan öğrenmeden iyi,
Terzaghi'yi MdAPE'de geçen model yok.

## Sınırlılıklar

- Betiğin "doğrudan" MLP satırları `sonuclar/mlp_ag2.csv` ve `mlp_ag2_tur2.csv` ile birebir aynı çıktı.
- Terzaghi ana formül olarak tüm 116 satırda sabit, öğrenilen parametresi yok; artık hedefi için
  eğitim/test sızıntısı yok.
- MLP mimarisi her dış katta yalnız iç doğrulamayla seçildi; iç doğrulama hedefi de artıktır.
- Koşu Colab'da yapıldı; ortam bilgisi yukarıda.
