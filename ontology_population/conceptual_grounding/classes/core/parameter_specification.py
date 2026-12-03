from typing import Union
from rdflib import URIRef, Literal, Namespace
from urllib.parse import quote

from ontology_population.common import ab


class ParameterSpecification:
    def __init__(self, parameter: URIRef, #this has Parameter type
                 value: Union[URIRef, Literal] = None,
                 namespace: Namespace = ab) -> None:
        super().__init__()
        self.parameter = parameter
        self.value = value
        self.namespace = namespace

        self.url_name = quote(f'{self.parameter.url_name}_{self.value}_specification'.replace(' ', '_').lower(), safe=":/-_")

        self.uri_ref = None