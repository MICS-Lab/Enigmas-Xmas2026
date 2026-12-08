"""Generate the website from data.yaml and the Jinja2 templates in templates/.

Outputs:
    index.html, script.js, finish_script.js, enigmas/index.html  (website)
    qrcode.svg, qrcode.png                                       (QR code of the website)
    print/MICS-XmasEvent-Codes.tex                               (printable sheet, see compile_pdfs.sh)
"""
import hashlib
import os

import segno
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined


def sha256(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def clean(answer):
    return str(answer).replace(' ', '')


def write(path, content):
    with open(path, 'w') as f:
        f.write(content)
    print("Wrote", path)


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
    # PNG version, made by compile_pdfs.sh
    enigmas[-1]['png'] = enigmas[-1]['pdf'].removesuffix('.pdf') + '.png'

# Finish code: first 8 hex chars of the hash of all answers concatenated.
# The page only stores the hash of that code.
finish_code = sha256(''.join(clean(e['answer']) for e in data['enigmas']))[:8].upper()
final_hash = sha256(finish_code)

context = {'url': data['url'], 'enigmas': enigmas, 'final_hash': final_hash}


################################ website ################################

env = Environment(
    loader=FileSystemLoader("templates"),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
)
outputs = {
    "index.html.j2": "index.html",
    "script.js.j2": "script.js",
    "finish_script.js.j2": "finish_script.js",
    "enigmas.html.j2": "enigmas/index.html",
}
for template, output in outputs.items():
    write(output, env.get_template(template).render(context))


################################ QR code ################################

qr = segno.make(data['url'], error='m')
qr.save("qrcode.svg", scale=10)
qr.save("qrcode.png", scale=10)
print("Wrote qrcode.svg, qrcode.png")


################################ printable sheet ################################

# LaTeX uses { } and % a lot, so this template uses << var >> and <% block %>.
tex_env = Environment(
    loader=FileSystemLoader("templates"),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
    variable_start_string='<<', variable_end_string='>>',
    block_start_string='<%', block_end_string='%>',
    comment_start_string='<#', comment_end_string='#>',
)
os.makedirs("print", exist_ok=True)
write("print/MICS-XmasEvent-Codes.tex", tex_env.get_template("codes.tex.j2").render(context))
