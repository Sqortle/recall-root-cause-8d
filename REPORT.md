# Teknik Rapor: Geri Çağırma Metninden Kök Neden Sınıflandırma (8D D2 → D4)

Derin Öğrenme dersi dönem projesi. Kod ve notebook'lar bu repoda; veri, bölmeler ve model ağırlıkları
Google Drive'da (`MyDrive/recall-root-cause-8d/`). Tüm sayılar Colab çıktılarından alınmıştır, seed 42.

## 1. Problem ve Önemi

8D, üretimde kalite sorunlarını çözmek için kullanılan sekiz adımlı bir yöntemdir. Bu projede üç adımı
metinden destekliyoruz:

| 8D adımı | Projedeki karşılığı |
|---|---|
| D2: Problem tanımı | Girdi: geri çağırma gerekçesi metni (`reason_for_recall`) |
| D4: Kök neden | Çıktı: 6 kök neden kategorisinden biri |
| D5/D7: Düzeltici faaliyet | Benzer geçmiş vakalar ve firmanın yaptığı saha eylemi (`action`) |

Kök neden analizi uzman zamanı gerektiren, yavaş bir süreçtir. Yeni bir sorun metninden olası kök neden
kategorisini önermek ve benzer geçmiş vakaları göstermek, analize başlangıç noktası sağlar.

Not: 8D eşlemesi yaklaşıktır. openFDA'daki `action` alanı kalıcı düzeltme değil, saha eylemidir (bildirim,
iade, düzeltme). Bu yüzden demoda "geri çağırma eylemi" olarak adlandırılır.

## 2. Veri Seti

**Kaynak:** openFDA Medical Device Recall (CC0, kamu malı), 59.705 kayıt. Hazır kök neden etiketi olan tek
açık kaynak olduğu için seçildi (NHTSA araç geri çağırmalarında kök neden alanı yok).

**Etiketler:** `root_cause_description` alanındaki 43 FDA sınıfı 6 üst kategoriye birleştirildi
(`src/labels.py`). Belirsiz ve idari sınıflar (Other, Under Investigation by firm, Unknown, Pending vb.)
çıkarıldı.

| Kategori | Birleşen FDA sınıflarından örnekler |
|---|---|
| Manufacturing Process | Process control, Process design, Employee error, Equipment maintenance |
| Design | Device Design, Component design/selection |
| Supplier/Material | Nonconforming Material/Component, Vendor change control, Contamination |
| Packaging/Storage | Packaging, Packaging process control, Storage |
| Software | 6 yazılım sınıfı |
| Labeling | Error in labeling, Labeling mix-ups, Incorrect expiration date |

**Temizleme adımları:**

| Adım | Kayıt |
|---|---|
| Ham veri | 59.705 |
| Boş metin atıldı | 49 |
| Belirsiz / eşlenmeyen etiket çıkarıldı | 18.772 |
| Tekilleştirme öncesi | 40.884 |
| **Tekilleştirme sonrası (metin + etiket)** | **15.941** |

Tekilleştirme kayıtların %61'ini sildi. openFDA'da kayıt birimi ürün olduğu için aynı olayın metni onlarca
üründe tekrar ediyor. Tekilleştirmeden eğitilen bir model aynı cümleyi hem eğitimde hem testte görür ve
skor yapay olarak şişer.

**Bölme:** Aynı geri çağırma olayına (`res_event_number`) ait kayıtlar yalnızca tek bir bölmeye düşecek
şekilde, sınıf oranlarını koruyan gruplu bölme (StratifiedGroupKFold) yapıldı. Kontroller: bölmeler arası
olay sızıntısı yok, her bölmede 6 sınıf var, sınıf oranı sapması 3 puanın altında.

| Bölme | Manufacturing | Design | Supplier/Material | Packaging/Storage | Software | Labeling | Toplam |
|---|---|---|---|---|---|---|---|
| train | 2.916 | 2.418 | 2.027 | 657 | 1.985 | 1.157 | 11.160 |
| val | 641 | 496 | 422 | 160 | 398 | 281 | 2.398 |
| test | 642 | 547 | 407 | 139 | 403 | 245 | 2.383 |

**Metin uzunluğu:** medyan 27 kelime, ortalama 32,3, %95'lik dilim 67. Bu yüzden en fazla 128 token yeterli.
Dengesizlik: en büyük / en küçük sınıf oranı yaklaşık 4,4; eğitimde sınıf ağırlıklı kayıp kullanıldı.

