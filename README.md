# GNN hardware-trojan detection (RTL): reproduction on the hw2vec toy subset

This repository reproduces the RTL part of the graph neural network (GNN) method for hardware-trojan detection in Yasaei, Chen, Yu and Al Faruque, "Hardware Trojan Detection using Graph Neural Networks" (IEEE TCAD; arXiv:2204.11431), the journal version of GNN4TJ. Each Verilog design is turned into a data-flow graph with the authors' own hw2vec code ([AICPS/hw2vec](https://github.com/AICPS/hw2vec)), and the model classifies the whole graph as HT-free or HT-infected.

It is a detection-only project. It uses public labeled benchmarks and inserts no new trojans.

## Scope and status

- **Data:** the 23-design trojan "toy" set that ships with hw2vec (9 HT-free, 14 HT-infected, RTL only). The paper used 132 RTL designs and 132 netlists over 5 test circuits. The full dataset is not publicly downloadable: the authors' AES graphs are behind an IEEE DataPort subscription, and DES and RC5 trojan-infected designs are not released anywhere.
- **Testable folds:** under leave-one-circuit-out, only RS232 and PIC16F84 have both HT-free and HT-infected designs, so every average here covers 2 folds. The fold list is detected automatically, so AES becomes a third fold if its designs are added to the data.
- **Netlist model:** not reproduced. No trojan-detection netlist graphs are public.

## Results (20 runs per fold, final model after 200 epochs)

| Loss | Macro precision | Macro recall | Macro F1 | Macro TNR |
|---|---|---|---|---|
| Class-weighted cross-entropy (hw2vec) | 90.0% | 17.5% | 29.0% | 90.0% |
| Unweighted cross-entropy (paper text) | 90.0% | 26.2% | 37.8% | 80.0% |
| Reference: always predict HT-infected | 85.5% | 100.0% | 92.1% | 0.0% |

Pooled over the 20 runs; per-run mean and standard deviation are in `results/summary.md`.

On this data the model does not separate clean from infected designs within a circuit family. In the PIC fold each run flags all five PIC designs or none of them. In the RS232 fold it only ever flags the same five designs (T600 to T901) together. With 12 to 18 training graphs per fold, these numbers say nothing about the method's accuracy on the paper's dataset. They show that the pipeline (Verilog to graph, model, protocol, metrics) runs end to end with the authors' data and settings. They are not comparable to the paper's figures.

## Model

Pinned to the authors' released trojan model (`assets/pretrained_DFG_TJ_RTL/model.cfg` in hw2vec): GCNConv 37->200 and 200->200 with ReLU and dropout 0.5, SAGPooling (ratio 0.8), global max pooling, and a single Linear(200, 2) head. Layer shapes match the authors' pretrained weights. Training uses Adam (lr 0.001, weight decay 5e-4), 200 epochs, batch size 4. The final-epoch model is evaluated, with no test-set checkpointing.

Differences from the paper text are listed in `results/summary.md`. The main ones: 37 node types (hw2vec's encoding) instead of the 300 the paper describes, and a class-weighted loss the paper does not mention.

## Repository layout

| Path | Contents |
|---|---|
| `model/gnn.py` | The GNN |
| `configs/rtl_hw2vec.yaml` | Model and training settings |
| `eval/loco.py` | Leave-one-circuit-out training and evaluation |
| `eval/summarize.py` | Metrics (pooled and per-run), `results/metrics.csv`, `results/tables.md` |
| `src/hw2vec_dfg.py` | Data-flow graph generation, copied from hw2vec (MIT license) |
| `src/build_graphs.py` | Builds `data/toy_rtl_dfg.pkl` from the Verilog designs |
| `tools/iverilog_passthrough` | Stand-in for Icarus Verilog's preprocessor (see below) |
| `data/toy_rtl_dfg.pkl` | The 23 prebuilt graphs |
| `results/` | Per-run predictions, logs, metrics and the write-up (`summary.md`) |
| `docs/dataset_inventory.md` | What data is public, what is missing, and why this path was chosen |
| `judge_packet.txt` | Code and results in one file, for an independent reviewer |

## Running it

Python 3 with the packages in `requirements.txt` (CPU is enough; one run takes about 35 to 55 s on a single core).

```bash
pip install -r requirements.txt

# Train and evaluate (2 folds x 20 seeds); about 35 minutes per loss on one core
python eval/loco.py --config configs/rtl_hw2vec.yaml --data data/toy_rtl_dfg.pkl --out results/runs_weighted_ce.csv --loss weighted_ce
python eval/loco.py --config configs/rtl_hw2vec.yaml --data data/toy_rtl_dfg.pkl --out results/runs_ce.csv --loss ce

# Aggregate
python eval/summarize.py results/runs_weighted_ce.csv results/runs_ce.csv --data data/toy_rtl_dfg.pkl --out_csv results/metrics.csv --out_md results/tables.md
```

Optional variants for two open questions in the paper: `--pooling topk` (TopKPooling instead of SAGPooling) and `--head_layers 2` (two-layer classifier head). These have not been run yet.

### Rebuilding the graphs (optional)

`data/toy_rtl_dfg.pkl` is included, so this step is not needed. To rebuild it from the Verilog sources (Linux, macOS or Colab):

```bash
git clone https://github.com/AICPS/hw2vec
unzip hw2vec/assets/datasets.zip -d hw2vec_data
PYVERILOG_IVERILOG=$PWD/tools/iverilog_passthrough python src/build_graphs.py hw2vec_data/TJ-RTL-toy data/toy_rtl_dfg.pkl
```

Pyverilog normally calls Icarus Verilog (`iverilog -E`) to preprocess files. `tools/iverilog_passthrough` replaces it by passing the file text through unchanged, and it stops with an error on any `` `include ``, `` `define `` or conditional directive. None of the 23 toy files has one. If Icarus Verilog is installed, leave out the `PYVERILOG_IVERILOG=...` part.

The pickle file is loaded with Python's `pickle` module, which can run code. Only load pickle files you trust.

## Credits and license

Graph generation in `src/hw2vec_dfg.py` is taken from hw2vec by the paper's authors, under the MIT license (`third_party_licenses/hw2vec-LICENSE.txt`). The toy designs come from the hw2vec repository and are derived from Trust-Hub benchmarks.
