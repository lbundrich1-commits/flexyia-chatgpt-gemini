#!/usr/bin/env python3
"""Gerador de documentos clínicos odontológicos em PDF.

Três modelos de layout (1 Clássico, 2 Elegante, 3 Moderno), A4 ou A5.
Base: Manual do Prontuário do CFO (2026, anexos 6, 7 e 8) e modelo vigente
(versão 2) da Receita de Controle Especial da Anvisa.
Este script só formata. Não escolhe medicamento, dose, exame nem conduta.

Uso:
  python gerar.py <tipo> --config config.json --dados dados.json --saida arq.pdf [--modelo 1|2|3] [--formato a4|a5]
  python gerar.py demo --config config.json --saida pasta
Tipos: receita, especial, exame, atestado, comparecimento, acompanhamento,
       encaminhamento-medico, encaminhamento-odonto, relatorio
"""
import argparse
import json
import os
import sys
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4, A5
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOGO = os.path.join(HERE, "..", "references", "exames-catalogo.json")
INK = colors.black
GRAY = colors.HexColor("#555555")
LINE = colors.HexColor("#8A8A8A")
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
MODELOS = {
    1: {"nome": "Clássico", "fonte": "Helvetica", "bold": "Helvetica-Bold"},
    2: {"nome": "Elegante", "fonte": "Times-Roman", "bold": "Times-Bold"},
    3: {"nome": "Moderno", "fonte": "Helvetica", "bold": "Helvetica-Bold"},
}
CTX = {}


def setup(modelo, formato, cfg, forcar_a4=False):
    W, H = A5 if (formato == "a5" and not forcar_a4) else A4
    m = MODELOS[modelo]
    CTX.update(modelo=modelo, W=W, H=H, M=36 if W < 500 else 52, F=m["fonte"], B=m["bold"],
               accent=colors.HexColor(cfg.get("cor", "#1B6E8C")))


# ---------- utilidades ----------
def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def data_extenso(d=None):
    d = d or date.today()
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


_U = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez",
      "onze", "doze", "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
_D = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
_C = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos",
      "setecentos", "oitocentos", "novecentos"]


def por_extenso(n):
    n = int(n)
    if n < 20:
        return _U[n]
    if n < 100:
        d, u = divmod(n, 10)
        return _D[d] + (f" e {_U[u]}" if u else "")
    if n == 100:
        return "cem"
    c, r = divmod(n, 100)
    return _C[c] + (f" e {por_extenso(r)}" if r else "")


def estilo(justify=True, size=11, leading=17):
    return ParagraphStyle("p", fontName=CTX["F"], fontSize=size, leading=leading,
                          alignment=TA_JUSTIFY if justify else TA_LEFT, textColor=INK)


def para(c, texto, x, y, w, justify=True):
    p = Paragraph(texto, estilo(justify))
    _, h = p.wrap(w, 2000)
    p.drawOn(c, x, y - h)
    return y - h


def ph(valor, rotulo):
    """Valor informado ou marcador entre colchetes. Nunca inventa dado."""
    return esc(valor) if valor else f"[{rotulo}]"


def campo(c, x, y, w, rotulo, valor=""):
    c.setFillColor(INK)
    c.setFont(CTX["B"], 9)
    c.drawString(x, y, rotulo)
    lw = c.stringWidth(rotulo, CTX["B"], 9) + 5
    c.setFont(CTX["F"], 10.5)
    c.drawString(x + lw, y, valor or "")
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(x + lw, y - 3, x + w, y - 3)


# ---------- partes da página ----------
def logo(c, cfg, x, y_top, align):
    p = cfg.get("logo")
    if not p or not os.path.exists(p):
        return 0
    img = ImageReader(p)
    iw, ih = img.getSize()
    s = min(46 / ih, 130 / iw)
    w, h = iw * s, ih * s
    x = x - w if align == "right" else (x - w / 2 if align == "center" else x)
    c.drawImage(img, x, y_top - h, w, h, mask="auto")
    return h


