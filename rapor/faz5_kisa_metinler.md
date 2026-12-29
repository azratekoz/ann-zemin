# Faz 5 kısa metinler

## Batch normalization neden kullanılmadı

Batch normalization, katman girdilerini her mini-batch'in ortalama ve standart sapmasıyla ölçekler; asıl yararı derin ağlarda eğitimi hızlandırması ve gradyanları dengede tutmasıdır. Ağ 1'in seçilen modelinde tek gizli katman ve 8 nöron vardır, girdiler de eğitimden önce standartlaştırılmıştır. Ayrıca batch boyu 16'dır; bu kadar az örnekle hesaplanan ortalama ve standart sapma gürültülü olur. Aşırı öğrenmeye karşı erken durdurma, L2, dropout ve topluluk denendi. Batch normalization denenmediği için bu bir tasarım gerekçesidir, deney sonucu değildir.

## Random Forest için ortamlar arası tolerans

Faz 4 baseline'ları Colab'ın varsayılan sürümleriyle, Faz 5'tekiler sabitlenmiş sürümlerle (numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1) hesaplandı. Ridge, Gradient Boosting ve Formül satırları dört ondalıkta aynı çıktı, yalnız Random Forest değişti. Tohum ortalamalarında kabul edilen en büyük fark:

| Metrik | Gözlenen en büyük fark | Tolerans |
|---|---|---|
| MdAPE (puan) | 0,0154 | 0,05 |
| RMSE (derece veya kPa) | 0,0043 | 0,01 |
| R² | 0,0009 | 0,002 |

Toleranslar gözlenen farklara bakılarak, üzerine pay bırakılarak seçildi. MdAPE ve RMSE toleransı, Random Forest'ın bu tablodaki en küçük tohum standart sapmasından (0,078 ve 0,017) küçüktür. Fark toleransı aşarsa sonuç yeniden üretilmiş sayılmaz ve nedeni araştırılır.

## CNN ve RNN neden seçilmedi

Bu projede her satır, birkaç sayısal özellikten oluşan bir tablo kaydıdır. CNN'in yerel bağlantı ve ağırlık paylaşımı, görüntüdeki gibi komşuluğu anlamlı olan girdilerde işe yarar; bizim özelliklerimizin (SPT N, derinlik, yeraltı su seviyesi, birim hacim ağırlık, plastisite indisi) sütun sırası keyfidir. RNN ve LSTM ise sıralı veri için tasarlanmıştır. Aynı sondajdaki ölçümler derinliğe göre bir dizi sayılabilir, ancak Taipei verisi yalnız 13 sahadan gelir ve hedefimiz her derinliği kendi ölçümlerinden tahmin etmektir. Bu nedenle az parametreli bir MLP seçildi; CNN ve RNN denenmedi.
