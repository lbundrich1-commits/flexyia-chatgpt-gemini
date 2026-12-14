#!/usr/bin/env python3
"""Painel do consultorio: perfil unico, verificacao das skills instaladas e guia de bolso.

  validar PERFIL.json                       confere campos, modelo, logo; avisa o que falta
  listar --skills-dir PASTA                 skills encontradas (nome, descricao, tem setup.json?)
  pendencias PERFIL.json --skills-dir PASTA perguntas de configuracao ainda sem resposta, por skill
  config PERFIL.json --saida PASTA          gera registro.json (gestao) a partir das respostas
  guia PERFIL.json --skills-dir PASTA --saida guia.pdf [--modelo 1|2|3]
                                            guia de bolso com frases de uso das skills instaladas

O perfil e o mesmo arquivo que as outras skills usam como --config. As respostas de cada skill ficam
em perfil["skills"][<id>]. Nenhum dado e inventado: campo obrigatorio ausente = pergunta.
"""
import argparse
import json
import os
import re
import sys

for _f in (sys.stdout, sys.stderr):
    try:
        _f.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OBRIGATORIOS = ["nome", "titulo", "registro", "endereco", "cidade_uf", "contato"]
PROFISSOES = ["cirurgiao-dentista"]


def ler(p):
    return json.load(open(p, encoding="utf-8"))


def validar(perfil):
    erros, avisos = [], []
    if perfil.get("profissao", "cirurgiao-dentista") not in PROFISSOES:
        erros.append("profissão não atendida nesta versão (apenas cirurgiões-dentistas)")
    for k in OBRIGATORIOS:
        if not perfil.get(k):
            erros.append(f"falta '{k}'")
    if perfil.get("registro") and not re.search(r"CRO[- ]?[A-Z]{2}", perfil["registro"].upper()):
        avisos.append("registro fora do formato 'CRO-UF nº 00000'")
    if int(perfil.get("modelo", 1)) not in (1, 2, 3):
        erros.append("modelo deve ser 1, 2 ou 3")
    if perfil.get("cor") and not re.fullmatch(r"#[0-9A-Fa-f]{6}", perfil["cor"]):
        erros.append("cor deve ser hexadecimal, ex.: #1B6E8C")
    if perfil.get("logo") and not os.path.exists(perfil["logo"]):
        avisos.append("arquivo de logo não encontrado neste ambiente (o PDF sai sem logo)")
    if perfil.get("formato", "a4") not in ("a4", "a5"):
        erros.append("formato deve ser a4 ou a5")
    return erros, avisos


def skills(pasta):
    out = []
    for n in sorted(os.listdir(pasta)):
        sm = os.path.join(pasta, n, "SKILL.md")
        if not os.path.exists(sm):
            continue
        t = open(sm, encoding="utf-8").read()
        m = re.search(r"^description:\s*(.+)$", t, re.M)
        out.append({"id": n, "descricao": (m.group(1) if m else "")[:160], "setup": os.path.exists(os.path.join(pasta, n, "assets", "setup.json"))})
    return out


def pendencias(perfil, pasta):
    res = {}
    for s in skills(pasta):
        if not s["setup"]:
            continue
        setup = ler(os.path.join(pasta, s["id"], "assets", "setup.json"))
        resp = (perfil.get("skills") or {}).get(s["id"], {})
        falta = [p["rotulo"] for p in setup.get("perguntas", []) if p["id"] not in resp and "padrao" not in p and "opcional" not in p["rotulo"].lower()]
        sem_perfil = [k for k in setup.get("perfil_profissional", []) if not perfil.get(k) and k != "especialidade"]
        if falta or sem_perfil:
            res[s["id"]] = {"perguntas": falta, "perfil": sem_perfil}
    return res


def config(perfil, saida):
    r = (perfil.get("skills") or {}).get("gestao-clinica-voz")
    if not r:
        raise SystemExit("Sem respostas de gestao-clinica-voz no perfil.")
    b = lambda v: str(v).lower() == "true"
    cfg = {"locais": [x.strip() for x in str(r.get("locais", "")).split(",") if x.strip()],
           "usa_etiqueta": b(r.get("usa_etiqueta", "true")), "ciclo_mensal": b(r.get("ciclo_mensal", "true")),
           "laudo_dias": [int(x) for x in str(r.get("laudo_dias", "10,14")).split(",") if x.strip()],
           "baixa_pendente": b(r.get("baixa_pendente", "false"))}
    os.makedirs(saida, exist_ok=True)
    json.dump(cfg, open(os.path.join(saida, "registro.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok:", os.path.join(saida, "registro.json"))


def guia(perfil, pasta, saida, modelo):
    import docflow
    import layout_base as L
    frases = ler(os.path.join(HERE, "..", "references", "frases.json"))
    doc = docflow.Doc(perfil, saida, modelo, "a4", "Guia de bolso")
    doc.titulo("GUIA DE BOLSO DO CONSULTÓRIO")
    doc.paragrafo("Frases que você pode ditar ou escrever no celular. Troque o que está entre colchetes pelos seus dados.", size=10, just=False)
    instaladas = {s["id"] for s in skills(pasta)}
    n = 0
    for sid, info in frases.items():
        if sid not in instaladas:
            continue
        n += 1
        doc.subtitulo(info["nome"])
        doc.lista([L.esc(f) for f in info["frases"]], size=10)
    if not n:
        doc.paragrafo("Nenhuma skill reconhecida na pasta indicada.", size=10)
    doc.caixa("A IA organiza e formata; o conteúdo clínico, a conferência e a assinatura dos documentos são sempre do profissional.", size=8.5)
    doc.salvar()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["validar", "listar", "pendencias", "config", "guia"])
    ap.add_argument("perfil", nargs="?")
    ap.add_argument("--skills-dir")
    ap.add_argument("--saida")
    ap.add_argument("--modelo", type=int, choices=[1, 2, 3])
    a = ap.parse_args()
    if a.cmd == "listar":
        if not a.skills_dir:
            raise SystemExit("Informe --skills-dir.")
        for s in skills(a.skills_dir):
            print(f"{s['id']:26s} {'[configura]' if s['setup'] else '           '} {s['descricao']}")
        return 0
    if not a.perfil:
        raise SystemExit("Informe o arquivo de perfil.")
    perfil = ler(a.perfil)
    if a.cmd == "validar":
        e, w = validar(perfil)
        for x in e:
            print("ERRO:", x)
        for x in w:
            print("AVISO:", x)
        print("perfil ok" if not e else "perfil incompleto: pergunte ao profissional")
        return 1 if e else 0
    if a.cmd == "pendencias":
        p = pendencias(perfil, a.skills_dir)
        for sid, v in p.items():
            print(f"{sid}: perguntas {v['perguntas']} | perfil {v['perfil']}")
        print("Nada pendente." if not p else "")
        return 0
    if a.cmd == "config":
        config(perfil, a.saida or ".")
        return 0
    if a.cmd == "guia":
        if not (a.skills_dir and a.saida):
            raise SystemExit("Informe --skills-dir e --saida.")
        guia(perfil, a.skills_dir, a.saida, a.modelo or int(perfil.get("modelo", 1)))
        print("ok:", a.saida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
