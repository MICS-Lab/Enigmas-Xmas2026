"""Generate the website from data.yaml and the Jinja2 templates in templates/.

Outputs:
    index.html, script.js, enigmas/index.html                    (website)
    qrcode.svg, qrcode.png                                       (QR code of the website)
    print/MICS-XmasEvent-Codes.tex                               (printable QR sheet, see compile_pdfs.sh)
    print/MICS-XmasEvent-Enigmas.tex                             (all enigmas in one PDF, see compile_pdfs.sh)
"""
import hashlib
import os
import re

import segno
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined


def sha256(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def clean(answer):
    """Normalize an answer before hashing.

    Must match normalize() in templates/script.js.j2, which does the same to
    what players type. Spaces are removed, and numbers are written in one
    canonical form, so that -2.7, -2.70, -2,70, +3.29 or 007 are accepted:
    comma or dot as decimal separator, any kind of dash as minus sign,
    any kind of space removed, no leading '+', no leading zeros, no trailing
    zeros after the decimal point.
    """
    # spaces: normal, tab, no-break (U+00A0), thin (U+2009), narrow no-break (U+202F)
    s = re.sub('[ \t\u00a0\u2009\u202f]', '', str(answer))
    # dashes: hyphen to horizontal bar (U+2010-2015), minus (U+2212),
    # small (U+FE63) and full-width (U+FF0D) hyphen-minus
    s = re.sub('[\u2010-\u2015\u2212\ufe63\uff0d]', '-', s)
    m = re.fullmatch(r'([+-]?)([0-9]*)(?:[.,]([0-9]*))?', s)
    if m and re.search(r'[0-9]', s):
        sign, integer, fraction = m.group(1), m.group(2), m.group(3) or ''
        integer = integer.lstrip('0') or '0'
        fraction = fraction.rstrip('0')
        s = integer + ('.' + fraction if fraction else '')
        if sign == '-' and s != '0':
            s = '-' + s
    return s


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

context = {'url': data['url'], 'enigmas': enigmas}


################################ website ################################

env = Environment(
    loader=FileSystemLoader("templates"),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
)
outputs = {
    "index.html.j2": "index.html",
    "script.js.j2": "script.js",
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
write("print/MICS-XmasEvent-Enigmas.tex", tex_env.get_template("all_enigmas.tex.j2").render(context))
