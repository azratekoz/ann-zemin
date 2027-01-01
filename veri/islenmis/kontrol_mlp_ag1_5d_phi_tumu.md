# Kontrol notu: Ağ 1 MLP, 5D düzenlileştirme (phi_tumu)

Betik: `kod/deney_5d_ag1.py --gorev phi_tumu --motor numpy`. tanh 8 ve relu 32-32, Adam, η = 0.01, batch 16, en çok 500 epoch.
Her ayarda tek düzenlileştirme. Girdi A seti: spt_n, derinlik_m, yasu_derinligi_m, gama_kullanilan, pi.
Tohumlar [42, 43, 44, 45, 46], 5 dış kat, saha bazlı iç doğrulama (bölmeler 5B ve 5C ile aynı). Dış test katı kullanılmadı.
Girdiler ve hedef φ iç eğitim satırlarından ölçeklendi; kayıplar ölçekli birimdedir (1/2 MSE). Değerler kat ve tohumlar üzerinden medyandır.
Ayarlar `model_dogrulama` ile kıyaslanır; `yoktan_iyi` aynı bölmede düzenlileştirmesiz ağdan iyi çıkan bölme sayısıdır.
Erken durdurmanın doğrulama kaybı, durma anı aynı kümeden seçildiği için iyimserdir; L2, dropout ve toplulukla doğrudan sıralanmaz.
L2 ve dropout yalnız eğitimi etkiler; raporlanan kayıplara L2 cezası dahil değildir.
φ girdisine gürültü Ağ 2'ye özgüdür, burada denenmedi. Batch normalization kullanılmadı (sığ ağ, küçük batch).

Ağ 1'in φ ve cu etiketleri ölçüm değil, korelasyonla üretilmiş zayıf etiketlerdir; sonuçlar formülün yeniden öğrenilmesini gösterir.
Gürültü tabanı (medyan): 0.0441. Eğitim kaybı bunun altındaysa ağ etiket gürültüsünü ezberliyor demektir.
İç doğrulama 23–34 satır ve 1–5 sahadır; gürültülüdür.

Motor: numpy, float64.
Ortam: Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, torch 2.15.0+cu132, Linux-6.6.159+-x86_64-with-glibc2.39.
Toplam süre: 430 s.
