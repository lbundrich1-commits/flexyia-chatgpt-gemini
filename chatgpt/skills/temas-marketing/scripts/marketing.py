#!/usr/bin/env python3
"""Apoio ao marketing educativo do consultorio odontologico.

  checar "texto"                     procura expressoes de risco nas regras de publicidade do CFO
  sugerir --mes AAAA-MM [--por-semana 2 --dias ter,qui --pilares a,b --usados arq.json]
                                     propoe um calendario (JSON) com temas ainda nao usados
  calendario --dados cal.json --config perfil.json --saida cal.pdf [--modelo 1|2|3]

O verificador e um filtro de palavras (nao e analise juridica). As sugestoes sao sementes: o conteudo
final, a revisao e a fonte de cada post sao do profissional.
"""
import argparse
import calendar
import json
import os
import re
import sys
import unicodedata
from datetime import date, datetime, timedelta

for _f in (sys.stdout, sys.stderr):
    try:
        _f.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BASE = os.path.join(HERE, "..", "references", "pilares-e-temas.json")
DIAS = {"seg": 0, "ter": 1, "qua": 2, "qui": 3, "sex": 4, "sab": 5, "dom": 6}
NOMES = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]

# (padrao, incisos do art. 44, motivo)
REGRAS = [
    (r"antes e depois|antes/depois|antes, durante e depois|antes e apos|resultado real", "I, XII", "imagens ou expressões de antes e depois"),
    (r"\bpreco|\bprecos|a partir de r\$|r\$ ?\d|\d+ ?reais|\bvalor(es)? (de|do|da|promocional)|parcel|sem juros|\d+ ?x\b|\bpix\b|forma(s)? de pagamento|cartao", "I", "preço ou forma de pagamento"),
    (r"desconto|promocao|promocional|\boferta|black ?friday|cupom|brinde|cortesia|liquidacao|imperdivel|ultimas vagas|\bvagas limitadas", "I; art. 20, VIII (brinde, premiação)", "promoção, desconto ou apelo comercial (consulte o CRO: a Res. 271/2025 mudou as regras sobre descontos)"),
    (r"gratuit|\bgratis|sem custo|\bgrátis|avaliacao gratis", "I, IX", "serviço gratuito"),
    (r"sorteio|concurso|ganhe|\bganhar\b|\bparticipe e", "X; art. 20, VIII", "serviço como prêmio ou sorteio"),
    (r"\bpopular\b", "VII", "expressão 'popular'"),
    (r"o melhor|a melhor|numero ?1|\bn[o°º] ?1\b|\blider\b|\bunico\b|a unica|referencia em|mais conceituad|maior do|incomparavel", "I, III", "superioridade sem comprovação"),
    (r"garantid|100 ?%|sem dor|indolor|resultado garantido|definitivo|milagr|perfeito|para sempre|\bcura\b|sem riscos?", "I, III", "promessa de resultado ou ausência de risco"),
    (r"inovador|revolucionari|exclusiv[oa]|tecnologia unica", "I, III", "técnica não comprovada ou apelo de exclusividade"),
    (r"diagnostico (online|por foto|pelo direct|gratis)|me (mande|envie|manda) (a|sua|uma) foto|receita (para|de) ", "V", "diagnóstico ou prescrição por veículo de massa"),
    (r"outros dentistas|outros profissionais|tecnica ultrapassada|metodo antigo", "IV", "crítica a técnicas de outros profissionais"),
]


def norm(s):
    return "".join(ch for ch in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(ch) != "Mn")


def checar(texto):
    t = norm(texto)
    ach = []
    for pad, inc, motivo in REGRAS:
        for m in re.finditer(pad, t):
            ach.append({"trecho": texto[m.start():m.end()] if len(texto) == len(t) else t[m.start():m.end()],
                        "incisos": inc, "motivo": motivo})
    return ach


def carregar():
    return json.load(open(BASE, encoding="utf-8"))


