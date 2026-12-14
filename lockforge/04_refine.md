# Step 04: Refine (LLM-A + execution)

Each row is something that actually happened in this build: what was run or found, and what changed. Dates are 2026, US Eastern time. LLM-A ran everything in its own Linux sandbox (2 CPU cores, no GPU) and, from Dec 14, used the built-in browser on the student's computer for GitHub.

This step was lighter than in the LL and SheLL repos. There was one implementation, one full evaluation run, and one judge round. No code version was rejected by a judge and rebuilt, so there is no `versions/` folder and no round reports. The model and evaluation code that the judge saw on Dec 12 has not changed since.

| # | Date | What was run or found | What changed |
|---|---|---|---|
| 1 | Dec 11 | The first prompt asked LLM-A to confirm it had read the attached paper, but no file was attached. | LLM-A said so and did not claim to have read it. The PDF came with the next prompt. |
| 2 | Dec 11 | Extraction from the arXiv PDF. The netlist and no-pooling results (Figs. 6 and 9) exist only as chart images; recomputing F1 from the printed precision and recall did not match the printed F1 in 5 of 10 circuit/model cells (largest gap: netlist RC5, 79.1 vs 75.5). | Figure values read from the page images. The aggregation question became ambiguity A13; the evaluation reports both pooled counts and per-run mean +/- std. |
| 3 | Dec 11 | Dataset search. The hw2vec repo ships only a 23-design raw-Verilog toy set; the full graph dataset (AES only) is on IEEE DataPort behind a subscription; no public release has DES or RC5 infected designs. | Chose to regenerate graphs from Verilog. DES and RC5 folds dropped under substitution S2 (no trojans inserted). Written up in `docs/dataset_inventory.md`. |
| 4 | Dec 11 | Pyverilog needs Icarus Verilog (`iverilog -E`) as its preprocessor. The system package mirror was blocked, and building Icarus from source needed flex and gperf, which were also unavailable. | Wrote `tools/iverilog_passthrough`, set through Pyverilog's `PYVERILOG_IVERILOG` variable. It passes file text through unchanged and exits with an error on `include`, `define` or conditional directives. None of the 23 files has one. |
| 5 | Dec 11 | hw2vec's `hw2graph.py` imports its PyTorch training code at the top, and the PyTorch wheel server was blocked (only PyPI was reachable). | Copied hw2vec's DFG generation and node normalization into `src/hw2vec_dfg.py` with the logic unchanged and the torch imports removed. Later installed PyTorch 2.15 (CPU) from PyPI. |
| 6 | Dec 11 | Smoke test on 4 designs, then all 23. | 23/23 converted, 0 failures. |
| 7 | Dec 11 | Duplicate check with a Weisfeiler-Lehman hash on the typed graphs. | RS232-T600 and RS232-T700 give identical graphs although their sources differ. Both sit in the RS232 fold; documented, not removed. |
| 8 | Dec 11 | Inspected hw2vec's released code and pretrained trojan model. | Reported what the code settles: `pretrained_DFG_TJ_RTL/model.cfg` uses SAGPooling 0.8 and Linear 200->2, the trainer uses Adam with weight decay 5e-4 and class-weighted cross-entropy, and node features have 37 types. The next prompt pinned the model to these and asked for the unweighted loss as a second run. hw2vec's example of keeping the checkpoint with the lowest test loss was not copied. |
| 9 | Dec 11 | Compared the model's parameter shapes with the authors' pretrained weights. | All 9 tensors match (GCN weights stored transposed in newer PyG). One extra 1x1 `select` scalar comes from PyG 2.x SAGPooling; recorded, not removed. |
| 10 | Dec 11 | 10-epoch test run on the RS232 fold. | Pipeline ran end to end (about 0.3 s per epoch); then launched the full run: 2 folds x 20 seeds x 2 losses, 200 epochs each. |
| 11 | Dec 11 | While the full run was going, `eval/summarize.py` guessed each design's label from its name (`-T` in the name means infected). | Changed it to read labels from the graph pickle before any results were aggregated. |
| 12 | Dec 11 | Full results. Per-design tables showed identical flag counts for every PIC design. | Checked the per-run patterns: each PIC run flags all five designs or none; RS232 runs flag only T600 to T901, together. Reported as "the model does not separate clean from infected within a family". Fisher exact tests show no difference between the two losses (p = 0.30 and 1.0). |
| 13 | Dec 12 | Built `judge_packet.txt` (now `05_judge_packet.txt`) and re-ran the shape check while building it. | Packet SHA-256 `49148be5...56d95`, 33,753 bytes. Judged by Gemini (step 05): overall 8.0. |
| 14 | Dec 12 | The judge listed four weaknesses: no validation split or early stopping, NaN-unsafe aggregation (-1.0 on R), fragile parsing in `eval/summarize.py`, and incomplete seed determinism plus files missing from the packet. A follow-up fix prompt was drafted in the planning chat. | **Not applied.** The submission was kept at the judged version. Final-epoch evaluation is kept on purpose. |
| 15 | Dec 14 | Repository check on GitHub: `src/build_graphs.py` and `src/smoke_dfg.py` wrote temporary files to a path that exists only in LLM-A's sandbox, so rebuilding graphs would fail elsewhere. | Both now use the system temp folder. Rebuilt all 23 graphs: identical to the committed pickle. These files were not part of the judged packet. |
| 16 | Dec 14 | GitHub stored the three CSVs in `results/` with Unix line endings (Git on Windows converted them on commit). | No data change. The SHA-256 listed for `results/metrics.csv` inside the judge packet is for the original Windows-line-ending copy, so it differs from the file's hash on GitHub. |

## Not done

- The judge's suggested fixes (row 14).
- The TopKPooling and two-layer-head variants (coded behind flags, never run).
- AES data (needs the student's own IEEE DataPort or Trust-Hub login).
- The netlist model.
- Undirected-edge ablation (ambiguity A7).

Human in the loop: Sahil chose the paper, supplied the PDF, set the constraints (detection only, public benchmarks, no new trojans, CPU-sized models), set the rule for choosing the dataset path, fixed the model and evaluation protocol, ran the Gemini judge, and pushed the repo.
