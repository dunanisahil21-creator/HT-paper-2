# LockForge pipeline for this reproduction

The course asks for the LockForge pipeline (Saha et al., arXiv 2511.18531): forethought, checklist, implement, refine, judge. This folder holds what each step produced in this build. Where a step was lighter than in the LL and SheLL repos, the table says so.

| Step | Who | File | Compared with LL and SheLL |
|---|---|---|---|
| 01 Forethought: paper to overview, concepts, ambiguities | LLM-A + paper | [01_forethought.md](01_forethought.md), raw: [01_extraction.json](01_extraction.json) | Same role. Written once, from the full arXiv PDF. |
| 02 Checklist: concepts to BCSRP | LLM-A | [02_checklist.yaml](02_checklist.yaml) | **Lighter.** Written after the build (Dec 14) as a status record, not before implementation. It did not steer the code. |
| 03 Implement | LLM-A | `src/`, `model/gnn.py`, `eval/loco.py`, `eval/summarize.py`, `configs/rtl_hw2vec.yaml` | **Different.** No single-file build. The judge saw the modules concatenated in `05_judge_packet.txt`. The "tiny test" was a 10-epoch run on one fold (see `04_refine.md`, row 10). |
| 04 Refine: run, read the output, patch | LLM-A + execution | [04_refine.md](04_refine.md) | **Lighter.** One implementation and one full run; no judge-driven rebuilds, so no `versions/` folder or round reports. |
| 05 Judge: fresh chat, other model, no paper | LLM-B (Gemini, 1 round) | prompt: [05_judge_prompt.md](05_judge_prompt.md), packet: [05_judge_packet.txt](05_judge_packet.txt), result: [05_judge_result.md](05_judge_result.md) | **Different.** The judge wrote and marked its own T/F statements; there is no LLM-A answer key. Verbatim reply still to be added. |

LLM-A is Claude (Anthropic). LLM-B is Gemini (Google), in a fresh chat with no access to the paper.

## Outcome

One judge round, overall 8.0 (B 9, C 8, S 8, R 7, -1.0 penalty on R). The judge's three suggestions (NaN-safe aggregation, deterministic-algorithm flags, packet completeness) were not applied, so the judged code is the code in this repo. Details: [05_judge_result.md](05_judge_result.md).

## Chat links

- LLM-A (coder) chat, Claude: **[LLM-A CHAT LINK: TO BE ADDED]**
- LLM-B (judge) chat, Gemini: **[LLM-B CHAT LINK: TO BE ADDED]**

The full prompt table is in [docs/AGENT_INTERACTIONS.md](../docs/AGENT_INTERACTIONS.md).
