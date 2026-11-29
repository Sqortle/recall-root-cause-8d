# 04_Results: Sonuçlar

Tüm skorlar Colab çıktılarından (kullanıcının yapıştırdığı özetler). Veri: tekilleştirilmiş, olay bazlı
gruplu bölme (train 11.160 / val 2.398 / test 2.383; bkz. 02_Data.md §4.1). Test seti yalnızca §2'de açılır.

## 1. Model Özetleri (validation)

| Model | Notebook | Val accuracy | Val macro-F1 | Val weighted-F1 | Eğitim süresi |
|-------|----------|--------------|--------------|-----------------|---------------|
| TF-IDF + LR | 02_baseline | 0,5405 | **0,5475** | 0,5299 | 11 s (CPU) |
| BiLSTM + Attention | 03_bilstm_attention | 0,5038 | 0,5095 | 0,4983 | 2.090 s (CPU, seçilen ayar); grid toplamı 9.471 s |
| BERT (bert-base-uncased) | 04_bert | 0,5317 | 0,5433 | 0,5142 | 404 s (T4) |

Sınıf bazlı val F1:

| Sınıf | TF-IDF + LR | BiLSTM + Att. | BERT |
|-------|-------------|---------------|------|
| Manufacturing Process | 0,436 | 0,432 | 0,338 |
| Design | 0,517 | 0,474 | 0,536 |
| Supplier/Material | 0,355 | 0,353 | 0,388 |
| Packaging/Storage | 0,543 | 0,493 | 0,575 |
| Software | 0,813 | 0,753 | 0,811 |
| Labeling | 0,621 | 0,552 | 0,612 |

### 1.1 TF-IDF + LR (2026-11-29)

- Ayarlar: TF-IDF (1-2 gram, min_df 2, sublinear_tf, 50.000 özellik), LogisticRegression
  (class_weight=balanced). C val macro-F1 ile seçildi: 0,25 → 0,515; 0,5 → 0,528; 1 → 0,537;
  **2 → 0,548**; 4 → 0,542; 8 → 0,531.
- En belirleyici n-gram'lar sınıf adının kendisi: software, labeling, packaging, supplier, design,
  manufacturing → etiket kelimesi sızıntısı doğrulandı (hata analizinde ölçülecek, §3).
- En zor sınıflar Supplier/Material (0,36) ve Manufacturing Process (0,44): "uygunsuz malzeme" ile
  "süreç kontrolü" metinde benzer anlatılıyor. En kolay Software (0,81).
- Literatürle ilişki: RecallRisk-BERT'te LightGBM 0,798 [1]; fark büyük ölçüde değerlendirme
  koşullarından (tekilleştirme yok / rastgele bölme / yapılandırılmış alanlar). Doğrudan kıyas yapılmaz.

### 1.2 BiLSTM + Attention (2026-11-29)

- Ayarlar: rastgele başlatılan embedding (200 boyut, sözlük 10.934), max_len 128, AdamW lr 1e-3 (weight decay 1e-4),
  batch 64, grad clip 1,0, en fazla 25 epoch, early stopping (patience 4, val macro-F1), sınıf ağırlıklı CE.
- Grid (hidden × dropout → en iyi epoch, val macro-F1): 128×0,3 → 17, **0,5095**; 128×0,5 → 8, 0,4945;
  256×0,3 → 6, 0,5026; 256×0,5 → 10, 0,4905. Seçilen: hidden 128, dropout 0,3.
- Baseline'ın 0,038 altında (0,5095 / 0,5475); her sınıfta geride, en büyük fark Software (−0,06) ve
  Labeling (−0,07). Sınıf sıralaması aynı: en zor Supplier/Material (0,35), en kolay Software (0,75).
- Yorum: 11 bin örnekle sıfırdan embedding öğrenmek, sınıf adlarının geçtiği n-gram'ları doğrudan
  yakalayan TF-IDF'i geçemiyor. Ön eğitimli temsilin (BERT) farkı bu yüzden önemli.
- Not: eğitim GPU yerine CPU'da koştu (`gpu: cpu`); sonuç geçerli, yalnızca süre uzun.