def rodape(c, cfg):
    W, M, m = CTX["W"], CTX["M"], CTX["modelo"]
    linhas = [t for t in (cfg.get("endereco"), cfg.get("contato")) if t]
    if m == 2 and linhas:
        c.setStrokeColor(INK)
        c.setLineWidth(0.5)
        c.line(M, 52, W - M, 52)
        c.setFont(CTX["F"], 9)
        c.setFillColor(GRAY)
        c.drawCentredString(W / 2, 40, "  ·  ".join(linhas))
    elif m == 3 and cfg.get("contato"):
        c.setStrokeColor(CTX["accent"])
        c.setLineWidth(1)
        c.line(M, 48, W - M, 48)
        c.setFont(CTX["F"], 8.5)
        c.setFillColor(GRAY)
        c.drawString(M, 36, cfg.get("contato", ""))


def cabecalho(c, cfg):
    W, H, M, m = CTX["W"], CTX["H"], CTX["M"], CTX["modelo"]
    F, B = CTX["F"], CTX["B"]
    reg = f'{cfg.get("titulo", "Cirurgião-dentista")} – {cfg.get("registro", "")}'
    if m == 1:
        logo(c, cfg, W - M, H - 38, "right")
        y = H - 54
        c.setFillColor(INK)
        c.setFont(B, 14)
        c.drawString(M, y, cfg.get("nome", ""))
        c.setFont(F, 9.5)
        y -= 15
        c.drawString(M, y, reg)
        for k in ("especialidade", "endereco", "contato"):
            if cfg.get(k):
                y -= 12.5
                c.drawString(M, y, cfg[k])
        y -= 10
        c.setStrokeColor(INK)
        c.setLineWidth(0.8)
        c.line(M, y, W - M, y)
        return y - 30
    if m == 2:
        y = H - 40
        h = logo(c, cfg, W / 2, y, "center")
        y -= (h + 16) if h else 14
        c.setFillColor(INK)
        c.setFont(B, 16)
        c.drawCentredString(W / 2, y, cfg.get("nome", ""))
        c.setFont(F, 10.5)
        y -= 15
        c.drawCentredString(W / 2, y, reg)
        if cfg.get("especialidade"):
            y -= 13
            c.drawCentredString(W / 2, y, cfg["especialidade"])
        y -= 12
        c.setStrokeColor(INK)
        c.setLineWidth(0.8)
        c.line(M, y, W - M, y)
        c.setLineWidth(0.3)
        c.line(M, y - 3, W - M, y - 3)
        rodape(c, cfg)
        return y - 34
    # modelo 3
    c.setFillColor(CTX["accent"])
    c.rect(0, 0, 10, H, fill=1, stroke=0)
    logo(c, cfg, W - M, H - 38, "right")
    y = H - 56
    c.setFont(B, 16)
    c.drawString(M, y, cfg.get("nome", ""))
    c.setFillColor(GRAY)
    c.setFont(F, 9.5)
    y -= 15
    c.drawString(M, y, reg)
    if cfg.get("especialidade"):
        y -= 12.5
        c.drawString(M, y, cfg["especialidade"])
    y -= 12
    c.setStrokeColor(CTX["accent"])
    c.setLineWidth(1.4)
    c.line(M, y, W - M, y)
    rodape(c, cfg)
    return y - 30


def titulo(c, texto, y):
    W, M, m = CTX["W"], CTX["M"], CTX["modelo"]
    c.setFillColor(INK)
    if m == 1:
        c.setFont(CTX["B"], 13)
        c.drawCentredString(W / 2, y, texto)
        return y - 30
    if m == 2:
        c.setFont(CTX["B"], 14)
        sp = 1.6
        w = c.stringWidth(texto, CTX["B"], 14) + sp * (len(texto) - 1)
        t = c.beginText((W - w) / 2, y)
        t.setFont(CTX["B"], 14)
        t.setCharSpace(sp)
        t.textOut(texto)
        t.setCharSpace(0)  # o espaçamento persiste no estado gráfico: zerar
        c.drawText(t)
        return y - 32
    c.setFillColor(CTX["accent"])
    c.setFont(CTX["B"], 15)
    c.drawString(M, y, texto)
    c.rect(M, y - 9, 38, 2.5, fill=1, stroke=0)
    c.setFillColor(INK)
    return y - 38


