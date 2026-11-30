"""Chave fim de curso YL-99 (Curto Circuito), refeita pelas fotos da loja em 29/11/2026.

Na peça real, a micro chave fica ATRAVESSADA na ponta da placa e a alavanca se move no sentido do comprimento
da placa, para longe dos pinos. Por isso a placa fica EM PÉ embaixo do gancho: alavanca para cima, pinos para baixo.
Os pinos OUT e GND são dobrados 90° para o lado da placa sem componentes (senão o conector bate na prateleira).

Referencial local: x = largura da placa (centro em 0), y = espessura (0 = meio da micro chave; componentes em -y),
z = comprimento (0 = borda de baixo, a dos pinos). A dobradiça da alavanca fica em +x e a ponta solta em -x
(olhando pelo lado dos componentes, com a alavanca para cima, a ponta solta fica à esquerda).

Medidas: 25 x 13,7 de placa + chave [loja]; micro chave 12,8 x 5,8 x 6,5 [ficha Würth do mesmo padrão];
alavanca de ~13,5 mm [foto]. O suporte C13 é separado e sai em 3 alturas, porque falta medir a peça real.
"""
import numpy as np
from manifold3d import Manifold, CrossSection
import tagandgo_v2 as M
import tagandgo_v3 as C
from tagandgo_v2 import cubo, cil, uniao

COMP = 25.0                      # borda de baixo da placa até o topo do corpo da micro chave [loja]
LARG, ESP = 13.7, 1.6            # placa
CORPO = (12.8, 5.8, 6.5)         # micro chave
PCB_Y = (0.25, 0.25 + ESP)       # a chave é soldada com as pernas na face dos componentes
DOBR = (6.0, COMP + 0.4)         # dobradiça da alavanca (x, z)
PONTA = (-12.5, COMP + 5.5)      # ponta solta da alavanca (~18,5 mm, medido na foto com régua)
PINOS_X = (-2.54, 0.0, 2.54)     # VCC, GND, OUT
XC = M.HOOK[0] + 7.5             # centro da placa: a alavanca real (18,5 mm) passa livre do trilho e o gancho aperta perto da ponta
ALTURAS = (12.8, 13.5, 14.2)     # onde a placa apoia em cada suporte C13 (baixo, médio, alto)
ZB = ALTURAS[1]
X_TOQUE = M.HOOK[0] - M.GANCHO_X - XC          # quina do gancho que aperta a alavanca (local)


def vao_gancho(zb):
    """Distância do fundo do gancho (garra fechada, com o pano previsto) até o topo do corpo da micro chave."""
    return M.Z_GANCHO_BAIXO - (zb + COMP)


def z_livre(x):
    return DOBR[1] + (DOBR[0] - x) * (PONTA[1] - DOBR[1]) / (DOBR[0] - PONTA[0])


ANG_LIVRE = np.degrees(np.arctan2(PONTA[1] - DOBR[1], DOBR[0] - PONTA[0]))
ANG_APERT = np.degrees(np.arctan2(COMP + vao_gancho(ZB) - 0.25 - DOBR[1], DOBR[0] - X_TOQUE))
ANG_A = float(ANG_APERT - ANG_LIVRE)           # negativo: a ponta (-x) desce


def curso(zb):
    """Quanto o gancho empurra a alavanca, no ponto em que encosta nela."""
    return z_livre(X_TOQUE) - COMP - vao_gancho(zb)


def partes_locais():
    zc = COMP - CORPO[2]
    pcb = cubo(-LARG / 2, PCB_Y[0], 0, LARG / 2, PCB_Y[1], zc) - cil(0, 0, 0, 1, 3.2).rotate([90, 0, 0]).translate([4.0, 2.5, 4.5]) \
        - cil(0, 0, 0, 1, 3.2).rotate([90, 0, 0]).translate([4.0, 1.5, 4.5])
    corpo = cubo(-CORPO[0] / 2, -CORPO[1] / 2, zc, CORPO[0] / 2, CORPO[1] / 2, COMP)
    pernas = uniao([cubo(x - 0.6, -0.5, zc - 4.0, x + 0.6, PCB_Y[0], zc) for x in (-5.08, 0.0, 5.08)])
    botao = cubo(2.0, -1.0, COMP, 3.4, 1.0, COMP + 0.2)
    smd = cubo(-2.5, -0.4, 9.0, -0.5, PCB_Y[0], 10.2) + cubo(0.8, -0.4, 6.5, 2.0, PCB_Y[0], 8.5)
    led = cubo(-5.0, -0.5, 8.0, -3.8, PCB_Y[0], 10.0)
    base = cubo(-3.9, -2.3, 0.0, 3.9, PCB_Y[0], 2.5)
    # pinos: descem 3 mm e viram 90° para +y (VCC fica reto, sem conector)
    pinos = uniao([cubo(x - 0.32, -1.35, -3.0, x + 0.32, -0.71, 0.1) + cubo(x - 0.32, -1.35, -3.0, x + 0.32, 4.5, -2.36) for x in PINOS_X[1:]])
    pinos = pinos + cubo(PINOS_X[0] - 0.32, -1.35, -3.0, PINOS_X[0] + 0.32, -0.71, 0.1)          # VCC cortado curto
    estaticas = [('#1d4ed8', pcb), ('#111827', corpo + base), ('#9ca3af', pernas), ('#ef4444', botao),
                 ('#0f172a', smd), ('#f87171', led), ('#d4a017', pinos)]
    hx, hz = DOBR
    alav = Manifold.batch_hull([cubo(hx - 0.3, -2.0, hz - 0.15, hx + 0.3, 2.0, hz + 0.15),
                                cubo(PONTA[0], -2.0, PONTA[1] - 0.15, PONTA[0] + 0.3, 2.0, PONTA[1] + 0.15)])
    return estaticas, [('#d1d5db', alav)]