def sugerir(mes, por_semana, dias, pilares, usados):
    cat = carregar()
    ano, m = (int(x) for x in mes.split("-"))
    pl = [p for p in cat["pilares"] if not pilares or p["id"] in pilares]
    if not pl:
        raise SystemExit("Nenhum pilar válido. Pilares: " + ", ".join(p["id"] for p in cat["pilares"]))
    fila = []
    for i in range(max(len(p["temas"]) for p in pl)):
        for p in pl:
            if i < len(p["temas"]) and p["temas"][i] not in usados:
                fila.append((p, p["temas"][i]))
    dias_idx = [DIAS[x] for x in dias]
    datas = []
    for d in range(1, calendar.monthrange(ano, m)[1] + 1):
        dt = date(ano, m, d)
        if dt.weekday() in dias_idx:
            datas.append(dt)
    por_sem = {}
    for dt in datas:
        por_sem.setdefault(dt.isocalendar()[1], []).append(dt)
    escolhidas = [dt for ds in por_sem.values() for dt in ds[:por_semana]]
    fmts = cat["formatos"]
    out = []
    for n, dt in enumerate(escolhidas):
        if n >= len(fila):
            break
        p, tema = fila[n]
        out.append({"data": dt.isoformat(), "formato": fmts[n % 2 if len(fmts) > 1 else 0], "pilar": p["nome"], "tema": tema, "status": "sugestão"})
    datas_m = [x for x in cat["datas"] if x["data"].startswith(f"{m:02d}-")]
    return {"mes": mes, "itens": out, "datas_relevantes": datas_m,
            "aviso": "Sugestões. Cada tema precisa de revisão, fonte e checagem das regras do CFO antes de virar post."}


def calendario(d, cfg, saida, modelo):
    import docflow
    import layout_base as L
    doc = docflow.Doc(cfg, saida, modelo, "a4", "Calendário de conteúdo")
    ano, m = (int(x) for x in d["mes"].split("-"))
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    doc.titulo(f"CALENDÁRIO DE CONTEÚDO · {meses[m - 1].upper()} DE {ano}")
    linhas, flags = [], []
    for it in d["itens"]:
        dt = datetime.strptime(it["data"], "%Y-%m-%d").date()
        ach = checar(" ".join([it.get("tema", ""), it.get("legenda", "")]))
        marca = "ok" if not ach else "revisar: " + "; ".join(sorted({a["motivo"] for a in ach}))
        if ach:
            flags.append((it["tema"], ach))
        linhas.append([f"{dt.day:02d}/{dt.month:02d} {NOMES[dt.weekday()][:3]}", L.esc(it.get("formato", "")), L.esc(it.get("pilar", "")),
                       L.esc(it.get("tema", "")), marca])
    doc.tabela(["Data", "Formato", "Pilar", "Tema", "Checagem"], linhas, [0.13, 0.17, 0.17, 0.35, 0.18], size=8.5)
    if d.get("datas_relevantes"):
        doc.subtitulo("Datas do mês (confirme antes de usar)")
        doc.lista([f"{x['data'][3:]}/{x['data'][:2]}: {L.esc(x['nome'])}" for x in d["datas_relevantes"]], size=9.5)
    doc.caixa("Checagem automática é um filtro de palavras sobre as regras de publicidade do CFO (art. 43 e 44 do Código de Ética). "
              "Não é análise jurídica. Confirme o texto vigente, revise cada conteúdo e cite a fonte científica no post.", size=8.5)
    doc.salvar()
    return flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["checar", "sugerir", "calendario"])
    ap.add_argument("texto", nargs="?")
    ap.add_argument("--arquivo")
    ap.add_argument("--mes")
    ap.add_argument("--por-semana", type=int, default=2)
    ap.add_argument("--dias", default="ter,qui")
    ap.add_argument("--pilares", default="")
    ap.add_argument("--usados")
    ap.add_argument("--dados")
    ap.add_argument("--config")
    ap.add_argument("--saida")
    ap.add_argument("--modelo", type=int, choices=[1, 2, 3])
    a = ap.parse_args()
    if a.cmd == "checar":
        txt = open(a.arquivo, encoding="utf-8").read() if a.arquivo else (a.texto or "")
        if not txt.strip():
            raise SystemExit("Informe o texto ou --arquivo.")
        ach = checar(txt)
        if not ach:
            print("Nenhuma expressão de risco encontrada pelo filtro. Isto não garante conformidade: revise as regras do CFO.")
        for x in ach:
            print(f"- '{x['trecho']}': {x['motivo']} (art. 44, inc. {x['incisos']})")
        return 1 if ach else 0
    if a.cmd == "sugerir":
        if not a.mes:
            raise SystemExit("Informe --mes AAAA-MM.")
        usados = set(json.load(open(a.usados, encoding="utf-8"))) if a.usados else set()
        r = sugerir(a.mes, a.por_semana, [x.strip() for x in a.dias.split(",")], [x for x in a.pilares.split(",") if x], usados)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    if not (a.dados and a.config and a.saida):
        raise SystemExit("Informe --dados, --config e --saida.")
    cfg = json.load(open(a.config, encoding="utf-8"))
    d = json.load(open(a.dados, encoding="utf-8"))
    flags = calendario(d, cfg, a.saida, a.modelo or int(cfg.get("modelo", 1)))
    for tema, ach in flags:
        print(f"REVISAR '{tema}': " + "; ".join(x["motivo"] for x in ach))
    print("ok:", a.saida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
