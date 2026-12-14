# Step 05: Judge prompt for LLM-B (Gemini)

How it was used (Dec 12, 11:48): a fresh Gemini chat, with no paper. The prompt below was sent with [05_judge_packet.txt](05_judge_packet.txt) attached as a text file (the task statement, the full source of `model/gnn.py`, `eval/loco.py`, `eval/summarize.py` and `configs/rtl_hw2vec.yaml`, the full `results/summary.md` and `results/metrics.csv`, and the architecture check against the authors' pretrained model).

Chat: https://share.gemini.google/5IyFPryj7JWv. Reply: [05_judge_reply_gemini.md](05_judge_reply_gemini.md).

Where it came from: the prompt was drafted by Claude in a separate planning chat and pasted into Gemini unchanged. The packet was built by LLM-A on request (prompt P6 in `docs/AGENT_INTERACTIONS.md`).

Difference from the LL and SheLL repos: in those, LLM-A wrote 10 True/False statements and an answer key, and the judge answered them. Here the prompt asked the judge to write its own 10 statements about the code and mark them. There is no LLM-A answer key, so no T/F score out of 10 was computed.

The prompt, word for word:

---

```
You are an independent reviewer grading a paper reproduction. The material below contains the task statement, the full reproduction code, its configuration, and its results. Read all of it, then respond in four parts.

Part 1. Explain the code: one paragraph each on graph construction, the model, the training and evaluation protocol, and how the metrics are computed.

Part 2. Score it 0 to 10 in each category, with one or two sentences of justification each, then an overall score:
- B (behavioral): does the code run the method correctly and produce the reported metrics from the stated protocol?
- C (conceptual): does the implementation match the method in the paper and the authors' released configuration?
- S (structural): is the code organized and readable?
- R (reproducibility): can the results be regenerated from the given seeds, config, and data, and are deviations and skips documented?
List any penalties separately. This is a reproduction on the authors' released toy subset, so grade faithfulness of the implementation, correctness of the protocol and metrics, and honesty of the comparison with the paper. The reproduction does not claim to match the paper's numbers.

Part 3. Give ten true/false statements about the code and mark each true or false, citing the exact function or line that supports it.

Part 4. List the main weaknesses, most important first, each tied to a specific place in the code.
```

---

(sent with `lockforge/05_judge_packet.txt` attached as a text file)
