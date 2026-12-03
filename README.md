# IAWO: Intent-Based Analytics Workflow Ontology
IAWO, an Intent-based Analytics Workflow Ontology. IAWO builds on top of the DMOP ontology, defining input and output requirements of data processing components using the Shapes Constraint
Language (SHACL), a W3C-recommended language
for defining and validating structural and semantic con-
straints on RDF graphs. This further facilitates automatic
verification of whether a data product (i.e., either an input
or an intermediate data result), whose characteristics are
represented as a knowledge graph, conforms to a given set
of input and output requirements.

## Project Structure

The project is organized into several packages, each responsible for a specific part of the implementation.

```text
IAWO/
│
├── evaluation/
│   ├── auto_population/
│   │   ├── data/
│   │   ├── latex_plot_generator.py
│   │   ├── metric_computer.py
│   │   ├── metrics_dag.csv
│   │   ├── metrics_llm.csv
│   │   ├── sklearn_miner_sampled.json
│   │   └── sklearn_sampler.py
│   │ 
│   └── I2WG/
│       ├── data/
│       ├── intent/
│       └── latex_plot_generator.py
│
├── ontology_population/
│   ├── conceptual_grounding/
│   │   ├── classes/
│   │   ├── conceptual_grounding.py
│   │   └── data_charactheristics.ttl
│   │ 
│   ├── operationalization/
│   │   ├── llm_input/
│   │   ├── llm_output/
│   │   ├── operationalization.py
│   │   ├── sklearn_miner.json
│   │   └── sklearn_miner.py
│   │ 
│   ├── common.py
│   └── ontology_populator.py
│
│
├── TBOX.ttl
├── CBOX.ttl
├── requirements.txt
└── README.md
```

### Directory and File Descriptions

### `evaluation/`

Contains the scripts and data used for ontology evaluation.

- `auto_population/`: Contains the materials for auto_population methodology.
    - `data/`: Sampled data charactheristics used to compute Precision and Recall metrics
    - `latex_plot_generator.py`: Generates significant plots given a set of data.
    - `metric_computer.py`: Computes FN, FP, TP, precision and recall for a given set of data.
    - `metrics_dag.csv` and `metrics_llm.csv`: The outputs of `metric_computer.py`, corresponding to the metrics computed for prompting with and without source code respectively.
    -  `sklearn_miner_sampled.json`: The sklearn components considered on the analysis.
    - `sklearn_sampler.py`: Creates a representative random sample from sklearn components.

- `I2WG/`: Contains the materials related to IAWO validation using I2WG
    - `data/`: Contains multiple subset of Autos dataset, correspondig to the data complexity dimension.
    - `intent/`: Contains different intent constrains, correspondig to different levels of intent specificity dimension.
    - `latex_plot_generator.py`: Generates relevant plots for the evaluation.

### `ontology_population/`

Contains the scripts required to populate IAWO

- `conceptual_grounding/`: Contain the materials related to conceptual grounding phase.
    - `classes/`: Support utility scripts for class instantiation.
    - `conceptual_grounding.py`: Functions to populate the concepts of the ontology related to this phase.
    - `dataCharacteristics.ttl`: Data characteristics definition.

- `operationalization/`: Contain the materials related to operationalization phase.
    - `llm_input/`: Materials to define the LLM prompts.
    - `llm_input/`: Contains the LLM results and postprocessing scripts.
    - `operationalization.py`: Functions to populate the concepts of the ontology related to this phase.
    - `sklearn_miner.json`: Information of sklearn components extracted from its API.
    - `sklearn_miner.py`: Script that generates `sklearn_miner.json`.
- `common.py`: General utility methods.
- `ontology_populator.py`: Main script for populating IAWO ontology. Executes both conceptual grounding and operationalization phase.


### Root Files

- `TBOX.ttl`: IAWO's TBOX.
- `CBOX.ttl`: IAWO's CBOX.
- `requirements.txt`: Lists the Python dependencies required to run the project.
- `README.md`: Provides project documentation, installation instructions, and usage examples.

## Install python dependecies
Use the `requirements.txt`file to install the required python dependecies:
```{shell}
pip install -r requirements.txt
```


## How to populate ontology

1. Extract information from sklearn API
```{shell}
python -m ontology_population.operationalization.sklearn_miner
```

2. Promt to LLM to obtain shapes
```{shell}
python -m ontology_population.operationalization.llm_input.prompt_generator
```

3. Postprocess the obtained shapes
```{shell}
python -m ontology_population.operationalization.llm_output.llm_output_processer
```

4. Populate ontology
```{shell}
python -m ontology_population.ontology_populator
```

## Recreate experiments

### Auto population
1. Get a random sample of sklearn components
```{shell}
python -m evaluation.auto_population.sklearn_sampler
```
2. Manually specify its data characteristics
3. Promt LLM for the automatic data characteristic generation (with and withoud DAG)
```{shell}
python -m evaluation.auto_population.prompt_generator
```
4. Extract metrics
```{shell}
python -m evaluation.auto_population.metric_computer
```
5. Generate plots
```{shell}
python -m evaluation.auto_population.latex_plot_generation
```

### I2WG evaluation
1. Generate plots
```{shell}
python -m evaluation.I2WG.latex_plot_generator
```

I2WG source code is available [here](https://github.com/dtak-upc/Intents2Workflows).