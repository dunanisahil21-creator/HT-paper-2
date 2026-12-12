# Dataset inventory

Date: 2026-12-11. Paper: Yasaei et al., "Hardware Trojan Detection using Graph Neural Networks", IEEE TCAD (arXiv:2204.11431v1).

## Decision

**Path: regenerate graphs from raw Verilog with Pyverilog, using the authors' own hw2vec DFG code.**

The only pre-built graphs the authors have released publicly are an AES graph archive on IEEE DataPort. Downloading it needs an IEEE DataPort subscription and a login, so I could not get it from this workspace. The material I could actually download is raw Verilog only. The decision rule applies: no usable pre-built graphs, so we regenerate. Graph generation for the 23 available designs is done, with no failures (see "Build results").

DES and RC5 trojan-infected designs are not in any public release I found. As required by substitution S2, I inserted no trojans. **The DES and RC5 test folds are dropped.** Every average in this reproduction is over the remaining circuits, and every results table will say so. The trojan-free RC5 design stays in the data as a training-only HT-free sample.

## Sources checked

| Source | What it is | Access | Result |
|---|---|---|---|
| github.com/AICPS/hw2vec, commit 545dd59 (HEAD on 2026-12-11) | Authors' tool (MIT license). Ships `assets/datasets.zip` (1,231,016 bytes), 4 pretrained models, graph code. | Public | Downloaded. Trojan part of the zip is `TJ-RTL-toy`: raw Verilog, no graphs, no netlists. |
| IEEE DataPort, "Hardware Design Dataset for Circuit Graph Analysis", DOI 10.21227/j1vv-hw18 (linked from the hw2vec README) | 3 files listed: AES benchmark graphs (23.18 MB zip), AES benchmark Verilog (412.57 KB zip), toy dataset (1.17 MB zip) | Subscription and login required | Not accessed. The listing page does not give design counts, label split or file format (it is tagged `.v` and `.json`). The toy zip is the same size as the GitHub `datasets.zip` (1.17 MiB), so it is probably the same file; I have not confirmed that byte for byte. |

No public release contains trojan-detection netlist graphs, and hw2vec has no netlist pipeline for trojan detection. Its netlist code and data cover only the IP-piracy use case (ISCAS c432, c499, c880).

## Inventory of what is in hand (`TJ-RTL-toy`)

Counts come from a script over the directory tree. Labels come from the folder each design sits in (`TjFree` = HT-free, `TjIn` = HT-infected).

| Measure | Count |
|---|---|
| Total designs | 23 |
| RTL / netlist | 23 / 0 |
| Pre-built graphs with node features | 0 |
| HT-free / HT-infected | 9 / 14 |

Per base-circuit family:

| Family | HT-free | HT-infected | Infected designs |
|---|---|---|---|
| RS232 | 1 | 10 | T100 to T900, T901 |
| PIC16F84 | 1 | 4 | T100 to T400 |
| AES | 0 | 0 | none |
| DES | 0 | 0 | none |
| RC5 | 1 | 0 | none |
| RC6 | 1 | 0 | n/a |
| det_1011 | 1 | 0 | n/a |
| spi_master | 1 | 0 | n/a |
| syncRAM | 1 | 0 | n/a |
| vga | 1 | 0 | n/a |
| xtea | 1 | 0 | n/a |

DES and RC5 infected instances: **absent**. DES is missing entirely, including an HT-free version.

## Comparison with the paper

| | Paper (RTL) | In hand | Gap |
|---|---|---|---|
| Total | 132 | 23 (17%) | 109 |
| HT-free | 47 | 9 | 38 |
| HT-infected | 85 | 14 | 71 |
| Netlist graphs | 132 | 0 | 132 |
| Test folds | 5 (AES, RS232, PIC, DES, RC5) | 2 usable (RS232, PIC) | AES missing; DES, RC5 dropped |

Missing relative to the paper:
- AES, the largest family in the paper. It has neither HT-free nor infected designs here.
- DES (clean and infected) and RC5 infected. These folds are dropped per S2.
- The standalone "extracted trojan" instances and the "variations" of HT-free circuits. The paper doesn't list these.
- The whole netlist side (132 graphs).

With only the toy set, the RS232 fold would train on 12 graphs and the PIC fold on 18. Those numbers cannot be compared to the paper's.

## Build results

