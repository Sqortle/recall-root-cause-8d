# recall-root-cause-8d

Derin Öğrenme dersi dönem projesi: bir kalite sorununun metninden (≈ 8D D2) kök neden kategorisini (≈ D4) tahmin
etmek ve benzer geçmiş vakaları, firmanın yaptığı eylemle birlikte göstermek (≈ D5/D7). Veri: FDA tıbbi cihaz
geri çağırma kayıtları.

- **Ekip:** İsa Mirza Sincap (modeller, değerlendirme, sunum) · Hamza Memiş (veri hazırlama, demo, teknik rapor)
- **Veri:** [openFDA Device Recall](https://open.fda.gov/apis/device/recall/) (CC0)
- **Etiketler:** 43 FDA kök neden sınıfı 6 kategoriye birleştirildi (`src/labels.py`)
- **Modeller:** TF-IDF + Logistic Regression (baseline), BiLSTM + Attention (ana model), BERT fine-tune (karşılaştırma)

## Sonuçlar (test seti)

| Model | Macro-F1 |
|---|---|
| BERT | 0,540 |
| TF-IDF + LR | 0,539 |
| BiLSTM + Attention | 0,490 |

BERT ile TF-IDF arasındaki fark istatistiksel olarak anlamlı değil; ikisi de BiLSTM'den anlamlı biçimde iyi.
Ayrıntılar ve hata analizi: [`REPORT.md`](REPORT.md).

## Tekrar üretme (Google Colab)

Tüm eğitimler Colab'da yapıldı. Veri, bölmeler ve model ağırlıkları bu repoda değil, Google Drive'da
(`MyDrive/recall-root-cause-8d/`) tutulur. Notebook'ları sırayla çalıştırın.

| Adım | Notebook |
|------|----------|
| 1. Veri indirme, temizleme, olay bazlı gruplu bölme | [`notebooks/01_data.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/01_data.ipynb) |
| 2. TF-IDF + Logistic Regression baseline | [`notebooks/02_baseline.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/02_baseline.ipynb) |
| 3. BiLSTM + Attention | [`notebooks/03_bilstm_attention.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/03_bilstm_attention.ipynb) |
| 4. BERT fine-tune (bert-base-uncased) | [`notebooks/04_bert.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/04_bert.ipynb) |
| 5. Test değerlendirmesi, hata analizi, güven eşiği | [`notebooks/05_evaluation.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/05_evaluation.ipynb) |
| 6. Demo: kök neden tahmini + benzer vakalar (Gradio) | [`notebooks/06_demo.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/06_demo.ipynb) |

Seed: 42. Paket sürümleri: `requirements.txt`.

## Test

```bash
python3 tests/test_labels.py
```

## Dokümanlar

- Teknik rapor: [`REPORT.md`](REPORT.md)
- Sunum (10 slayt): [`Sunum.pdf`](Docs/Presentation/Sunum.pdf), [`Sunum.pptx`](Docs/Presentation/Sunum.pptx)
