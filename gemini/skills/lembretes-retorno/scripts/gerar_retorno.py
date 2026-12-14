#!/usr/bin/env python3
"""Planeja os retornos do paciente: datas, mensagens prontas, arquivo de agenda (.ics) e cartao em PDF.

Nao envia nada e nao decide intervalo clinico: usa o catalogo editavel ou o que o profissional informar.
Nao gera se faltar prazo de algum retorno.

Uso:
  python gerar_retorno.py --listar
  python gerar_retorno.py <protocolo> --dados dados.json --config perfil.json --saida-dir pasta [--modelo 1|2|3]
  python gerar_retorno.py --mensagem lembrete|convite|faltou --dados dados.json --config perfil.json
dados.json: {"paciente": "Maria Souza", "telefone": "", "data_base": "2026-12-01",
             "prazos": {"Controle da integração": 120}, "horarios": {"Revisão pós-operatória": "14:30"},
             "extras": [{"rotulo": "Retoque", "dias": 21, "motivo": "retoque"}],
             "evitar_fim_de_semana": true, "agenda_titulo": "generico"}
"""
import argparse
import json
import os
import sys
from datetime import date, datetime, timedelta

for _f in (sys.stdout, sys.stderr):
    try:
        _f.reconfigure(encoding="utf-8")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CAT = os.path.join(HERE, "..", "references", "retornos.json")
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def carregar():
    return json.load(open(CAT, encoding="utf-8"))


def achar(cat, pid):
    for p in cat["protocolos"]:
        if p["id"] == pid:
            return p
    raise SystemExit(f"Protocolo desconhecido: {pid}. Use --listar.")


def fmt(d):
    return f"{d.day:02d}/{d.month:02d}/{d.year} ({DIAS[d.weekday()]})"


def calcular(cat, pid, d):
    """Retorna (lista de retornos com data, lista do que falta)."""
    p = achar(cat, pid)
    base = datetime.strptime(d["data_base"], "%Y-%m-%d").date()
    prazos = d.get("prazos") or {}
    evitar = d.get("evitar_fim_de_semana", True)
    itens = list(p["retornos"]) + list(d.get("extras") or [])
    out, falta = [], []
    for r in itens:
        dias = prazos.get(r["rotulo"], r.get("dias"))
        if dias is None:
            falta.append(r["rotulo"])
            continue
        alvo = base + timedelta(days=int(dias))
        ajuste = ""
        if evitar and alvo.weekday() >= 5:
            alvo += timedelta(days=7 - alvo.weekday())
            ajuste = "ajustada para dia útil (segunda-feira)"
        out.append({"rotulo": r["rotulo"], "motivo": r.get("motivo", ""), "dias": int(dias), "data": alvo,
                    "hora": (d.get("horarios") or {}).get(r["rotulo"], ""), "ajuste": ajuste})
    return out, falta


def nome_curto(paciente):
    return (paciente or "").split()[0] if paciente else ""


def mensagem(cat, tipo, cfg, d, r=None):
    m = cat["mensagens"][tipo]
    r = r or {}
    data = fmt(r["data"]) if r.get("data") else d.get("data", "")
    return m.format(nome=nome_curto(d.get("paciente", "")), dentista=cfg.get("nome", ""),
                    motivo=(r.get("motivo") or d.get("motivo", "")), data=data, hora=r.get("hora") or d.get("hora", ""))


def ics(retornos, cfg, d):
    def esc(t):
        return t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    linhas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//lembretes-retorno//PT", "CALSCALE:GREGORIAN"]
    agora = datetime.now().strftime("%Y%m%dT%H%M%S")
    quem = d.get("paciente", "")
    for i, r in enumerate(retornos):
        titulo = f"Retorno: {quem}" if d.get("agenda_titulo", "generico") == "generico" else f"{r['rotulo']}: {quem}"
        linhas += ["BEGIN:VEVENT", f"UID:retorno-{agora}-{i}@local", f"DTSTAMP:{agora}"]
        if r["hora"]:
            ini = datetime.strptime(f"{r['data']} {r['hora']}", "%Y-%m-%d %H:%M")
            linhas += [f"DTSTART:{ini.strftime('%Y%m%dT%H%M%S')}", f"DTEND:{(ini + timedelta(minutes=30)).strftime('%Y%m%dT%H%M%S')}"]
        else:
            linhas += [f"DTSTART;VALUE=DATE:{r['data'].strftime('%Y%m%d')}",
                       f"DTEND;VALUE=DATE:{(r['data'] + timedelta(days=1)).strftime('%Y%m%d')}"]
        linhas += [f"SUMMARY:{esc(titulo)}", f"DESCRIPTION:{esc('Prazo previsto, a confirmar com o paciente. ' + r['motivo'])}",
                   "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Retorno amanhã", "TRIGGER:-P1D", "END:VALARM", "END:VEVENT"]
    linhas.append("END:VCALENDAR")
    return "\r\n".join(linhas) + "\r\n"


