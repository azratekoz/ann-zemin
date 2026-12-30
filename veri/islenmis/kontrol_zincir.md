# Kontrol notu: uçtan uca zincir, SPT → Ağ 1 → φ → Ağ 2 → qu (5G-4)

**Bu not doğruluk ölçmez.** Aynı yerde hem SPT hem ölçülmüş qu bulunan veri yok. Gösterilen yalnız zincirin
Terzaghi ile tutarlılığı ve girdilere duyarlılığıdır. Terzaghi burada gerçek değer değil, karşılaştırma noktasıdır.

Betik: `kod/zincir_ag1_ag2.py`. Çıktılar: `sonuclar/zincir_satir.csv`, `zincir_tutarlilik.csv`,
`zincir_duyarlilik.csv`, `zincir.png`. Tohumlar 42–46; ± tohumlar arası standart sapmadır.

## Kurulum ve varsayımlar

- Satırlar: Taipei'nin 32 iri daneli numunesi, derinlik ≤ 6 m. İnce daneli satırlar kapsam dışı (Ağ 2 yalnız φ alır).
- **B, D, L/B sondajdan gelmez.** S1'in rastgele geometrisi (`sentetik_temel.csv`) kullanıldı; gerçek temel değildir.
- γ: `gama_kullanilan`; yeraltı suyu temel tabanından B derinliğe kadar olan 7 satırda γ − 9,81 (S4 ile aynı kural).
- Numunenin φ'si temel altının tamamı için geçerli sayıldı.
- Ağ 1: ana model (A seti). Her numune φ'yi, sahasını eğitimde görmeyen ağdan aldı. φ etiketi ölçüm değil, korelasyon + gürültüdür.
- Kişi 2'nin kayıtlı φ tahminleriyle (`mlp_ag1_tahmin.csv`) en büyük fark: 0.0005°.
- Ağ 2: 116 gerçek deneyin tamamıyla, ilk tur girdileriyle eğitildi. İç doğrulamayla seçilen mimari: tanh 32-32.

## Ağ 2'nin eğitim aralığı

| girdi | 116 deney | zincir satırları | aralık dışı satır |
|---|---|---|---|
| phi | 32,00–44,80 | 26,84–49,40 | 21 |
| gama | 9,85–17,20 | 6,38–19,33 | 14 |
| B | 0,03–3,02 | 0,34–2,82 | 0 |
| D | 0,00–0,89 | 0,02–0,85 | 0 |
| L_B | 1,00–6,00 | 1,15–5,63 | 0 |

En az bir girdisi aralık dışında olan satır: **24 / 32**. φ için 5 tohumun ortalamasına bakıldı.
Bu satırlarda Ağ 2 dışa değer biçer (ekstrapolasyon); sonuçları güvenilir sayılmaz.

## Tutarlılık

Ortanca mutlak fark (%) ve ortanca oran, ilk büyüklüğün ikinciye göre değeridir.

