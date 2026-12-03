from pathlib import Path
import random
import json
from rdflib import RDF, RDFS, Literal, Graph, SH, XSD


from ontology_population.common import tb, cb
from ontology_population.conceptual_grounding.classes.core import Implementation, IOSpecTag, OutputIOSpec, InputIOSpec, Component, Parameter, AbstractImplementation, FactorParameter
from ontology_population.conceptual_grounding.classes.python.python_implementation import PythonImplementation
from ontology_population.conceptual_grounding.classes.python.python_parameter import PythonTextParameter

custom_parameters = {}
custom_python_parameters = {}

shapesPath = Path("./ontology_population/operationalization/llm_output/processed_output")

with open('./ontology_population/operationalization/sklearn_miner.json') as f:
    sklearn_components = json.load(f)

random.seed(5734)

def add_algorithm(cbox, algorithm_name, problem):
    algorithm = cb.term(algorithm_name)
    cbox.add((algorithm, RDF.type, tb.Algorithm))
    cbox.add((algorithm, RDFS.label, Literal(algorithm_name)))
    cbox.add((algorithm, tb.solves, problem))
    return algorithm

def get_shape_injected(shapePath: Path):
    shapeGraph = Graph().parse(shapePath)
    shapeGraph.add((cb.term(shapePath.stem), RDF.type, tb.DataCharacteristic))
    return shapeGraph

def getIOPorts(cbox:Graph, component, input_ports=True):
    port_type = "input" if input_ports else "output"
    ports = []
    model_ports = []
    is_model_port = False
    for port in Path(component/port_type).iterdir():
        iotags = []
        for element in port.iterdir(): 
                
                if element.suffix == '.ttl':
                    shape = element
                    if (cb.term(shape.stem), RDF.type, SH.NodeShape) not in cbox:
                        #print(cb.term(shape.stem), RDF.type, SH.NodeShape)
                        newshape = get_shape_injected(shape)
                        if not newshape is None:
                            cbox += newshape
 
                    iotags.append(IOSpecTag(cb.term(shape.stem)))
                    if (cb.term(shape.stem), RDF.type, tb.ModelTag) in cbox: 
                        is_model_port = True #on coincidence is enough to consider a port of model type    
                           
        if is_model_port:
            model_ports.append(InputIOSpec(iotags)) if input_ports else model_ports.append(OutputIOSpec(iotags))
            is_model_port=False
        else:
            ports.append(InputIOSpec(iotags)) if input_ports else ports.append(OutputIOSpec(iotags))
            
    return ports, model_ports

def get_transformations(component):
    port_type = "output"
    transf = []
    for port in Path(component/port_type).iterdir():
        for element in port.iterdir():
            if element.suffix == '.sparql':
                transf.append(element.read_text())
    return transf


def add_components (cbox:Graph, problem_dict):
    #manual_path = Path("./auto_populator/manual/")
    abstract_impls = {}
    components = []


    for iterator in (shapesPath.iterdir(),[]):
        for component in iterator:
            components.append(component)


    for component in components:
        print("Generating", component.name)

        component_type = sklearn_components[component.name]["estimator_type"]
        problem = problem_dict[component_type]
        needs_applier = True 
        is_transformer = component_type == 'transformer'
        module = sklearn_components[component.name]["module"]
        function = sklearn_components[component.name]["name"]

        
        inputs, model_inputs = getIOPorts(cbox, component, input_ports=True)
        outputs, model_outputs = getIOPorts(cbox, component, input_ports=False)

        implementation_type= tb.LearnerImplementation if needs_applier  else tb.Implementation


        algorithm = add_algorithm(cbox, component.name, problem)
        implementation = Implementation(name=component.name, algorithm=algorithm, parameters=[
            Parameter("Target Class column", XSD.string, default_value="$$LABEL_CATEGORICAL$$"),
            *custom_parameters.get(component.name, [])
        ], 
        input=inputs, output = model_outputs + outputs if needs_applier else outputs, implementation_type=implementation_type, transformations = get_transformations(component))
        impl_component = Component(name=implementation.name+" Component", implementation=implementation, transformations=[])
        
        implementation.add_to_graph(cbox)
        impl_component.add_to_graph(cbox)

        #Dict for generating abstract implementations by grouping implementations with the same input and output data specs
        for output in outputs:
            key =frozenset([frozenset([hash(i) for i in inputs]),hash(output)])
            if key in abstract_impls:
                abstract_impls[key]['implementations'].append(implementation)
            else:
                abstract_impls[key] = {
                    'implementations':[implementation],
                    'output': [output]
                }

        if needs_applier:
            if is_transformer:
                python_template = 'sklearn_train_transform'
            else:
                python_template = "sklearn_train"
        else:
            python_template = "basic_sklearn_fittransform_function"


        python_impl = PythonImplementation(name=f"{component.name}Python", baseImplementation=implementation, parameters=[
                PythonTextParameter(key="Target", 
                                    base_parameter= next((param for param in implementation.parameters.keys() if param.label == 'Target Class column'),None),
                                    default_value="target", control_parameter=True),
                *custom_python_parameters.get(component.name, [])
        ],python_module=f'sklearn.{module}', python_dependences=[('scikit-learn', '1.7.2')], python_function=function, template=python_template)
        python_impl.add_to_graph(cbox)


        if needs_applier:
            applier_model_inputs = [InputIOSpec(m.specs) for m in model_outputs] 
            applier_data_inputs = inputs

            applier_implementation = Implementation(name=component.name+" Applier", algorithm=algorithm, parameters=[], input=applier_model_inputs+applier_data_inputs, 
                                                    output = outputs if is_transformer else [OutputIOSpec([IOSpecTag(cb.isTabularDatasetShapeDatasetShape)])], 
                                                    implementation_type=tb.ApplierImplementation, counterpart=implementation)
            appl_component = Component(name=component.name+" Applier Component", implementation=applier_implementation, transformations=[], counterpart=impl_component) 
            
            
            applier_implementation.add_to_graph(cbox) 
            appl_component.add_to_graph(cbox)
            implementation.add_counterpart_relationship(cbox)
            applier_implementation.add_counterpart_relationship(cbox)
            impl_component.add_counterpart_relationship(cbox)
            appl_component.add_counterpart_relationship(cbox)

            if is_transformer:
                applier_template = 'sklearn_test_transform'
            else:
                applier_template = 'sklearn_predict'

            python_impl = PythonImplementation(name=f"{component.name}TestPython", baseImplementation=applier_implementation, parameters=[],
                                            python_module='sklearn', python_dependences=[('scikit-learn', '1.7.2')], python_function=function, template=applier_template)
            python_impl.add_to_graph(cbox)

        #Generate abstract implementations
        for key, values in abstract_impls.items():
        
            implementations = values['implementations']
            assert len(implementations) > 0
            impl:Implementation = implementations[0]
            inputs = impl.input
            print(inputs)
            outputs = values['output']
            name = str(hash(key))+ "_" + impl.name + " Aggregation"
            abs = AbstractImplementation(name=name,implementations=implementations, input=inputs, output=outputs)
            abs.add_to_graph(cbox)