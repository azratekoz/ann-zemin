# Kontrol notu: Ağ 2 baseline (Faz 4, Kişi 1)

Betik: `kod/baseline_ag2.py`. Girdi: `veri/islenmis/asama2_sig_temel.csv` (116 gerçek deney). Çıktı: `sonuclar/baseline_ag2.csv`.

## Yöntem

- Formüller: Terzaghi, Meyerhof, Vesić (`kod/formuller.py`), eğitim yok.
- Ridge, Random Forest, Gradient Boosting: girdiler φ, γ, B, D, L/B; hedef ln(qu). Metrikler e^x ile kPa'ya çevrildikten sonra hesaplanır.
- Katlar: dosyadaki `fold` (yayın bazlı GroupKFold, 5 kat; boyutlar 50, 24, 15, 14, 13).
- Ölçekleyici yalnız eğitim katında öğrenilir. Tohumlar 42–46.
- Hiperparametre ayarı yok (scikit-learn 1.9.1 varsayılanları).
- Metrikler kat dışı tahminler birleştirilerek her tohum için hesaplanır.

## Sonuçlar (5 tohum ortalaması)

| Model | MdAPE % (tümü) | RMSE kPa (tümü) | R² (tümü) | MdAPE % (B ≤ 0,3) | MdAPE % (B > 0,3) | R² (B > 0,3) |
|---|---|---|---|---|---|---|
| Terzaghi | 16,4 | 247 | 0,78 | 14,2 | 18,4 | 0,68 |
| Meyerhof | 23,8 | 222 | 0,82 | 28,4 | 22,9 | 0,77 |
| Vesić | 22,2 | 233 | 0,80 | 24,4 | 21,7 | 0,72 |
| Ridge | 25,2 | 416 | 0,36 | 26,0 | 23,1 | 0,09 |
| Random Forest | 24,3 | 330 | 0,60 | 27,9 | 15,3 | 0,43 |
| Gradient Boosting | 26,6 | 292 | 0,69 | 27,7 | 24,0 | 0,56 |

## Yorum

- Tüm veride ve B ≤ 0,3 alt kümesinde en düşük MdAPE Terzaghi'de; üç öğrenen model formüllerin gerisinde.
- B > 0,3 alt kümesinde Random Forest'ın MdAPE'si Terzaghi'den düşük (15,3 / 18,4), ama RMSE ve R²'si belirgin kötü: tipik hata küçük, büyük hatalar daha büyük. "Formülü geçti" denemez.
- Test katları eğitimde görülmeyen yayınlardır; sonuç yeni bir çalışmaya genellemeyi ölçer.

## Sınırlamalar

- 116 satır ve dengesiz katlar; alt küme sonuçları (64 / 52 satır) oynaktır.
- Tohum standart sapması yalnız model rastgeleliğini gösterir, veri belirsizliğini değil.
- φ'ye ±1,5° gürültü eklenen varyant yapılmadı (planda var, görev listelerinde yok).

## Tekrarlanabilirlik

`python kod/baseline_ag2.py` iki kez çalıştırıldı, CSV'nin MD5'i iki seferde aynı (Python 3.13, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1).

Platform: Linux, x86_64 işlemci, yalnız CPU. Repodaki `sonuclar/baseline_ag2.csv` Google Colab'da üretildi; iki kez çalıştırma kontrolü ayrı bir Linux x86_64 ortamında yapıldı ve aynı CSV elde edildi. Mac veya Windows'ta denenmedi.