def bloco_paciente(c, y, d, endereco=True):
    W, M = CTX["W"], CTX["M"]
    wf = W - 2 * M
    campo(c, M, y, wf, "Paciente:", d.get("paciente", ""))
    y -= 24
    campo(c, M, y, wf * 0.52, "RG / CPF:", d.get("documento", ""))
    campo(c, M + wf * 0.56, y, wf * 0.44, "Data de nascimento:", d.get("nascimento", ""))
    y -= 24
    if endereco:
        campo(c, M, y, wf, "Endereço:", d.get("endereco_paciente", ""))
        y -= 24
    campo(c, M, y, wf * 0.5, "Telefone:", d.get("telefone_paciente", ""))
    return y - 34


def assinatura(c, cfg, y, d, ciencia=None):
    W, M, m = CTX["W"], CTX["M"], CTX["modelo"]
    local = d.get("local_data") or f'{cfg.get("cidade_uf", "[Cidade/UF]")}, {data_extenso()}'
    c.setFillColor(INK)
    c.setFont(CTX["F"], 10.5)
    if m == 1:
        c.drawCentredString(W / 2, y, local)
        cx = W / 2
    else:
        c.drawString(M, y, local)
        cx = W - M - 120 if m == 2 else M + 120
    y -= 62
    c.setStrokeColor(INK)
    c.setLineWidth(0.7)
    c.line(cx - 120, y, cx + 120, y)
    c.setFont(CTX["B"], 10)
    c.drawCentredString(cx, y - 14, cfg.get("nome", ""))
    c.setFont(CTX["F"], 9.5)
    c.drawCentredString(cx, y - 27, f'{cfg.get("titulo", "Cirurgião-dentista")} – {cfg.get("registro", "")}')
    if ciencia:
        c.setFont(CTX["F"], 9)
        c.setFillColor(GRAY)
        c.drawString(M, y - 62, ciencia)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.line(M + c.stringWidth(ciencia, CTX["F"], 9) + 6, y - 62, W - M, y - 62)
    return y - 40


# ---------- documentos ----------
def receita(c, cfg, d):
    W, M = CTX["W"], CTX["M"]
    y = cabecalho(c, cfg)
    y = titulo(c, "RECEITA", y)
    y = bloco_paciente(c, y, d)
    meds = d.get("medicamentos") or [{}]
    c.setFillColor(INK)
    for i, m in enumerate(meds, 1):
        c.setFont(CTX["B"], 10.5)
        c.drawString(M, y, f'{i}) {m.get("uso") or "[Uso interno / Uso externo]"}')
        y -= 17
        l1 = " – ".join(x for x in [m.get("nome"), m.get("concentracao"), m.get("quantidade"), m.get("forma")] if x)
        y = para(c, f'<b>{ph(l1, "Medicamento – concentração – quantidade (por extenso) – forma")}</b>', M + 14, y, W - 2 * M - 14, False)
        y = para(c, ph(m.get("posologia"), "Posologia – intervalo entre doses – duração"), M + 14, y - 3, W - 2 * M - 14, False)
        y -= 18
    if d.get("recomendacoes"):
        c.setFont(CTX["B"], 10.5)
        c.drawString(M, y, "Recomendações:")
        y = para(c, esc(d["recomendacoes"]), M, y - 6, W - 2 * M, False) - 12
    assinatura(c, cfg, max(y - 20, 150), d)


def carregar_catalogo():
    try:
        return json.load(open(CATALOGO, encoding="utf-8"))
    except Exception:
        return None


