# recall-root-cause-8d

Deep Learning term project: predicting the root-cause category (8D step D4) of a quality problem from its
description text (≈ D2), using FDA medical device recall records, plus a similar-case search that shows past
cases and their actions (≈ D5/D7).

- Data: [openFDA Device Recall](https://open.fda.gov/apis/device/recall/) (CC0)
- Labels: 43 FDA root-cause classes merged into 6 categories (`src/labels.py`)
- Models: TF-IDF + Logistic Regression (baseline), BiLSTM + Attention (main), BERT fine-tune (comparison)

## Reproduce (Google Colab)

All training runs on Colab. Data, splits and model weights are stored in Google Drive
(`MyDrive/recall-root-cause-8d/`), not in this repo.

| Step | Notebook |
|------|----------|
| 1. Data download, cleaning, grouped split | [`notebooks/01_data.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/01_data.ipynb) |
| 2. TF-IDF + logistic regression baseline | [`notebooks/02_baseline.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/02_baseline.ipynb) |
| 3. BiLSTM + attention | [`notebooks/03_bilstm_attention.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/03_bilstm_attention.ipynb) |
| 4. BERT fine-tune (bert-base-uncased) | [`notebooks/04_bert.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/04_bert.ipynb) |
| 5. Test evaluation, error analysis, confidence threshold | [`notebooks/05_evaluation.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/05_evaluation.ipynb) |
| 6. Demo: root-cause prediction + similar past cases (Gradio) | [`notebooks/06_demo.ipynb`](https://colab.research.google.com/github/Sqortle/recall-root-cause-8d/blob/main/notebooks/06_demo.ipynb) |

Random seed: 42.

## Tests

```bash
python3 tests/test_labels.py
```

## Documentation

Technical report (Turkish): [`REPORT.md`](REPORT.md) · Project notes (Turkish): `Docs/Internal/00_Master.md`
