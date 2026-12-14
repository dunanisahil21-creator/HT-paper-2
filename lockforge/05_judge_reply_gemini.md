# Step 05: Gemini (LLM-B) reply, verbatim

Source: the shared Gemini chat, https://share.gemini.google/5IyFPryj7JWv ("Paper Reproduction Review", created 12 December 2026 at 11:48). The prompt is in [05_judge_prompt.md](05_judge_prompt.md); the packet was attached to it as a text file (`judge_packet`), the same file as [05_judge_packet.txt](05_judge_packet.txt).

The text below was copied from the shared page on Dec 14 without edits. The lines reading `judge_packet.txt` are the source markers Gemini's page shows next to text it took from the attached file; they are kept as they appear.

---

Part 1. Code Explanation

Graph construction: The included evaluation and aggregation code does not construct data-flow graphs (DFGs) from RTL directly; rather, to_data(rec) in eval/loco.py converts prebuilt graph records loaded from a pickle file (data/toy_rtl_dfg.pkl) into torch_geometric.data.Data objects. Each record provides a graph g (rec["graph"]), a binary label rec["label"], a design name, and a circuit family, with integer node feature indices read from g.nodes[n]["x"] and directed edges mapped onto 0..N-1 node indices. As documented in the task statement and results/summary.md, upstream DFG extraction comes from hw2vec's vendored code (src/hw2vec_dfg.py, src/build_graphs.py) with tools/iverilog_passthrough substituting for iverilog -E and a 37-token DFG vocabulary, while eval/summarize.py reads rec["label"] from the same pickle solely to map design names to "HT-infected" or "HT-free" labels in its per-design table.

The model: TrojanGNN in model/gnn.py implements a graph-level classifier configured by default (configs/rtl_hw2vec.yaml) to match hw2vec's released RTL trojan model (assets/pretrained_DFG_TJ_RTL/model.cfg). In forward(x_idx, edge_index, batch), integer node indices are one-hot encoded to in_dim=37 floats, passed through num_layers=2 GCNConv layers (hidden=200, symmetric normalization with self-loops) each followed by F.relu and F.dropout(..., p=0.5, training=self.training), pooled via SAGPooling(hidden, ratio=pool_ratio) (0.8 by default, or TopKPooling under --pooling topk), aggregated across nodes per graph using READOUTS[readout] (global_max_pool by default), and mapped to 2 class logits via a linear layer (head_layers=1) or a two-layer Linear-ReLU-Linear MLP (head_layers=2). predict_proba wraps forward under @torch.no_grad() and applies F.softmax(..., dim=1) without training-time dropout.

Training and evaluation protocol: eval/loco.py loads configs/rtl_hw2vec.yaml (applying optional CLI overrides for --loss, --pooling, --head_layers, and --threads), filters testable_families(recs) to circuit families containing at least one label 0 and one label 1 (RS232 and PIC16F84 on the 23-graph toy subset), and runs leave-one-circuit-out (LOCO) validation where all records from d.family != fold train and d.family == fold forms the test set. For each fold and each repeat r in 0..repeats-1 (20 repeats, seed = base_seed + r), train_eval reseeds random, numpy, and torch, constructs TrojanGNN from scratch with Adam(lr=0.001, weight_decay=0.0005), optionally computes scikit-learn-style balanced class weights len(y_tr) / (2 * counts) when loss == "weighted_ce", shuffles training batches with a seeded torch.Generator, trains for epochs=200 (batch_size=4) using F.cross_entropy, and evaluates the final-epoch model on a single full-test-fold batch with no validation split, checkpointing, or early stopping.

