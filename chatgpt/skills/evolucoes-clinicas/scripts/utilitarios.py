#!/usr/bin/env python3
"""Utilitários determinísticos para a skill de evoluções clínicas.

  python utilitarios.py data "quinta passada" [--hoje AAAA-MM-DD]
  python utilitarios.py fdi 38 48 19 54

`data` converte datas relativas em absolutas (America/Sao_Paulo, usa a data de hoje do computador
se --hoje não for informado). `fdi` valida números de dentes na notação FDI (permanentes 11-48,
decíduos 51-85) e avisa sobre repetição. Só calcula: não interpreta clínica.
"""
import argparse
import json
import re
import sys
import unicodedata
from datetime import date, timedelta

DIAS = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"]
NOMES = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
NUM = {"um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6,
       "sete": 7, "oito": 8, "nove": 9, "dez": 10}


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", s).split()


def _n(tok):
    return int(tok) if tok.isdigit() else NUM.get(tok)


def resolver(expr, hoje):
    t = norm(expr)
    txt = " ".join(t)
    t = [x for x in t if x != "feira"]
    nota = None
    if txt in ("hoje",):
        d = hoje
    elif txt == "ontem":
        d = hoje - timedelta(days=1)
    elif txt == "anteontem":
        d = hoje - timedelta(days=2)
    elif txt == "amanha":
        d = hoje + timedelta(days=1)
    elif txt in ("depois de amanha",):
        d = hoje + timedelta(days=2)
    else:
        d = None
        m = re.match(r"^(?:ha|faz) (\w+) (dia|dias|semana|semanas|mes|meses)$", " ".join(t))
        m2 = re.match(r"^daqui a (\w+) (dia|dias|semana|semanas|mes|meses)$", " ".join(t))
        mm = m or m2
        if mm and _n(mm.group(1)):
            n, u = _n(mm.group(1)), mm.group(2)
            dias = n * (1 if u.startswith("dia") else 7 if u.startswith("semana") else 30)
            d = hoje - timedelta(days=dias) if m else hoje + timedelta(days=dias)
            if u.startswith("mes"):
                nota = "mês contado como 30 dias; confirme a data exata."
        else:
            for i, nome in enumerate(DIAS):
                if nome in t:
                    atual = hoje.weekday()
                    if any(x in t for x in ("passada", "passado", "ultima", "ultimo")):
                        delta = (atual - i) % 7 or 7
                        d = hoje - timedelta(days=delta)
                        nota = "considerado o dia mais recente antes de hoje; confirme com o profissional."
                    elif any(x in t for x in ("proxima", "proximo", "vem")):
                        delta = (i - atual) % 7 or 7
                        d = hoje + timedelta(days=delta)
                        nota = "considerado o próximo dia depois de hoje; confirme com o profissional."
                    break
    if d is None:
        return {"erro": "expressão não reconhecida; pergunte a data ao profissional", "expressao": expr}
    r = {"expressao": expr, "iso": d.isoformat(), "data": d.strftime("%d/%m/%Y"), "dia_da_semana": NOMES[d.weekday()]}
    if nota:
        r["atencao"] = nota
    return r


def validar_fdi(nums):
    perm = {q * 10 + n for q in (1, 2, 3, 4) for n in range(1, 9)}
    dec = {q * 10 + n for q in (5, 6, 7, 8) for n in range(1, 6)}
    out, vistos = [], set()
    for n in nums:
        item = {"dente": n}
        if n in perm:
            item["tipo"] = "permanente"
        elif n in dec:
            item["tipo"] = "decíduo"
        else:
            item["tipo"] = "INVÁLIDO na notação FDI"
        if n in vistos:
            item["aviso"] = "dente repetido"
        vistos.add(n)
        out.append(item)
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("data")
    a.add_argument("expressao")
    a.add_argument("--hoje")
    f = sub.add_parser("fdi")
    f.add_argument("dentes", nargs="+", type=int)
    args = ap.parse_args()
    if args.cmd == "data":
        hoje = date.fromisoformat(args.hoje) if args.hoje else date.today()
        print(json.dumps(resolver(args.expressao, hoje), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(validar_fdi(args.dentes), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
