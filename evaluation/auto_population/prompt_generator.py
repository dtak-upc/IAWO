import jinja2
import json
import pyperclip
import inspect
import sklearn
import importlib

print(sklearn.__all__)

root_modules_to_check = sklearn.__all__ + ["feature_extraction.text"]

print(root_modules_to_check)

def get_sklearn_module(module_name:str):

    for root_module_name in root_modules_to_check:
        try:
            module = importlib.import_module(
                f"sklearn.{root_module_name}"
            )
            obj = getattr(module, module_name, None)

            if obj is not None:
                return obj

        except (ImportError, AttributeError, TypeError):
            continue

environment = jinja2.Environment(loader=jinja2.FileSystemLoader(["./ontology_population/operationalization/llm_input"]))

prompt_template = environment.get_template('prompt.txt.jinja')

with open('./evaluation/auto_population/sklearn_miner_sampled.json') as f:
    impls = json.load(f)

ids = set(impls.keys())
ids = sorted(ids)

for k in ids:
    text = prompt_template.render(algorithm=k)
    module = get_sklearn_module(k)
    source = inspect.getsource(module)
    pyperclip.copy(text+source)
    input(k)