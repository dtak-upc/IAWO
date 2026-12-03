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


## Directory and File Descriptions

### `evaluation/`

Contains the scripts and data used to evaluate the ontology.

- `auto_population/`: Contains the materials related to the auto-population methodology.
    - `data/`: Contains sampled data characteristics used to compute precision and recall metrics.
    - `latex_plot_generator.py`: Generates plots from the evaluation results.
    - `metric_computer.py`: Computes the number of false positives (FP), false negatives (FN), and true positives (TP), as well as precision and recall.
    - `metrics_dag.csv` and `metrics_llm.csv`: Store the outputs of `metric_computer.py`, corresponding to the metrics obtained using prompting with and without source-code information, respectively.
    - `sklearn_miner_sampled.json`: Contains the sampled scikit-learn components considered in the evaluation.
    - `sklearn_sampler.py`: Generates a representative random sample of scikit-learn components.

- `I2WG/`: Contains the materials related to the validation of IAWO using I2WG.
    - `data/`: Contains different subsets of the Autos dataset, corresponding to different levels of data complexity.
    - `intent/`: Contains different intent constraints, corresponding to different levels of intent specificity.
    - `latex_plot_generator.py`: Generates the plots used to present the evaluation results.

### `ontology_population/`

Contains the scripts required to populate the IAWO ontology.

- `conceptual_grounding/`: Contains the materials related to the conceptual grounding phase.
    - `classes/`: Contains utility scripts supporting ontology class instantiation.
    - `conceptual_grounding.py`: Implements the functions required to populate the ontology concepts associated with this phase.
    - `dataCharacteristics.ttl`: Defines the data characteristics used in the ontology.

- `operationalization/`: Contains the materials related to the operationalization phase.
    - `llm_input/`: Contains the scripts and resources used to define and generate prompts for the LLM.
    - `llm_output/`: Contains the LLM-generated results and the scripts required to post-process them.
    - `operationalization.py`: Implements the functions required to populate the ontology concepts associated with this phase.
    - `sklearn_miner.json`: Stores information about scikit-learn components extracted from its API.
    - `sklearn_miner.py`: Extracts information from the scikit-learn API and generates `sklearn_miner.json`.

- `common.py`: Provides general-purpose utility functions shared across the project.
- `ontology_populator.py`: Main entry point for populating the IAWO ontology. It executes both the conceptual grounding and operationalization phases.

### Root Files

- `TBOX.ttl`: Defines the TBox of IAWO.
- `CBOX.ttl`: Defines the CBox of IAWO.
- `requirements.txt`: Lists the Python dependencies required to run the project.
- `README.md`: Provides project documentation, installation instructions, and usage examples.

## Installation

Install the required Python dependencies using `requirements.txt`:

```shell
pip install -r requirements.txt
```

## Ontology Population

The ontology population process consists of the following steps:

1. **Extract information from the scikit-learn API.**

   ```shell
   python -m ontology_population.operationalization.sklearn_miner
   ```

2. **Generate LLM prompts to obtain data characteristics for each algorithm.**

   ```shell
   python -m ontology_population.operationalization.llm_input.prompt_generator
   ```

3. **Post-process the LLM-generated data characteristics.**

   ```shell
   python -m ontology_population.operationalization.llm_output.llm_output_processer
   ```

4. **Populate the ontology.**

   ```shell
   python -m ontology_population.ontology_populator
   ```

## Reproducing the Experiments

### Auto-Population Evaluation

1. **Generate a random sample of scikit-learn components.**

   ```shell
   python -m evaluation.auto_population.sklearn_sampler
   ```

2. **Manually specify the data characteristics of the sampled components.**

3. **Generate data characteristics using an LLM, with and without DAG information.**

   ```shell
   python -m evaluation.auto_population.prompt_generator
   ```

4. **Compute the evaluation metrics.**

   ```shell
   python -m evaluation.auto_population.metric_computer
   ```

5. **Generate the evaluation plots.**

   ```shell
   python -m evaluation.auto_population.latex_plot_generation
   ```

### I2WG Evaluation

Generate the plots used to present the I2WG evaluation results:

```shell
python -m evaluation.I2WG.latex_plot_generator
```

The I2WG source code is available [here](https://github.com/dtak-upc/Intents2Workflows).