def alavanca_girada(alav_local, ang):
    hx, hz = DOBR
    return [(c, m.translate([-hx, 0, -hz]).rotate([0, ang, 0]).translate([hx, 0, hz])) for c, m in alav_local]


def para_A(m, zb=ZB):
    return C.P(m.translate([XC, M.HOOK[1], zb]))


def A_estaticas(zb=ZB):
    return [(c, para_A(m, zb)) for c, m in partes_locais()[0]]


def A_alavanca(apertada=False):
    a = partes_locais()[1]
    if apertada:
        a = alavanca_girada(a, ANG_A)
    return [(c, para_A(m)) for c, m in a]


def A_pivo():
    return C.P_pt(XC + DOBR[0], M.HOOK[1], ZB + DOBR[1]), [1.0, 0.0, 0.0]


def A_pino(i):
    """Ponta do conector (14 mm, deitado) do pino i, na caixa."""
    return C.P_pt(XC + PINOS_X[i], M.HOOK[1] + 3.0 + 14.0, ZB - 2.7)


# ---------------- suporte C13: peça separada, presa na prateleira com 2 pinos C9 ----------------
RANHURA_Y = (PCB_Y[0] - 0.15, PCB_Y[1] + 0.15)      # 1,9 mm para a placa de 1,6
ALT_RANHURA = 11.0


def suporte(zb=ZB):
    """No referencial do módulo. 2 postes com ranhura: a placa desce por cima e apoia em zb. Marcas na base: 1, 2 ou 3 furinhos."""
    import caixa_encaixe as E
    y0 = M.HOOK[1]
    ya, yb = y0 - 3.5, y0 + RANHURA_Y[1] + 1.6
    s = cubo(XC - 9.4, ya, 0, XC + 9.4, yb + 0.5, 2) + cubo(XC - 9.4, yb, 0, XC + 10.0, y0 + 18.5, 2)
    for sg in (-1, 1):
        a, b = sorted((XC + sg * 5.2, XC + sg * 9.4))
        s = s + cubo(a, ya, 0, b, yb, zb)                                        # apoio da placa
        a, b = sorted((XC + sg * 5.95, XC + sg * 9.4))
        g0, g1 = sorted((XC + sg * 5.0, XC + sg * 7.15))
        s = s + (cubo(a, ya, zb - 0.1, b, yb, zb + ALT_RANHURA) - cubo(g0, y0 + RANHURA_Y[0], zb, g1, y0 + RANHURA_Y[1], zb + ALT_RANHURA + 1))
    s = s + cubo(XC - 9.4, ya, 0, XC + 9.4, ya + 1.4, zb - 5.0)                  # travessa atrás, abaixo dos pinos
    # trava elástica de encaixe (snap-fit) atrás do corpo da chave: impede a placa de subir com a garra aberta, sem cola nem parafuso
    # chanfros de 45° embaixo e em cima para imprimir sem suporte e encaixar fácil por cima
    pts = [[3.15, -zb + 0.5], [4.75, -zb + 0.5], [4.75, 27.2], [3.15, 27.2], [2.25, 26.3], [2.25, 25.95], [3.15, 25.05]]
    trava = Manifold.extrude(CrossSection([pts]), 3.0).rotate([90, 0, 90]).translate([XC + 4.2, y0, zb])
    s = s + trava
    for px, py in E.PINO_CH:
        s = s - cil(194.0 - py, px + 9.0, -1, 3, E.D_PLAST)
    for k in range(ALTURAS.index(zb) + 1):
        s = s - cil(XC - 6.5, y0 + 8.0 + 3.0 * k, 1.0, 3, 1.8)
    return s