### 1.3 BERT fine-tune (2026-11-29)

- Ayarlar: bert-base-uncased, max_len 128, AdamW lr 2e-5 (weight decay 0,01), %10 linear warmup, batch 16,
  4 epoch (early stopping yok, en iyi epoch val macro-F1 ile), sınıf ağırlıklı CE, fp16, grad clip 1,0.
- Epoch geçmişi (train loss / val loss / val macro-F1): 1 → 1,368 / 1,120 / 0,514; 2 → 1,018 / 1,140 / 0,526;
  **3 → 0,820 / 1,201 / 0,543**; 4 → 0,670 / 1,268 / 0,537. Val loss 1. epoch'tan sonra artıyor
  (aşırı öğrenme başlıyor); F1 yine de 3. epoch'a kadar yükseliyor.
- Baseline'la neredeyse eşit (0,5433 / 0,5475, fark −0,004), BiLSTM'in 0,034 üstünde. Design, Supplier/Material
  ve Packaging/Storage'da baseline'dan iyi (+0,02–0,03); Manufacturing Process'te belirgin kötü (0,338 / 0,436).
- Yorum: Üç farklı model (n-gram, sıfırdan RNN, ön eğitimli Transformer) ≈0,51–0,55 bandında. Tavan muhtemelen modelden çok
  veriden kaynaklanıyor (hipotez): etiket gürültüsü ve Manufacturing ↔ Supplier/Material gibi metinde benzer anlatılan
  sınıflar. §3 hata analizinde ölçülecek.

## 2. Test Karşılaştırması (05_evaluation, 2026-11-29)

| Model | Test accuracy | Test macro-F1 | Test weighted-F1 | Val macro-F1 (kıyas) |
|-------|---------------|---------------|------------------|----------------------|
| TF-IDF + LR | 0,5304 | 0,5392 | 0,5192 | 0,5475 |
| BiLSTM + Attention | 0,4906 | 0,4904 | 0,4842 | 0,5095 |
| BERT | 0,5325 | **0,5403** | 0,5076 | 0,5433 |

Sınıf bazlı test F1:

| Sınıf | TF-IDF + LR | BiLSTM + Att. | BERT |
|-------|-------------|---------------|------|
| Manufacturing Process | 0,404 | 0,402 | 0,294 |
| Design | 0,522 | 0,475 | 0,542 |
| Supplier/Material | 0,404 | 0,384 | 0,414 |
| Packaging/Storage | 0,569 | 0,454 | 0,577 |
| Software | 0,767 | 0,733 | 0,815 |
| Labeling | 0,568 | 0,494 | 0,599 |

Eşleştirilmiş bootstrap (1.000 tekrar), test macro-F1 farkı ve %95 güven aralığı:

| Karşılaştırma | Fark | %95 GA | Sonuç |
|---------------|------|--------|-------|
| BERT − TF-IDF + LR | +0,001 | [−0,017, +0,019] | Anlamlı değil |
| BERT − BiLSTM | +0,050 | [+0,029, +0,073] | Anlamlı |
| TF-IDF + LR − BiLSTM | +0,049 | [+0,028, +0,070] | Anlamlı |

- Val → test düşüşü küçük (0,003–0,019), sıralama aynı: model seçimi val'e aşırı uymamış.
- BERT ve TF-IDF istatistiksel olarak eşit; ikisi de BiLSTM'den anlamlı biçimde iyi.
- BERT Manufacturing Process'te en kötü (0,29), diğer beş sınıfta en iyi.

## 3. Hata Analizi (05_evaluation, 2026-11-29)

### 3.1 Karışan sınıflar
En çok karışan çiftler (gerçek → tahmin, satır oranı): TF-IDF: Supplier → Manufacturing 0,24, Supplier → Design 0,22,
Manufacturing → Design 0,20. BERT: Supplier → Design 0,30, Manufacturing → Supplier 0,27, Manufacturing → Design 0,24.
Hataların çoğu **Manufacturing / Supplier-Material / Design üçgeninde**: geri çağırma metni çoğunlukla belirtiyi
anlatıyor ("cihaz çatlıyor"), çatlağın tasarımdan mı, malzemeden mi, süreçten mi geldiği metinde yok.

