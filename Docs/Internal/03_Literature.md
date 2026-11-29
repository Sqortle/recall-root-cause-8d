# 03_Literature: Literatür

Erişim tarihi: 2026-11-29. Yalnızca özetler okundu, tam metinler okunmadı. [1], [2], [4], [7], [8]
ana agent tarafından arXiv / ACL Anthology'de ayrıca doğrulandı; [3], [5], [6] alt agent tarafından
PMC / Crossref üzerinden doğrulandı. **Ön baskı** olanlar hakem değerlendirmesinden geçmemiştir;
atıf öncesi sürüm numarası sabitlenir.

## 1. Çalışma Listesi (IEEE)

[1] A. S. Atalay and S. Yigit-Sert, "RecallRisk-BERT: Joint prediction of severity and reported root cause
in FDA medical device recall records," arXiv:2606.27174, 2026. [Online]. Available:
https://arxiv.org/abs/2606.27174 (ön baskı)

[2] Y. Hu, "In-depth analysis of recall initiators of medical devices with a machine learning-natural
language processing workflow," arXiv:2406.10312, 2024. [Online]. Available: https://arxiv.org/abs/2406.10312

[3] W.-P. Chen et al., "Regulatory insights from 27 years of AI/ML-enabled medical device recalls in the
United States," *JMIR Med. Inform.*, vol. 13, e67552, 2025, doi: 10.2196/67552.

[4] H. Ihshaish, P. Mayhew, T. M. A. Zayet, and A. Del Amo, "The record is part of the task: Matched-record
evaluation of text classifiers across maintenance, safety and recall reporting," arXiv:2609.16267, 2026.
[Online]. Available: https://arxiv.org/abs/2609.16267 (ön baskı)

[5] M. P. Brundage, T. Sexton, M. Hodkiewicz, A. Dima, and S. Lukens, "Technical language processing:
Unlocking maintenance knowledge," *Manuf. Lett.*, vol. 27, pp. 42-46, 2021, doi: 10.1016/j.mfglet.2020.11.001.

[6] S. Sundaram and A. Zeid, "Technical language processing for prognostics and health management: Applying
text similarity and topic modeling to maintenance work orders," *J. Intell. Manuf.*, vol. 36, no. 3, 2024,
doi: 10.1007/s10845-024-02323-4.

[7] P. Zhou et al., "Attention-based bidirectional long short-term memory networks for relation
classification," in *Proc. ACL (Short Papers)*, 2016, pp. 207-212, doi: 10.18653/v1/P16-2034.

[8] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of deep bidirectional transformers
for language understanding," in *Proc. NAACL-HLT*, 2019, doi: 10.18653/v1/N19-1423.

## 2. Yöntem Karşılaştırması

| # | Veri | Yöntem | Sonuç / katkı | Güçlü | Zayıf |
|---|------|--------|---------------|-------|-------|
| [1] | openFDA, 54.165 kayıt | PubMedBERT + yapılandırılmış alanlar, şiddet + kök neden (9 kategori) | Kök neden macro-F1: LightGBM 0,798, RecallRisk-BERT 0,710 (rastgele bölme); zamana göre bölmede düşüş | Görevimize en yakın; zamansal bölme | Ön baskı; yalnız metin değil; BiLSTM yok |
| [2] | FDA geri çağırma 2018-2024 | DBSCAN kümeleme + metin benzerliği | Geri çağırma nedenlerinin gruplanması | Neden metnini işliyor | Denetimsiz, etiketli değerlendirme yok |
| [3] | openFDA 510(k), 43.100 kayıt | Betimsel istatistik, anahtar kelime | AI/ML cihaz geri çağırmalarının %42'si yazılım tasarımı | `root_cause_description` yapısını anlatıyor | Model yok; belirsiz kategorilere dikkat çekiyor |
| [4] | GE bakım, NASA ASRS, NHTSA | Sıralı modeller vs. sözcük tabanlı baseline | Hangi metnin kullanıldığı mimariden daha etkili | D2'den tahmin sorusuna doğrudan ilgili | Ön baskı; model detayı özetten belli değil |
| [5] | Bakım iş emirleri | Kavramsal çerçeve (TLP) | Teknik metinde hazır NLP yetersizliği | Alan gerekçesi | Deneysel değil |
| [6] | Uçak bakım iş emirleri | Kosinüs benzerliği + LDA | Benzer geçmiş vakadan düzeltici faaliyet önerisi | Benzer vaka aramamızın emsali | Derin model yok |
| [7] | SemEval-2010 Task 8 | BiLSTM + Attention | Elle özellik olmadan güçlü sınıflandırma | Ana mimarimizin standart atfı | İlişki sınıflandırması, belge değil |
| [8] | Genel derlem | Transformer ön eğitim + fine-tune | Birçok NLP görevinde SOTA (2019) | Karşılaştırma modelinin temeli | Genel alan; teknik metne uyarlama gerekebilir |

## 3. Projemizin Farkı

- [1] dışındaki FDA çalışmaları betimsel ([3]) veya denetimsiz ([2]). [1] aynı görevi yapıyor; fark:
  **yalnızca metin girdisi**, **BiLSTM+Attention** ana model ve TF-IDF / BERT ile aynı bölmede karşılaştırma,
  attention ile **açıklanabilirlik**.
- Sınıflandırma ile **benzer vaka aramasının (D5/D7)** tek demoda birleşmesi; emsali yalnızca bakım
  alanında ve derin modelsiz [6].
- 8D çerçevesine eşleme (D2 → D4) literatürde bulunmadı.
- Sonuçlar [1] ile ilişkilendirilebilir, ancak etiket birleştirmesi ve veri sürümü farklı olduğundan
  doğrudan kıyas yapılamaz; sunumda bu açıkça belirtilir.
- Boşluk: NHTSA metinleri için hakemli sınıflandırma makalesi bulunamadı.
