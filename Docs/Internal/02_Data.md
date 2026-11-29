# 02_Data: Veri Kaynakları

Doğrulama: 2026-11-29 (canlı API sorguları ve resmi dosyalar; alt agent raporları ana agent tarafından
örneklemeyle tekrar kontrol edildi). Veri bu bilgisayara indirilmedi; tam indirme Colab'da yapılır.

## 1. Kaynak Karşılaştırması

| Özellik | openFDA Device Recall | NHTSA Recalls |
|---------|----------------------|---------------|
| Kayıt | 59.705 (kayıt = ürün; aynı olay birden çok kayıt) | ~330 bin satır, ~30,5 bin kampanya (2010 sonrası 15.435) |
| Girdi metni (≈ D2) | `reason_for_recall` | `DESC_DEFECT` (+ `CONEQUENCE_DEFECT`) |
| Kök neden etiketi (≈ D4) | **Var:** `root_cause_description`, 43 FDA kategorisi | **Yok** (`COMPNAME` parça/sistem adı, neden değil) |
| Düzeltici faaliyet (≈ D5/D7) | `action` (saha eylemi: bildirim, iade; kalıcı düzeltme değil) | `CORRECTIVE_ACTION` (remedy: parça değişimi, yazılım güncelleme) |
| Metin uzunluğu (kelime) | Medyan 28, ort. 32, max 110 (210 kayıtlık örneklem) | Medyan 61, max 315 (2010 sonrası tam veri) |
| Dengesizlik | Güçlü; uzun kuyruk, %28 belirsiz etiket | Parça sınıfları dengesiz (ELECTRICAL 44 bin satır) |
| Lisans | CC0 1.0 / public domain | ABD kamu verisi (data.gov); nhtsa.gov şartları okunamadı (403) |
| İndirme | Tek zip, 276 MB (`download.json`) | `FLAT_RCL_POST_2010.zip`, TAB ayraçlı, 29 sütun |

## 2. openFDA Detayı

- API: `https://api.fda.gov/device/recall.json`, bulk: `https://download.open.fda.gov/device/recall/device-recall-0001-of-0001.json.zip`
- API ile tam çekim yapılamaz (`skip` ≤ 25.000), bulk zip gerekir. Son güncelleme 2026-11-26.
- Eksik alan: `reason_for_recall` 47, `root_cause_description` 13, `action` 326 kayıt (ihmal edilebilir).
- Kök neden dağılımı (ilk 10): Other 8928, Device Design 7678, Under Investigation by firm 7031,
  Process control 6626, Nonconforming Material/Component 5990, Software design 3532, Packaging 1667,
  Component design/selection 1611, Packaging process control 1462, Process design 1208.
- Belirsiz sınıflar: Other, Under Investigation by firm, Unknown/Undetermined by firm, Pending
  (toplam 16.958, ~%28). Çıkarılırsa ~42.700 kayıt kalır.
- Kök neden olmayan idari sınıflar: No Marketing Application, PMA, Radiation Control for Health and Safety Act.
- Tedarikçi/malzeme ile ilgili sınıflar: Nonconforming Material/Component, Component design/selection,
  Component change control, Vendor change control, Material/Component Contamination, Counterfeit.
- Benzer sınıf aileleri (birleştirme adayı): yazılım (4 sınıf), ambalaj (4), etiketleme (5), değişiklik kontrolü.
- Örneklemde metinlerin ~%16'sı tekrar (aynı olay, farklı ürün).

## 3. NHTSA Detayı

- Kaynak: `https://static.nhtsa.gov/odi/ffdd/rcl/`, sözlük `RCL.txt` (29 alan). Dosyalar günlük yenileniyor.
- Ayrı kök neden alanı yok; `COMPNAME` hiyerarşik parça adı (ilk seviyede 41 sınıf). Etiket olarak
  kullanılırsa görev "kök neden" değil "konu/sistem" sınıflandırması olur.
- 2010 öncesi metinler kısa, büyük harfli ve %10-21 boş; dışarıda bırakılması önerilir.
- Satırlar marka-model-yıl bazında çoğaltılmış; `CAMPNO` (+ `COMPNAME`) ile tekilleştirme şart.

## 4. Öneri ve Gerekçe

1. **Sınıflandırma (D2 → D4): yalnızca openFDA.** Hazır kök neden etiketi olan tek kaynak, açık lisanslı,
   Colab için uygun boyutta, kısa metinli (BiLSTM+Attention için uygun).