![Temizlenmiş veride sınıf dağılımı](reports/figures/class_dist.png)

## 3. İlgili Çalışmalar

| Çalışma | Yöntem | Sonuç | Güçlü yön | Zayıf yön |
|---|---|---|---|---|
| RecallRisk-BERT [1] | PubMedBERT + yapılandırılmış alanlar, 9 kök neden kategorisi | Macro-F1: LightGBM 0,798, BERT 0,710 (rastgele bölme) | Görevimize en yakın çalışma | Ön baskı; girdi yalnız metin değil |
| Hu [2] | DBSCAN kümeleme + metin benzerliği | Geri çağırma nedenlerinin gruplanması | Neden metnini işliyor | Denetimsiz, etiketli değerlendirme yok |
| Chen vd. [3] | Betimsel istatistik | AI/ML cihaz geri çağırmalarının %42'si yazılım tasarımı | Etiket yapısını anlatıyor | Model yok |
| Ihshaish vd. [4] | Sıralı modeller vs. sözcük tabanlı yöntemler | Hangi metnin kullanıldığı mimariden daha etkili | Bizim bulgumuzla örtüşüyor | Ön baskı |
| Sundaram ve Zeid [6] | Kosinüs benzerliği + LDA | Benzer vakadan düzeltici faaliyet önerisi | Benzer vaka aramamızın emsali | Derin model yok |
| Zhou vd. [7] | BiLSTM + Attention | Elle özellik olmadan güçlü sınıflandırma | Ana mimarimizin temeli | İlişki sınıflandırması için |
| Devlin vd. [8] | BERT ön eğitim + fine-tune | Birçok NLP görevinde en iyi sonuç (2019) | Karşılaştırma modelimiz | Genel alan metni |

**Projemizin farkı:** yalnızca metin girdisi; ders mimarisi (BiLSTM + Attention), klasik yöntem (TF-IDF) ve
ön eğitimli Transformer (BERT) aynı bölmede karşılaştırıldı; sınıflandırma ve benzer vaka araması tek demoda
birleşti. 8D çerçevesine eşleme literatürde bulunamadı.

[1]'in 0,80'lik sonucuyla doğrudan kıyas yapılmaz: orada rastgele bölme, tekilleştirme olmaması ve ek
yapılandırılmış alanlar var; kategori sayısı da farklı (9 / 6).

## 4. Yöntem

### 4.1 Neden BiLSTM + Attention?