The pipeline is the authors' `DFGGenerator.process` and `DataProcessor.normalize` (DFG branch) from `hw2vec/hw2graph.py`, vendored into `src/hw2vec_dfg.py` with the logic unchanged. Only the torch-dependent imports were dropped. The driver is `src/build_graphs.py`. Output is in `data/toy_rtl_dfg.pkl`.

- 23 of 23 designs converted, 0 failures, 0.5 to 3.2 s each on CPU.
- Graph sizes: 32 nodes (syncRAM) to 2,636 nodes (PIC16F84-T200/T300/T400).
- Node features: integer type index into hw2vec's 37-entry DFG vocabulary, one-hot at model time. These 23 graphs use 32 of the 37 types.
- Edges run from outputs toward inputs, as the paper describes.
- Duplicate check (Weisfeiler-Lehman hash on the typed graph): RS232-T600 and RS232-T700 give identical graphs after normalization, although their source files differ (468 vs 473 lines). Both sit in the RS232 fold, so they cannot leak across folds. Each still counts as one design in the metrics, so the RS232 fold effectively has 9 distinct infected graphs. Equal WL hashes strongly suggest the graphs are identical but do not prove it.

## Effect on the open ambiguities

- **A8 (RTL node features): resolved by the authors' code, with a deviation from the paper text.** The released hw2vec encoding has 37 types: operators plus `signal`, `input`, `output`, `numeric`, `concat`, `partselect`, `branch`, `pointer`. It has no signal-name tags. The paper text describes a 300-dimensional encoding with a curated signal-name list. The authors' pretrained `pretrained_DFG_TJ_RTL/model.cfg` takes 37 inputs, so their released model uses the 37-type encoding as well. I'm using 37 and recording it as a deviation from the paper text.
- **A19 (glue scripts): resolved for RTL** (the authors' code). It stays open for netlists, because no trojan-netlist pipeline or Yosys script was released.
- **A9 (17 netlist classes): still open.** It only matters if we build netlists.
- Facts from the released code that bear on later decisions. I am noting these only; the model hasn't been built yet:
  - The pretrained trojan model config is `gcn 37->200, gcn 200->200, sagpool ratio 0.8, max readout, linear 200->2`. That supports assumptions A1 (SAGPool for RTL) and A2 (single linear head). The example YAML says `pooling_type: "topk"`, which conflicts with that config.
  - Optimizer: Adam, lr 0.001, weight decay 5e-4 (bears on A5).
  - Loss: cross-entropy with `balanced` class weights computed from the training labels (bears on A17). The paper text doesn't mention class weighting.
  - The example trains with a random stratified 80/20 split and keeps the checkpoint with the lowest test loss. That is model selection on the test set. The paper's leave-one-circuit-out protocol is different, and I won't copy the test-loss checkpointing.

## Tooling substitutions made in this step

- **Icarus Verilog (`iverilog -E`), used by Pyverilog's preprocessor.** It can't be installed here: the system package mirror is blocked, and building from source needs flex and gperf, which aren't available. `tools/iverilog_passthrough` stands in through Pyverilog's `PYVERILOG_IVERILOG` variable. It concatenates files unchanged and exits with an error on any `` `include ``, `` `define `` or conditional directive. None of the 23 files has those; one has `` `timescale ``, which Pyverilog's lexer accepts. For files without directives this gives the same text real preprocessing would. When new sources arrive (AES), any file with directives will stop the build so I don't silently mis-parse it.
- **PyTorch.** download.pytorch.org is blocked here, and only PyPI is reachable. This blocks nothing in the graph step. At the model step the options are the PyPI torch wheel (large, includes CUDA libraries) or running training on Colab.

## What would close the gap (needs your decision)

1. **AES data.** Either download the two AES archives from IEEE DataPort with an account that has access (NYU may have an institutional subscription), or download the AES Trust-Hub RTL benchmarks with a free Trust-Hub account. Both need your login, so I can't fetch them. Either way we also need an HT-free AES base design, or the AES fold has no negatives and its precision means nothing.
2. **Extracted-trojan instances.** The paper adds trojan logic cut out of the Trust-Hub designs as extra infected samples. That repackages existing public trojans and creates no new ones, but it is a step beyond using the benchmarks as released. It is **off** unless you say otherwise.
3. **Netlist model.** No public trojan netlist graphs exist. Reproducing that half means running Yosys on the RTL designs ourselves (an open-source tool; ambiguities A9 and A19 apply). Yosys availability here hasn't been checked yet.