Metric computation: eval/loco.py records per-run confusion counts (TP, FN, FP, TN) and semicolon-delimited name:pred strings in a CSV file, which eval/summarize.py aggregates into results/metrics.csv and Markdown tables. metrics(tp, fn, fp, tn) computes Precision tp / (tp + fp) (0.0 when tp + fp == 0), Recall tp / (tp + fn) (nan when tp + fn == 0), F1 2 * p * r / (p + r) (0.0 when p + r == 0), and TNR tn / (tn + fp) (nan when tn + fp == 0). For each (variant, fold), eval/summarize.py reports both pooled metrics (summed TP, FN, FP, TN across all runs of the fold, then metrics(...) called once) and per_run_mean (mean and ddof=1 sample std of per-run metrics(...) plus mean confusion counts and runs_no_positive_pred), computes unweighted MACRO averages across folds (mean of per-fold pooled metrics for pooled; mean and ddof=1 std across runs of each run's cross-fold mean for per_run_mean), adds a non-model reference_always_infected baseline, and computes each design's positive-prediction fraction across runs from r["preds"]
.
judge_packet.txt

Part 2. Scores and Justification

B (behavioral): 9 / 10. eval/loco.py and eval/summarize.py faithfully execute the stated LOCO, training, and aggregation logic and produce consistent outputs across the code, results/metrics.csv, and results/summary.md. One small flaw is that eval/summarize.py sets r = tp / (tp + fn) to float("nan") when tp + fn == 0 and then uses np.mean / np.std instead of np.nanmean / np.nanstd, which would silently turn macro averages into NaN on a positive-free test fold.

C (conceptual): 8 / 10. The implementation accurately pins to hw2vec's released model.cfg and trainer conventions while explicitly documenting and ablating key divergences from the paper text (37-dim vocabulary vs. 300-dim, weighted vs. unweighted CE, weight decay, SAGPool vs. top-k/GCN scorer, final-epoch evaluation, and toy-set scope). However, it lacks a runnable test/validation split for early stopping/checkpointing and leaves alternative interpretations (--pooling topk, --head_layers 2) unexecuted in the reported run.

S (structural): 8 / 10. All three Python files are concise, self-contained, well-commented, and easy to follow, with clean CLI flags and deterministic CSV/Markdown generation. Minor structural drawbacks include eval/summarize.py reading --data only at the very end with an inline import pickle, mixing CLI execution with formatting logic in main(), and lacking helper separation for aggregation steps.

R (reproducibility): 7 / 10. Seeds, config values, Python/PyG/Pyverilog versions, SHA-256 hashes, deviations, and unrun flags are clearly documented, and the architecture matches model.pth tensor shapes on CPU. However, data/toy_rtl_dfg.pkl, graph-building scripts, and per-run CSVs are omitted from the packet ("available on request"), set_seed does not set torch.cuda.manual_seed_all or deterministic flags, and eval/summarize.py has an unused --data argument (used only at the end for label lookup) that would fail if omitted.

Penalties:

-1.0 on R (and minor note on B): Non-NaN-safe averaging (np.mean / np.std over metrics() outputs that return float("nan") when tp + fn == 0 or tn + fp == 0) in eval/summarize.py (metrics and main), plus omitting data/toy_rtl_dfg.pkl and per-run CSVs from the packet itself
.

judge_packet.txt

Overall score: 8.0 / 10 (simple mean of B=9, C=8, S=8, R=7; this is a toy-subset pipeline and faithfulness check rather than a full-dataset reproduction).

Part 3. Ten True/False Statements

True — TrojanGNN.forward one-hot encodes integer node indices into self.in_dim (37) floating-point features before passing them to GCNConv. (model/gnn.py, TrojanGNN.__init__ and TrojanGNN.forward: x = F.one_hot(x_idx, num_classes=self.in_dim).float())

False — TrojanGNN.forward disables dropout during evaluation by checking self.training, which is False after model.eval() in eval/loco.py; however, SAGPooling and global_max_pool run regardless of model.eval(), and eval/loco.py evaluates the model after the final epoch rather than loading a validation checkpoint. (model/gnn.py, TrojanGNN.forward: F.dropout(..., p=self.dropout, training=self.training); eval/loco.py, train_eval: model.eval() followed by model.predict_proba(...))

True — In eval/loco.py, a circuit family is included in folds only if it contains at least one design with label 0 and at least one design with label 1. (eval/loco.py, testable_families: [f for f in fams if {r["label"] for r in recs if r["family"] == f} == {0, 1}])

False — When tcfg["loss"] == "weighted_ce", eval/loco.py computes class weights from the training fold labels (y_tr), not the full dataset or test fold. (eval/loco.py, train_eval: y_tr = np.array([int(d.y) for d in train]) and weight = torch.tensor(len(y_tr) / (2 * counts), dtype=torch.float))

True — eval/loco.py uses a dedicated torch.Generator().manual_seed(seed) to shuffle batches in the training DataLoader. (eval/loco.py, train_eval: gen = torch.Generator().manual_seed(seed) and DataLoader(train, batch_size=tcfg["batch_size"], shuffle=True, generator=gen))

True — In eval/summarize.py, when a run predicts zero positives (tp + fp == 0), metrics() sets precision p to 0.0, which causes f1 to also be 0.0 (2 * 0.0 * r / (0.0 + r) when p + r > 0, or 0.0 when p + r == 0). (eval/summarize.py, metrics: p = tp / (tp + fp) if tp + fp else 0.0 and f1 = 2 * p * r / (p + r) if (p + r) else 0.0)

False — In eval/summarize.py, MACRO pooled precision, recall, F1, and TNR are computed as the unweighted mean across folds of the per-fold pooled metrics (pooled_by_fold), not by calling metrics() on the summed tot (TP, FN, FP, TN) across folds. (eval/summarize.py, main: mp = {k: float(np.mean([pooled_by_fold[f][k] for f in folds])) for k in ("P", "R", "F1", "TNR")})

True — eval/summarize.py sorts variants so that any variant string containing "weighted" appears before variants without "weighted". (eval/summarize.py, main: variants = sorted({r["variant"] for r in rows}, key=lambda v: ("weighted" not in v, v)))

False — The reference_always_infected rows in eval/summarize.py do not train or evaluate a GNN; they derive npos and nneg from the first run (rs[0]) of variants[0] for each fold and set FN = 0 and TN = 0. (eval/summarize.py, main: r0 = by[(variants[0], f)][0], npos = r0["TP"] + r0["FN"]; nneg = r0["FP"] + r0["TN"], and metrics(npos, 0, nneg, 0))

True — eval/summarize.py computes each design's positive-prediction fraction across runs by parsing semicolon-separated name:p entries from r["preds"] in the input run CSVs. (eval/summarize.py, main: for item in r["preds"].split(";"): name, p = item.rsplit(":", 1); cnt[name] += int(p); tot_r[name] += 1)

Part 4. Main Weaknesses (Most Important First)

No validation split, early stopping, or checkpointing against overfitting on tiny training sets (eval/loco.py, train_eval). With only 12 or 18 training graphs per fold and 200 epochs of Adam (lr=0.001, weight_decay=0.0005), training always stops at the final epoch without model selection, contributing to degenerate all-or-nothing or fixed-subset prediction behavior across seeds.

Non-NaN-safe aggregation when denominators for Recall or TNR are zero (eval/summarize.py, metrics and main). metrics() returns float("nan") for R when tp + fn == 0 and for TNR when tn + fp == 0, while main() computes np.mean and np.std over per and run_macro; on any test fold lacking positive or negative examples, this would propagate NaN into per-run means, standard deviations, and macro averages.

Fragile/implicit parsing and sorting assumptions in eval/summarize.py (eval/summarize.py, main). Per-design prediction rates rely on splitting r["preds"] on ";" and ":" (which would break if a design name ever contained ":" or ";"), per-design table ordering splits design names on "-" (n.split("-")[0]), and reference_always_infected reads by[(variants[0], f)][0], assuming all variants share identical test-fold class counts.

Incomplete seed determinism and missing packet artifacts (eval/loco.py, set_seed and main; packet omission). set_seed seeds Python random, numpy, and torch on CPU, but omits CUDA seeding (torch.cuda.manual_seed_all) and deterministic algorithm flags (torch.use_deterministic_algorithms), while data/toy_rtl_dfg.pkl, graph generation scripts, and per-run CSVs are excluded from the packet itself.
