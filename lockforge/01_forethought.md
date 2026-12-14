# Step 01: Forethought (LLM-A + paper)

LLM-A: Claude (Anthropic), working as the coding agent.
Paper: R. Yasaei, L. Chen, S.-Y. Yu, M. A. Al Faruque, "Hardware Trojan Detection Using Graph Neural Networks," IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems. The copy used was the arXiv preprint, arXiv:2204.11431v1 (25 Apr 2022), 14 pages. The PDF is not in this repo.

History: written on Dec 11 from the full arXiv PDF, as the structured extraction in [01_extraction.json](01_extraction.json) (keys: problem, graph, architecture, dataset, training, metrics, ambiguities, substitutions), with a page reference for each fact. The JSON is kept exactly as it was written then. This file is a readable version of it, with one added column, "Status after the build", recording what the authors' released hw2vec code and the later steps settled. Figures 6, 7 and 9 carry their numbers only in the chart images; those values were read from the page images.

## Overview

The paper detects hardware trojans (HTs) at design time, before fabrication, without a golden reference. A Verilog design (RTL) or a synthesized gate-level netlist is turned into a data-flow graph (DFG); a graph neural network classifies the whole graph as HT-free or HT-infected. There are two separate models, one for RTL and one for netlists. Evaluation is leave-one-circuit-out over five base circuits (AES, RS232, PIC, DES, RC5), so the trojans in the test circuit are unseen during training. Reported results: RTL macro recall 97%, F1 94%, 21.1 ms per design; netlist recall 84%, F1 86%.

This repository reproduces the RTL model only (see "Scope" in the main README).

## Concepts (N = 10)

1. Threat model (Section I-D): a trojan inserted at design time by a rogue designer, a third-party EDA tool, or an untrusted IP vendor. No assumption about trigger or payload.
2. Task (Section II, Eq. 1): binary, graph-level classification. One label per design, (1,0) HT-infected and (0,1) HT-free. No localization.
3. Golden-reference-free: the clean version of the circuit under test is never seen in training (leave-one-circuit-out). Training is still supervised on other circuits.
4. RTL graph (Section II-B1): flatten the design, parse it with Pyverilog, build one DFG per signal with Pyverilog's dataflow analyzer, merge them, and trim disconnected parts. Nodes are signals, constants and operations; edges are directed from outputs toward inputs; edges carry no features.
5. Node features (Section II-B1): one-hot node type. The text describes 28 operation types, a constant tag, and signal tags from a curated name list, 300 entries in all.
6. Model (Sections II-A, II-B2, Fig. 3): GCN layers (Eq. 4), attention-based top-k pooling with a learned score (Eqs. 5 and 6), a max readout over nodes (Eq. 7), an MLP, and softmax (Eq. 8).
7. RTL hyperparameters (Section III-D): 2 GCN layers, 200 hidden units, dropout 0.5, pooling ratio 0.8, max readout, one MLP layer from 200 to 2, cross-entropy (Eq. 9), "batch gradient descent" with learning rate 0.001, 200 epochs, batch size 4.
8. Dataset (Section III-A): 34 Trust-Hub trojans in AES, PIC and RS232, extended by the authors with extracted trojans, trojans inserted into DES and RC5, and extra HT-free circuits. 132 RTL designs: 47 HT-free, 85 HT-infected.
9. Protocol (Section III-B): hold out one base circuit (its HT-free and HT-infected designs), train on the rest, repeat 20 times per circuit.
10. Metrics (Section III-B): precision, recall (true positive rate) and F1 with HT-infected as the positive class, counted over the 20 repetitions. No accuracy, TNR or true-negative counts are reported.

## Parameters

