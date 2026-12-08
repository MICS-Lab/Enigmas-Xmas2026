"""Generate the website from data.yaml and the Jinja2 templates in templates/.

Outputs: index.html, script.js, finish_script.js, enigmas/index.html
"""
import hashlib

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined


def sha256(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def clean(answer):
    return str(answer).replace(' ', '')


with open("data.yaml", 'r') as stream:
    data = yaml.safe_load(stream)

enigmas = []
for i, enigma in enumerate(data['enigmas']):
    enigmas.append({
        'description': enigma['description'],
        'hash': sha256(clean(enigma['answer'])),
        # statement PDF, by default 01enigma.pdf, 02enigma.pdf, ...
        'pdf': enigma.get('pdf', f"{i+1:02d}enigma.pdf"),
    })

# Finish code: first 8 hex chars of the hash of all answers concatenated.
# The page only stores the hash of that code.
finish_code = sha256(''.join(clean(e['answer']) for e in data['enigmas']))[:8].upper()
final_hash = sha256(finish_code)

env = Environment(
    loader=FileSystemLoader("templates"),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
)
context = {'enigmas': enigmas, 'final_hash': final_hash}

outputs = {
    "index.html.j2": "index.html",
    "script.js.j2": "script.js",
    "finish_script.js.j2": "finish_script.js",
    "enigmas.html.j2": "enigmas/index.html",
}
for template, output in outputs.items():
    with open(output, 'w') as f:
        f.write(env.get_template(template).render(context))
    print("Wrote", output)
