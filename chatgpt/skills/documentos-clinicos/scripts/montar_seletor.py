#!/usr/bin/env python3
"""Monta assets/seletor-exames.html embutindo references/exames-catalogo.json no modelo."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
cat = json.load(open(os.path.join(HERE, "..", "references", "exames-catalogo.json"), encoding="utf-8"))
tpl = open(os.path.join(HERE, "seletor_template.html"), encoding="utf-8").read()
saida = os.path.join(HERE, "..", "assets", "seletor-exames.html")
open(saida, "w", encoding="utf-8").write(tpl.replace("/*CATALOGO*/null", json.dumps(cat, ensure_ascii=False)))
print("ok:", os.path.normpath(saida))
