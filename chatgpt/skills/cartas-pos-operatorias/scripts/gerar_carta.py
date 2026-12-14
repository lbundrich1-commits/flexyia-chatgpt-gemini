#!/usr/bin/env python3
"""Gerador de cartas de recomendações pós-operatórias em PDF (3 modelos de layout).

Uso:
  python gerar_carta.py --listar
  python gerar_carta.py siso --config perfil.json --saida Carta_Nome.pdf [--dados dados.json] [--ajustes ajustes.json]
                        [--modelo 1|2|3] [--formato a4|a5] [--texto mensagem.txt]
  python gerar_carta.py demo --config perfil.json --saida pasta

dados.json: {"paciente": "...", "emergencia": "(00) 00000-0000", "local_data": "Cidade/UF, 1 de janeiro de 2026"}
ajustes.json (edição por ditado):
  {"remover": ["id"], "substituir": {"id": {"titulo": "...", "texto": "...", "icone": "..."}},
   "adicionar": [{"secao": "ALIMENTAÇÃO", "apos": "id", "item": {"icone": "copo", "titulo": "...", "texto": "..."}}],
   "titulo": "novo título", "contatos": true}
O conteúdo vem de references/cartas.json. Este script só formata: não cria orientação clínica.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout_base as L  # noqa: E402
import icones  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_LEFT  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402
from reportlab.platypus import Paragraph  # noqa: E402

CARTAS = os.path.join(HERE, "..", "references", "cartas.json")
R = 12          # raio do ícone
BOTTOM = 58     # margem inferior


def carregar():
    return json.load(open(CARTAS, encoding="utf-8"))


def montar(cat, cid, ajustes=None):
    carta = next((c for c in cat["cartas"] if c["id"] == cid), None)
    if carta is None:
        raise SystemExit(f"Carta '{cid}' não existe. Use --listar.")
    it = cat["itens"]
    secoes = [{"titulo": s["titulo"], "itens": [dict(it[i], id=i) for i in s["itens"]]} for s in carta["secoes"]]
    for k in carta.get("comuns", []):
        s = cat["secoes_comuns"][k]
        secoes.append({"titulo": s["titulo"], "itens": [dict(it[i], id=i) for i in s["itens"]], "destaque": True})
    aj = ajustes or {}
    rem = set(aj.get("remover", []))
    for s in secoes:
        s["itens"] = [x for x in s["itens"] if x["id"] not in rem]
        for x in s["itens"]:
            if x["id"] in aj.get("substituir", {}):
                x.update(aj["substituir"][x["id"]])
    for n, ad in enumerate(aj.get("adicionar", [])):
        novo = dict(ad["item"])
        novo.setdefault("id", f"custom-{n}")
        alvo = next((s for s in secoes if s["titulo"] == ad.get("secao")), None)
        if alvo is None:
            alvo = {"titulo": ad.get("secao", "OUTRAS ORIENTAÇÕES"), "itens": []}
            pos = next((i for i, s in enumerate(secoes) if s.get("destaque")), len(secoes))
            secoes.insert(pos, alvo)
        idx = next((i + 1 for i, x in enumerate(alvo["itens"]) if x["id"] == ad.get("apos")), len(alvo["itens"]))
        alvo["itens"].insert(idx, novo)
    return {"id": cid, "titulo": aj.get("titulo", carta["titulo"]), "nome": carta["nome"],
            "secoes": [s for s in secoes if s["itens"]], "contatos": aj.get("contatos", carta.get("contatos", False))}


def contatos(cfg, dados):
    tel = cfg.get("contato") or "[telefone do dentista]"
    linhas = [("Seu dentista", f'{cfg.get("nome", "")}, {tel}')]
    emer = dados.get("emergencia") or cfg.get("emergencia")
    if emer:
        linhas.append(("Emergência do consultório", emer))
    if cfg.get("samu", True) not in (False, "nao", "não"):
        linhas.append(("SAMU", "192"))
    itens = [{"titulo": a, "texto": b} for a, b in linhas]
    return {"titulo": "CONTATOS", "itens": itens, "linhas": linhas}


def caixa_contatos(c, x, y, w, linhas):
    """Caixa compacta de contatos, sem ícones. Retorna o novo y."""
    h = 15 * len(linhas) + 12
    c.setStrokeColor(L.CTX["accent"] if L.CTX["modelo"] == 3 else L.INK)
    c.setLineWidth(0.7)
    c.roundRect(x - 10, y - h + 6, w + 20, h, 6, stroke=1, fill=0)
    yy = y - 8
    for rot, val in linhas:
        c.setFillColor(L.INK)
        c.setFont(L.CTX["B"], 10)
        c.drawString(x, yy, rot + ":")
        c.setFont(L.CTX["F"], 10)
        c.drawString(x + c.stringWidth(rot + ": ", L.CTX["B"], 10) + 4, yy, val)
        yy -= 15
    return y - h - 4


def fecho(c, cfg, y, dados):
    """Data e assinatura, versão compacta para as cartas."""
    W, M, m = L.CTX["W"], L.CTX["M"], L.CTX["modelo"]
    local = dados.get("local_data") or f'{cfg.get("cidade_uf", "[Cidade/UF]")}, {L.data_extenso()}'
    c.setFillColor(L.INK)
    c.setFont(L.CTX["F"], 10)
    if m == 1:
        c.drawCentredString(W / 2, y, local)
        cx = W / 2
    else:
        c.drawString(M, y, local)
        cx = W - M - 110 if m == 2 else M + 110
    y -= 34
    c.setStrokeColor(L.INK)
    c.setLineWidth(0.7)
    c.line(cx - 110, y, cx + 110, y)
    c.setFont(L.CTX["B"], 9.5)
    c.drawCentredString(cx, y - 12, cfg.get("nome", ""))
    c.setFont(L.CTX["F"], 9)
    c.drawCentredString(cx, y - 24, f'{cfg.get("titulo", "Cirurgião-dentista")} – {cfg.get("registro", "")}')


# ---------- desenho ----------
def _estilos():
    return (ParagraphStyle("t", fontName=L.CTX["B"], fontSize=10.5, leading=13, alignment=TA_LEFT, textColor=L.INK),
            ParagraphStyle("x", fontName=L.CTX["F"], fontSize=9.5, leading=12.6, alignment=TA_LEFT, textColor=L.INK))


def _tint():
    a = L.CTX["accent"]
    return colors.Color(1 - (1 - a.red) * 0.16, 1 - (1 - a.green) * 0.16, 1 - (1 - a.blue) * 0.16)


def icone(c, nome, x, yc):
    m = L.CTX["modelo"]
    if m == 1:
        c.setStrokeColor(colors.HexColor("#9A9A9A"))
        c.setLineWidth(0.8)
        c.circle(x + R, yc, R)
        icones.desenhar(c, nome, x + R, yc, R * 0.55, L.INK)
    elif m == 2:
        icones.desenhar(c, nome, x + R, yc, R * 0.5, L.INK)
    else:
        c.setFillColor(_tint())
        c.circle(x + R, yc, R, stroke=0, fill=1)
        icones.desenhar(c, nome, x + R, yc, R * 0.55, L.CTX["accent"])


GAP, SEC, PAD = 8, 21, 4   # espacos verticais; renderizar() compacta se sobrar uma pagina quase vazia


def item(c, x, y, w, it):
    st, sx = _estilos()
    tw = w - (2 * R + 12)
    pt = Paragraph(f"<b>{L.esc(it['titulo'])}</b>", st)
    px = Paragraph(L.esc(it["texto"]), sx)
    _, h1 = pt.wrap(tw, 2000)
    _, h2 = px.wrap(tw, 2000)
    h = max(2 * R, h1 + h2 + 3)
    icone(c, it.get("icone", "alerta"), x, y - R - 1)
    pt.drawOn(c, x + 2 * R + 12, y - h1)
    px.drawOn(c, x + 2 * R + 12, y - h1 - 3 - h2)
    return y - h - GAP, h


def altura_item(w, it):
    st, sx = _estilos()
    tw = w - (2 * R + 12)
    _, h1 = Paragraph(f"<b>{L.esc(it['titulo'])}</b>", st).wrap(tw, 2000)
    _, h2 = Paragraph(L.esc(it["texto"]), sx).wrap(tw, 2000)
    return max(2 * R, h1 + h2 + 3) + GAP


def secao_titulo(c, x, y, w, texto):
    m = L.CTX["modelo"]
    c.setFont(L.CTX["B"], 9.5 if m != 3 else 10.5)
    if m == 1:
        c.setFillColor(L.GRAY)
        c.drawString(x, y, texto)
        c.setStrokeColor(L.LINE)
        c.setLineWidth(0.5)
        c.line(x + c.stringWidth(texto, L.CTX["B"], 9.5) + 8, y + 3, x + w, y + 3)
    elif m == 2:
        c.setFillColor(L.INK)
        tw = c.stringWidth(texto, L.CTX["B"], 9.5)
        c.drawCentredString(x + w / 2, y, texto)
        c.setStrokeColor(L.INK)
        c.setLineWidth(0.4)
        c.line(x, y + 3, x + w / 2 - tw / 2 - 10, y + 3)
        c.line(x + w / 2 + tw / 2 + 10, y + 3, x + w, y + 3)
    else:
        c.setFillColor(L.CTX["accent"])
        c.drawString(x, y, texto)
        c.rect(x, y - 6, 26, 2, stroke=0, fill=1)
    c.setFillColor(L.INK)
    return y - SEC


def nova_pagina(c, cfg):
    """Página de continuação com cabeçalho compacto (nome, registro e linha)."""
    c.showPage()
    W, H, M, m = L.CTX["W"], L.CTX["H"], L.CTX["M"], L.CTX["modelo"]
    if m == 3:
        c.setFillColor(L.CTX["accent"])
        c.rect(0, 0, 10, H, fill=1, stroke=0)
    L.rodape(c, cfg)
    y = H - 44
    c.setFillColor(L.CTX["accent"] if m == 3 else L.INK)
    c.setFont(L.CTX["B"], 11)
    c.drawString(M, y, cfg.get("nome", ""))
    c.setFillColor(L.GRAY)
    c.setFont(L.CTX["F"], 9)
    c.drawRightString(W - M, y, f'{cfg.get("titulo", "Cirurgião-dentista")} – {cfg.get("registro", "")}')
    c.setStrokeColor(L.CTX["accent"] if m == 3 else L.INK)
    c.setLineWidth(0.8)
    c.line(M, y - 8, W - M, y - 8)
    c.setFillColor(L.INK)
    return y - 34


def _renderizar(carta, cfg, dados, saida, modelo=1, formato="a4"):
    L.setup(modelo, formato, cfg)
    W, H, M = L.CTX["W"], L.CTX["H"], L.CTX["M"]
    w = W - 2 * M
    c = canvas.Canvas(saida, pagesize=(W, H))
    c.setTitle(carta["titulo"])
    y = L.cabecalho(c, cfg)
    y = L.titulo(c, carta["titulo"].upper(), y)
    L.campo(c, M, y, w, "Para:", dados.get("paciente", ""))
    y -= 36
    secoes = list(carta["secoes"])
    if carta["contatos"]:
        secoes.append(contatos(cfg, dados))
    for s in secoes:
        if s.get("linhas"):
            if y - 21 - (15 * len(s["linhas"]) + 16) < BOTTOM:
                y = nova_pagina(c, cfg)
            y = secao_titulo(c, M, y, w, s["titulo"])
            y = caixa_contatos(c, M, y + 6, w, s["linhas"]) - 4
            continue
        if y - 24 - altura_item(w, s["itens"][0]) < BOTTOM:
            y = nova_pagina(c, cfg)
        y -= 5
        y = secao_titulo(c, M, y, w, s["titulo"])
        topo, pag = y + 9, c.getPageNumber()
        for it in s["itens"]:
            if y - altura_item(w, it) < BOTTOM:
                y = nova_pagina(c, cfg)
            y, _ = item(c, M, y, w, it)
        if s.get("destaque") and c.getPageNumber() == pag:
            c.setStrokeColor(L.CTX["accent"] if modelo == 3 else L.INK)
            c.setLineWidth(0.7)
            c.roundRect(M - 10, y + 6, w + 20, topo - y - 4, 6, stroke=1, fill=0)
            y -= 6
        y -= PAD
    if y < BOTTOM + 70:
        y = nova_pagina(c, cfg)
    fecho(c, cfg, y - 6, dados)
    paginas = c.getPageNumber()
    c.showPage()
    c.save()
    return paginas


def renderizar(carta, cfg, dados, saida, modelo=1, formato="a4"):
    """Gera o PDF. Se a carta passar de uma pagina por pouco, compacta os espacos (ate 3 niveis)."""
    global GAP, SEC, PAD
    original = (GAP, SEC, PAD)
    try:
        for gap, sec, pad in ((8, 21, 4), (6, 18, 3), (4, 15, 2), (3, 13, 1)):
            GAP, SEC, PAD = gap, sec, pad
            if _renderizar(carta, cfg, dados, saida, modelo, formato) == 1:
                return
        GAP, SEC, PAD = original
        _renderizar(carta, cfg, dados, saida, modelo, formato)  # nao coube em uma pagina: espacamento normal
    finally:
        GAP, SEC, PAD = original


def texto_mensagem(carta, cfg, dados):
    linhas = [f"*{carta['titulo']}*"]
    if dados.get("paciente"):
        linhas.append(f"Para: {dados['paciente']}")
    secoes = list(carta["secoes"]) + ([contatos(cfg, dados)] if carta["contatos"] else [])
    for s in secoes:
        linhas += ["", f"*{s['titulo']}*"]
        for it in s["itens"]:
            linhas.append(f"- *{it['titulo']}*: {it['texto']}")
    # (contatos já entram como itens com título e texto)
    linhas += ["", f"{cfg.get('nome', '')}, {cfg.get('titulo', 'Cirurgião-dentista')} - {cfg.get('registro', '')}"]
    return "\n".join(linhas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("carta", nargs="?", help="id da carta, ou 'demo'")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--config")
    ap.add_argument("--dados")
    ap.add_argument("--ajustes")
    ap.add_argument("--saida")
    ap.add_argument("--modelo", type=int, choices=[1, 2, 3])
    ap.add_argument("--formato", choices=["a4", "a5"], default="a4")
    ap.add_argument("--texto", help="grava também a versão em texto (mensagem)")
    a = ap.parse_args()
    cat = carregar()
    if a.listar or not a.carta:
        for c in cat["cartas"]:
            print(f"{c['id']:24s} {c['nome']}")
        return 0
    if not a.config or not a.saida:
        raise SystemExit("Informe --config e --saida.")
    cfg = json.load(open(a.config, encoding="utf-8"))
    dados = json.load(open(a.dados, encoding="utf-8")) if a.dados else {}
    modelo = a.modelo or int(cfg.get("modelo", 1))
    if a.carta == "demo":
        os.makedirs(a.saida, exist_ok=True)
        for c in cat["cartas"]:
            renderizar(montar(cat, c["id"]), cfg, dados, os.path.join(a.saida, f"m{modelo}_{c['id']}.pdf"), modelo, a.formato)
        print("ok:", a.saida)
        return 0
    aj = json.load(open(a.ajustes, encoding="utf-8")) if a.ajustes else None
    carta = montar(cat, a.carta, aj)
    renderizar(carta, cfg, dados, a.saida, modelo, a.formato)
    if a.texto:
        open(a.texto, "w", encoding="utf-8").write(texto_mensagem(carta, cfg, dados))
    print("ok:", a.saida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
