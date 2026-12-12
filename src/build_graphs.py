"""Build hw2vec-normalized DFGs for every <root>/<TjFree|TjIn>/<design>/topModule.v.
Usage: python -I build_graphs.py <dataset_root> <out_pickle>"""
import sys, os, pickle, shutil, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hw2vec_dfg import verilog_to_dfg, normalize
FAMILY = lambda d: d.split('-')[0]
root, out = sys.argv[1], sys.argv[2]
recs, fails = [], []
for lab_dir, label in (('TjFree', 0), ('TjIn', 1)):
    for d in sorted(os.listdir(os.path.join(root, lab_dir))):
        src = os.path.join(root, lab_dir, d, 'topModule.v')
        wd = tempfile.mkdtemp(dir='/home/claude/repro/work'); shutil.copy(src, wd + '/topModule.v')
        cwd = os.getcwd(); os.chdir(wd); t = time.time()
        try:
            g = normalize(verilog_to_dfg('topModule.v'))
            recs.append(dict(name=d, family=FAMILY(d), label=label, level='RTL', graph=g, secs=time.time()-t))
        except Exception as e:
            fails.append((d, f"{type(e).__name__}: {str(e)[:200]}"))
        os.chdir(cwd); shutil.rmtree(wd)
pickle.dump(dict(records=recs, failures=fails), open(out, 'wb'))
for r in recs: print(r['name'], r['family'], r['label'], r['graph'].number_of_nodes(), r['graph'].number_of_edges(), f"{r['secs']:.1f}s")
print('FAILURES:', fails)
