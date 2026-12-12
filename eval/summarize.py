"""Aggregate LOCO run files into results/metrics.csv and the numeric tables for results/summary.md.

Conventions
- Positive class = HT-infected.
- Pooled: TP/FN/FP/TN summed over the 20 runs of a fold, then P, R, F1, TNR computed once.
- Per-run: P, R, F1, TNR computed for each run, then mean and sample std (ddof=1) over runs.
  When a run predicts no positives, its precision (and F1) is set to 0 (sklearn zero_division=0);
  the number of such runs is reported.
- Macro: unweighted mean over folds. Pooled macro = mean of the per-fold pooled metrics.
  Per-run macro = for run r, mean of the fold metrics of run r; then mean and std over r.
- Reference row (not a trained model): always predict HT-infected.

Usage: python -I eval/summarize.py results/runs_weighted_ce.csv results/runs_ce.csv --data data/toy_rtl_dfg.pkl --out_csv results/metrics.csv --out_md results/tables.md
"""
import argparse, csv, collections
import numpy as np


def metrics(tp, fn, fp, tn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    tnr = tn / (tn + fp) if tn + fp else float("nan")
    return dict(P=p, R=r, F1=f1, TNR=tnr)


def load(paths):
    rows = []
    for p in paths:
        with open(p) as fh:
            for r in csv.DictReader(fh):
                for k in ("run", "seed", "n_train", "n_train_pos", "n_train_neg", "n_test", "TP", "FN", "FP", "TN"):
                    r[k] = int(r[k])
                rows.append(r)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+"); ap.add_argument("--out_csv", required=True); ap.add_argument("--out_md", required=True); ap.add_argument("--data", required=True)
    a = ap.parse_args()
    rows = load(a.runs)
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["variant"], r["fold"])].append(r)
    variants = sorted({r["variant"] for r in rows}, key=lambda v: ("weighted" not in v, v))
    folds = sorted({r["fold"] for r in rows})
    out, md = [], []
    for v in variants:
        md.append(f"\n### Variant: {v}\n")
        md.append("| Fold | Agg. | TP | FN | FP | TN | Precision | Recall | F1 | TNR |")
        md.append("|---|---|---|---|---|---|---|---|---|---|")
        pooled_by_fold, runs_by_fold = {}, {}
        for f in folds:
            rs = sorted(by[(v, f)], key=lambda r: r["run"])
            c = {k: sum(r[k] for r in rs) for k in ("TP", "FN", "FP", "TN")}
            pm = metrics(**{k.lower(): c[k] for k in c})
            pooled_by_fold[f] = pm
            per = [metrics(r["TP"], r["FN"], r["FP"], r["TN"]) for r in rs]
            runs_by_fold[f] = per
            no_pos = sum(1 for r in rs if r["TP"] + r["FP"] == 0)
            out.append(dict(variant=v, fold=f, aggregation="pooled", n_runs=len(rs), n_train=rs[0]["n_train"],
                            n_test=rs[0]["n_test"], **c, **{k: round(x, 4) for k, x in pm.items()},
                            runs_no_positive_pred=no_pos))
            mean = {k: float(np.mean([m[k] for m in per])) for k in pm}
            std = {k: float(np.std([m[k] for m in per], ddof=1)) for k in pm}
            cm = {k: float(np.mean([r[k] for r in rs])) for k in c}
            out.append(dict(variant=v, fold=f, aggregation="per_run_mean", n_runs=len(rs), n_train=rs[0]["n_train"],
                            n_test=rs[0]["n_test"], **{k: round(x, 2) for k, x in cm.items()},
                            **{k: round(x, 4) for k, x in mean.items()}, **{k + "_std": round(std[k], 4) for k in std},
                            runs_no_positive_pred=no_pos))
            md.append(f"| {f} | pooled (20 runs) | {c['TP']} | {c['FN']} | {c['FP']} | {c['TN']} | "
                      + " | ".join(f"{pm[k]*100:.1f}%" for k in ("P", "R", "F1", "TNR")) + " |")
            md.append(f"| {f} | mean ± std | {cm['TP']:.2f} | {cm['FN']:.2f} | {cm['FP']:.2f} | {cm['TN']:.2f} | "
                      + " | ".join(f"{mean[k]*100:.1f} ± {std[k]*100:.1f}%" for k in ("P", "R", "F1", "TNR")) + " |")
        # macro
        mp = {k: float(np.mean([pooled_by_fold[f][k] for f in folds])) for k in ("P", "R", "F1", "TNR")}
        n = min(len(runs_by_fold[f]) for f in folds)
        run_macro = [{k: float(np.mean([runs_by_fold[f][i][k] for f in folds])) for k in mp} for i in range(n)]
        mm = {k: float(np.mean([m[k] for m in run_macro])) for k in mp}
        ms = {k: float(np.std([m[k] for m in run_macro], ddof=1)) for k in mp}
        tot = {k: sum(r[k] for f in folds for r in by[(v, f)]) for k in ("TP", "FN", "FP", "TN")}
        out.append(dict(variant=v, fold="MACRO", aggregation="pooled", n_runs=n, **tot, **{k: round(x, 4) for k, x in mp.items()}))
        out.append(dict(variant=v, fold="MACRO", aggregation="per_run_mean", n_runs=n, **{k: round(x, 4) for k, x in mm.items()},
                        **{k + "_std": round(ms[k], 4) for k in ms}))
        md.append(f"| **Macro** | pooled | {tot['TP']}* | {tot['FN']}* | {tot['FP']}* | {tot['TN']}* | "
                  + " | ".join(f"{mp[k]*100:.1f}%" for k in ("P", "R", "F1", "TNR")) + " |")
        md.append(f"| **Macro** | mean ± std | | | | | "
                  + " | ".join(f"{mm[k]*100:.1f} ± {ms[k]*100:.1f}%" for k in ("P", "R", "F1", "TNR")) + " |")
    # reference: always predict infected
    md.append("\n### Reference (no model): always predict HT-infected\n")
    md.append("| Fold | TP | FN | FP | TN | Precision | Recall | F1 | TNR |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    refs = []
    for f in folds:
        r0 = by[(variants[0], f)][0]
        npos = r0["TP"] + r0["FN"]; nneg = r0["FP"] + r0["TN"]
        m = metrics(npos, 0, nneg, 0); refs.append(m)
        out.append(dict(variant="reference_always_infected", fold=f, aggregation="per_design", n_test=npos + nneg,
                        TP=npos, FN=0, FP=nneg, TN=0, **{k: round(x, 4) for k, x in m.items()}))
        md.append(f"| {f} | {npos} | 0 | {nneg} | 0 | " + " | ".join(f"{m[k]*100:.1f}%" for k in ("P", "R", "F1", "TNR")) + " |")
    rm = {k: float(np.mean([m[k] for m in refs])) for k in ("P", "R", "F1", "TNR")}
    out.append(dict(variant="reference_always_infected", fold="MACRO", aggregation="per_design", **{k: round(x, 4) for k, x in rm.items()}))
    md.append("| **Macro** | | | | | " + " | ".join(f"{rm[k]*100:.1f}%" for k in ("P", "R", "F1", "TNR")) + " |")
    # per-design positive-prediction rate
    md.append("\n### Per-design: fraction of the 20 runs that flagged the design as HT-infected\n")
    md.append("| Design | Label | " + " | ".join(variants) + " |")
    md.append("|---|---|" + "---|" * len(variants))
    rate = collections.defaultdict(dict); label = {}
    for v in variants:
        cnt = collections.Counter(); tot_r = collections.Counter()
        for r in rows:
            if r["variant"] != v: continue
            for item in r["preds"].split(";"):
                name, p = item.rsplit(":", 1)
                cnt[name] += int(p); tot_r[name] += 1
        for name in tot_r:
            rate[name][v] = cnt[name] / tot_r[name]
    import pickle
    for rec in pickle.load(open(a.data, "rb"))["records"]:
        label[rec["name"]] = "HT-infected" if rec["label"] == 1 else "HT-free"
    for name in sorted(rate, key=lambda n: (n.split("-")[0], label[n] == "HT-infected", n)):
        md.append(f"| {name} | {label[name]} | " + " | ".join(f"{rate[name].get(v, float('nan'))*20:.0f}/20" for v in variants) + " |")
    keys = ["variant", "fold", "aggregation", "n_runs", "n_train", "n_test", "TP", "FN", "FP", "TN", "P", "R", "F1", "TNR",
            "P_std", "R_std", "F1_std", "TNR_std", "runs_no_positive_pred"]
    with open(a.out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, keys); w.writeheader()
        for r in out: w.writerow(r)
    open(a.out_md, "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
