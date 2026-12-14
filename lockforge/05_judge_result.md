# Step 05: Judge result

## Judge: Gemini (LLM-B), fresh chat, no paper, one round (Dec 12)

Chat: https://share.gemini.google/5IyFPryj7JWv. Prompt: [05_judge_prompt.md](05_judge_prompt.md). Verbatim reply: [05_judge_reply_gemini.md](05_judge_reply_gemini.md).

Material judged: [05_judge_packet.txt](05_judge_packet.txt), attached to the prompt as a text file. 33,753 bytes, SHA-256 `49148be5e05fcfa746bb4c43546cdcf294945ad1ee87090576c175862e756d95`. The file in this folder is byte-identical to the one Gemini received (it was moved here from the repo root, not changed).

### Scores

| B | C | S | R | Penalties | Overall |
|---|---|---|---|---|---|
| 9 | 8 | 8 | 7 | -1.0 on R | 8.0 / 10 |

Gemini gives the overall as the simple mean of B, C, S and R; the -1.0 penalty is listed against R (NaN-unsafe averaging, and the pickle and per-run CSVs left out of the packet).

Pass rule used in this course: overall 8 or more. **Passed, with no margin.**

### True/False

The prompt asked Gemini to write and mark its own ten statements; it marked six True and four False. LLM-A wrote no answer key for this paper, so there is no T/F score out of 10. Reading them against the code: the four statements marked False (2, 4, 7, 9) describe the code correctly, so the marks are not a reliable check here.

### Weaknesses the judge listed, and what was done

In the order of Part 4 of the reply, then the other points from Part 2.

| Judge's point | Status |
|---|---|
| 1. No validation split, early stopping or checkpointing (`eval/loco.py`, `train_eval`). | Kept on purpose. The model after the last epoch is evaluated; picking a checkpoint by test loss (as hw2vec's example script does) would use the test fold. Any selection would need a validation split taken from the training families only. |
| 2. NaN-unsafe aggregation: `metrics()` returns NaN for recall with no positives and for TNR with no negatives, and `main()` averages with `np.mean` / `np.std` (the -1.0 on R). | Not fixed. It cannot happen with the current code, because `testable_families()` admits a fold only if it has both HT-free and HT-infected designs, and every run tests the whole fold. It is still an unguarded edge case. |
| 3. Fragile parsing in `eval/summarize.py`: predictions split on `;` and `:`, table order from the design name split on `-`, and the reference row reads the first run of the first variant. | Not fixed. None of the 23 design names contains `;` or `:`, and both loss variants test the same folds, so the reported results are not affected. |
| 4. Incomplete seed determinism (no `torch.use_deterministic_algorithms`, no CUDA seeding) and files missing from the packet (the graph pickle, the graph-building scripts, the per-run CSVs). | Not fixed. The runs were on CPU with seeded `torch`, `numpy`, `random` and DataLoader generator. The three missing files are in this repo (`data/toy_rtl_dfg.pkl`, `src/`, `results/runs_*.csv`) but were not added to the packet. |
| Part 2, C: the `--pooling topk` and `--head_layers 2` alternatives were not run. | Still not run. |

### Why the fixes were not applied

The judged version was kept, so the score refers to the code that is here. A fix prompt (NaN-safe aggregation, deterministic-algorithm flags, and more files in the packet) was drafted in the planning chat but not run. Applying it would need a new judge round on a new packet.

### Changes since the judge round

None to the judged files (`model/gnn.py`, `eval/loco.py`, `eval/summarize.py`, `configs/rtl_hw2vec.yaml`, `results/summary.md`, `results/metrics.csv`). On Dec 14, `src/build_graphs.py` and `src/smoke_dfg.py` (not in the packet) were fixed to use the system temp folder, and the README, this `lockforge/` folder, the chat links, the verbatim reply and `docs/AGENT_INTERACTIONS.md` were added. `results/metrics.csv` is stored on GitHub with Unix line endings, so its SHA-256 differs from the one printed inside the packet; the content is the same.
