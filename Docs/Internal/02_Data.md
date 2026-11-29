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
2. **Etiket hazırlığı:** belirsiz ve idari sınıflar çıkarılır; benzer aileler ~8-10 üst kategoriye
   birleştirilir (eşleme tablosu veri aşamasında onaylanacak). Literatürde RecallRisk-BERT 9 kategoriye
   birleştirmiş (bkz. 03_Literature.md).
3. **Benzerlik araması (D5/D7):** openFDA içinde benzer vakalar ve kök nedenleri gösterilir. NHTSA,
   gerçek düzeltici faaliyet (remedy) içerdiği için isteğe bağlı ikinci arama havuzu; alan farkı
   (otomotiv vs. tıbbi cihaz) nedeniyle ayrı kaynak olarak işaretlenir. Karar: veri aşamasında.

## 5. Riskler

| Risk | Önlem |
|------|-------|
| Aynı olayın kayıtları train ve test'e dağılır (sızıntı) | `res_event_number` ile gruplu bölme |
| Belirsiz etiketler (%28) ve etiket gürültüsü (firma beyanı) | Çıkarma; hata analizinde ayrıca inceleme |
| Güçlü dengesizlik, 4 kayıtlı sınıflar | Sınıf birleştirme, sınıf ağırlığı, macro-F1 |
| Metinde etiket kelimesi geçmesi ("due to a software bug") | Hata analizinde anahtar kelime etkisini ölçme; attention görselleştirmesi |
| Zaman kayması (2003-2026) | Ek deney olarak zamana göre bölme |
| openFDA `action` kalıcı düzeltme değil, saha eylemi | Demoda "geri çağırma eylemi" olarak adlandırma; 8D eşlemesinin yaklaşık olduğunu belirtme |
