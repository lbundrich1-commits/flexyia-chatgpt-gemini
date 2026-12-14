"""Ícones em linha desenhados com o canvas do reportlab (sem fontes de emoji).

Cada ícone é desenhado num quadrado de -1 a 1 e escalado por `desenhar`.
"""


def _circ(c, x, y, r, fill=0):
    c.circle(x, y, r, stroke=1, fill=fill)


def _xicara(c):
    c.roundRect(-0.75, -0.55, 1.1, 1.0, 0.15, stroke=1, fill=0)
    p = c.beginPath(); p.moveTo(0.35, 0.25); p.curveTo(0.95, 0.25, 0.95, -0.35, 0.35, -0.35); c.drawPath(p, stroke=1, fill=0)
    for x in (-0.5, -0.15):
        c.line(x, 0.65, x, 0.95)


def _pao(c):
    p = c.beginPath(); p.moveTo(-0.9, -0.6); p.lineTo(-0.9, -0.1); p.curveTo(-0.9, 0.8, 0.9, 0.8, 0.9, -0.1); p.lineTo(0.9, -0.6); p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.line(-0.35, 0.25, -0.15, -0.2); c.line(0.2, 0.3, 0.4, -0.15)


def _biscoito(c):
    _circ(c, 0, 0, 0.8)
    for x, y in ((-0.25, 0.25), (0.3, 0.1), (-0.05, -0.35), (0.35, -0.4)):
        _circ(c, x, y, 0.07, 1)
    _circ(c, 0.95, -0.75, 0.05, 1); _circ(c, -0.95, -0.8, 0.05, 1)


def _cama(c):
    c.line(-0.95, -0.35, 0.95, -0.35); c.line(-0.95, -0.35, -0.95, 0.55)
    c.line(-0.95, -0.35, -0.95, -0.75); c.line(0.95, -0.35, 0.95, -0.75)
    c.roundRect(-0.8, 0.0, 0.5, 0.3, 0.1, stroke=1, fill=0)
    c.line(-0.25, 0.0, 0.95, 0.0); c.line(0.95, 0.0, 0.95, -0.35)


def _halter(c):
    c.line(-0.6, 0, 0.6, 0)
    c.rect(-0.9, -0.45, 0.3, 0.9, stroke=1, fill=0); c.rect(0.6, -0.45, 0.3, 0.9, stroke=1, fill=0)


def _gelo(c):
    import math
    for a in (0, 60, 120):
        x, y = math.cos(math.radians(a)) * 0.9, math.sin(math.radians(a)) * 0.9
        c.line(-x, -y, x, y)
    for a in range(0, 360, 60):
        x, y = math.cos(math.radians(a)) * 0.6, math.sin(math.radians(a)) * 0.6
        _circ(c, x, y, 0.07, 1)


def _gota(c):
    p = c.beginPath(); p.moveTo(0, 0.95); p.curveTo(0.3, 0.45, 0.7, 0.1, 0.7, -0.25); p.curveTo(0.7, -0.75, -0.7, -0.75, -0.7, -0.25); p.curveTo(-0.7, 0.1, -0.3, 0.45, 0, 0.95); p.close()
    c.drawPath(p, stroke=1, fill=0)


def _escova(c):
    c.roundRect(-0.95, -0.12, 1.2, 0.24, 0.1, stroke=1, fill=0); c.roundRect(0.25, -0.2, 0.7, 0.4, 0.08, stroke=1, fill=0)
    for x in (0.4, 0.6, 0.8):
        c.line(x, 0.2, x, 0.5)


def _cigarro(c):
    c.rect(-0.95, -0.15, 1.3, 0.3, stroke=1, fill=0); c.line(0.05, -0.15, 0.05, 0.15)
    c.line(0.6, 0.1, 0.6, 0.4); c.line(0.8, 0.1, 0.8, 0.55)
    c.line(-0.8, 0.8, 0.8, -0.8)


def _termometro(c):
    c.roundRect(-0.15, -0.2, 0.3, 1.1, 0.15, stroke=1, fill=0); _circ(c, 0, -0.55, 0.32)
    for y in (0.2, 0.5):
        c.line(0.3, y, 0.5, y)


def _telefone(c):
    c.roundRect(-0.45, -0.9, 0.9, 1.8, 0.15, stroke=1, fill=0); _circ(c, 0, -0.7, 0.06, 1); c.line(-0.25, 0.7, 0.25, 0.7)


def _alerta(c):
    p = c.beginPath(); p.moveTo(0, 0.9); p.lineTo(0.95, -0.7); p.lineTo(-0.95, -0.7); p.close(); c.drawPath(p, stroke=1, fill=0)
    c.line(0, 0.35, 0, -0.2); _circ(c, 0, -0.47, 0.07, 1)


def _pilula(c):
    c.saveState(); c.rotate(45); c.roundRect(-0.9, -0.35, 1.8, 0.7, 0.35, stroke=1, fill=0); c.line(0, -0.35, 0, 0.35); c.restoreState()


def _sol(c):
    import math
    _circ(c, 0, 0, 0.38)
    for a in range(0, 360, 45):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        c.line(x * 0.65, y * 0.65, x * 0.95, y * 0.95)


def _dente(c):
    p = c.beginPath(); p.moveTo(-0.65, 0.55); p.curveTo(-0.65, 0.95, -0.1, 0.85, 0, 0.65); p.curveTo(0.1, 0.85, 0.65, 0.95, 0.65, 0.55)
    p.curveTo(0.65, 0.0, 0.4, -0.1, 0.35, -0.45); p.curveTo(0.3, -0.95, 0.1, -0.95, 0.08, -0.5); p.curveTo(0.05, -0.3, -0.05, -0.3, -0.08, -0.5)
    p.curveTo(-0.1, -0.95, -0.3, -0.95, -0.35, -0.45); p.curveTo(-0.4, -0.1, -0.65, 0.0, -0.65, 0.55); p.close(); c.drawPath(p, stroke=1, fill=0)


def _calendario(c):
    c.rect(-0.8, -0.7, 1.6, 1.4, stroke=1, fill=0); c.line(-0.8, 0.3, 0.8, 0.3); c.line(-0.4, 0.7, -0.4, 0.95); c.line(0.4, 0.7, 0.4, 0.95)


def _copo(c):
    p = c.beginPath(); p.moveTo(-0.5, 0.8); p.lineTo(-0.35, -0.8); p.lineTo(0.35, -0.8); p.lineTo(0.5, 0.8); c.drawPath(p, stroke=1, fill=0); c.line(-0.45, 0.1, 0.45, 0.1)


ICONES = {"xicara": _xicara, "pao": _pao, "biscoito": _biscoito, "cama": _cama, "halter": _halter, "gelo": _gelo,
          "gota": _gota, "escova": _escova, "cigarro": _cigarro, "termometro": _termometro, "telefone": _telefone,
          "alerta": _alerta, "pilula": _pilula, "sol": _sol, "dente": _dente, "calendario": _calendario, "copo": _copo}


def desenhar(c, nome, cx, cy, r, cor):
    c.saveState()
    c.translate(cx, cy)
    c.scale(r, r)
    c.setStrokeColor(cor)
    c.setFillColor(cor)
    c.setLineWidth(0.11)
    c.setLineCap(1)
    c.setLineJoin(1)
    ICONES.get(nome, _alerta)(c)
    c.restoreState()
