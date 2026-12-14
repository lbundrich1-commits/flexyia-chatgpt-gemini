#!/usr/bin/env python3
"""Conferência aritmética de uma linha de prescrição.

Calcula a quantidade total esperada (unidades por dose x doses por dia x dias) e compara
com a quantidade prescrita. Opcionalmente compara a dose diária em mg com um máximo
informado (que deve vir de fonte citada). Não decide nada: só faz a conta.

Exemplos:
  python conferir_quantidade.py --unidades-por-dose 1 --intervalo-horas 8 --dias 7 --quantidade 21
  python conferir_quantidade.py --unidades-por-dose 2 --vezes-dia 3 --dias 5 --quantidade 30 --mg-por-unidade 500 --max-mg-dia 3000
"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--unidades-por-dose", type=float, required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--intervalo-horas", type=float, help="intervalo entre doses, em horas (ex.: 8 para 8/8h)")
    g.add_argument("--vezes-dia", type=float, help="número de doses por dia")
    ap.add_argument("--dias", type=float, required=True)
    ap.add_argument("--quantidade", type=float, required=True, help="quantidade total prescrita, em unidades")
    ap.add_argument("--mg-por-unidade", type=float)
    ap.add_argument("--max-mg-dia", type=float, help="máximo diário em mg, vindo de fonte citada")
    a = ap.parse_args()

    doses_dia = 24 / a.intervalo_horas if a.intervalo_horas else a.vezes_dia
    esperado = a.unidades_por_dose * doses_dia * a.dias
    r = {"doses_por_dia": round(doses_dia, 2), "quantidade_esperada": round(esperado, 2),
         "quantidade_prescrita": a.quantidade}
    dif = a.quantidade - esperado
    if abs(dif) < 1e-6:
        r["quantidade"] = "confere"
    elif dif > 0:
        r["quantidade"] = f"prescrita {dif:g} unidade(s) a mais que o esperado"
    else:
        r["quantidade"] = f"prescrita {-dif:g} unidade(s) a menos que o esperado"
    if a.mg_por_unidade:
        mg_dia = a.unidades_por_dose * a.mg_por_unidade * doses_dia
        r["dose_diaria_mg"] = round(mg_dia, 2)
        if a.max_mg_dia:
            r["maximo_diario_mg_informado"] = a.max_mg_dia
            r["dose_diaria"] = "dentro do máximo informado" if mg_dia <= a.max_mg_dia else "ACIMA do máximo informado"
    if a.intervalo_horas and 24 % a.intervalo_horas:
        r["observacao"] = "O intervalo não divide 24 horas de forma exata; confirme a frequência."
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
