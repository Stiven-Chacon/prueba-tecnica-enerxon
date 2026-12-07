"""Mini tracker: muestra el avance por línea a partir de takehome_datos.xlsx.
Ejecutar: pip install flask openpyxl && python app.py  ->  http://127.0.0.1:5000
"""
from collections import defaultdict
from flask import Flask
from openpyxl import load_workbook

app = Flask(__name__)
DATA = "../takehome_datos.xlsx"

def load_rows():
    ws = load_workbook(DATA, read_only=True).active
    head = [c for c in next(ws.iter_rows(values_only=True))]
    return [dict(zip(head, r)) for r in ws.iter_rows(min_row=2, values_only=True)]

def line_progress(rows):
    total, done = defaultdict(int), defaultdict(int)
    for r in rows:
        line = r["Línea"]
        total[line] += 1
        if r["Estado"].startswith("END"):
            done[line] += 1
    return {l: round(100 * done[l] / total[l], 1) for l in sorted(total)}

@app.route("/")
def index():
    prog = line_progress(load_rows())
    items = "".join(f"<tr><td>{l}</td><td>{p}%</td></tr>" for l, p in prog.items())
    return f"<h1>Avance por línea</h1><table border=1><tr><th>Línea</th><th>Avance</th></tr>{items}</table>"

if __name__ == "__main__":
    app.run(debug=True)
