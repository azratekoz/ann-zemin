# Kontrol notu: Ağ 2, test φ'sine gürültü (MLP, Ridge, RF, Terzaghi)

Betik: `kod/karsilastir_phi_gurultu_ag2.py`. Eğitim ayarları `kod/degerlendir_mlp_ag2.py` ile aynı: Adam, η = 0,01,
batch 16, en çok 500 epoch, erken durdurma sabır 50, tanh + Xavier, tohumlar 42-46, yayın bazlı katlar.
Girdiler: phi, gama, B, D, L/B (ilk tur).
Varsayım: plandaki "±1,5°" σ = 1,5° Gauss gürültüsü olarak alındı (plan metni repoda bulunamadı); bu yorum doğrulanmadı.
Yöntem: modeller temiz φ ile eğitildi; her model hem temiz hem φ + N(0, 1,5°) test satırlarında tahmin yaptı.
Gürültü yalnız test satırlarına eklendi, tohum başına bir kez çekildi, tüm modeller aynı gürültülü satırları gördü.
Terzaghi'de gürültülü φ formüle girdi. Ayrı eğitimde gürültü (5D) bu betikte yoktur.
Mimari seçimi (kat: mimari), yalnız iç doğrulama, temiz girdiyle: {0: 'tanh 8-8', 1: 'tanh 32-32', 2: 'tanh 8-8', 3: 'tanh 8-8', 4: 'tanh 8-8'}.

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.6.159+-x86_64-with-glibc2.39.

## Sonuç (ilk tur: ham girdiler)

Tümü (116 deney), MdAPE % / R² / RMSE (kPa), temiz -> gürültülü test φ'si:

| model | temiz | φ + N(0, 1,5°) |
|---|---|---|
| Terzaghi | 16,39 / 0,78 / 247 | 23,95 / 0,71 / 283 |
| MLP | 34,17 / 0,68 / 296 | 39,24 / 0,67 / 301 |
| Ridge | 25,19 / 0,36 / 416 | 30,67 / 0,19 / 469 |
| Random Forest | 24,25 / 0,60 / 330 | 31,04 / 0,56 / 345 |

Okuma: Gürültü MdAPE'yi her modelde artırdı. Artış Terzaghi'de en büyük (+7,6 puan), sonra RF (+6,8),
Ridge (+5,5) ve MLP (+5,1). Buna rağmen Terzaghi MdAPE, R² ve RMSE'nin üçünde de hâlâ en iyi model.
MLP'nin R² ve RMSE'si gürültüde neredeyse değişmedi (0,68 -> 0,67; 296 -> 301), MdAPE artışı ise tohum
std'leri (1,9 ve 5,0) düzeyinde. B <= 0,3 alt kümesinde MLP'nin R²'si 0,29'dan -0,06'ya düştü.
Terzaghi'de aynı alt kümede R² 0,80 -> 0,27, RMSE 41 -> 78. Bu deneyle öğrenen modellerin neden daha
az etkilendiğini ayırt edemiyoruz.

## İkinci tur (girdiler: phi, gama, ln B, D/B, L/B)

Tümü, MdAPE % / R², temiz -> gürültülü: MLP 40,70 / 0,48 -> 43,20 / 0,44 (std 16,9 ve 14,8); Ridge
33,86 / 0,53 -> 35,10 / 0,48; Random Forest 64,60 / -2,11 -> 69,95 / -2,35 (B <= 0,3'te 601,7 -> 649,6).
Terzaghi ilk turla aynı (girdi gösteriminden etkilenmez). MLP'deki fark tohum std'sinin altında.
Hiçbir model Terzaghi'yi geçmedi.

## Sınırlılıklar

- "±1,5°" σ = 1,5° Gauss gürültüsü olarak yorumlandı; plan metni repoda bulunamadı, yorum doğrulanmadı.
- Gürültü yalnız test satırlarında; modeller temiz φ ile eğitildi. Eğitimde φ gürültüsü Ceren'in 5D deneyinde ayrı ele alındı.
- σ = 1,5° Ağ 1'in gerçek φ hatasıyla karşılaştırılmadı.
- Tohum başına tek gürültü çekimi (5 çekim). MLP ve RF std'si model ve gürültü rastgeleliğini birlikte içerir;
  Ridge ve Terzaghi'de yalnız gürültü çekimini yansıtır.
- "temiz" satırları sonuclar/mlp_ag2.csv ve mlp_ag2_tur2.csv ile (MLP, Ridge, RF) ve Terzaghi satırı ile birebir aynı çıktı.
- Koşu Colab'da yapıldı; ortam bilgisi yukarıda.