def grupos_exames(d):
    if d.get("grupos"):
        return d["grupos"]
    cat = carregar_catalogo()
    grupos = {}
    if cat:
        ex = cat["exames"]
        bl = {b["id"]: b for b in cat["blocos"]}

        def itens(b):
            out = []
            for i in b.get("inclui", []):
                out += itens(bl[i])
            return out + [ex[e]["nome_pedido"] for e in b.get("exames", [])]
        for bid in d.get("blocos", []):
            if bid in bl:
                vistos, lista = set(), []
                for it in itens(bl[bid]):
                    if it not in vistos:
                        vistos.add(it)
                        lista.append(it)
                grupos[bl[bid]["titulo"]] = lista
        avulsos = [ex[e]["nome_pedido"] if e in ex else e for e in d.get("exames", [])]
        if avulsos:
            grupos["Outros exames" if grupos else ""] = avulsos
    elif d.get("exames"):
        grupos[""] = list(d["exames"])
    return grupos or {"": ["[Exame solicitado]"]}


def exame(c, cfg, d):
    W, M = CTX["W"], CTX["M"]
    y = cabecalho(c, cfg)
    y = titulo(c, "SOLICITAÇÃO DE EXAMES", y)
    y = bloco_paciente(c, y, d, endereco=False)
    c.setFillColor(INK)
    c.setFont(CTX["B"], 11)
    c.drawString(M, y, "Solicito:")
    y -= 22
    for nome, itens in grupos_exames(d).items():
        if nome:
            c.setFont(CTX["B"], 10)
            c.setFillColor(GRAY)
            c.drawString(M, y, nome.upper())
            c.setFillColor(INK)
            y -= 16
        for it in itens:
            c.setFont(CTX["F"], 11)
            c.drawString(M + 6, y, "•")
            y = para(c, esc(it), M + 20, y + 11, W - 2 * M - 20, False) - 5
        y -= 8
    if d.get("indicacao"):
        c.setFont(CTX["B"], 10.5)
        c.drawString(M, y - 4, "Indicação clínica:")
        y = para(c, esc(d["indicacao"]), M, y - 10, W - 2 * M, False) - 10
    assinatura(c, cfg, max(y - 24, 150), d)


FINALIDADES = {"trabalhista": "trabalhistas", "trabalhistas": "trabalhistas", "escolar": "escolares",
               "escolares": "escolares", "desportiva": "desportivas", "desportivas": "desportivas",
               "desportivo": "desportivas"}
ATOS = {"consulta": "consulta odontológica", "cirurgia": "cirurgia odontológica",
        "procedimento": "procedimento odontológico"}


def atestado(c, cfg, d):
    W, M = CTX["W"], CTX["M"]
    y = cabecalho(c, cfg)
    y = titulo(c, "ATESTADO ODONTOLÓGICO", y - 6)
    fin = d.get("finalidade")
    fim = ph(FINALIDADES.get(str(fin).lower(), fin) if fin else None, "finalidade: trabalhistas / escolares / desportivas")
    pac = ph(d.get("paciente"), "nome completo do paciente")
    doc = ph(d.get("documento"), "RG ou CPF nº")
    ato = ph(ATOS.get(d.get("ato", "")), "consulta / cirurgia / procedimento odontológico")
    cid = d.get("cid")
    if isinstance(cid, list):
        cid = ", ".join(cid)
    resp = d.get("responsavel")
    if resp:
        pedido = f"a pedido do(a) responsável legal <b>{esc(resp)}</b>, {ph(d.get('documento_responsavel'), 'RG ou CPF nº do responsável')}"
    else:
        pedido = "a pedido do(a) interessado(a)"
    txt = (f"Atesto, para fins {fim}, e {pedido}, que o(a) paciente <b>{pac}</b>, {doc}, esteve em {ato}, "
           f"no dia {ph(d.get('data_atendimento'), 'dd/mm/aaaa')}, das {ph(d.get('hora_inicio'), 'hh:mm')} às {ph(d.get('hora_fim'), 'hh:mm')} horas, "
           f"devendo permanecer {ph(d.get('repouso'), 'tempo de repouso, em horas ou dias')} em repouso, "
           f"retornando às suas atividades no dia {ph(d.get('retorno_data'), 'dd/mm/aaaa')}, às {ph(d.get('retorno_hora'), 'hh:mm')} horas.")
    y = para(c, txt, M, y, W - 2 * M)
    if cid:
        y = para(c, f"CID-11: <b>{esc(cid)}</b>, mencionado a pedido do(a) paciente" + (" (ou responsável legal)." if resp else "."), M, y - 12, W - 2 * M)
    y -= 40
    assinatura(c, cfg, y, d, ciencia="Ciente / De acordo (paciente ou responsável legal, na via arquivada pelo profissional):")