### 3.2 Etiket kelimesi sızıntısı (test accuracy)

| Grup | Test payı | TF-IDF + LR | BiLSTM + Att. | BERT |
|------|-----------|-------------|---------------|------|
| Metinde kendi sınıfının kelimesi var | %19 (461) | 0,863 | 0,781 | 0,850 |
| Yalnızca başka sınıfın kelimesi var | %14 (343) | 0,280 | 0,265 | 0,297 |
| Sınıf kelimesi yok | %66 (1.579) | 0,488 | 0,455 | 0,491 |

- Sınıf adı geçen metinlerde üç model de çok başarılı, başka sınıfın adı geçince (ör. "label" kelimesi geçen ama
  kök nedeni Manufacturing olan) çoğunlukla yanılıyor: modeller anahtar kelimeye güçlü biçimde dayanıyor. BERT de.
- Kelime olmayan çoğunlukta (%66) accuracy ≈0,49: 6 sınıfta şans düzeyinin (≈0,17) çok üstü, yani modeller
  anahtar kelime dışında da öğreniyor ama skorun bir kısmı sızıntıdan geliyor.

### 3.3 Güven eşiği τ
Kural: val'de kabul edilen tahminlerde accuracy ≥ 0,70 olan en küçük τ.

| Model | τ | Val kapsama | Test kapsama | Test accuracy (kabul edilen) |
|-------|---|-------------|--------------|------------------------------|
| TF-IDF + LR | 0,60 | %28,8 | %28,0 | 0,690 |
| BiLSTM + Att. | yok (hedefe hiçbir τ'da ulaşmadı) | | | |
| BERT | 0,79 | %36,3 | %37,3 | 0,681 |

- Aynı doğruluk hedefinde BERT daha fazla örneğe karar verebiliyor (%37 / %28): demo için en uygun model.
- Test'te kabul edilenlerin doğruluğu 0,68–0,69, hedefin hemen altında; val ve test tutarlı.

### 3.4 Çıkarılan "Other" kayıtları (8.915 metin)

| Tahmin edilen sınıf | TF-IDF + LR | BiLSTM + Att. | BERT |
|---------------------|-------------|---------------|------|
| Manufacturing Process | 0,220 | 0,264 | 0,148 |
| Design | 0,239 | 0,213 | 0,269 |
| Supplier/Material | 0,211 | 0,221 | 0,245 |
| Packaging/Storage | 0,138 | 0,119 | 0,142 |
| Software | 0,100 | 0,103 | 0,090 |
| Labeling | 0,093 | 0,079 | 0,106 |

- τ altında kalan ("Belirsiz") oran: BERT'te Other metinlerinde %71, normal test metinlerinde %63; TF-IDF'te %74 / %72.
  τ, Other metinlerini normal metinlerden **ayırt etmiyor**: Other metinleri dil olarak diğerlerine benziyor.
- Dağılım üçgendeki sınıflara yığılıyor: "Other" etiketli kayıtların önemli bir kısmı büyük olasılıkla gerçek bir
  süreç/malzeme/tasarım nedenini taşıyor ama firma "Other" seçmiş. Bu, ≈0,54 tavanının veri kaynaklı olduğu
  hipotezini (§1.3) destekliyor: etiket firma beyanı ve gürültülü.

### 3.5 Sunum için ana mesajlar
1. Üç mimari karşılaştırıldı; ön eğitimli BERT ≈ TF-IDF > BiLSTM (fark bootstrap'la doğrulandı).
2. Zorluk veride: metin belirtiyi anlatıyor, kök nedeni değil; etiketler firma beyanı.
3. Modeller sınıf adı geçince çok başarılı (≈0,85), geçmeyince ≈0,49: anahtar kelime bağımlılığı ölçüldü.
4. Demo, emin olmadığında (BERT τ = 0,79) "Belirsiz" der; kabul edilen tahminlerde doğruluk ≈0,68.