def cartao(retornos, cfg, d, saida, modelo, formato):
    import docflow
    import layout_base as L
    doc = docflow.Doc(cfg, saida, modelo, formato, "Cartão de retorno")
    doc.titulo("CARTÃO DE RETORNO")
    doc.campo("Paciente:", d.get("paciente", ""))
    doc.espaco(4)
    doc.tabela(["Retorno", "Data prevista", "Horário"],
               [[L.esc(r["rotulo"]), f"{r['data'].day:02d}/{r['data'].month:02d}/{r['data'].year}", r["hora"] or "____:____"] for r in retornos],
               [0.5, 0.28, 0.22], size=10)
    doc.paragrafo("As datas são previstas e podem ser ajustadas. Confirme o horário com o consultório. "
                  "Em caso de dor intensa, febre, sangramento que não para ou inchaço crescente, entre em contato com o consultório "
                  "e, se não conseguir, procure um pronto atendimento.", size=9.5, gap=8)
    if cfg.get("contato"):
        doc.paragrafo(f"Contato do consultório: {L.esc(cfg['contato'])}", size=10, just=False)
    doc.salvar()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("protocolo", nargs="?")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--mensagem", choices=["lembrete", "convite", "faltou"])
    ap.add_argument("--dados")
    ap.add_argument("--config")
    ap.add_argument("--saida-dir")
    ap.add_argument("--modelo", type=int, choices=[1, 2, 3])
    ap.add_argument("--formato", choices=["a4", "a5"], default="a5")
    a = ap.parse_args()
    cat = carregar()
    if a.listar or (not a.protocolo and not a.mensagem):
        for p in cat["protocolos"]:
            print(f"{p['id']:20s} {p['nome']}")
        return 0
    cfg = json.load(open(a.config, encoding="utf-8")) if a.config else {}
    d = json.load(open(a.dados, encoding="utf-8")) if a.dados else {}
    if a.mensagem:
        r = d.get("retorno") or {}
        exige = {"lembrete": ["motivo", "data", "hora"], "convite": ["motivo", "data"], "faltou": ["data"]}[a.mensagem]
        falt = [k for k in ["paciente"] + exige if not (r.get(k) or d.get(k))]
        if falt:
            raise SystemExit("Faltam dados: " + ", ".join(falt) + ". Pergunte ao profissional.")
        print(mensagem(cat, a.mensagem, cfg, d, d.get("retorno")))
        return 0
    faltam = [k for k in ("paciente", "data_base") if not d.get(k)]
    if faltam:
        raise SystemExit("Faltam dados: " + ", ".join(faltam) + ". Pergunte ao profissional.")
    retornos, falta = calcular(cat, a.protocolo, d)
    if falta:
        raise SystemExit("Faltam prazos (informe em 'prazos'): " + ", ".join(falta) + ". Pergunte ao profissional.")
    if not retornos:
        raise SystemExit("Nenhum retorno definido. Informe 'extras' com rótulo, dias e motivo.")
    out = a.saida_dir or "."
    os.makedirs(out, exist_ok=True)
    modelo = a.modelo or int(cfg.get("modelo", 1))
    base = "Retorno_" + "_".join((d["paciente"].split()[0], d["paciente"].split()[-1])) if len(d["paciente"].split()) > 1 else "Retorno_" + d["paciente"]
    open(os.path.join(out, base + ".ics"), "w", encoding="utf-8", newline="").write(ics(retornos, cfg, d))
    cartao(retornos, cfg, d, os.path.join(out, base + ".pdf"), modelo, a.formato)
    msgs = []
    for r in retornos:
        msgs.append(f"[{r['rotulo']}]\n" + mensagem(cat, "convite", cfg, d, r))
    open(os.path.join(out, base + "_mensagens.txt"), "w", encoding="utf-8").write("\n\n".join(msgs) + "\n")
    for r in retornos:
        print(f"{r['rotulo']}: {fmt(r['data'])}" + (f" {r['hora']}" if r['hora'] else "") + (f"  [{r['ajuste']}]" if r['ajuste'] else ""))
    print("Confirme feriados e a agenda do consultório antes de combinar com o paciente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
