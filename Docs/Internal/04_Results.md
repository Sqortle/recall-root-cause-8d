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

## 2. Test Karşılaştırması

(05_evaluation sonrası doldurulacak: üç modelin test accuracy / macro-F1 / weighted-F1, confusion matrix'ler.)

## 3. Hata Analizi

(05_evaluation sonrası doldurulacak.)

- Karışan sınıf çiftleri (confusion matrix)
- Etiket kelimesi sızıntısı: metinde sınıf adı geçen / geçmeyen örneklerde başarı farkı
- Çıkarılan "Other" kayıtlarının modelce sınıflara dağılımı
- Güven eşiği τ: val'de kapsama-doğruluk eğrisi ve seçilen değer