2. **Etiket hazırlığı (onaylandı 2026-11-29, kod: `src/labels.py`):** 43 sınıf 6 üst kategoriye
   birleştirilir, belirsiz/idari sınıflar çıkarılır. Literatürde RecallRisk-BERT 9 kategori kullanmış
   (bkz. 03_Literature.md). Sayılar kayıt bazlı, tekilleştirme öncesi:

   | Üst kategori | Birleşen FDA sınıfları | Kayıt |
   |--------------|------------------------|-------|
   | Manufacturing Process | Process control, Process design, Process change control, Employee error, Equipment maintenance, Environmental control, Manufacturing material removal, Reprocessing Controls, Finished device change control | 11.141 |
   | Design | Device Design, Component design/selection | 9.289 |
   | Supplier/Material | Nonconforming Material/Component, Material/Component Contamination, Component change control, Mixed-up of materials/components, Vendor change control, Release of Material/Component prior to receiving test results, Counterfeit | 8.045 |
   | Packaging/Storage | Packaging, Packaging process control, Package design/selection, Packaging change control, Storage | 4.587 |
   | Software | 6 yazılım sınıfı | 4.329 |
   | Labeling | Error in labeling, Labeling design, Labeling Change Control, Labeling mix-ups, Labeling False and Misleading, Incorrect or no expiration date | 3.526 |
   | *(çıkarılır)* | Other, Under Investigation by firm, Unknown/Undetermined by firm, Pending, No Marketing Application, PMA, Radiation Control for Health and Safety Act, Use error | 18.775 |

   Kalan: 40.917 kayıt; en büyük / en küçük sınıf oranı ~3,2.
3. **Belirsizlik:** Model "Other" görmediği için her metne 6 sınıftan birini atar. Demoda en yüksek
   olasılık τ eşiğinin altındaysa "Belirsiz, insan incelemesi" gösterilir; τ doğrulama setinde seçilir.
   Ek analiz: çıkarılan "Other" kayıtlarının modelce hangi sınıflara dağıtıldığı (hata analizi).
4. **Benzerlik araması (D5/D7):** openFDA içinde benzer vakalar ve kök nedenleri gösterilir. NHTSA,
   gerçek düzeltici faaliyet (remedy) içerdiği için isteğe bağlı ikinci arama havuzu; alan farkı
   (otomotiv vs. tıbbi cihaz) nedeniyle ayrı kaynak olarak işaretlenir. Karar: veri aşamasında.

## 4.1 Gerçek Sayılar (01_data.ipynb, Colab, 2026-11-29)

| Adım | Kayıt |
|------|-------|
| Ham | 59.705 |
| Boş metin atıldı | 49 |
| Eşlenmeyen / belirsiz etiket (excluded.csv) | 18.772 |
| Tekilleştirme öncesi | 40.884 |
| **Tekilleştirme sonrası (metin + etiket)** | **15.941** |

- Tekilleştirme kayıtların %61'ini sildi: openFDA'da aynı olay / aynı metin çok sayıda ürün için tekrar
  ediyor. Gerçek bağımsız örnek sayısı ~16 bin; sunumda veri temizliği bulgusu olarak anlatılır.
- Sınıf dağılımı tekilleştirmeyle değişti: Packaging/Storage 4.587 → 956 (çok ürünlü geri çağırmalar),
  Software oransal olarak büyüdü. En büyük / en küçük oran ~4,4.
- Aynı metnin farklı etiketle geçtiği 21 durum var; bunlardan 9 metin splitler arasında kalıyor (ihmal edilebilir).
- Metin uzunluğu (kelime): min 1, medyan 27, ort. 32,3, p95 67, max 330 → BiLSTM için max_len ~128 token yeterli.
- Tüm split kontrolleri geçti (olay sızıntısı yok, 6 sınıf her splitte, oran sapması ≤ 3 puan).

| Split | Manufacturing | Design | Supplier/Material | Packaging/Storage | Software | Labeling | Toplam |
|-------|---------------|--------|-------------------|-------------------|----------|----------|--------|
| train | 2.916 | 2.418 | 2.027 | 657 | 1.985 | 1.157 | 11.160 |
| val | 641 | 496 | 422 | 160 | 398 | 281 | 2.398 |
| test | 642 | 547 | 407 | 139 | 403 | 245 | 2.383 |

Grafikler Drive'da: `MyDrive/recall-root-cause-8d/figures/` (raw_class_dist, class_dist, text_length, year_dist).

## 5. Riskler

| Risk | Önlem |
|------|-------|
| Aynı olayın kayıtları veya aynı metin train ve test'e dağılır (sızıntı) | Metin+etiketle tekilleştirme, `res_event_number` ile gruplu bölme (`01_data.ipynb`) |
| Belirsiz etiketler (%28) ve etiket gürültüsü (firma beyanı) | Çıkarma; hata analizinde ayrıca inceleme |
| Güçlü dengesizlik, 4 kayıtlı sınıflar | Sınıf birleştirme, sınıf ağırlığı, macro-F1 |
| Metinde etiket kelimesi geçmesi ("due to a software bug") | Hata analizinde anahtar kelime etkisini ölçme; attention görselleştirmesi |
| Zaman kayması (2003-2026) | Ek deney olarak zamana göre bölme |
| openFDA `action` kalıcı düzeltme değil, saha eylemi | Demoda "geri çağırma eylemi" olarak adlandırma; 8D eşlemesinin yaklaşık olduğunu belirtme |
