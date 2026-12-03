import random
from rdflib import RDF, RDFS, Literal, Graph

from ontology_population.common import cb, tb, sh, dmop
from ontology_population.conceptual_grounding.classes.core import Implementation, IOSpecTag, OutputIOSpec, InputIOSpec, Component, Parameter, AbstractImplementation, FactorParameter
from ontology_population.conceptual_grounding.classes.python.python_implementation import PythonImplementation
from ontology_population.conceptual_grounding.classes.python.io import python_reader_implementation, python_writer_implementation
from ontology_population.conceptual_grounding.classes.simple.io import data_reader_implementation, data_reader_components, data_writer_implementation, data_writer_component


dataCharactheristicsPath = "./ontology_population/conceptual_grounding/dataCharacteristics.ttl"

random.seed(5734)

def add_operations(cbox):
    operations = [
        cb.SUM,
        cb.SUB,
        cb.MUL,
        cb.DIV,
        cb.POW,
        cb.SQRT,
        cb.EQ,
        cb.NEQ,
        cb.COPY,
    ]

    for o in operations:
        cbox.add((o, RDF.type, tb.Operation))

def add_engines(cbox):
    engines = [
        cb.KNIME,
        cb.Python,
    ]

    for engine in engines:
        cbox.add((engine, RDF.type, tb.Engine))

def add_problems(cbox, problem_dict):
    problems = problem_dict.values()
    for p in problems:
        cbox.add((p, RDF.type, tb.Task))

def add_algorithm(cbox, algorithm_name, problem):
    algorithm = cb.term(algorithm_name)
    cbox.add((algorithm, RDF.type, tb.Algorithm))
    cbox.add((algorithm, RDFS.label, Literal(algorithm_name)))
    cbox.add((algorithm, tb.solves, problem))
    return algorithm
 
def add_partitioning(cbox:Graph):
    inputs = [InputIOSpec(io_tags=[IOSpecTag(cb.isTabularDatasetShapeDatasetShape)])]
    outputs = [OutputIOSpec(io_tags=[IOSpecTag(cb.isTrainDatasetShapeDatasetShape)]), OutputIOSpec(io_tags=[IOSpecTag(cb.isTestDatasetShapeDatasetShape)])]

    algorithm = add_algorithm(cbox, "partition", cb.DataTransformation) 
    implementation = Implementation("Data partition", algorithm, parameters=[], input=inputs, output=outputs)
    abs_implementation = AbstractImplementation("Data partitioners", implementations=[implementation], input=implementation.input, output=implementation.output)
    component = Component("Data partition component", implementation=implementation, transformations=[])

    implementation.add_to_graph(cbox) 
    component.add_to_graph(cbox)

    abs_implementation.add_to_graph(cbox)



    python_impl = PythonImplementation(name=f"PartitioningPython", baseImplementation=implementation, parameters=[],
                                        python_module='sklearn.model_selection', python_dependences=[('scikit-learn', '1.7.2')], python_function='train_test_split',
                                        template='basic_function')
    python_impl.add_to_graph(cbox)

    cbox.add((cb.isTrainDatasetShapeDatasetShape, RDF.type, sh.NodeShape))
    cbox.add((cb.isTrainDatasetShapeDatasetShape, sh.property, cb.isTrainDatasetShape))
    cbox.add((cb.isTrainDatasetShapeDatasetShape, sh.targetClass, dmop.TabularDataset))

    cbox.add((cb.isTestDatasetShapeDatasetShape, RDF.type, sh.NodeShape))
    cbox.add((cb.isTestDatasetShapeDatasetShape, sh.property, cb.isTestDatasetShape))
    cbox.add((cb.isTestDatasetShapeDatasetShape, sh.targetClass, dmop.TabularDataset))


def add_sanitizer(cbox:Graph):
    inputs = [InputIOSpec(io_tags=[IOSpecTag(cb.isTabularDatasetShapeDatasetShape)])]
    outputs = [OutputIOSpec(io_tags=[IOSpecTag(cb.isCategoricalOrNumericPropertyShapeFeatureShape)])]


    transformation_query = f""" 
    DELETE {{

    ?subject ?predicate ?object .
    ?base dmop:hasColumn ?subject .
    
    }}
    WHERE {{
    ?base a dmop:TabularDataset .
    ?base dmop:hasColumn ?subject .
    VALUES ?subject {{ $$COLUMNS_TO_TRANSFORM$$ }}
    OPTIONAL {{ ?subject <http://www.e-lico.eu/ontologies/dmo/DMOP/DMOP.owl#hasDataPrimitiveTypeColumn> ?insVal_1 . }}
    ?subject <http://www.e-lico.eu/ontologies/dmo/DMOP/DMOP.owl#isFeature> true.
    }}
    """

    algorithm = add_algorithm(cbox, "cleaning", cb.DataTransformation)
    implementation = Implementation("Nonstandard column remover", algorithm, parameters=[], input=inputs, output=outputs, transformations= [transformation_query])
    abs_implementation = AbstractImplementation("Column removers", implementations=[implementation], input=implementation.input, output=implementation.output)
    component = Component("Nonstandard column remover component", implementation=implementation, transformations=[])
        
    implementation.add_to_graph(cbox)
    component.add_to_graph(cbox)

    abs_implementation.add_to_graph(cbox)

    python_impl = PythonImplementation(name=f"ColumnRemoverPython", baseImplementation=implementation, parameters=[],
                                        python_module='pandas', python_dependences=[('pandas', '3.0.2')], python_function='',
                                        template='column_remover')
    python_impl.add_to_graph(cbox)



def add_io(cbox:Graph):
    data_reader_implementation.add_to_graph(cbox)

    for reader in data_reader_components:
        reader.add_to_graph(cbox)

    data_writer_implementation.add_to_graph(cbox)
    data_writer_component.add_to_graph(cbox)

    python_reader_implementation.add_to_graph(cbox)
    python_writer_implementation.add_to_graph(cbox)
    

def add_datasets(cbox):
    cbox.add((dmop.TabularDataset, RDF.type, tb.Dataset))

    cbox.add((dmop.TensorDataset, RDF.type, tb.Dataset))

    cbox.add((dmop.Column, RDF.type, tb.Column))


def add_dataCharacteristics(cbox):
    common_graph = Graph().parse(dataCharactheristicsPath, format="turtle")
    cbox += common_graph
