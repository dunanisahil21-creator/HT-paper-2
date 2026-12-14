# Reproduction: Hardware Trojan Detection Using Graph Neural Networks (RTL model)

Author: Sahil Dunani (NetID sd6429), NYU Tandon, LLM4ChipDesign (Fall 2026), hardware Trojan paper reproduction.

Paper: R. Yasaei, L. Chen, S.-Y. Yu, M. A. Al Faruque, "Hardware Trojan Detection Using Graph Neural Networks," IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems, vol. 44, no. 1, pp. 25-38, 2025 (early access 2022). DOI: [10.1109/TCAD.2022.3178355](https://doi.org/10.1109/TCAD.2022.3178355). Preprint: [arXiv:2204.11431](https://arxiv.org/abs/2204.11431).

The copy of the paper used for this work is the arXiv preprint (v1, 25 Apr 2022). It carries the TCAD header but no DOI, volume or pages; those come from the IEEE DOI record. The PDF is not in this repo.

This repository rebuilds the paper's RTL detection model in Python with an AI agent (Claude), on CPU. Graphs are generated with the authors' own released code ([AICPS/hw2vec](https://github.com/AICPS/hw2vec)), and the model is pinned to the authors' released trojan-detection configuration. It is detection-only work: it uses public labeled benchmarks and inserts no new trojans.

**Scope in one line:** a pipeline and faithfulness check on the authors' public hw2vec toy subset (23 RTL designs, 2 testable folds). It is not a reproduction of the paper's 132-design, 5-circuit numbers, and it does not claim to match them.

## Prompt and reply logs

- LLM-A (coder) chat, Claude: https://claude.ai/share/871acc4c-e8e8-4f7a-a04f-eac0734175f4
- LLM-B (judge) chat, Gemini: https://share.gemini.google/5IyFPryj7JWv

LLM-A received the student's prompts and did the work itself in its own sandbox (reading the paper, finding the data, writing and running the code, building the judge packet). LLM-B got one review prompt and the judge packet, in a fresh chat with no paper. The prompt table, the text of each prompt, and what each reply did are in [docs/AGENT_INTERACTIONS.md](docs/AGENT_INTERACTIONS.md).

## LockForge pipeline

The LockForge steps are in [lockforge/](lockforge/README.md): the forethought (concepts, parameters and 20 ambiguities taken from the paper, with the original extraction JSON), a BCSRP checklist, the refinement log, and the judge step (prompt, the exact packet Gemini read, and the result). Three steps were lighter or different than in the LL and SheLL repos, and the folder says so: the checklist was written after the build as a status record, there is no single-file build, and the judge wrote its own True/False statements instead of answering an LLM-A answer key.

Judge (LLM-B, Gemini, no paper, one round): overall **8.0** (B 9, C 8, S 8, R 7, -1.0 penalty on R). The judge's three suggested fixes were not applied, so the judged code is the code here. Details: [lockforge/05_judge_result.md](lockforge/05_judge_result.md).

## The method

The paper detects hardware trojans at design time without a golden reference (a known-clean copy of the design under test).

1. **Graph.** A Verilog design is flattened and parsed with Pyverilog; Pyverilog's dataflow analyzer builds one data-flow graph (DFG) per signal, and these are merged into one graph per design. Nodes are signals, constants and operations; edges run from outputs toward inputs. Each node gets a one-hot type feature.
2. **Model.** Graph convolution layers (GCN), attention-based top-k pooling with a learned node score (SAGPool), a max readout over the remaining nodes, and a linear layer with softmax. The output is one label per design: HT-free or HT-infected.
3. **Protocol.** Leave-one-circuit-out over five base circuits (AES, RS232, PIC, DES, RC5): all designs of one circuit are held out, the model trains on the rest, and this is repeated 20 times. The trojans in the held-out circuit are never seen in training.
4. **Results claimed.** RTL: recall 97%, F1 94%, 21.1 ms per design. A second model on gate-level netlists: recall 84%, F1 86%.

## What this repository implements

- The RTL model only. No trojan-detection netlist graphs are public, so the netlist model was not attempted.
- Graph generation with hw2vec's own code (`src/hw2vec_dfg.py`, MIT license), on the 23 Verilog designs of the hw2vec toy set.
- The model pinned to the authors' released trojan model (`assets/pretrained_DFG_TJ_RTL/model.cfg` in hw2vec): GCNConv 37->200 and 200->200 (self-loops, symmetric normalization), ReLU and dropout 0.5 after each, SAGPooling with ratio 0.8, global max pooling, Linear(200, 2). The layer shapes match the authors' pretrained weights.
- Training as in hw2vec's trainer: Adam, learning rate 0.001, weight decay 5e-4, class-weighted cross-entropy (primary run), plus an unweighted run (the paper text's loss). 200 epochs, batch size 4.
- Leave-one-circuit-out evaluation where a family becomes a test fold automatically if it has both HT-free and HT-infected designs. 20 runs per fold (seeds 0 to 19). The model after the final epoch is evaluated, with no test-set checkpointing or model selection.
- Metrics per fold and as a macro average: TP, FN, FP, TN, precision, recall, F1 and TNR, both pooled over the 20 runs and as mean +/- std.

## Scope of the data

| | Paper | This repo |
|---|---|---|
| RTL designs | 132 (47 HT-free, 85 HT-infected) | 23 (9 HT-free, 14 HT-infected) |
| Netlist designs | 132 | 0 |
| Test folds | AES, RS232, PIC, DES, RC5 | RS232, PIC16F84 |
| Training graphs per fold | not reported | 12 (RS232 fold), 18 (PIC fold) |

Why: the hw2vec repository ships only the 23-design raw-Verilog toy set. The authors' full graph release covers AES only and sits behind an IEEE DataPort subscription. No public release contains trojan-infected DES or RC5 designs, and no trojans were inserted to make some, so those folds are dropped and every average covers 2 folds. Each test fold has one HT-free design, so per-run TNR is 0% or 100%. RS232-T600 and RS232-T700 give identical graphs; both are in the RS232 fold. Full inventory: [docs/dataset_inventory.md](docs/dataset_inventory.md). AES becomes a third fold, with no code change, if its designs are added to the data.

## Results

Pooled over 20 runs per fold, final model after 200 epochs. Macro = unweighted mean of the 2 folds. Full tables, per-run mean +/- std and per-design results: [results/summary.md](results/summary.md).

| Loss | Macro precision | Macro recall | Macro F1 | Macro TNR |
|---|---|---|---|---|
| Class-weighted cross-entropy (hw2vec) | 90.0% | 17.5% | 29.0% | 90.0% |
| Unweighted cross-entropy (paper text) | 90.0% | 26.2% | 37.8% | 80.0% |
| Reference: always predict HT-infected | 85.5% | 100.0% | 92.1% | 0.0% |

On this data the model does not separate clean from infected designs within a circuit family. In the PIC fold each run flags all five PIC designs, the clean one included, or none of them. In the RS232 fold it never flags the clean design, but it also never flags T100 to T500; when it flags anything, it is always the same five designs (T600 to T901) together. The two losses are not distinguishable (Fisher exact test, p = 0.30 on PIC and 1.0 on RS232).

Against the paper, direction only: recall and F1 are much lower on both circuits. Precision and TNR are not compared, because each fold here has one HT-free design and the paper reports no TNR. With 12 to 18 training graphs per fold, these numbers say nothing about how the method performs on the paper's dataset. They show that the pipeline, from Verilog to graph to model to metrics, runs end to end on the authors' data and settings.

## Deviations from the paper text

1. **Node features: 37 types instead of 300.** The paper describes a 300-entry one-hot with signal-name tags. hw2vec's released code uses 37 node types with no signal names, and the authors' pretrained trojan model also takes 37 inputs.
2. **Class-weighted loss.** The paper does not mention class weighting; hw2vec's trainer uses balanced class weights. Both are reported.
3. **Weight decay 5e-4 and Adam.** The paper says "batch gradient descent" with learning rate 0.001 and gives no weight decay; the values here are hw2vec's.
4. **Pooling scorer.** SAGPooling as hw2vec calls it in PyTorch Geometric, which scores nodes with a GraphConv layer. The paper's RTL section says "top-k filtering"; the SAGPool paper it cites uses a GCN scorer.
5. **Data:** 23 designs and 2 folds, as above.
6. **Preprocessor:** Pyverilog's `iverilog -E` step is replaced by `tools/iverilog_passthrough`, because Icarus Verilog could not be installed in the build environment. It stops with an error on any `include`, `define` or conditional directive; none of the 23 files has one.
7. **No timing comparison** (different hardware).

All 20 ambiguities found in the paper, with the assumption made for each and how it was settled: [lockforge/01_forethought.md](lockforge/01_forethought.md).

## How to run

Python 3 with the packages in `requirements.txt`. CPU is enough; one training run takes about 35 to 55 s on one core.

```bash
pip install -r requirements.txt

# Train and evaluate: 2 folds x 20 seeds, about 35 minutes per loss on one core
python eval/loco.py --config configs/rtl_hw2vec.yaml --data data/toy_rtl_dfg.pkl --out results/runs_weighted_ce.csv --loss weighted_ce
python eval/loco.py --config configs/rtl_hw2vec.yaml --data data/toy_rtl_dfg.pkl --out results/runs_ce.csv --loss ce

# Aggregate: writes results/metrics.csv and results/tables.md
python eval/summarize.py results/runs_weighted_ce.csv results/runs_ce.csv --data data/toy_rtl_dfg.pkl --out_csv results/metrics.csv --out_md results/tables.md
```

`eval/loco.py` is the entry point. It reads the model and training settings from `configs/rtl_hw2vec.yaml`, finds the testable folds in the data, and writes one row per run (counts and per-design predictions) to `results/runs_*.csv`. `eval/summarize.py` computes every metric from those rows and writes `results/metrics.csv` and the tables in `results/tables.md`. `results/summary.md` is those tables plus the written analysis (scope, per-run patterns, deviations).

Variants for two open questions in the paper, coded but not run yet: `--pooling topk` (TopKPooling instead of SAGPooling) and `--head_layers 2` (two-layer classifier head).

### Rebuilding the graphs (optional)

`data/toy_rtl_dfg.pkl` is included, so this step is not needed. To rebuild it from the Verilog sources (Linux, macOS or Colab):

```bash
git clone https://github.com/AICPS/hw2vec
unzip hw2vec/assets/datasets.zip -d hw2vec_data
PYVERILOG_IVERILOG=$PWD/tools/iverilog_passthrough python src/build_graphs.py hw2vec_data/TJ-RTL-toy data/toy_rtl_dfg.pkl
```

If Icarus Verilog is installed, leave out the `PYVERILOG_IVERILOG=...` part. The rebuild gives graphs identical to the committed pickle. The pickle is loaded with Python's `pickle` module, which can run code, so only load pickle files you trust.

## Repository layout

```
model/gnn.py                 the GNN
configs/rtl_hw2vec.yaml      model and training settings
eval/loco.py                 leave-one-circuit-out training and evaluation (entry point)
eval/summarize.py            metrics, results/metrics.csv, results/tables.md
src/hw2vec_dfg.py            DFG generation and node encoding, copied from hw2vec (MIT)
src/build_graphs.py          builds data/toy_rtl_dfg.pkl from the Verilog designs
src/smoke_dfg.py             development smoke test for graph generation
tools/iverilog_passthrough   stand-in for Icarus Verilog's preprocessor
data/toy_rtl_dfg.pkl         the 23 prebuilt graphs
results/                     per-run CSVs, logs, metrics.csv, tables.md, summary.md
docs/dataset_inventory.md    what data is public, what is missing, and the path chosen
docs/AGENT_INTERACTIONS.md   prompts, replies, errors and fixes
lockforge/                   LockForge steps 01, 02, 04, 05 (see lockforge/README.md)
third_party_licenses/        hw2vec MIT license
requirements.txt             pinned versions used for the results
```

## References

1. R. Yasaei, L. Chen, S.-Y. Yu, M. A. Al Faruque, "Hardware Trojan Detection Using Graph Neural Networks," IEEE TCAD 44(1):25-38, 2025, DOI 10.1109/TCAD.2022.3178355; arXiv:2204.11431.
2. hw2vec, the authors' graph-learning tool and toy datasets: https://github.com/AICPS/hw2vec (MIT license).
3. Trust-Hub hardware trojan benchmarks: https://trust-hub.org.
4. J. Lee, I. Lee, J. Kang, "Self-Attention Graph Pooling," ICML 2019 (SAGPool).
5. T. N. Kipf, M. Welling, "Semi-Supervised Classification with Graph Convolutional Networks," ICLR 2017 (GCN).
