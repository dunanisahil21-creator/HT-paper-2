# RTL trojan-detection GNN: leave-one-circuit-out results on the toy set

Generated 2026-12-11 from `results/runs_weighted_ce.csv` and `results/runs_ce.csv` by `eval/summarize.py`. Every number here was computed in this run. The code is `model/gnn.py` and `eval/loco.py`, with config `configs/rtl_hw2vec.yaml`.

## Read this first

- **Data: the 23-design hw2vec toy set (9 HT-free, 14 HT-infected), RTL only.** The paper used 132 RTL designs over 5 test circuits. These results are not a reproduction of the paper's numbers.
- **Only two families are testable** (they have both HT-free and HT-infected designs): RS232 and PIC16F84. AES is absent. The DES and RC5 folds are dropped because no public infected versions exist and no trojans were inserted (substitution S2). Every macro average here is over **2 folds**, not 5.
- **Training-set size per fold:**

| Held-out fold | Train graphs | Train HT-infected | Train HT-free | Test graphs (infected / free) |
|---|---|---|---|---|
| PIC16F84 | 18 | 10 | 8 | 5 (4 / 1) |
| RS232 | 12 | 4 | 8 | 11 (10 / 1) |

- Each test fold has **one** HT-free design. TNR per run is either 0% or 100%, and precision cannot fall much below the share of infected designs in the fold (80% for PIC, 91% for RS232) unless the model flags nothing. Read precision and TNR with that in mind.
- **Duplicate graphs:** RS232-T600 and RS232-T700 give the same graph after hw2vec normalization (equal Weisfeiler-Lehman hash), although their source files differ. Both are in the RS232 fold, so they never cross between train and test. Each still counts as one design in the RS232 numbers.
- **No comparison of absolute numbers with the paper.** See "Direction against the paper".

## Setup

- Model (pinned to the authors' released hw2vec trojan config, `assets/pretrained_DFG_TJ_RTL/model.cfg`): GCNConv 37->200 and 200->200 (self-loops, symmetric normalization), each followed by ReLU and dropout 0.5; SAGPooling ratio 0.8 (PyG default GraphConv scorer, tanh gating); global max pool; Linear(200, 2); softmax. 48,603 trainable parameters, plus one 1x1 `select` scalar that newer PyG adds inside SAGPooling. Layer shapes match the authors' pretrained weights one for one (GCN weights are stored transposed in newer PyG).
- Training: Adam, lr 0.001, weight decay 5e-4, 200 epochs, batch size 4. Loss is cross-entropy, either with balanced class weights from the training labels (primary, as in hw2vec) or unweighted (paper text).
- Evaluation: leave-one-circuit-out. A fold is any family with both labels; the whole family is held out and every other design trains, including the HT-free-only families. 20 runs per fold with seeds 0 to 19 (run r uses seed r in every fold). The model after epoch 200 is evaluated. No checkpointing, early stopping or test-set model selection.
- Positive class = HT-infected. Pooled = TP/FN/FP/TN summed over the 20 runs, then metrics computed once. Mean ± std = metrics per run, then mean and sample standard deviation over the 20 runs. A run that flags nothing gets precision 0 and F1 0 (zero_division = 0). Macro = unweighted mean over the 2 folds. Macro TP/FN/FP/TN marked * are totals over both folds.
- Environment: CPU only (1 thread per run), PyTorch 2.15.0, PyTorch Geometric 2.8.1, Pyverilog 1.3.0. About 35 to 55 s per run.

## Results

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

## What the numbers show

- **The model does not separate clean from infected designs within a family.** In every PIC run it flagged either all five PIC designs (the clean one included) or none of them: 4 of 20 runs flagged all five with weighted loss, 8 of 20 with unweighted. Its PIC precision of 80% equals the share of infected designs in the fold, which is what flagging everything gives.
- On RS232 it never flagged the clean design (TNR 100%), but it also never flagged T100 to T500. When it flagged anything, it was always the same five designs, T600 to T901, together (6 of 20 runs weighted, 5 of 20 unweighted). That is a fixed subset, not trojan-by-trojan detection.
- Both variants have far lower recall and F1 than the trivial "always infected" reference: macro F1 29.0% (weighted) and 37.8% (unweighted) pooled, against 92.1% for the reference. The reference has 0% TNR.
- **Weighted vs unweighted loss: no detectable difference.** The flag rates are 4/20 vs 8/20 on PIC (Fisher exact p = 0.30) and 6/20 vs 5/20 on RS232 (p = 1.0). The higher unweighted macro recall comes from the extra all-PIC runs, which also add the false positives.
- With 12 or 18 training graphs, these results say nothing about how the method performs with the paper's 132-design dataset. They are a pipeline check: graph generation, model, protocol and metrics run end to end on the authors' data and configuration.

## Direction against the paper

The paper reports high RTL recall and F1 on both of these circuits (Fig. 7). Here recall and F1 are much lower on both folds, for both loss variants. Precision and TNR are not compared: each fold here has a single HT-free design, and the paper does not report TNR.

## Deviations from the paper text

1. **Node features: 37 node types (hw2vec's released DFG vocabulary) instead of the 300-dimensional encoding with signal-name tags in the paper text.** The authors' pretrained trojan model also takes 37 inputs.
2. **Class-weighted cross-entropy (balanced weights) as the primary loss.** The paper text does not mention class weighting; hw2vec's trainer uses it. The unweighted variant (paper text) is reported alongside.
3. Weight decay 5e-4 (hw2vec). The paper text gives no weight decay.
4. Pooling is SAGPool with PyG's default GraphConv scorer, as hw2vec calls it. The paper's RTL section says "top-k filtering"; the SAGPool paper it cites uses a GCN scorer.
5. Final-epoch evaluation. hw2vec's example script keeps the checkpoint with the lowest test loss; that was not copied.
6. Dataset: 23 designs and 2 folds instead of 132 designs and 5 folds (AES absent; DES and RC5 dropped under S2).
7. Pyverilog's `iverilog -E` preprocessing step is replaced by a pass-through (`tools/iverilog_passthrough`). Icarus can't be installed here. The pass-through stops on any `include`/`define`/conditional directive; none of the 23 files has one.

Alternatives implemented behind flags but **not run** in this pass: TopKPooling (`--pooling topk`, ambiguity A1) and a two-layer MLP head (`--head_layers 2`, ambiguity A2).
