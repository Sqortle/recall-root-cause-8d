# 01_ProjectBrief: Dönem Projesi Yönergesi

Kaynak: `Docs/Sources/Derin_Ogrenme_Donem_Projesi_Yonergesi.docx.pdf`

## 1. Genel Bilgi

| Konu | Kural |
|------|-------|
| Grup yapısı | Bireysel veya en fazla 3 kişi |
| Sunum sınırı | En fazla 10 slayt |
| Sunum takvimi | 14. hafta, canlı demo ile |

## 2. Konu ve Mimari

- Ders içeriğindeki mimarilerden biri temel alınır: MLP, CNN, RNN, LSTM, GRU, Encoder-Decoder,
  Attention mekanizmalı modeller, Transformer, GAN vb.
- Özgün bir problem üzerinde **uçtan uca** uygulama geliştirilir.
- Seçilen mimarinin problemin veri ve görev yapısına (ardışık veri, zaman serisi tahmini, metin üretimi,
  makine çevirisi, sınıflandırma vb.) neden uygun olduğu **bilimsel olarak gerekçelendirilir**.

## 3. Teslim Kuralları

- İlk slaytta grup üyelerinin ad-soyad, öğrenci numarası ve görev dağılımı yer alır.
- Çıktı en fazla 10 slaytlık bir sunum dosyasıdır.
- Kod, teknik rapor, sunum ve ilgili dosyalar GitHub/Bitbucket gibi bir platformda düzenli ve tekrar
  üretilebilir şekilde tutulur (bkz. §5 Proje Dokümantasyonu).

## 4. Sunum Akışı (zorunlu 5 bölüm)

| Bölüm | Slayt | İçerik beklentisi |
|-------|-------|-------------------|
| 1. Problem Tanımı | 1-2 | Problemin tanımı ve önemi; veri setinin özellikleri (boyut, sınıf dağılımı, ön işleme adımları); hedeflenen çıktı |
| 2. Yapılan Çalışmalar | 3-4 | Literatürdeki yöntemler, klasik veya derin öğrenme yaklaşımları, mevcut çalışmaların güçlü/zayıf yönleri |
| 3. Kendi Çözümünüz | 5-6 | Mimarinin yapısı (katmanlar, hiperparametreler, kayıp fonksiyonu, optimizasyon yöntemi) ve eğitim süreci |
| 4. Elde Edilen Sonuçlar | 7-8 | Nicel metrikler (Doğruluk, F1, Loss grafikleri, BLEU vb.), hata analizi, karşılaştırmalar |
| 5. Demo / Uygulama | 9-10 | Eğitilen modelin test veya gerçek veri üzerindeki çıktıları: canlı arayüz veya kod ortamı |

## 5. Değerlendirme (100 puan)

| Kriter | Puan | Beklenti | Bu projede |
|--------|------|----------|------------|
| Proje Konusu | 15 | Seçim gerekçesi, ilgili alandaki uygulamaların incelenmesi, alanın önemi | 8D kalite yönetimi; geri çağırma literatürü [1]-[4] (03_Literature.md) |
| Veri Setinin Belirlenmesi | 15 | Uygun veri seti seçimi/oluşturulması, veri analizi, temizleme, ön işleme, train/val/test ayrımı | openFDA 59.705 kayıt; belirsiz sınıf temizliği, sınıf birleştirme, olay bazlı gruplu bölme (02_Data.md) |
| Yöntem / Algoritma Seçim Gerekçesi | 15 | Mimari seçim gerekçesi, literatür yöntemlerinin karşılaştırmalı analizi | Kısa metin + orta veri → BiLSTM+Attention; TF-IDF+LR ve BERT ile karşılaştırma; [1] ile ilişkilendirme |
| Model Eğitimi ve Değerlendirmesi | 20 | Eğitim, hiperparametre ayarları, uygun metriklerle ölçüm, kayıp/başarım grafikleri, hata analizi | Colab'da eğitim; macro-F1, confusion matrix, loss eğrileri; sızıntı ve etiket gürültüsü analizi |
| Proje Dokümantasyonu | 10 | Kod, teknik rapor, sunum ve dosyaların GitHub'da düzenli ve tekrar üretilebilir tutulması | GitHub, seed, requirements, Colab notebook'ları |
| Projenin Sunumu | 25 | 10 slayt sınırı, zorunlu akışa uyum, görsel netlik, zaman yönetimi, canlı demo, soru-cevap | Demo: metin → kök neden + attention vurgusu + benzer vakalar |

## 6. Kontrol Listesi

- [ ] Konu seçildi; önemi ve seçim gerekçesi yazıldı
- [ ] Literatür incelendi (klasik ve DL yöntemleri, güçlü/zayıf yönler)
- [ ] Mimari seçildi; veri/görev yapısına uygunluğu bilimsel olarak gerekçelendirildi
- [ ] Veri seti seçildi; boyut ve sınıf dağılımı analiz edildi
- [ ] Temizleme ve ön işleme yapıldı; train/val/test ayrımı yapıldı
- [ ] Model eğitildi; hiperparametreler, kayıp fonksiyonu ve optimizer kayıt altında
- [ ] Metrikler ölçüldü; loss/başarım grafikleri üretildi
- [ ] Hata analizi ve karşılaştırma (baseline/literatür) yapıldı
- [ ] Çalışan demo hazır (canlı arayüz veya kod ortamı)
- [ ] GitHub reposu düzenli ve tekrar üretilebilir (README, requirements, seed)
- [ ] Teknik rapor hazır
- [ ] Sunum en fazla 10 slayt; 5 bölümlük akışa uygun
- [ ] İlk slaytta ad-soyad, numara ve görev dağılımı var
