#!/usr/bin/env python3
"""Gera termos de consentimento odontologicos em PDF (3 modelos de layout).

Base: modelo de TCLE do CFO (Manual do Prontuario, 2026, Anexo 3). So formata e preenche
com o catalogo e com o que o profissional informar. Nao gera com dado faltando.

Uso:
  python gerar_termo.py --listar
  python gerar_termo.py <id> --config perfil.json --dados dados.json --saida termo.pdf
         [--modelo 1|2|3] [--formato a4|a5] [--modo preenchido|em_branco] [--permitir-lacunas]
  python gerar_termo.py <id> --campos          # mostra o que precisa ser informado
  python gerar_termo.py demo --config perfil.json --saida pasta --modelo 1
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
import docflow  # noqa: E402
import layout_base as L  # noqa: E402

CAT = os.path.join(HERE, "..", "references", "termos.json")


def carregar():
    return json.load(open(CAT, encoding="utf-8"))


def achar(cat, tid):
    for t in cat["termos"]:
        if t["id"] == tid:
            return t
    raise SystemExit(f"Termo desconhecido: {tid}. Use --listar.")


def campos_necessarios(t):
    """Campos obrigatorios para o termo sair completo."""
    base = ["paciente", "documento"]
    tipo = t.get("tipo", "tratamento")
    if tipo == "tratamento":
        base += ["tratamento", "apontamento"]
    base += list(t.get("vars", []))
    for e in t.get("campos_extra", []):
        base.append("extra:" + e)
    return base


def faltando(t, d, modo):
    falta = []
    for k in campos_necessarios(t):
        if modo == "em_branco" and k in ("tratamento", "apontamento"):
            continue
        if k.startswith("extra:"):
            if not (d.get("extras") or {}).get(k[6:]):
                falta.append(k[6:])
        elif not (d.get("vars", {}).get(k) if k in t.get("vars", []) else d.get(k)):
            falta.append(k)
    if d.get("menor") and not d.get("responsavel_legal"):
        falta.append("responsavel_legal")
    return falta


def _subst(texto, vars_, cat):
    texto = texto.replace("{anestesia}", cat["comuns"]["anestesia"])
    for k, v in vars_.items():
        texto = texto.replace("{" + k + "}", L.esc(str(v)))
    return texto


def gerar(tid, cfg, d, saida, modelo=1, formato="a4", modo="preenchido", permitir=False):
    cat = carregar()
    t = achar(cat, tid)
    falta = faltando(t, d, modo)
    if falta and not permitir:
        raise SystemExit("Faltam dados: " + ", ".join(falta) + ". Pergunte ao profissional antes de gerar.")
    vars_ = dict(d.get("vars", {}))
    doc = docflow.Doc(cfg, saida, modelo, formato, t["titulo"])
    doc.titulo(t["titulo"])
    tipo = t.get("tipo", "tratamento")

    # identificacao
    doc.campo("Paciente:", d.get("paciente", ""))
    doc.campos_lado_a_lado(("RG / CPF:", d.get("documento", "")), ("Data de nascimento:", d.get("nascimento", "")))
    if d.get("menor") or d.get("responsavel_legal"):
        doc.campo("Responsável legal:", d.get("responsavel_legal", ""))
        doc.campo("RG / CPF do responsável:", d.get("documento_responsavel", ""))
    reg = cfg.get("registro", "")
    doc.campo("Cirurgião-dentista:", f'{cfg.get("nome", "")}  ({reg})')
    if cfg.get("clinica"):
        doc.campo("Clínica:", cfg["clinica"])
    doc.espaco(2)

    if tipo == "tratamento":
        for par in cat["preambulo"]:
            doc.paragrafo(par, size=9.3, gap=5)
        doc.espaco(8)
        doc.subtitulo("Sobre o tratamento planejado")
        for n in "123456789":
            rot = cat["rotulos"][n]
            ov = (d.get("itens") or {}).get(n)
            if n == "1":
                txt = L.esc(d.get("tratamento", ""))
            elif n == "9":
                txt = L.esc(d.get("apontamento", ""))
            elif ov:
                txt = L.esc(ov)
            elif modo == "preenchido" and n in t["itens"]:
                txt = _subst(t["itens"][n], vars_, cat)
            else:
                txt = ""
            extra = (d.get("acrescentar") or {}).get(n)
            if extra:
                txt = (txt + " " + L.esc(extra)).strip()
            doc.item_numerado(rot, txt, linhas=3)
        if t.get("campos_extra"):
            doc.subtitulo("Rastreabilidade do produto")
            ex = d.get("extras") or {}
            for e in t["campos_extra"]:
                doc.campo(e + ":", ex.get(e, ""))
        doc.espaco(6)
        doc.paragrafo(cat["fecho"], size=9.3, gap=14)
    elif tipo == "autorizacao":
        for par in t["texto"]:
            doc.paragrafo(par, size=10, gap=6)
        doc.subtitulo("Autorizo (marque o que se aplica)")
        escolhidas = d.get("opcoes")
        doc.checklist(t["opcoes"] if escolhidas is None else [t["opcoes"][i] for i in escolhidas])
    elif tipo == "recusa":
        for par in t["texto"]:
            doc.paragrafo(_subst(par, vars_, cat), size=10, gap=6)
        for rot in t["itens_livres"]:
            ov = (d.get("itens_livres") or {}).get(rot)
            doc.item_numerado(rot, L.esc(ov) if ov else "", linhas=3)

    rot = [("Paciente / Responsável legal", "")]
    rot.append(("Cirurgião-dentista", f'{cfg.get("nome", "")} – {reg}'))
    if tipo == "recusa" or d.get("testemunha"):
        rot.append(("Testemunha (opcional)", ""))
    doc.assinaturas(rot, d.get("local_data"))
    doc.salvar()
    return falta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("termo", nargs="?")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--campos", action="store_true")
    ap.add_argument("--config")
    ap.add_argument("--dados")
    ap.add_argument("--saida")
    ap.add_argument("--modelo", type=int, choices=[1, 2, 3])
    ap.add_argument("--formato", choices=["a4", "a5"], default="a4")
    ap.add_argument("--modo", choices=["preenchido", "em_branco"], default="preenchido")
    ap.add_argument("--permitir-lacunas", action="store_true")
    a = ap.parse_args()
    cat = carregar()
    if a.listar or not a.termo:
        for t in cat["termos"]:
            print(f"{t['id']:20s} {t['nome']}")
        return 0
    if a.campos:
        t = achar(cat, a.termo)
        print(json.dumps(campos_necessarios(t), ensure_ascii=False))
        return 0
    if not a.config or not a.saida:
        raise SystemExit("Informe --config e --saida.")
    cfg = json.load(open(a.config, encoding="utf-8"))
    modelo = a.modelo or int(cfg.get("modelo", 1))
    if a.termo == "demo":
        os.makedirs(a.saida, exist_ok=True)
        for t in cat["termos"]:
            d = {"paciente": "Paciente Exemplo", "documento": "000.000.000-00",
                 "tratamento": "Descrição do tratamento proposto, conforme o profissional.",
                 "apontamento": "Nenhum.", "vars": {k: f"({k})" for k in t.get("vars", [])},
                 "extras": {e: f"({e})" for e in t.get("campos_extra", [])}}
            gerar(t["id"], cfg, d, os.path.join(a.saida, f"m{modelo}_{t['id']}.pdf"), modelo, a.formato)
        print("ok:", a.saida)
        return 0
    d = json.load(open(a.dados, encoding="utf-8")) if a.dados else {}
    gerar(a.termo, cfg, d, a.saida, modelo, a.formato, a.modo, a.permitir_lacunas)
    print("ok:", a.saida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
