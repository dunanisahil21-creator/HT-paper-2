"""Leave-one-circuit-out evaluation for the RTL trojan GNN.

A family becomes a test fold automatically if it has at least one HT-free and
one HT-infected design. The whole family is held out; everything else trains.
Each fold is repeated `repeats` times with seeds base_seed + r. The model after
the final epoch is evaluated; there is no checkpointing or test-set selection.

Usage: python -I eval/loco.py --config configs/rtl_hw2vec.yaml --data data/toy_rtl_dfg.pkl
         --out results/runs_<tag>.csv [--loss ce|weighted_ce] [--pooling topk] [--head_layers 2]
"""
import argparse, csv, os, pickle, random, sys, time
import numpy as np, torch, torch.nn.functional as F, yaml
from torch_geometric.data import Data
from torch_geometric.loader import DataLoader
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from model.gnn import TrojanGNN

POS = 1  # HT-infected


def to_data(rec):
    g = rec["graph"]
    idx = {n: i for i, n in enumerate(g.nodes())}
    x = torch.tensor([g.nodes[n]["x"] for n in g.nodes()], dtype=torch.long)
    ei = torch.tensor([[idx[u], idx[v]] for u, v in g.edges()], dtype=torch.long).t().contiguous()
    return Data(x=x, edge_index=ei, y=torch.tensor([rec["label"]]), name=rec["name"], family=rec["family"])


def testable_families(recs):
    fams = sorted({r["family"] for r in recs})
    return [f for f in fams if {r["label"] for r in recs if r["family"] == f} == {0, 1}]


def set_seed(s):
    random.seed(s); np.random.seed(s); torch.manual_seed(s)


def train_eval(train, test, mcfg, tcfg, seed):
    set_seed(seed)
    model = TrojanGNN(**mcfg)
    opt = torch.optim.Adam(model.parameters(), lr=tcfg["lr"], weight_decay=tcfg["weight_decay"])
    y_tr = np.array([int(d.y) for d in train])
    if tcfg["loss"] == "weighted_ce":   # sklearn 'balanced': n / (n_classes * count_c), as hw2vec
        counts = np.bincount(y_tr, minlength=2)
        weight = torch.tensor(len(y_tr) / (2 * counts), dtype=torch.float)
    elif tcfg["loss"] == "ce":
        weight = None
    else:
        raise ValueError(tcfg["loss"])
    gen = torch.Generator().manual_seed(seed)
    loader = DataLoader(train, batch_size=tcfg["batch_size"], shuffle=True, generator=gen)
    for _ in range(tcfg["epochs"]):
        model.train()
        for b in loader:
            opt.zero_grad()
            loss = F.cross_entropy(model(b.x, b.edge_index, b.batch), b.y, weight=weight)
            loss.backward(); opt.step()
    model.eval()
    b = next(iter(DataLoader(test, batch_size=len(test), shuffle=False)))
    pred = model.predict_proba(b.x, b.edge_index, b.batch).argmax(1).numpy()
    y = b.y.numpy()
    return dict(TP=int(((pred == POS) & (y == POS)).sum()), FN=int(((pred != POS) & (y == POS)).sum()),
                FP=int(((pred == POS) & (y != POS)).sum()), TN=int(((pred != POS) & (y != POS)).sum()),
                preds=";".join(f"{n}:{p}" for n, p in zip(b.name, pred)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True); ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--loss"); ap.add_argument("--pooling"); ap.add_argument("--head_layers", type=int)
    ap.add_argument("--threads", type=int, default=1)
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    cfg = yaml.safe_load(open(a.config))
    mcfg, tcfg, ecfg = cfg["model"], cfg["train"], cfg["eval"]
    if a.loss: tcfg["loss"] = a.loss
    if a.pooling: mcfg["pooling"] = a.pooling
    if a.head_layers: mcfg["head_layers"] = a.head_layers
    recs = pickle.load(open(a.data, "rb"))["records"]
    data = [to_data(r) for r in recs]
    folds = testable_families(recs)
    print(f"config model={mcfg} train={tcfg} eval={ecfg}", flush=True)
    print(f"testable folds: {folds}", flush=True)
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, ["variant", "fold", "run", "seed", "n_train", "n_train_pos", "n_train_neg",
                                "n_test", "TP", "FN", "FP", "TN", "secs", "preds"])
        w.writeheader()
        variant = f"loss={tcfg['loss']},pool={mcfg['pooling']},head={mcfg['head_layers']}"
        for fold in folds:
            train = [d for d in data if d.family != fold]; test = [d for d in data if d.family == fold]
            ntp = sum(int(d.y) for d in train)
            print(f"fold {fold}: train {len(train)} ({ntp} infected, {len(train)-ntp} free), test {len(test)}", flush=True)
            for r in range(ecfg["repeats"]):
                seed = ecfg["base_seed"] + r; t = time.time()
                res = train_eval(train, test, mcfg, tcfg, seed)
                w.writerow(dict(variant=variant, fold=fold, run=r, seed=seed, n_train=len(train), n_train_pos=ntp,
                                n_train_neg=len(train) - ntp, n_test=len(test), secs=round(time.time() - t, 1), **res))
                fh.flush()
                print(f"  {fold} run {r} seed {seed}: TP={res['TP']} FN={res['FN']} FP={res['FP']} TN={res['TN']} ({time.time()-t:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
