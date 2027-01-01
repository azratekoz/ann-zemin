# Kontrol notu: girdi önemi (permütasyon)

Betik: `kod/girdi_onemi.py`. Her test katında tek girdi 20 kez karıştırıldı; tohumlar [42, 43, 44, 45, 46].
MLP tahminleri kayıtlı dış test tahminleriyle aynı çıktı (betik bunu denetler).

| Görev | Model | Girdi | Asıl hata | Artış (± tohum std) |
|---|---|---|---|---|
| phi_tumu | GB | SPT N | RMSE 2.37 | +4.99 ± 0.11 |
| phi_tumu | GB | derinlik | RMSE 2.37 | +1.44 ± 0.15 |
| phi_tumu | GB | γ | RMSE 2.37 | +0.06 ± 0.08 |
| phi_tumu | GB | yeraltı suyu derinliği | RMSE 2.37 | +0.01 ± 0.02 |
| phi_tumu | GB | PI | RMSE 2.37 | -0.05 ± 0.00 |
| phi_tumu | MLP | SPT N | RMSE 2.06 | +5.62 ± 0.04 |
| phi_tumu | MLP | derinlik | RMSE 2.06 | +1.64 ± 0.05 |
| phi_tumu | MLP | yeraltı suyu derinliği | RMSE 2.06 | +0.07 ± 0.01 |
| phi_tumu | MLP | γ | RMSE 2.06 | -0.01 ± 0.01 |
| phi_tumu | MLP | PI | RMSE 2.06 | -0.03 ± 0.01 |
| cu | MLP | SPT N | RMSE 7.07 | +25.76 ± 0.61 |
| cu | MLP | PI | RMSE 7.07 | +0.24 ± 0.05 |
| cu | MLP | γ | RMSE 7.07 | +0.09 ± 0.03 |
| cu | MLP | derinlik | RMSE 7.07 | -0.03 ± 0.04 |
| cu | MLP | yeraltı suyu derinliği | RMSE 7.07 | -0.04 ± 0.03 |
| cu | RF | SPT N | RMSE 7.67 | +24.92 ± 0.26 |
| cu | RF | PI | RMSE 7.67 | +0.29 ± 0.05 |
| cu | RF | yeraltı suyu derinliği | RMSE 7.67 | +0.05 ± 0.03 |
| cu | RF | derinlik | RMSE 7.67 | +0.02 ± 0.03 |
| cu | RF | γ | RMSE 7.67 | -0.05 ± 0.04 |
| qu | MLP | φ | MdAPE 34.17 | +13.34 ± 3.78 |
| qu | MLP | D | MdAPE 34.17 | +12.55 ± 4.98 |
| qu | MLP | B | MdAPE 34.17 | +5.87 ± 1.25 |
| qu | MLP | γ | MdAPE 34.17 | +0.45 ± 1.42 |
| qu | MLP | L/B | MdAPE 34.17 | -0.01 ± 0.68 |
| qu | RF | D | MdAPE 24.25 | +15.68 ± 1.66 |
| qu | RF | φ | MdAPE 24.25 | +10.29 ± 1.73 |
| qu | RF | B | MdAPE 24.25 | +6.38 ± 1.09 |
| qu | RF | γ | MdAPE 24.25 | +2.18 ± 1.08 |
| qu | RF | L/B | MdAPE 24.25 | -0.52 ± 0.59 |
| qu | Terzaghi | φ | MdAPE 16.39 | +28.69 ± 1.11 |
| qu | Terzaghi | D | MdAPE 16.39 | +12.97 ± 0.41 |
| qu | Terzaghi | B | MdAPE 16.39 | +7.08 ± 0.53 |
| qu | Terzaghi | γ | MdAPE 16.39 | +0.46 ± 0.24 |
| qu | Terzaghi | L/B | MdAPE 16.39 | +0.00 ± 0.00 |

## Sınırlılıklar

- Dış test görüldükten sonra yapılan açıklayıcı analizdir; model veya ayar seçiminde kullanılmadı.
- Önem, modelin girdiye ne kadar dayandığını gösterir; fiziksel nedensellik göstermez.
- İlişkili girdiler (ör. B ve D, derinlik ve SPT N) karıştırılınca gerçekte olmayan birleşimler
  oluşur ve önem paylaşılır.
- Buradaki Terzaghi'de şekil faktörü yoktur (`formuller.py`), bu yüzden L/B önemi tanım gereği sıfırdır.
- Ağ 1 etiketleri korelasyondan üretildi: sonuç kısmen formülün yapısını yansıtır.

Ortam: Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1, matplotlib 3.11.2, Linux-6.18.44-fc-v5796-x86_64-with-glibc2.39.
