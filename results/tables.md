
### Variant: loss=weighted_ce,pool=sagpool,head=1

| Fold | Agg. | TP | FN | FP | TN | Precision | Recall | F1 | TNR |
|---|---|---|---|---|---|---|---|---|---|
| PIC16F84 | pooled (20 runs) | 16 | 64 | 4 | 16 | 80.0% | 20.0% | 32.0% | 80.0% |
| PIC16F84 | mean ± std | 0.80 | 3.20 | 0.20 | 0.80 | 16.0 ± 32.8% | 20.0 ± 41.0% | 17.8 ± 36.5% | 80.0 ± 41.0% |
| RS232 | pooled (20 runs) | 30 | 170 | 0 | 20 | 100.0% | 15.0% | 26.1% | 100.0% |
| RS232 | mean ± std | 1.50 | 8.50 | 0.00 | 1.00 | 30.0 ± 47.0% | 15.0 ± 23.5% | 20.0 ± 31.3% | 100.0 ± 0.0% |
| **Macro** | pooled | 46* | 234* | 4* | 36* | 90.0% | 17.5% | 29.0% | 90.0% |
| **Macro** | mean ± std | | | | | 23.0 ± 27.9% | 17.5 ± 23.1% | 18.9 ± 23.4% | 90.0 ± 20.5% |

### Variant: loss=ce,pool=sagpool,head=1

| Fold | Agg. | TP | FN | FP | TN | Precision | Recall | F1 | TNR |
|---|---|---|---|---|---|---|---|---|---|
| PIC16F84 | pooled (20 runs) | 32 | 48 | 8 | 12 | 80.0% | 40.0% | 53.3% | 60.0% |
| PIC16F84 | mean ± std | 1.60 | 2.40 | 0.40 | 0.60 | 32.0 ± 40.2% | 40.0 ± 50.3% | 35.6 ± 44.7% | 60.0 ± 50.3% |
| RS232 | pooled (20 runs) | 25 | 175 | 0 | 20 | 100.0% | 12.5% | 22.2% | 100.0% |
| RS232 | mean ± std | 1.25 | 8.75 | 0.00 | 1.00 | 25.0 ± 44.4% | 12.5 ± 22.2% | 16.7 ± 29.6% | 100.0 ± 0.0% |
| **Macro** | pooled | 57* | 223* | 8* | 32* | 90.0% | 26.2% | 37.8% | 80.0% |
| **Macro** | mean ± std | | | | | 28.5 ± 26.2% | 26.2 ± 25.0% | 26.1 ± 23.7% | 80.0 ± 25.1% |

### Reference (no model): always predict HT-infected

| Fold | TP | FN | FP | TN | Precision | Recall | F1 | TNR |
|---|---|---|---|---|---|---|---|---|
| PIC16F84 | 4 | 0 | 1 | 0 | 80.0% | 100.0% | 88.9% | 0.0% |
| RS232 | 10 | 0 | 1 | 0 | 90.9% | 100.0% | 95.2% | 0.0% |
| **Macro** | | | | | 85.5% | 100.0% | 92.1% | 0.0% |

### Per-design: fraction of the 20 runs that flagged the design as HT-infected

| Design | Label | loss=weighted_ce,pool=sagpool,head=1 | loss=ce,pool=sagpool,head=1 |
|---|---|---|---|
| PIC16F84 | HT-free | 4/20 | 8/20 |
| PIC16F84-T100 | HT-infected | 4/20 | 8/20 |
| PIC16F84-T200 | HT-infected | 4/20 | 8/20 |
| PIC16F84-T300 | HT-infected | 4/20 | 8/20 |
| PIC16F84-T400 | HT-infected | 4/20 | 8/20 |
| RS232 | HT-free | 0/20 | 0/20 |
| RS232-T100 | HT-infected | 0/20 | 0/20 |
| RS232-T200 | HT-infected | 0/20 | 0/20 |
| RS232-T300 | HT-infected | 0/20 | 0/20 |
| RS232-T400 | HT-infected | 0/20 | 0/20 |
| RS232-T500 | HT-infected | 0/20 | 0/20 |
| RS232-T600 | HT-infected | 6/20 | 5/20 |
| RS232-T700 | HT-infected | 6/20 | 5/20 |
| RS232-T800 | HT-infected | 6/20 | 5/20 |
| RS232-T900 | HT-infected | 6/20 | 5/20 |
| RS232-T901 | HT-infected | 6/20 | 5/20 |
