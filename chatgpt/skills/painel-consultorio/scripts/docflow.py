"""Motor de documento corrido (texto, campos, tabelas, assinaturas) sobre layout_base.

Os 3 modelos (1 Classico, 2 Elegante, 3 Moderno) vem de layout_base. Copie este arquivo e
layout_base.py juntos para qualquer skill que gere PDF. So formata; nao cria conteudo clinico.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_base as L  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402
from reportlab.platypus import Paragraph  # noqa: E402

BOTTOM = 62


def _st(size=10.5, leading=None, just=True, bold=False, color=None, left=0):
    return ParagraphStyle("p", fontName=L.CTX["B"] if bold else L.CTX["F"], fontSize=size,
                          leading=leading or size * 1.42, alignment=TA_JUSTIFY if just else TA_LEFT,
                          textColor=color or L.INK, leftIndent=0)


def nova_pagina(c, cfg):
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


class Doc:
    def __init__(self, cfg, saida, modelo=1, formato="a4", titulo_pdf="Documento", cabecalho=True):
        self.cfg = cfg
        L.setup(modelo, formato, cfg)
        self.c = canvas.Canvas(saida, pagesize=(L.CTX["W"], L.CTX["H"]))
        self.c.setTitle(titulo_pdf)
        self.W, self.H, self.M = L.CTX["W"], L.CTX["H"], L.CTX["M"]
        self.w = self.W - 2 * self.M
        self.y = L.cabecalho(self.c, cfg)

    # -- controle de pagina
    def _cabe(self, h):
        if self.y - h < BOTTOM:
            self.y = nova_pagina(self.c, self.cfg)

    def _par(self, texto, largura=None, **kw):
        p = Paragraph(texto, _st(**kw))
        return p, p.wrap(largura or self.w, 4000)[1]

    # -- blocos
    def titulo(self, texto):
        """Titulo nos 3 modelos; se for largo demais, quebra em duas linhas."""
        m = L.CTX["modelo"]
        tam = {1: 13, 2: 14, 3: 15}[m]
        sp = 1.6 if m == 2 else 0

        def larg(s):
            return self.c.stringWidth(s, L.CTX["B"], tam) + sp * max(len(s) - 1, 0)

        if larg(texto) <= self.w:
            self.y = L.titulo(self.c, texto, self.y)
            return
        palavras = texto.split()
        melhor = min(range(1, len(palavras)), key=lambda i: abs(larg(" ".join(palavras[:i])) - larg(" ".join(palavras[i:]))))
        a, b = " ".join(palavras[:melhor]), " ".join(palavras[melhor:])
        if m == 3:
            self.c.setFillColor(L.CTX["accent"])
            self.c.setFont(L.CTX["B"], tam)
            self.c.drawString(self.M, self.y, a)
            self.c.drawString(self.M, self.y - 19, b)
            self.c.rect(self.M, self.y - 28, 38, 2.5, fill=1, stroke=0)
            self.c.setFillColor(L.INK)
            self.y -= 57
        else:
            y1 = L.titulo(self.c, a, self.y)
            self.y = L.titulo(self.c, b, y1 + 30 - 18)

    def subtitulo(self, texto):
        self._cabe(44)
        self.y -= 4
        self.c.setFillColor(L.CTX["accent"] if L.CTX["modelo"] == 3 else L.INK)
        self.c.setFont(L.CTX["B"], 11)
        self.c.drawString(self.M, self.y, texto)
        self.y -= 6
        self.c.setStrokeColor(L.LINE)
        self.c.setLineWidth(0.4)
        self.c.line(self.M, self.y, self.W - self.M, self.y)
        self.c.setFillColor(L.INK)
        self.y -= 14

    def paragrafo(self, texto, size=10.5, just=True, bold=False, color=None, gap=7):
        p, h = self._par(texto, size=size, just=just, bold=bold, color=color)
        if self.y - h >= BOTTOM:
            p.drawOn(self.c, self.M, self.y - h)
            self.y -= h
        else:
            self._cabe(60)
            for q in p.split(self.w, self.y - BOTTOM):
                hh = q.wrap(self.w, 4000)[1]
                if self.y - hh < BOTTOM:
                    self.y = nova_pagina(self.c, self.cfg)
                    sobra = q.split(self.w, self.y - BOTTOM)
                    for r in sobra:
                        h3 = r.wrap(self.w, 4000)[1]
                        if self.y - h3 < BOTTOM:
                            self.y = nova_pagina(self.c, self.cfg)
                        r.drawOn(self.c, self.M, self.y - h3)
                        self.y -= h3
                    continue
                q.drawOn(self.c, self.M, self.y - hh)
                self.y -= hh
        self.y -= gap

    def lista(self, itens, size=10.5, marcador="•"):
        for it in itens:
            p, h = self._par(it, largura=self.w - 14, size=size, just=False)
            self._cabe(h + 3)
            self.c.setFont(L.CTX["F"], size)
            self.c.setFillColor(L.INK)
            self.c.drawString(self.M + 2, self.y - size, marcador)
            p.drawOn(self.c, self.M + 14, self.y - h)
            self.y -= h + 3
        self.y -= 5

    def checklist(self, itens, size=10.5):
        for it in itens:
            p, h = self._par(it, largura=self.w - 22, size=size, just=False)
            self._cabe(h + 5)
            self.c.setStrokeColor(L.INK)
            self.c.setLineWidth(0.8)
            self.c.rect(self.M + 1, self.y - 11, 10, 10, fill=0, stroke=1)
            p.drawOn(self.c, self.M + 22, self.y - h)
            self.y -= max(h, 12) + 5
        self.y -= 4

    def campo(self, rotulo, valor="", frac=1.0):
        self._cabe(26)
        L.campo(self.c, self.M, self.y, self.w * frac, rotulo, valor)
        self.y -= 24

    def campos_lado_a_lado(self, a, b, fa=0.52):
        self._cabe(26)
        L.campo(self.c, self.M, self.y, self.w * fa, a[0], a[1] if len(a) > 1 else "")
        L.campo(self.c, self.M + self.w * (fa + 0.04), self.y, self.w * (0.96 - fa), b[0], b[1] if len(b) > 1 else "")
        self.y -= 24

    def item_numerado(self, rotulo, texto="", linhas=3):
        """Item com rotulo e texto (se houver) ou linhas em branco para escrever a mao."""
        r, hr = self._par(rotulo, size=10.5, just=False, bold=True)
        self._cabe(hr + 40)
        r.drawOn(self.c, self.M, self.y - hr)
        self.y -= hr + 4
        if texto:
            self.paragrafo(texto, size=10, just=True, gap=6)
        else:
            for _ in range(linhas):
                self._cabe(18)
                self.c.setStrokeColor(L.LINE)
                self.c.setLineWidth(0.4)
                self.c.line(self.M, self.y - 12, self.W - self.M, self.y - 12)
                self.y -= 18
            self.y -= 4

    def caixa(self, texto, size=9.5):
        p, h = self._par(texto, largura=self.w - 16, size=size, just=True, color=L.GRAY)
        self._cabe(h + 18)
        self.c.setStrokeColor(L.CTX["accent"] if L.CTX["modelo"] == 3 else L.LINE)
        self.c.setLineWidth(0.8)
        self.c.roundRect(self.M, self.y - h - 12, self.w, h + 12, 4, fill=0, stroke=1)
        p.drawOn(self.c, self.M + 8, self.y - h - 6)
        self.y -= h + 24

    def tabela(self, cab, linhas, larguras, size=9.5):
        """Tabela simples. larguras em fracao (soma 1). Quebra de pagina entre linhas."""
        ws = [self.w * f for f in larguras]

        def linha(cels, negrito=False, fundo=None):
            ps = [Paragraph(str(t), _st(size, just=False, bold=negrito)) for t in cels]
            hs = [p.wrap(w - 8, 2000)[1] for p, w in zip(ps, ws)]
            h = max(hs) + 8
            self._cabe(h)
            if fundo:
                self.c.setFillColor(fundo)
                self.c.rect(self.M, self.y - h, self.w, h, fill=1, stroke=0)
                self.c.setFillColor(L.INK)
            x = self.M
            for p, w, hp in zip(ps, ws, hs):
                p.drawOn(self.c, x + 4, self.y - 4 - hp)
                x += w
            self.c.setStrokeColor(L.LINE)
            self.c.setLineWidth(0.4)
            self.c.line(self.M, self.y - h, self.M + self.w, self.y - h)
            self.y -= h

        tint = colors.Color(L.CTX["accent"].red, L.CTX["accent"].green, L.CTX["accent"].blue, alpha=0.14)
        linha(cab, True, tint)
        for r in linhas:
            linha(r)
        self.y -= 10

    def espaco(self, h=10):
        self.y -= h

    def assinaturas(self, rotulos, local_data=None):
        """Linhas de assinatura lado a lado. rotulos = [(titulo, subtitulo), ...]."""
        self._cabe(120)
        self.y -= 6
        c = self.c
        local = local_data or f'{self.cfg.get("cidade_uf", "[Cidade/UF]")}, {L.data_extenso()}'
        c.setFont(L.CTX["F"], 10.5)
        c.setFillColor(L.INK)
        c.drawString(self.M, self.y, local)
        self.y -= 58
        col = self.w / len(rotulos)
        c.setStrokeColor(L.INK)
        c.setLineWidth(0.7)
        for i, (r, sub) in enumerate(rotulos):
            cx = self.M + col * i + col / 2
            c.line(cx - col / 2 + 12, self.y, cx + col / 2 - 12, self.y)
            c.setFont(L.CTX["B"], 9.5)
            c.drawCentredString(cx, self.y - 13, r)
            if sub:
                c.setFont(L.CTX["F"], 8.5)
                c.setFillColor(L.GRAY)
                c.drawCentredString(cx, self.y - 25, sub)
                c.setFillColor(L.INK)
        self.y -= 44

    def salvar(self):
        self.c.showPage()
        self.c.save()