| Parameter | Paper | This reproduction |
|---|---|---|
| Designs | 132 RTL (47 HT-free, 85 HT-infected) + 132 netlists | 23 RTL (9 HT-free, 14 HT-infected), the hw2vec toy set; no netlists |
| Test folds | AES, RS232, PIC, DES, RC5 | RS232, PIC16F84 (the only families with both labels) |
| Node features | 300-entry one-hot (text) | 37-entry one-hot (hw2vec's released encoding) |
| GNN | 2 x GCN, 200 units, dropout 0.5 | same |
| Pooling | "top-k filtering", ratio 0.8 | SAGPooling, ratio 0.8 (as in the authors' pretrained config) |
| Readout and head | max; one MLP layer 200 -> 2 | max; Linear(200, 2) |
| Loss | cross-entropy | class-weighted cross-entropy (hw2vec), plus unweighted as a second run |
| Optimizer | "batch gradient descent", lr 0.001 | Adam, lr 0.001, weight decay 5e-4 (hw2vec) |
| Epochs, batch size | 200, 4 | 200, 4 |
| Repetitions | 20 per held-out circuit | 20 per fold, seeds 0 to 19 |
| Metrics | P, R, F1 | P, R, F1, TNR, and TP/FN/FP/TN, both pooled and as mean +/- std |

## Ambiguities, the assumption made, and the status after the build

The assumption column is what was written on Dec 11, before any code. The last column records what changed.

| ID | Ambiguity | Assumption (Dec 11) | Status after the build |
|---|---|---|---|
| A1 | RTL pooling: text says "top-k filtering", the netlist section says SAGPool, Section II-A describes SAGPool-style scoring | SAGPooling for both; TopKPooling as an ablation | Settled by the authors' pretrained config (`sagpool`, ratio 0.8). TopKPooling is behind `--pooling topk` but was not run. |
| A2 | Head depth: text says one layer, figures draw an MLP box | Single Linear(200, 2) | Settled by the pretrained config (`fc [200, 2]`). Two-layer head behind `--head_layers 2`, not run. |
| A3 | Activation "such as ReLU" | ReLU | Kept (hw2vec uses ReLU). |
| A4 | Dropout stated only for RTL | 0.5 for netlist too | Not used: no netlist model. |
| A5 | Optimizer not named, no weight decay given | Adam, lr 1e-3, no weight decay | Changed: hw2vec's trainer uses Adam with weight decay 5e-4, and that was used. |
| A6 | Eq. 9 printed without its minus sign | Standard cross-entropy | Kept. |
| A7 | Directed edges vs the symmetric GCN formula | Edges as stored, PyG GCNConv defaults | Kept. The undirected ablation was not run. |
| A8 | RTL vocabulary of 300 not published | Use the released encoding | Settled: hw2vec's 37 node types; recorded as a deviation from the paper text. |
| A9 | 17 netlist classes not listed | Use the released encoding | Not used: no netlist model. |
| A10 | Rounding of k = ratio x nodes | ceil (PyG) | Kept. |
| A11 | Per-circuit counts and the fold of the extracted trojans | Group each design with its source circuit | Moot: the toy set has no extracted-trojan instances. Families come from design names. |
| A12 | DES/RC5 folds may leak (their trojans come from AES/PIC/RS232) | Report with a caveat | Moot: DES and RC5 folds dropped (no public infected designs, no trojans inserted). |
| A13 | Aggregation over 20 runs (pooled counts vs mean of per-run F1); some printed F1 values do not equal 2PR/(P+R) | Report both | Done: `eval/summarize.py` reports pooled and mean +/- std. |
| A14 | Which HT-free designs go in each test fold | All HT-free variants of the family | Applied; each toy family has one HT-free design. |
| A15 | No validation set; netlist hyperparameters picked on test folds | Fix the paper's values, no retuning | Kept. hw2vec's example script keeps the checkpoint with the lowest test loss; that was not copied. |
| A16 | No early stopping described | Final epoch | Kept. |
| A17 | Class imbalance with no weighting described | Unweighted cross-entropy as the faithful run | Changed: hw2vec's trainer weights classes ("balanced"), so weighted is the primary run and unweighted (paper text) is reported next to it. |
| A18 | Inconsistent timing numbers in the text | Table I values authoritative | No timing comparison made (different hardware). |
| A19 | Yosys and Pyverilog glue scripts not published | Reimplement if needed | Settled for RTL: hw2vec's own DFG code was used (`src/hw2vec_dfg.py`). Netlist side not attempted. |
| A20 | Leftover editing note in the Fig. 1 caption | No effect | No effect. |

## Substitutions

| ID | Original | Substitute | Status |
|---|---|---|---|
| S1 | Authors' 132-design dataset | Public hw2vec / GNN4TJ release | The only public pre-built graphs are an AES archive behind an IEEE DataPort subscription. Used the 23-design raw-Verilog toy set in the hw2vec repo and rebuilt the graphs. See `docs/dataset_inventory.md`. |
| S2 | Trojans inserted into DES and RC5 by the authors | No insertion | DES and RC5 folds dropped; averages cover 2 folds. |
| S3 | Pyverilog + Yosys + unpublished glue | hw2vec's DFG code with Pyverilog | Done. Icarus Verilog (Pyverilog's preprocessor) could not be installed in the build environment; `tools/iverilog_passthrough` replaces it for files without preprocessor directives. |
| S4 | Authors' GNN implementation | PyTorch Geometric GCNConv, SAGPooling, global_max_pool, Linear | Done. Layer shapes match the authors' pretrained weights. |
| S5 | GTX 1080 / V100 | CPU | Done. No timing comparison. |
| S6 | Proprietary parts | None in the method | Trust-Hub needs a free account; all tools are open source. |