- Girdi kısa, sıralı bir metin (medyan 27 kelime). LSTM sözcük sırasını ve bağlamı (ör. "due to a
  supplier's nonconforming component") sabit uzunlukta bir temsile çevirir.
- Çift yön, her kelimenin hem önündeki hem arkasındaki bağlamı görmesini sağlar.
- Attention, sınıf kararında hangi kelimelerin etkili olduğunu ağırlıklarla gösterir; bu, kalite
  mühendisine kararın gerekçesini açıklamak için önemlidir.
- Veri orta büyüklükte (11 bin eğitim örneği): Transformer'ı sıfırdan eğitmek için az, BiLSTM için uygun.

### 4.2 Modeller

| | TF-IDF + LR (baseline) | BiLSTM + Attention (ana model) | BERT (karşılaştırma) |
|---|---|---|---|
| Girdi temsili | 1-2 gram TF-IDF, 50.000 özellik, sublinear_tf | Rastgele başlatılan embedding (200 boyut, sözlük 10.934) | `bert-base-uncased` WordPiece |
| Model | Logistic Regression, C = 2 | BiLSTM (hidden 128, iki yön) → additive attention → tam bağlı katman | 12 katmanlı Transformer + sınıflandırma başı |
| Kayıp | Sınıf ağırlıklı log-loss | Sınıf ağırlıklı cross-entropy | Sınıf ağırlıklı cross-entropy |
| Optimizasyon | lbfgs | AdamW, lr 1e-3, weight decay 1e-4, grad clip 1,0 | AdamW, lr 2e-5, weight decay 0,01, %10 warmup, fp16 |
| Diğer | | max_len 128, batch 64, dropout 0,3, en çok 25 epoch, early stopping (patience 4) | max_len 128, batch 16, 4 epoch |
| Eğitim süresi | 11 sn (CPU) | 2.090 sn (CPU) | 404 sn (T4 GPU) |

BiLSTM'de attention: her zaman adımının gizli durumu `h_t` için `skor_t = v·tanh(W·h_t)`, dolgu (padding)
konumları maskelenir, softmax ile ağırlıklar bulunur, bağlam vektörü `Σ a_t·h_t` sınıflandırıcıya girer
(`src/bilstm.py`).

### 4.3 Eğitim ve Model Seçimi

Tüm modellerde seçim ölçütü **doğrulama (val) macro-F1**: sınıflar dengesiz olduğu için her sınıfa eşit
ağırlık veren ölçüt seçildi. Test seti yalnızca son değerlendirme notebook'unda (`05_evaluation`) açıldı.

- **TF-IDF + LR:** C ∈ {0,25 … 8} tarandı; en iyi C = 2 (val macro-F1 0,548).
- **BiLSTM:** hidden × dropout ızgarası: 128×0,3 → **0,510** (17. epoch); 128×0,5 → 0,495;
  256×0,3 → 0,503; 256×0,5 → 0,491. Seçilen: hidden 128, dropout 0,3.
- **BERT:** epoch geçmişi (train loss / val loss / val macro-F1): 1 → 1,368 / 1,120 / 0,514;
  2 → 1,018 / 1,140 / 0,526; **3 → 0,820 / 1,201 / 0,543**; 4 → 0,670 / 1,268 / 0,537. Val loss 1. epoch'tan
  sonra artıyor (aşırı öğrenme başlıyor), en iyi epoch 3 seçildi.

Her iki modelde de val loss erken yükselmeye başlıyor (BiLSTM'de 3. epoch'tan, BERT'te 1. epoch'tan sonra), ama
val macro-F1 bir süre daha artıyor. Model, yanlış tahminlerinde giderek daha emin hale geliyor (loss artıyor), doğru
tahmin sayısı ise yine artıyor. Bu yüzden seçim loss'a göre değil, macro-F1'e göre yapıldı.

![BiLSTM + Attention eğitim eğrileri](reports/figures/bilstm_curves.png)

![BERT eğitim eğrileri](reports/figures/bert_curves.png)

## 5. Sonuçlar

### 5.1 Test seti

| Model | Accuracy | Macro-F1 | Weighted-F1 | Val macro-F1 |
|---|---|---|---|---|
| TF-IDF + LR | 0,530 | 0,539 | 0,519 | 0,548 |
| BiLSTM + Attention | 0,491 | 0,490 | 0,484 | 0,510 |
| BERT | 0,533 | **0,540** | 0,508 | 0,543 |

Val'den teste düşüş küçük (0,003 ile 0,019 arası) ve sıralama aynı: model seçimi val setine aşırı uymamış.

### 5.2 Sınıf bazlı test F1

| Sınıf | TF-IDF + LR | BiLSTM | BERT |
|---|---|---|---|
| Manufacturing Process | 0,404 | 0,402 | 0,294 |
| Design | 0,522 | 0,475 | 0,542 |
| Supplier/Material | 0,404 | 0,384 | 0,414 |
| Packaging/Storage | 0,569 | 0,454 | 0,577 |
| Software | 0,767 | 0,733 | 0,815 |
| Labeling | 0,568 | 0,494 | 0,599 |

### 5.3 Farklar anlamlı mı?

Eşleştirilmiş bootstrap (1.000 tekrar), test macro-F1 farkı:

| Karşılaştırma | Fark | %95 güven aralığı | Sonuç |
|---|---|---|---|
| BERT − TF-IDF | +0,001 | [−0,017, +0,019] | Anlamlı değil |
| BERT − BiLSTM | +0,050 | [+0,029, +0,073] | Anlamlı |
| TF-IDF − BiLSTM | +0,049 | [+0,028, +0,070] | Anlamlı |

BERT ve TF-IDF istatistiksel olarak eşit; ikisi de BiLSTM'den anlamlı biçimde iyi.

![Test seti karışıklık matrisleri (satır normalize)](reports/figures/test_cm_all.png)

## 6. Hata Analizi: Skorlar Neden 0,54 Civarında?

Macro-F1 0,54 ilk bakışta düşük görünüyor. Analiz, sınırın modelden değil veriden geldiğini gösteriyor.

1. **Şans düzeyi yaklaşık 0,17.** 6 sınıfta 0,54 bunun üç katından fazla.
2. **Üç farklı mimari aynı bantta.** Kelime sayan TF-IDF ile 110 milyon parametreli BERT istatistiksel
   olarak eşit. Darboğaz model olsaydı BERT açık farkla öne geçerdi.
3. **Metin belirtiyi anlatıyor, kök nedeni anlatmıyor.** "Cihaz çatlıyor" cümlesinde çatlağın tasarımdan
   mı, malzemeden mi, süreçten mi geldiği yazmıyor. En çok karışan çiftler (gerçek → tahmin):

   | Model | 1. | 2. | 3. |
   |---|---|---|---|
   | TF-IDF | Supplier → Manufacturing 0,24 | Supplier → Design 0,22 | Manufacturing → Design 0,20 |
   | BERT | Supplier → Design 0,30 | Manufacturing → Supplier 0,27 | Manufacturing → Design 0,24 |

   Hataların çoğu Manufacturing / Supplier-Material / Design üçgeninde.
4. **Anahtar kelime bağımlılığı.** Test metinleri, sınıf adının metinde geçip geçmediğine göre ayrıldı:

   | Grup | Test payı | TF-IDF | BiLSTM | BERT |
   |---|---|---|---|---|
   | Kendi sınıfının kelimesi geçiyor | %19 | 0,863 | 0,781 | 0,850 |
   | Yalnız başka sınıfın kelimesi geçiyor | %14 | 0,280 | 0,265 | 0,297 |
   | Sınıf kelimesi yok | %66 | 0,488 | 0,455 | 0,491 |

   Sınıf adı geçince modeller çok başarılı, başka sınıfın adı geçince çoğunlukla yanılıyor (ör. "label"
   kelimesi geçen ama kök nedeni üretim olan kayıt). Kelime olmayan çoğunlukta doğruluk 0,49: modeller
   anahtar kelime dışında da öğreniyor, ama skorun bir kısmı bu kelimelerden geliyor.
5. **Etiketler gürültülü.** Kök neden firmanın kendi beyanı. Veriden çıkarılan 8.915 "Other" kaydını
   modeller ağırlıkla üçgendeki sınıflara atıyor (BERT: Design %27, Supplier %25, Manufacturing %15). Bu
   kayıtların önemli bir kısmı muhtemelen gerçek bir nedene sahip ama firma "Other" seçmiş.
6. **Değerlendirme bilerek zor.** Tekilleştirme ve olay bazlı bölme yapılmasaydı aynı metinler hem eğitimde
   hem testte olurdu ve skor yükselirdi; ama bu, modelin yeni bir vakadaki başarısını ölçmezdi.
7. **BiLSTM neden geride?** 11 bin örnekle sıfırdan öğrenilen embedding, büyük derlemde ön eğitilmiş BERT
   temsiline ve sınıf adı içeren n-gram'ları doğrudan yakalayan TF-IDF'e yetişemiyor. En büyük fark
   Packaging/Storage (−0,12) ve Labeling (−0,07) sınıflarında.

### 6.1 Pratik çözüm: güven eşiği

Model emin olmadığında karar vermemeli. Val setinde, kabul edilen tahminlerde doğruluğu en az 0,70 yapan
en küçük eşik (τ) seçildi:

| Model | τ | Test kapsama | Kabul edilenlerde test doğruluğu |
|---|---|---|---|
| TF-IDF + LR | 0,60 | %28,0 | 0,690 |
| BiLSTM | hedefe hiçbir eşikte ulaşmadı | | |
| BERT | 0,79 | %37,3 | 0,681 |

BERT aynı doğruluk hedefinde daha fazla vakaya karar verebiliyor; demoda BERT ve τ = 0,79 kullanılır.
Eşiğin altındaki tahminler "Belirsiz, insan incelemesi önerilir" olarak gösterilir.

![Kapsama ve doğruluk ilişkisi (val); kesikli çizgi 0,70 hedefi](reports/figures/coverage_accuracy_val.png)

## 7. Demo

Colab'da çalışan Gradio arayüzü (`notebooks/06_demo.ipynb`):

1. Kullanıcı bir problem metni girer (≈ D2).
2. BERT en olası 3 kök neden kategorisini olasılıklarıyla gösterir (≈ D4). En yüksek olasılık 0,79'un
   altındaysa sonuç "Belirsiz".
3. Eğitim setinde TF-IDF kosinüs benzerliğiyle en benzer 5 geçmiş vaka listelenir: metin, kök neden
   kategorisi ve firmanın yaptığı geri çağırma eylemi (≈ D5/D7).

Sunumda gösterilen üç örnek (val setinden seçildi):

| Örnek | Metin (özet) | Tahmin | Yorum |
|---|---|---|---|
| a. Emin ve doğru | MultiQuant MD yazılımı, belirli koşullarda yanlış nicel sonuç gösteriyor | Software, %97 | Sınıf metinde net |
| b. Belirsiz | Kateter ile kılavuz kılıf arasında olası etkileşim, kateter kendiliğinden ilerliyor | Design, %72 | 0,79 altında: insan incelemesi önerilir |
| c. Anahtar kelime tuzağı | AED kapasitörü yavaş şarj oluyor, yazılım bunu arıza olarak yorumluyor | Software, %90 | Gerçek etiket Software değil: "software" kelimesi modeli yanıltıyor |

Üçüncü örnek, §6'daki anahtar kelime bağımlılığının canlı bir örneği: model eşiğin üstünde güvenle yanılabiliyor.

![Demo: emin ve doğru tahmin](reports/figures/demo_a_confident.png)

![Demo: Belirsiz sonuç](reports/figures/demo_b_uncertain.png)

![Demo: anahtar kelime tuzağı](reports/figures/demo_c_keyword_trap.png)

## 8. Sınırlar ve Gelecek Çalışma

- **Etiket gürültüsü:** firma beyanına dayanan etiketler modelin tavanını sınırlıyor. Uzman tarafından
  yeniden etiketlenmiş küçük bir test alt kümesi gerçek başarımı daha iyi ölçerdi.
- **Ön eğitimli embedding:** BiLSTM'e GloVe gibi hazır kelime vektörleri eklemek ana modelin farkını
  kapatabilir (denenmedi).
- **Ek alanlar:** ürün kodu, cihaz sınıfı gibi yapılandırılmış alanlar [1]'deki gibi başarımı artırabilir;
  bu projede bilinçli olarak yalnız metin kullanıldı.
- **Zaman kayması:** veri 2003-2026 arasını kapsıyor; zamana göre bölme ile değerlendirme yapılmadı.
- **8D eşlemesi yaklaşık:** `action` alanı kalıcı düzeltici faaliyet değil, saha eylemi.

## 9. Tekrar Üretme

1. README'deki Colab linklerinden notebook'ları sırayla çalıştır (`01_data` → `05_evaluation`).
2. Veri ve modeller `MyDrive/recall-root-cause-8d/` altına yazılır. Seed 42, paket sürümleri
   `requirements.txt`.
3. Etiket eşlemesi testi: `python3 tests/test_labels.py`

## Kaynaklar

[1] A. S. Atalay and S. Yigit-Sert, "RecallRisk-BERT: Joint prediction of severity and reported root cause
in FDA medical device recall records," arXiv:2606.27174, 2026 (ön baskı).

[2] Y. Hu, "In-depth analysis of recall initiators of medical devices with a machine learning-natural
language processing workflow," arXiv:2406.10312, 2024.

[3] W.-P. Chen et al., "Regulatory insights from 27 years of AI/ML-enabled medical device recalls in the
United States," *JMIR Med. Inform.*, vol. 13, e67552, 2025, doi: 10.2196/67552.

[4] H. Ihshaish, P. Mayhew, T. M. A. Zayet, and A. Del Amo, "The record is part of the task: Matched-record
evaluation of text classifiers across maintenance, safety and recall reporting," arXiv:2609.16267, 2026
(ön baskı).

[5] M. P. Brundage, T. Sexton, M. Hodkiewicz, A. Dima, and S. Lukens, "Technical language processing:
Unlocking maintenance knowledge," *Manuf. Lett.*, vol. 27, pp. 42-46, 2021, doi: 10.1016/j.mfglet.2020.11.001.

[6] S. Sundaram and A. Zeid, "Technical language processing for prognostics and health management: Applying
text similarity and topic modeling to maintenance work orders," *J. Intell. Manuf.*, vol. 36, no. 3, 2024,
doi: 10.1007/s10845-024-02323-4.

[7] P. Zhou et al., "Attention-based bidirectional long short-term memory networks for relation
classification," in *Proc. ACL (Short Papers)*, 2016, pp. 207-212, doi: 10.18653/v1/P16-2034.

[8] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of deep bidirectional transformers
for language understanding," in *Proc. NAACL-HLT*, 2019, doi: 10.18653/v1/N19-1423.