def comparecimento(c, cfg, d):
    W, M = CTX["W"], CTX["M"]
    y = cabecalho(c, cfg)
    y = titulo(c, "DECLARAÇÃO DE COMPARECIMENTO", y - 6)
    txt = (f"Declaro, para fins {ph(d.get('finalidade'), 'finalidade específica')} e a pedido do(a) interessado(a), que o(a) paciente "
           f"<b>{ph(d.get('paciente'), 'nome completo do paciente')}</b>, {ph(d.get('documento'), 'RG ou CPF nº')}, "
           f"compareceu a este consultório odontológico, onde esteve sob meus cuidados profissionais, "
           f"no dia {ph(d.get('data_atendimento'), 'dd/mm/aaaa')}, das {ph(d.get('hora_inicio'), 'hh:mm')} às {ph(d.get('hora_fim'), 'hh:mm')} horas.")
    y = para(c, txt, M, y, W - 2 * M) - 40
    assinatura(c, cfg, y, d)


def acompanhamento(c, cfg, d):
    W, M = CTX["W"], CTX["M"]
    y = cabecalho(c, cfg)
    y = titulo(c, "DECLARAÇÃO DE ACOMPANHAMENTO", y - 6)
    txt = (f"Declaro, para fins {ph(d.get('finalidade'), 'finalidade específica')} e a pedido do(a) interessado(a), que o(a) Sr(a). "
           f"<b>{ph(d.get('acompanhante'), 'nome do acompanhante')}</b>, {ph(d.get('documento_acompanhante'), 'RG ou CPF nº')}, "
           f"responsável legal pelo(a) paciente <b>{ph(d.get('paciente'), 'nome completo do paciente')}</b>, "
           f"{ph(d.get('documento'), 'RG ou CPF nº do paciente')}, acompanhou o(a) paciente durante o atendimento odontológico por mim realizado, "
           f"no dia {ph(d.get('data_atendimento'), 'dd/mm/aaaa')}, das {ph(d.get('hora_inicio'), 'hh:mm')} às {ph(d.get('hora_fim'), 'hh:mm')} horas.")
    y = para(c, txt, M, y, W - 2 * M) - 40
    assinatura(c, cfg, y, d)


def _encaminhamento(c, cfg, d, medico):
    W, M = CTX["W"], CTX["M"]
    y = cabecalho(c, cfg)
    y = titulo(c, "ENCAMINHAMENTO MÉDICO" if medico else "ENCAMINHAMENTO ODONTOLÓGICO", y - 6)
    y = bloco_paciente(c, y, d)
    area = ph(d.get("area"), "área / especialidade a ser consultada")
    proc = ph(d.get("procedimento"), "descrever em detalhe o procedimento planejado")
    if medico:
        txt = (f"Solicitação de avaliação, conduta e parecer médico no campo da <b>{area}</b>.<br/><br/>"
               f"Encaminho o(a) paciente acima qualificado(a) para sua avaliação e/ou conduta médica, informando que necessita "
               f"realizar procedimento odontológico de <b>{proc}</b>, a ser realizado sob anestesia local, com expectativa de duração "
               f"de aproximadamente {ph(d.get('duracao'), 'nº')} hora(s).<br/><br/>"
               f"Solicito que seja especificado no parecer médico se o(a) paciente está apto(a) a ser submetido(a) ao procedimento, "
               f"com apontamento de eventuais observações e/ou cuidados médicos específicos, no pré e no pós-procedimento.")
    else:
        txt = (f"Solicitação de avaliação, conduta e parecer odontológico no campo da <b>{area}</b>.<br/><br/>"
               f"Encaminho o(a) paciente acima qualificado(a) para sua avaliação e/ou conduta odontológica, informando que necessita "
               f"realizar procedimento de <b>{proc}</b>.<br/><br/>"
               f"Dentes e área/região a serem avaliados: {ph(d.get('regiao'), 'dentes / região')}.<br/><br/>"
               f"Solicito que seja especificado no parecer odontológico apontamento sobre sua análise especializada, detalhamento "
               f"de procedimento e/ou conduta realizada, bem como eventuais observações e/ou cuidados específicos que entender pertinentes.")
    txt += f"<br/><br/>Em anamnese/inventário de saúde o(a) paciente relatou: {ph(d.get('anamnese'), 'condição, patologia ou medicação informada pelo paciente')}."
    if d.get("retorno") == "avaliacao":
        txt += "<br/><br/>Este encaminhamento é apenas para avaliação, com retorno do(a) paciente a este profissional."
    elif d.get("retorno") == "conduta":
        txt += "<br/><br/>Este encaminhamento é para avaliação e conduta, sem retorno do(a) paciente a este profissional."
    y = para(c, txt, M, y, W - 2 * M) - 36
    assinatura(c, cfg, y, d)


