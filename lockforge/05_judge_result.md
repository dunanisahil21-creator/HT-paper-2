# Step 05: Judge result

## Judge: Gemini (LLM-B), fresh chat, no paper, one round (Dec 12)

Prompt: [05_judge_prompt.md](05_judge_prompt.md). Material judged: [05_judge_packet.txt](05_judge_packet.txt), 33,753 bytes, SHA-256 `49148be5e05fcfa746bb4c43546cdcf294945ad1ee87090576c175862e756d95`. The file in this folder is byte-identical to the one Gemini received (it was moved here from the repo root, not changed).

Full Gemini chat: **[LLM-B CHAT LINK: TO BE ADDED]**

Verbatim reply: **[TO BE ADDED: paste Gemini's full four-part reply into `05_judge_reply_gemini.md`]**. The reply was not available to LLM-A when this file was written; the scores below are taken from the student's planning chat, where the reply was read on Dec 12.

### Scores

| B | C | S | R | Penalties | Overall |
|---|---|---|---|---|---|
| 9 | 8 | 8 | 7 | -1.0 (on R) | 8.0 / 10 |

Pass rule used in this course: overall 8 or more. **Passed, with no margin.**

There is no True/False score: the prompt asked the judge to write and mark its own 10 statements, and LLM-A wrote no answer key for this paper (see the note in `05_judge_prompt.md`).

### What the judge raised, and what was done

These points are as summarized in the planning chat on Dec 12; check them against the verbatim reply once it is added.

| Judge concern | Status |
|---|---|
| `metrics()` in `eval/summarize.py` returns NaN for recall when a fold has no positives and for TNR when it has no negatives, and the aggregation uses plain `np.mean` / `np.std`, so such a fold would turn the macro averages into NaN (the -1.0 penalty on R). | Not fixed. It cannot happen with the current code, because `testable_families()` admits a fold only if it has both HT-free and HT-infected designs, and every run tests the whole fold. It is still an unguarded edge case. |
| Seed determinism: no deterministic-algorithm flag is set. | Not fixed. The run is on CPU with seeded `torch`, `numpy`, `random` and DataLoader generator; `torch.use_deterministic_algorithms(True)` is not set. |
| No model selection. | Kept on purpose. The model after the last epoch is evaluated; picking a checkpoint by test loss (as hw2vec's example script does) would use the test fold. Any selection would need a validation split taken from the training families only. |
| Framing | The judge described the work as a toy-subset pipeline and faithfulness check, not a reproduction of the paper's full-dataset numbers, which matches how it is presented. |

### Why the fixes were not applied

The judged version was kept, so the score refers to the code that is here. A fix prompt (NaN-safe aggregation, deterministic-algorithm flags, and more files in the packet) was drafted in the planning chat but not run. Applying it would need a new judge round on a new packet.

### Changes since the judge round

None to the judged files (`model/gnn.py`, `eval/loco.py`, `eval/summarize.py`, `configs/rtl_hw2vec.yaml`, `results/summary.md`, `results/metrics.csv`). On Dec 14, `src/build_graphs.py` and `src/smoke_dfg.py` (not in the packet) were fixed to use the system temp folder, and the README, this `lockforge/` folder and `docs/AGENT_INTERACTIONS.md` were added. `results/metrics.csv` is stored on GitHub with Unix line endings, so its SHA-256 differs from the one printed inside the packet; the content is the same.
