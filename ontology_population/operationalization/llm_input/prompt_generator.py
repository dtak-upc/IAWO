import jinja2
import json
import pyperclip

environment = jinja2.Environment(loader=jinja2.FileSystemLoader(["./ontology_population/operationalization/llm_input"]))

prompt_template = environment.get_template('prompt.txt.jinja')

with open('./sklearn_miner.json') as f:
    impls = json.load(f)

ids = set(impls.keys())
ids = sorted(ids)

for k in ids:
    text = prompt_template.render(algorithm=k)
    pyperclip.copy(text)
    input(k)