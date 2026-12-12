"""DFG generation and node normalization, vendored from the authors' hw2vec
(https://github.com/AICPS/hw2vec, MIT License, Copyright (c) 2021 louisccc):
DFGGenerator.process and DataProcessor.normalize (DFG branch) in hw2vec/hw2graph.py.
Logic is unchanged; torch-dependent imports were dropped so graphs can be built
without PyTorch. Output: networkx.DiGraph with integer node attribute 'x'
(index into DFG_TYPES), edges pointing from outputs toward inputs."""
import networkx as nx
from pyverilog.dataflow.dataflow_analyzer import VerilogDataflowAnalyzer
from pyverilog.dataflow.optimizer import VerilogDataflowOptimizer
from pyverilog.dataflow.graphgen import VerilogGraphGenerator

DFG_TYPES = ['concat','input','unand','unor','uxor','signal','uand','ulnot','uxnor','numeric','partselect',
             'and','unot','branch','or','uor','output','plus','eq','minus','xor','lor','noteq','land',
             'greatereq','greaterthan','sll','lessthan','times','srl','pointer','mod','divide','sra','sla',
             'xnor','lesseq']
TYPE2IDX = {t: i for i, t in enumerate(DFG_TYPES)}

def verilog_to_dfg(verilog_file, top="top"):
    da = VerilogDataflowAnalyzer(verilog_file, top)
    da.generate()
    binddict = da.getBinddict(); terms = da.getTerms()
    opt = VerilogDataflowOptimizer(terms, binddict)
    opt.resolveConstant()
    gg = VerilogGraphGenerator(top, terms, binddict, opt.getResolvedTerms(),
                               opt.getResolvedBinddict(), opt.getConstlist(), './seperate_modules.pdf')
    signals = [str(b) for b in gg.binddict]
    for s in sorted(signals, key=str.casefold):
        gg.generate(s, walk=False)
    label_to_node = {}
    for node in gg.graph.nodes():
        if gg.graph.in_degree(node) == 0:
            label = node.attr['label'] if node.attr['label'] != '\\N' else str(node)
            label_to_node[label] = node
    for node in list(gg.graph.nodes()):
        label = node.attr['label'] if node.attr['label'] != '\\N' else str(node)
        if '_' in label and label.replace('_', '.') in label_to_node:
            parents = gg.graph.predecessors(node)
            gg.graph.delete_node(node)
            for p in parents:
                gg.graph.add_edge(p, label_to_node[label.replace('_', '.')])
    g = nx.DiGraph()
    for node in gg.graph.nodes():
        g.add_node(node.name)
        for child in gg.graph.successors(node):
            g.add_edge(node.name, child.name)
    return g

def normalize(g):
    indeg = dict(g.in_degree()); outdeg = dict(g.out_degree())
    for n in g.nodes():
        name = n[:n.index('_graphrename')] if '_graphrename' in n else n
        if "'d" in name or "'b" in name or "'o" in name or "'h" in name: t = "numeric"
        elif indeg[n] == 0: t = "output"
        elif outdeg[n] == 0: t = "input"
        elif '.' in name or '_' in name: t = "signal"
        else: t = name.lower()
        if t not in TYPE2IDX:
            raise ValueError(f"node type {t!r} not in hw2vec DFG vocabulary")
        g.nodes[n]['x'] = TYPE2IDX[t]
    return g
