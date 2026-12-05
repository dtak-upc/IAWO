from rdflib import Namespace, Graph

dmop = Namespace('http://www.e-lico.eu/ontologies/dmo/DMOP/DMOP.owl#')
tb = Namespace('https://w3id.org/iawo//tbox#')
cb = Namespace('https://w3id.org/iawo//cbox#')
ab = Namespace('https://w3id.org/iawo//abox#')
dolce = Namespace('http://ontologydesignpatterns.org/ont/dul/DUL.owl#')
sh = Namespace('http://www.w3.org/ns/shacl#')

def get_graph_IAWO():
    g = Graph()
    g.bind('tb', tb)
    g.bind('cb', cb)
    g.bind('ab', ab)
    g.bind('dmop', dmop)
    g.bind('dolce', dolce)
    return g