| karşılaştırma | grup | n | ortanca mutlak fark % | ortanca oran |
|---|---|---|---|---|
| zincir / Terzaghi (ikisi de Ağ 1 φ'si) | tümü | 32 | 78,1 ± 58,8 | 1,55 |
| zincir / Terzaghi (ikisi de Ağ 1 φ'si) | aralık içi | 8 | 36,1 ± 16,6 | 1,02 |
| zincir / Terzaghi (ikisi de Ağ 1 φ'si) | aralık dışı | 24 | 91,2 ± 69,3 | 1,69 |
| Ağ 2 / Terzaghi (ikisi de etiket φ'si) | tümü | 32 | 71,9 ± 47,6 | 1,48 |
| Ağ 2 / Terzaghi (ikisi de etiket φ'si) | aralık içi | 8 | 35,1 ± 14,3 | 0,86 |
| Ağ 2 / Terzaghi (ikisi de etiket φ'si) | aralık dışı | 24 | 86,0 ± 62,0 | 1,66 |
| zincir / Ağ 2 (etiket φ'si), Ağ 1 hatasının etkisi | tümü | 32 | 6,3 ± 4,9 | 1,00 |
| zincir / Ağ 2 (etiket φ'si), Ağ 1 hatasının etkisi | aralık içi | 8 | 11,2 ± 9,2 | 0,96 |
| zincir / Ağ 2 (etiket φ'si), Ağ 1 hatasının etkisi | aralık dışı | 24 | 5,8 ± 4,9 | 1,02 |
| Terzaghi (Ağ 1 φ'si) / Terzaghi (etiket φ'si) | tümü | 32 | 18,6 ± 3,0 | 1,01 |
| Terzaghi (Ağ 1 φ'si) / Terzaghi (etiket φ'si) | aralık içi | 8 | 29,6 ± 3,1 | 0,83 |
| Terzaghi (Ağ 1 φ'si) / Terzaghi (etiket φ'si) | aralık dışı | 24 | 15,6 ± 3,2 | 1,04 |

## Duyarlılık

Her satırda yalnız bir girdi değişti. SPT N değişikliği Ağ 1'den geçer, diğerleri doğrudan Ağ 2'ye girer.
"Aynı yön": zincirin Terzaghi ile aynı yönde değiştiği satır × tohum oranı. L/B Terzaghi sürümünde yer almadığı için yazılmadı.

| değişen girdi | grup | zincir, qu değişimi % | Terzaghi % | aynı yön % |
|---|---|---|---|---|
| SPT N −%20 | tümü | −3,6 ± 4,1 | −10,7 | 74 |
| SPT N −%20 | aralık içi | −7,7 ± 9,2 | −18,7 | 70 |
| SPT N +%20 | tümü | 3,9 ± 4,6 | 12,7 | 73 |
| SPT N +%20 | aralık içi | 9,8 ± 11,8 | 24,8 | 72 |
| φ −1,5° | tümü | −6,8 ± 8,4 | −19,4 | 74 |
| φ −1,5° | aralık içi | −7,1 ± 8,9 | −20,1 | 70 |
| φ +1,5° | tümü | 8,1 ± 10,2 | 24,0 | 73 |
| φ +1,5° | aralık içi | 8,2 ± 10,1 | 25,5 | 72 |
| γ −%20 | tümü | 1,9 ± 11,7 | −20,0 | 50 |
| γ −%20 | aralık içi | 0,7 ± 15,6 | −20,0 | 55 |
| γ +%20 | tümü | −2,7 ± 13,6 | 20,0 | 41 |
| γ +%20 | aralık içi | −3,9 ± 16,8 | 20,0 | 38 |
| B −%20 | tümü | −4,8 ± 5,8 | −13,4 | 74 |
| B −%20 | aralık içi | −4,5 ± 7,6 | −16,0 | 68 |
| B +%20 | tümü | 3,6 ± 4,7 | 13,4 | 68 |
| B +%20 | aralık içi | 3,1 ± 6,8 | 16,0 | 57 |
| D −%20 | tümü | −6,5 ± 3,9 | −6,6 | 98 |
| D −%20 | aralık içi | −5,1 ± 3,8 | −4,0 | 100 |
| D +%20 | tümü | 6,4 ± 4,8 | 6,6 | 95 |
| D +%20 | aralık içi | 5,1 ± 4,2 | 4,0 | 100 |
| L/B −%20 | tümü | −0,4 ± 0,7 | 0,0 | — |
| L/B −%20 | aralık içi | −0,6 ± 0,8 | 0,0 | — |
| L/B +%20 | tümü | 0,4 ± 0,8 | 0,0 | — |
| L/B +%20 | aralık içi | 0,5 ± 1,1 | 0,0 | — |

## Yorum

- **Kapsam dar:** 32 satırın 24'ünde φ veya γ, Ağ 2'nin eğitim aralığının dışında. Aralık içinde yalnız 8 satır var; bu sayıyla genelleme yapılmaz.
- **Tutarlılık zayıf:** zincir aralık içinde Terzaghi'den ortanca %36,1, aralık dışında %91,2 ayrılıyor. Etiket φ'si verildiğinde de fark benzer (%35,1 ve %86,0); yani ayrışma esas olarak Ağ 2'den geliyor.
- **Ağ 1 hatasının etkisi küçük görünüyor, ama bu Ağ 1'in başarısı değildir:** φ'nin kaynağı değişince zincir tümünde %6,3, aralık içinde %11,2 değişiyor. Aynı φ farkı Terzaghi'de %18,6 ve %29,6 değişim yaratıyor. Ağ 2 φ'ye zayıf tepki verdiği için hata sönümleniyor.
- **Duyarlılık:** φ, SPT N ve B'de zincir ortancada beklenen yönde, ama Terzaghi'nin yaklaşık üçte biri kadar değişiyor ve tohumlar arası std ortancadan büyük; tepki tohuma bağlı. D'de yön (%95–98) ve büyüklük Terzaghi ile uyumlu.
- **γ'da tutarsız:** γ arttığında zincir satır × tohumların yalnız %41'inde artıyor; Ağ 2 γ etkisini öğrenmemiş görünüyor. Nedeni bu notta incelenmedi.
- **Sonuç:** zincir teknik olarak çalışıyor, ancak bu haliyle qu tahmini için kullanılamaz. Terzaghi'den ayrılması tek başına hangisinin doğru olduğunu göstermez.

Ortam: Python 3.13.9, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, macOS-27.2.1-arm64-arm-64bit-Mach-O.
