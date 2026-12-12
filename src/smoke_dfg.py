import sys, os, time, collections, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hw2vec_dfg import verilog_to_dfg, normalize, DFG_TYPES
for src in sys.argv[1:]:
    wd = tempfile.mkdtemp(dir='/home/claude/repro/work'); shutil.copy(src, wd + '/topModule.v')
    cwd = os.getcwd(); os.chdir(wd); t = time.time()
    try:
        g = normalize(verilog_to_dfg('topModule.v'))
        c = collections.Counter(DFG_TYPES[d['x']] for _, d in g.nodes(data=True))
        print(src.split('/')[-2], g.number_of_nodes(), g.number_of_edges(), f"{time.time()-t:.1f}s", dict(c.most_common(5)))
    except Exception as e:
        print(src.split('/')[-2], 'FAILED', type(e).__name__, str(e)[:150])
    os.chdir(cwd)
