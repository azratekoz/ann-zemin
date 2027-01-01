# Kil ağı: sentetik satır ablasyonu

Test hep gerçek satırlar; sentetik satır yalnız eğitimde. RMSE kPa, ± 5 tohum std.

| durum   | alt_kume            |   n_test |   sentetik_satir_kat_basi | r2          | rmse       | mdape      |
|:--------|:--------------------|---------:|--------------------------:|:------------|:-----------|:-----------|
| gercek  | tümü                |      230 |                       0   | 0.55 ± 0.01 | 43.6 ± 0.4 | 30.8 ± 0.7 |
| gercek  | sert kil (N60 > 21) |       82 |                       0   | 0.27 ± 0.02 | 61.9 ± 0.7 | 32.8 ± 0.9 |
| gurultu | tümü                |      230 |                     295.2 | 0.56 ± 0.02 | 43.1 ± 0.7 | 31.1 ± 0.7 |
| gurultu | sert kil (N60 > 21) |       82 |                     295.2 | 0.29 ± 0.03 | 61.1 ± 1.4 | 32.7 ± 1.1 |
| formul  | tümü                |      230 |                     100   | 0.57 ± 0.01 | 42.8 ± 0.7 | 29.6 ± 0.5 |
| formul  | sert kil (N60 > 21) |       82 |                     100   | 0.31 ± 0.04 | 60.0 ± 1.6 | 29.6 ± 0.2 |

RMSE farkı (tümü, sentetik - gerçek): gurultu -0.5 kPa, formul -0.8 kPa.
Negatif fark iyileşme demektir; tohumlar arası std'den küçük farklar anlamlı sayılmamalıdır.


**Yorum (2027-01-01):** İki sentetik türü de RMSE'yi 0,5-0,8 kPa düşürdü; bu fark tohumlar arası std ile aynı büyüklükte, anlamlı bir iyileşme sayılmaz. Faz 5'teki sentetik sert kil denemesinin aksine (hata %13'ten %24-25'e çıkmıştı) burada zarar da vermedi, çünkü sentetik satırlar ölçülmüş verinin yanına küçük bir oranda eklendi. Formül satırları ağı formüle yaklaştırdığı için sayfadaki ağ yalnız gerçek satırlarla eğitilmiş olarak kalır (`kil_agi_agirlik.json`).
