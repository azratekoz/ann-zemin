# Kontrol notu: Ağ 1 MLP, 5C mimari, ilklendirme ve girdi seti (phi_tumu)

Betik: `kod/deney_5c_ag1.py --gorev phi_tumu --motor numpy`. Adam, η = 0.01, batch 16, 500 epoch; erken durdurma, dropout, L2 ve kırpma yok.
Rastgele arama: 24 adaydan 12'si (tohum 42) ve iki referans mimari (seçilenlerde varsa tekrar edilmedi), toplam 12 aday; ayrıca sıfır ilklendirme.
Girdi seti deneyi: 16-16 ağı, ReLU ve tanh. A: spt_n, derinlik_m, yasu_derinligi_m, gama_kullanilan, pi. B: n1_70.
Tohumlar [42, 43, 44, 45, 46], 5 dış kat, saha bazlı iç doğrulama (bölmeler 5B ile aynı). Dış test katı kullanılmadı.
Girdiler ve hedef φ iç eğitim satırlarından ölçeklendi; kayıplar ölçekli birimdedir (1/2 MSE).
Ölçüt: son 50 epoch'un ortalama iç doğrulama kaybı, kat ve tohumlar üzerinden medyan.
`parametre_orani` = parametre sayısı / iç eğitim satırı (medyan).

Ağ 1'in φ ve cu etiketleri ölçüm değil, korelasyonla üretilmiş zayıf etiketlerdir; sonuçlar formülün yeniden öğrenilmesini gösterir.
B seti formülün kendi girdileridir; A seti ham ölçümlerdir; B sonucu üst sınır referansıdır, gerçek bir tahmin başarısı değildir.
İç doğrulama küçük ve gürültülüdür (1-5 saha).
Eğitim kaybı gürültü tabanının (≈0,038 φ, ≈0,017 ln cu) altına inerse ağ etiket gürültüsünü ezberliyor demektir.
Bu görevde ölçülen taban: 0.0441 (bölmelerde 0.0268–0.0656); gürültüsüz formülün iç eğitim etiketlerine karşı ölçekli kaybı, medyan. Taban etiketin std'sine bağlıdır, bu yüzden görevden göreve değişir; yorumda bu değer kullanılmalı.
Bölme başına ölçülen: iç eğitim 84–102 satır, iç doğrulama 23–34 satır ve 1–5 saha.

NumPy/PyTorch tutarlılık kontrolü 5B'de yapıldı, burada tekrarlanmadı.
Motor: numpy, float64.
Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, torch 2.15.0+cu132, Linux-6.6.159+-x86_64-with-glibc2.39.
Toplam süre: 397 s.
