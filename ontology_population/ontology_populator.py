import sys

from ontology_population.common import cb, get_graph_IAWO
from rdflib import URIRef, RDF, OWL, RDFS, Literal, Graph

import ontology_population.conceptual_grounding.conceptual_grounding as conceptual_grounding
import ontology_population.operationalization.operationalization as operationalization

problem_dict={
    "transformer": cb.DataTransformation,
    "classifier": cb.Classification,
    "cluster": cb.Clustering,
    "regressor": cb.Regression
}

def init_cbox() -> Graph:
    cbox = get_graph_IAWO()

    cbox.add((URIRef(str(cb)), RDF.type, OWL.Ontology))
    cbox.add((URIRef(str(cb)), RDFS.label, Literal("IAWO Ontology CBox")))

    return cbox

def main(dest='./CBOX.ttl'):

    print("Executing conceptual grounding")

    cbox = init_cbox()
    conceptual_grounding.add_operations(cbox)
    conceptual_grounding.add_engines(cbox)
    conceptual_grounding.add_problems(cbox, problem_dict)
    conceptual_grounding.add_dataCharacteristics(cbox)
    conceptual_grounding.add_partitioning(cbox)
    conceptual_grounding.add_sanitizer(cbox)
    conceptual_grounding.add_io(cbox)
    conceptual_grounding.add_datasets(cbox)

    print("Executing operationalization")
    
    operationalization.add_components(cbox, problem_dict)
    
    cbox.serialize(dest, format='turtle')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        main(sys.argv[1])
    else:
        main()