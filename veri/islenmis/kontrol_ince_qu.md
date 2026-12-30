# Kontrol notu: ince zemin için ayrı qu modeli (yalnız sentetik)

Betik: `kod/deney_ince_qu.py`. Çıktı: `sonuclar/ince_qu.csv`.

**Gerçek taşıma gücü doğruluğu ölçülmez.** 78 satırın qu etiketi formülden (5,7·cu·(1 + 0,3/L_B) + γ·D)
gürültü eklenerek üretildi; cu da SPT'den korelasyonla bulunmuş zayıf etikettir. `formul` satırı
ulaşılabilecek düzeyi gösterir. Gerçek ince zemin qu verisi yoktur.

Faz 4'teki Seçenek B: ana Ağ 2 (116 gerçek deney) değişmez. Girdiler cu, γ, B, D, L/B; hedef ln(qu);
Taipei saha katları, tohumlar 42–46; MLP ayarları Ağ 2 ile aynı.

| model | MdAPE % | RMSE (kPa) | R² | MAE (kPa) |
|---|---|---|---|---|
| formul | 25,2 ± 0,0 | 57,4 | 0.74 | 39,9 |
| ridge | 34,3 ± 0,0 | 269,0 | −4.76 | 91,9 |
| random_forest | 24,9 ± 1,2 | 57,0 | 0.74 | 39,3 |
| gradient_boosting | 25,8 ± 0,7 | 57,8 | 0.73 | 41,5 |
| mlp | 29,8 ± 3,9 | 69,3 | 0.61 | 48,8 |

## Okuma

- MLP (MdAPE %29,8) formülün (%25,2) ve Random Forest'ın (%24,9) gerisinde.
- Formülün kendisi %25 hata veriyor: kalan hata eklenen gürültüdür, bunun altına inmek beklenmez.
- Ridge büyük hata veriyor (R² < 0).

Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, Linux-6.18.44-fc-v5796-x86_64-with-glibc2.39. Colab'da değil, ayrı bir Linux ortamında koşuldu.
