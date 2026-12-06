"""Genera pagina/index.html a partir de plantilla.html, los datos y codigo/gmm_em.py."""
import json, re
from pathlib import Path

raiz = Path(__file__).resolve().parent.parent
codigo = (raiz / "codigo" / "gmm_em.py").read_text(encoding="utf-8")
claves = {"Paso 1": "p1", "Paso 2": "p2", "Paso 3E": "p3e", "Paso 3M": "p3m",
          "Paso 4": "p4", "Paso 5": "p5", "Paso 6": "p6", "Paso 7": "p7"}
bloques = {}
for nombre, clave in claves.items():
    m = re.search(rf"# --- {nombre}:.*?---\n(.*?)# --- fin {nombre} ---", codigo, re.S)
    bloques[clave] = m.group(1).strip()
pagina = (raiz / "pagina" / "plantilla.html").read_text(encoding="utf-8")
datos = raiz / "datos"
reemplazos = {
    "__CSV95__": json.dumps((datos / "marcha_95.csv").read_text()),
    "__CSV190__": json.dumps((datos / "marcha_190.csv").read_text()),
    "__CSVTIR__": json.dumps((datos / "tiroides.csv").read_text()),
    "__BLOCKS__": json.dumps(bloques, ensure_ascii=False),
    "__FULL__": json.dumps(codigo, ensure_ascii=False),
}
for k, v in reemplazos.items():
    pagina = pagina.replace(k, v.replace("</", "<\\/"))
(raiz / "pagina" / "index.html").write_text(pagina, encoding="utf-8")
print("pagina/index.html generada")