def encaminhamento_medico(c, cfg, d):
    _encaminhamento(c, cfg, d, True)


def encaminhamento_odonto(c, cfg, d):
    _encaminhamento(c, cfg, d, False)


def relatorio(c, cfg, d):
    W, M = CTX["W"], CTX["M"]
    y = cabecalho(c, cfg)
    y = titulo(c, "RELATÓRIO ODONTOLÓGICO", y - 6)
    y = bloco_paciente(c, y, d, endereco=False)
    corpo = ph(d.get("texto"), "texto do relatório, conforme ditado e revisado pelo profissional").replace("\n", "<br/>")
    y = para(c, corpo, M, y, W - 2 * M) - 36
    assinatura(c, cfg, y, d)


def _caixa(c, x, y_top, w, h, titulo_txt=None):
    c.setStrokeColor(INK)
    c.setLineWidth(0.9)
    c.rect(x, y_top - h, w, h)
    if titulo_txt:
        c.setFillColor(INK)
        c.rect(x, y_top - 17, w, 17, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont(CTX["B"], 8.5)
        c.drawCentredString(x + w / 2, y_top - 12, titulo_txt)
        c.setFillColor(INK)


def especial(c, cfg, d):
    """Receita de Controle Especial, 2 vias, conforme o modelo vigente (versão 2) da Anvisa. Sempre A4."""
    W, H, M = CTX["W"], CTX["H"], CTX["M"]
    F, B = CTX["F"], CTX["B"]
    wf = W - 2 * M
    for via in (1, 2):
        y = H - 48
        c.setFillColor(INK)
        c.setFont(B, 14)
        c.drawCentredString(W / 2, y, "RECEITA DE CONTROLE ESPECIAL")
        y -= 14
        _caixa(c, M, y, wf, 78, "IDENTIFICAÇÃO DO EMITENTE")
        c.setFont(B, 10)
        c.drawString(M + 8, y - 32, f'{cfg.get("nome", "")}  –  {cfg.get("registro", "")}')
        c.setFont(F, 9.5)
        c.drawString(M + 8, y - 46, f'{cfg.get("endereco", "")}  {cfg.get("cidade_uf", "")}')
        c.drawString(M + 8, y - 60, f'Telefone: {cfg.get("contato", "")}')
        y -= 90
        c.setFont(B if via == 1 else F, 9.5)
        c.drawString(M, y, ("[X] " if via == 1 else "[  ] ") + "1ª VIA – RETENÇÃO PELA FARMÁCIA")
        c.setFont(B if via == 2 else F, 9.5)
        c.drawString(M + 250, y, ("[X] " if via == 2 else "[  ] ") + "2ª VIA – PACIENTE")
        y -= 12
        _caixa(c, M, y, wf, 58, "IDENTIFICAÇÃO DO PACIENTE")
        campo(c, M + 8, y - 34, wf - 16, "NOME COMPLETO:", d.get("paciente", "[nome completo]"))
        campo(c, M + 8, y - 50, wf - 16, "CPF ou, se estrangeiro, PASSAPORTE Nº:", d.get("documento", "[CPF]"))
        y -= 70
        h_presc = 250
        _caixa(c, M, y, wf, h_presc, "PRESCRIÇÃO")
        yy = y - 34
        for i, m in enumerate(d.get("medicamentos") or [{}], 1):
            l1 = " – ".join(x for x in [m.get("nome"), m.get("concentracao"), m.get("quantidade"), m.get("forma")] if x)
            yy = para(c, f'<b>{i}) {m.get("uso") or "[Uso]"}</b>', M + 10, yy, wf - 20, False) - 2
            yy = para(c, f'<b>{ph(l1, "Medicamento – concentração – quantidade em algarismos e por extenso – forma")}</b>', M + 10, yy, wf - 20, False)
            yy = para(c, ph(m.get("posologia"), "Posologia – intervalo – duração"), M + 10, yy - 2, wf - 20, False) - 12
        y -= h_presc + 12
        campo(c, M, y - 6, 150, "DATA:", d.get("data", data_extenso()))
        y -= 38
        c.setStrokeColor(INK)
        c.setLineWidth(0.7)
        c.line(M + 150, y, W - M, y)
        c.setFont(F, 8)
        c.drawString(M + 150, y - 10, "IDENTIFICAÇÃO E ASSINATURA DO PRESCRITOR")
        y -= 28
        _caixa(c, M, y, wf, 100, "IDENTIFICAÇÃO DO COMPRADOR")
        c.setFont(F, 7.5)
        c.setFillColor(GRAY)
        c.drawString(M + 8, y - 26, "*Impressão opcional (Portaria nº 6/99, art. 85, alínea c): a farmácia pode apor estes dados por carimbo no verso.")
        c.setFillColor(INK)
        campo(c, M + 8, y - 42, wf - 16, "NOME COMPLETO:")
        campo(c, M + 8, y - 57, wf - 16, "CPF ou, se estrangeiro, PASSAPORTE Nº:")
        campo(c, M + 8, y - 72, wf - 16, "ENDEREÇO COMPLETO:")
        campo(c, M + 8, y - 87, (wf - 16) * 0.6, "CIDADE:")
        campo(c, M + 8 + (wf - 16) * 0.64, y - 87, (wf - 16) * 0.36, "TELEFONE:")
        c.setFont(F, 8.5)
        c.drawCentredString(W / 2, 36, "1ª via – Retenção pela Farmácia  /  2ª via – Paciente")
        c.showPage()


TIPOS = {
    "receita": receita, "especial": especial, "exame": exame, "atestado": atestado,
    "comparecimento": comparecimento, "acompanhamento": acompanhamento,
    "encaminhamento-medico": encaminhamento_medico, "encaminhamento-odonto": encaminhamento_odonto,
    "relatorio": relatorio,
}


def gerar(tipo, cfg, dados, saida, modelo=1, formato="a4"):
    setup(modelo, formato, cfg, forcar_a4=(tipo == "especial"))
    c = canvas.Canvas(saida, pagesize=(CTX["W"], CTX["H"]))
    c.setTitle(tipo)
    TIPOS[tipo](c, cfg, dados)
    if tipo != "especial":
        c.showPage()
    c.save()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tipo", choices=list(TIPOS) + ["demo"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--dados")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--modelo", type=int, choices=[1, 2, 3])
    ap.add_argument("--formato", choices=["a4", "a5"], default="a4")
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    modelo = a.modelo or int(cfg.get("modelo", 1))
    if a.tipo == "demo":
        os.makedirs(a.saida, exist_ok=True)
        for m in (1, 2, 3):
            for t in TIPOS:
                gerar(t, cfg, {}, os.path.join(a.saida, f"modelo{m}_{t}.pdf"), m, a.formato)
        print("ok:", a.saida)
        return
    dados = json.load(open(a.dados, encoding="utf-8")) if a.dados else {}
    gerar(a.tipo, cfg, dados, a.saida, modelo, a.formato)
    print("ok:", a.saida)


if __name__ == "__main__":
    sys.exit(main())
