"""Montagem de conjunto da v4 com os comprados modelados de forma realista, a fiação e os fixadores.

Gera:
- 2-fabricacao/montagem/TagAndGo_v4_montagem.step  (montagem de conjunto para o Fusion: árvore, nomes e cores)
- 2-fabricacao/montagem/INTERFERENCIAS_v4.md        (conferência dos comprados e da fiação contra as peças impressas)

As medidas dos comprados vêm de 0-gestao/medidas-reais.md. O que é estimativa ([E]) está marcado no código:
posição dos conectores do expansor, passo dos LEDs, alavanca da chave e saída do cabo do servo.

Rodar: python montagem_v4.py   (precisa de manifold3d, numpy e cadquery-ocp para o STEP)
"""
import os
import numpy as np
from manifold3d import Manifold
import tagandgo_v4 as V
from tagandgo_v4 import cubo, cil, cil_y, uniao, ret_arred

SEG_P = 20                         # segmentos dos cilindros pequenos

# ======================= cores =======================
C = dict(pla_base='#94a3b8', pla_corpo='#e5e7eb', pla_tampa='#cbd5e1', pla_garra='#f97316', pla_ling='#16a34a', pla_braco='#2563eb',
         pcb_azul='#1e3a8a', pcb_verde='#166534', pcb_preto='#111827', plastico_preto='#1f2937', metal='#c0c4cc', ouro='#d4a017',
         modulo='#9ca3af', servo='#1d4ed8', pb='#0f172a', qi='#7c2d12', cobre='#b45309', cap='#1e40af',
         led_r='#ef4444', led_y='#facc15', led_g='#22c55e', branco='#f8fafc',
         fio_marrom='#78350f', fio_vermelho='#dc2626', fio_laranja='#f97316', fio_amarelo='#eab308', fio_preto='#0a0a0a',
         fio_verde='#16a34a', fio_azul='#2563eb', cabo='#18181b')


def cil_x(y, z, x0, x1, d, seg=SEG_P):
    return Manifold.cylinder(x1 - x0, d / 2, d / 2, seg).rotate([0, 90, 0]).translate([x0, y, z])


def esfera(p, d, seg=10):
    return Manifold.sphere(d / 2, seg).translate(list(p))


def fio(pts, d=1.5):
    """Fio flexível: cápsulas ligando os pontos (cantos arredondados naturalmente)."""
    segs = [Manifold.batch_hull([esfera(a, d), esfera(b, d)]) for a, b in zip(pts[:-1], pts[1:])]
    return uniao(segs)


# ======================= peças compradas realistas =======================
# Cada item: lista de (sub-nome, sólido, cor). Tudo já na posição montada (travada).

def expansor_e_esp32():
    x0, y0 = V.EXP_X0, V.EXP_Y0
    x1, y1 = x0 + V.EXP[0], y0 + V.EXP[1]
    z0 = V.ZS + V.EXP_ASSENTO
    z1 = z0 + 1.6
    cy = (y0 + y1) / 2
    ex = x0 + 6.0 + 51.5 / 2                        # centro do ESP32 (USB-C dele virado para a ponta dos conectores) [E]
    itens = [('placa expansora', cubo(x0, y0, z0, x1, y1, z1), C['pcb_preto'])]
    # soquetes fêmea do ESP32 (2 x 15, fileiras a 25,4)
    soq = uniao([cubo(ex - 19.05, cy + s * 12.7 - 1.27, z1, ex + 19.05, cy + s * 12.7 + 1.27, z1 + 8.5) for s in (-1, 1)])
    itens.append(('soquetes do ESP32', soq, C['plastico_preto']))
    # barras S/V/G (3 colunas por lado, 15 posições): plástico + pinos
    plast, pinos = [], []
    for s in (-1, 1):
        for k in range(1, 4):
            yc = cy + s * (12.7 + 2.54 * k)
            plast.append(cubo(ex - 19.05, yc - 1.27, z1, ex + 19.05, yc + 1.27, z1 + 2.5))
            for i in range(15):
                xc = ex + (i - 7) * 2.54
                pinos.append(cubo(xc - 0.32, yc - 0.32, z0 - 2.5, xc + 0.32, yc + 0.32, z1 + 8.5))
    itens += [('barras S-V-G (plástico)', uniao(plast), C['plastico_preto']), ('barras S-V-G (pinos)', uniao(pinos), C['ouro'])]
    # conectores na ponta (-x): P4, USB-C e micro-USB [E]
    itens.append(('conector P4', cubo(x0 - 1.5, y0 + 4, z1, x0 + 13, y0 + 13, z1 + 11), C['plastico_preto']))
    itens.append(('USB-C do expansor', ret_arred(x0 - 0.8, y0 + 20, x0 + 6.5, y0 + 29, z1, z1 + 3.2, 1.2), C['metal']))
    itens.append(('micro-USB do expansor', cubo(x0 - 0.8, y0 + 36, z1, x0 + 5, y0 + 44, z1 + 3.0), C['metal']))
    itens.append(('regulador e jumper 5V', cubo(x0 + 16, y0 + 2, z1, x0 + 22, y0 + 8, z1 + 4) + cubo(x1 - 8, y1 - 9, z1, x1 - 5.5, y1 - 1.5, z1 + 8.5), C['plastico_preto']))
    # ESP32 DevKit V1 (51,5 x 28,3) por cima dos soquetes; antena para +x
    zb = z1 + 8.5
    e0, e1 = ex - 25.75, ex + 25.75
    itens.append(('ESP32 (placa)', cubo(e0, cy - 14.15, zb, e1, cy + 14.15, zb + 1.6), C['pcb_azul']))
    itens.append(('ESP32 (módulo WROOM)', cubo(e1 - 19.0, cy - 9.0, zb + 1.6, e1 - 1.0, cy + 9.0, zb + 1.6 + 3.1), C['modulo']))
    itens.append(('ESP32 (USB-C e botões)', ret_arred(e0 - 1.0, cy - 4.5, e0 + 6.5, cy + 4.5, zb + 1.6, zb + 4.8, 1.2)
                  + cubo(e0 + 2, cy - 11, zb + 1.6, e0 + 6, cy - 7, zb + 3.2) + cubo(e0 + 2, cy + 7, zb + 1.6, e0 + 6, cy + 11, zb + 3.2), C['metal']))
    return itens


def pino_svg(gpio, col):
    """Posição (x, y, z do topo do plástico) do pino S, V ou G de uma GPIO na fileira da frente do expansor.
    Ordem da fileira (DOIT 30 pinos, lado EN..VIN), contada da ponta dos conectores [E: conferir a serigrafia]."""
    ordem = ['EN', 'VP', 'VN', 34, 35, 32, 33, 25, 26, 27, 14, 12, 13, 'GND', 'VIN']
    i = ordem.index(gpio)
    ex = V.EXP_X0 + 6.0 + 51.5 / 2
    cy = V.EXP_Y0 + V.EXP[1] / 2
    k = {'S': 1, 'V': 2, 'G': 3}[col]
    return np.array([ex + (i - 7) * 2.54, cy - (12.7 + 2.54 * k), V.ZS + V.EXP_ASSENTO + 1.6 + 2.5])


def servo_mg90s(caso='alto'):
    sv = V.SV
    fundo = sv['fundo_min'] if caso == 'alto' else sv['fundo_max']
    bx0 = V.XS - sv['eixo_ponta']
    bx1 = bx0 + sv['c']
    cx = (bx0 + bx1) / 2
    yo = V.Y_ORELHA
    y_topo = yo - (sv['topo_corpo'] - fundo)
    z0, z1 = V.ZSV - sv['l'] / 2, V.ZSV + sv['l'] / 2
    corpo_ = ret_arred(bx0, y_topo, bx1, yo + fundo, z0, z1, 0.8).rotate([0, 0, 0])
    corpo_ = cubo(bx0, y_topo, z0, bx1, yo + fundo, z1)
    orel = cubo(cx - sv['orelhas'] / 2, yo - sv['orelha_e'], z0, cx + sv['orelhas'] / 2, yo, z1)
    for s in (-1, 1):
        orel = orel - cil_y(cx + s * 14.16, V.ZSV, yo - 4, yo + 1, 2.2, SEG_P)
    torre = cil_y(V.XS, V.ZSV, y_topo - 4.5, y_topo + 0.01, 11.8, 32) + cil_y(bx0 + 13.5, V.ZSV, y_topo - 2.5, y_topo + 0.01, 6.0, SEG_P)
    y_chifre = yo - (sv['braco_max'] if caso == 'alto' else sv['braco_min'])
    eixo = cil_y(V.XS, V.ZSV, y_chifre + V.CANAL_E - 0.01, y_topo - 4.5 + 0.01, 4.8, SEG_P)
    chifre = V.chifre(-V.ANG, caso)
    etiqueta = cubo(bx0 + 2, yo + 2, z1, bx1 - 2, yo + fundo - 2, z1 + 0.1)
    return [('corpo', corpo_ + torre, C['servo']), ('orelhas', orel, C['servo']), ('eixo estriado', eixo, C['ouro']),
            ('braço plástico (cortado a 7 mm)', chifre, C['branco']), ('etiqueta', etiqueta, C['branco'])]


def servo_saida_cabo():
    """Saída do cabo: ponta do corpo do lado oposto ao eixo, perto do fundo [E]."""
    bx1 = V.XS - V.SV['eixo_ponta'] + V.SV['c']
    return np.array([bx1, V.Y_ORELHA + V.SV['fundo_min'] - 3.0, V.ZSV - 3.5])


def chave_yl99():
    x0 = V.CH_X0
    y0, y1 = V.CH_Y[1] - V.CHAVE[1], V.CH_Y[1]
    z0 = V.CH_Z0
    z1 = z0 + 1.6
    yc = (y0 + y1) / 2
    itens = [('placa', cubo(x0, y0, z0, x0 + V.CHAVE[0], y1, z1), C['pcb_azul'])]
    itens.append(('microchave', cubo(x0 + 0.5, yc - 2.9, z1, x0 + 13.3, yc + 2.9, z0 + V.CHAVE[2]), C['plastico_preto']))
    # alavanca: lâmina de 0,3 mm presa na ponta da microchave, subindo até o fundo do gancho (apertada) [E]
    zt = V.Z_GANCHO_BAIXO
    a = np.array([x0 + 11.5, yc, z0 + V.CHAVE[2] + 0.2])
    b = np.array([V.X_GANCHO - 2.0, yc, zt - 0.4])
    lam = Manifold.batch_hull([cubo(a[0] - 0.2, yc - 2.0, a[2] - 0.15, a[0] + 0.2, yc + 2.0, a[2] + 0.15),
                               cubo(b[0] - 0.2, yc - 2.0, b[2] - 0.15, b[0] + 0.2, yc + 2.0, b[2] + 0.15)])
    itens.append(('alavanca (apertada pelo gancho)', lam, C['metal']))
    # 3 pinos dobrados 90° para +x (como na montagem da v3)
    pinos = uniao([cubo(x0 + 22.5, yc + k * 2.54 - 0.32, z1 + 1.0, x0 + 31.0, yc + k * 2.54 + 0.32, z1 + 1.64) for k in (-1, 0, 1)])
    itens.append(('pinos VCC-GND-OUT (dobrados)', pinos + cubo(x0 + 22.0, yc - 3.8, z1, x0 + 24.5, yc + 3.8, z1 + 2.5), C['ouro']))
    return itens


def chave_pinos():
    x0 = V.CH_X0
    yc = V.CH_Y[1] - V.CHAVE[1] / 2
    z = V.CH_Z0 + 1.6 + 1.32
    return {'VCC': np.array([x0 + 31.0, yc - 2.54, z]), 'GND': np.array([x0 + 31.0, yc, z]), 'OUT': np.array([x0 + 31.0, yc + 2.54, z])}


def semaforo():
    x0, x1 = V.SEM_X0, V.SEM_X0 + V.SEMAF[0]
    yb = 0.5 + V.SEMAF[2]
    z0, z1 = V.ZS, V.ZS + V.SEMAF[1]
    zc = (z0 + z1) / 2
    xc = (x0 + x1) / 2
    itens = [('placa', cubo(x0, yb - 1.6, z0, x1, yb, z1), C['pcb_preto'])]
    for dx, cor in ((-12.5, 'led_r'), (0, 'led_y'), (12.5, 'led_g')):         # passo dos LEDs [E]
        led = cil_y(xc + dx, zc, 0.5 + 4.0, yb - 1.6, 8.0, 24) + Manifold.sphere(4.0, 24).translate([xc + dx, 0.5 + 4.0, zc])
        led = led + cil_y(xc + dx, zc, yb - 3.0, yb - 1.6, 9.2, 24)
        itens.append((f'LED {cor[-1].upper()}', led, C[cor]))
    pinos = uniao([cubo(x0 - 8.5, yb - 1.1, zc + k * 2.54 - 0.32, x0 + 0.5, yb - 0.46, zc + k * 2.54 + 0.32) for k in (-1.5, -0.5, 0.5, 1.5)])
    itens.append(('pinos GND-R-Y-G', pinos + cubo(x0 - 2.5, yb - 2.05, zc - 5.1, x0, yb + 0.5, zc + 5.1), C['ouro']))
    return itens


def semaforo_pinos():
    zc = V.ZS + V.SEMAF[1] / 2
    yb = 0.5 + V.SEMAF[2] - 0.78
    return {n: np.array([V.SEM_X0 - 8.5, yb, zc + k * 2.54]) for n, k in zip(('GND', 'R', 'Y', 'G'), (-1.5, -0.5, 0.5, 1.5))}


def power_bank():
    x0, y0 = V.PB_X0, V.PB_Y0
    x1, y1 = x0 + V.PB[0], y0 + V.PB[1]
    pb = ret_arred(x0, y0, x1, y1, 0, V.PB[2], 6.0)
    portas = []
    for yc, larg, alt in ((y0 + 15.0, 12.0, 4.6), (y0 + 34.5, 8.8, 3.2), (y0 + 54.0, 12.0, 4.6)):     # USB-A, USB-C, USB-A [E]
        portas.append(cubo(x0 - 0.01, yc - larg / 2, 7.5 - alt / 2, x0 + 8, yc + larg / 2, 7.5 + alt / 2))
    pb = pb - uniao(portas)
    botao = cubo(x0 + 13, y1 - 0.01, 5.5, x0 + 22, y1 + 0.4, 9.5)
    return [('carcaça', pb, C['pb']), ('botão', botao, C['modulo'])]


def receptor_qi():
    qx, qy = V.PB_X0 + V.PB[0] / 2, V.YI / 2
    placa = cubo(qx - V.QI[0] / 2, qy - V.QI[1] / 2, -1.0, qx + V.QI[0] / 2, qy + V.QI[1] / 2, -0.2)
    bob = cil(qx, qy, -0.2, -0.01, 40.0, 48) - cil(qx, qy, -1, 1, 20.0, 32)
    # rabicho flexível pela canaleta do fundo até a zona dos plugues; adaptador micro-USB (F) -> USB-C (M) 90° na
    # entrada USB-C do power bank. A v3 usava a entrada micro-USB da lateral, que na v4 não tem espaço [E][CONFERIR]
    rab = cubo(V.PB_X0 - 3.0, qy - 3, -0.9, qx - V.QI[0] / 2 + 0.01, qy + 3, -0.6) + cubo(V.PB_X0 - 3.6, qy - 3, -0.9, V.PB_X0 - 3.0, qy + 3, 2.5)
    adapt = ret_arred(V.PB_X0 - 9.5, V.PB_Y0 + 34.5 - 4.6, V.PB_X0 - 2.7, V.PB_Y0 + 34.5 + 4.6, 1.5, 12.5, 1.5) \
        + cubo(V.PB_X0 - 2.7, V.PB_Y0 + 34.5 - 4.0, 6.0, V.PB_X0 + 6.5, V.PB_Y0 + 34.5 + 4.0, 9.0)
    return [('placa e bobina', placa, C['qi']), ('bobina', bob, C['cobre']), ('rabicho', rab, C['qi']),
            ('adaptador micro-USB F -> USB-C M 90°', adapt, C['plastico_preto'])]


def cabo_usb():
    """USB-A 90° (power bank) -> micro-USB 90° (expansor), subindo pelo furo da prateleira."""
    yA = V.PB_Y0 + 15.0
    plugA = ret_arred(V.PB_X0 - 11.0, yA - 7.0, V.PB_X0 - 1.5, yA + 7.0, 2.0, 13.5, 1.5) \
        + cubo(V.PB_X0 - 1.6, yA - 5.8, 5.4, V.PB_X0 + 7.5, yA + 5.8, 9.6)
    ym = V.EXP_Y0 + 40.0
    zm = V.ZS + V.EXP_ASSENTO + 1.6 + 1.5
    plugM = ret_arred(V.EXP_X0 - 12.0, ym - 5.5, V.EXP_X0 - 1.0, ym + 5.5, zm - 2.5, zm + 8.5, 1.5) \
        + cubo(V.EXP_X0 - 1.1, ym - 3.6, zm - 1.2, V.EXP_X0 + 4.5, ym + 3.6, zm + 1.2)
    pts = [(V.PB_X0 - 6.0, yA, 12.0), (6.0, 25.5, 12.5), (6.0, 28.5, V.Z_BASE - 1.0), (6.5, 30.0, V.ZS + 3.0), (7.0, 36.0, V.ZS + 6.0),
           (V.EXP_X0 - 7.0, ym - 3.0, zm + 8.0)]
    return [('plugue USB-A 90°', plugA, C['plastico_preto']), ('plugue micro-USB 90°', plugM, C['plastico_preto']),
            ('cabo', fio(pts, 3.6), C['cabo'])]


def capacitor():
    x, y, z = 88.0, 48.0, V.ZS + 5.2
    corpo_ = cil_y(x, z, y - 8, y + 8, 10.0, 32)
    pernas = uniao([cil_y(x + s * 2.5, z, y - 12, y - 7.9, 0.6, 8) for s in (-1, 1)])
    return [('corpo 1000 µF', corpo_, C['cap']), ('terminais', pernas, C['metal'])], {'+': np.array([x - 2.5, y - 12, z]), '-': np.array([x + 2.5, y - 12, z])}


# ======================= fiação =======================
Z_FIO = V.ZS + 24.0                  # altura onde os fios correm por cima do ESP32 (topo dele: ZS + 17,8)


def housing_vertical(p, n=1, eixo='y'):
    """Housing Dupont fêmea encaixado num pino vertical (p = topo do plástico da barra)."""
    w = 2.5 * n / 2
    if eixo == 'y':
        return cubo(p[0] - 1.25, p[1] - w, p[2], p[0] + 1.25, p[1] + w, p[2] + 14.5)
    return cubo(p[0] - w, p[1] - 1.25, p[2], p[0] + w, p[1] + 1.25, p[2] + 14.5)


def housing_horizontal(p, sentido):
    """Housing Dupont num pino horizontal (sentido = +1 sai para +x, -1 para -x); p = ponta do pino."""
    x0, x1 = (p[0] - 0.5, p[0] + 13.5) if sentido > 0 else (p[0] - 13.5, p[0] + 0.5)
    return cubo(x0, p[1] - 1.25, p[2] - 1.25, x1, p[1] + 1.25, p[2] + 1.25)


def fiacao():
    """Cada ligação: (nome, housings, fio, cor). Rotas por cima do ESP32 e longe do braço do servo e da lingueta."""
    L = []
    # servo -> GPIO 13 (conector de 3 vias no S-V-G)
    pS, pV, pG = (pino_svg(13, c) for c in 'SVG')
    h13 = housing_vertical(pV, 3)
    sai = servo_saida_cabo()
    top = pV[2] + 14.5
    for dy, cor in ((-2.54, 'fio_laranja'), (0.0, 'fio_vermelho'), (2.54, 'fio_marrom')):
        pts = [sai + [0.5, dy * 0.4, 0], sai + [4.0, dy * 0.6, 2.0], (sai[0] + 5.0, 64.0 + dy * 0.6, V.ZS + 30.0),
               (100.0, 64.0 + dy * 0.6, V.ZS + 30.0), (pV[0] + 4.0, 40.0, Z_FIO + 2.0), (pV[0], pV[1] + dy, top + 4.0), (pV[0], pV[1] + dy, top)]
        L.append((f'servo -> GPIO 13 ({ {"fio_laranja": "S", "fio_vermelho": "V", "fio_marrom": "G"}[cor] })',
                  h13 if cor == 'fio_vermelho' else None, fio(pts, 1.0), C[cor]))
    # chave -> GPIO 27 (OUT no S, GND no G)
    cp = chave_pinos()
    for nome, col, cor in (('OUT', 'S', 'fio_amarelo'), ('GND', 'G', 'fio_preto')):
        p = cp[nome]
        q = pino_svg(27, col)
        hh = housing_horizontal(p, +1)
        e = p + [13.5, 0, 0]
        pts = [e, e + [3.0, 0, 3.0], (e[0] + 3.0, 18.0, V.ZS + 26.0), (V.X_GANCHO - 8.0, 18.0, V.ZS + 26.0),
               (q[0] + 4.0, q[1] + 0.5, Z_FIO + 1.0), (q[0], q[1], q[2] + 14.5 + 3.0), (q[0], q[1], q[2] + 14.5)]
        L.append((f'chave {nome} -> GPIO 27 {col}', hh + housing_vertical(q), fio(pts, 1.4), C[cor]))
    # semáforo -> 26 (R), 33 (Y), 25 (G) e G da 25 (GND)
    sp = semaforo_pinos()
    for nome, (g, col), cor in (('R', (26, 'S'), 'fio_vermelho'), ('Y', (33, 'S'), 'fio_amarelo'),
                                ('G', (25, 'S'), 'fio_verde'), ('GND', (25, 'G'), 'fio_preto')):
        p = sp[nome]
        q = pino_svg(g, col)
        hh = housing_horizontal(p, -1)
        e = p - [13.5, 0, 0]
        pts = [e, e - [2.0, -1.0, -3.0], (e[0] - 3.0, 13.5, Z_FIO), (q[0] + 2.0, q[1] - 1.0, Z_FIO + 0.5),
               (q[0], q[1], q[2] + 14.5 + 3.0), (q[0], q[1], q[2] + 14.5)]
        L.append((f'semáforo {nome} -> GPIO {g} {col}', hh + housing_vertical(q), fio(pts, 1.4), C[cor]))
    # capacitor -> V e G da GPIO 12
    _, cpin = capacitor()
    for pol, col, cor in (('+', 'V', 'fio_vermelho'), ('-', 'G', 'fio_preto')):
        p = cpin[pol]
        q = pino_svg(12, col)
        hh = cubo(p[0] - 1.25, p[1] - 14.0, p[2] - 1.25, p[0] + 1.25, p[1], p[2] + 1.25)
        e = p - [0, 14.0, 0]
        pts = [e, e + [0, -2.0, 3.0], (p[0] - 6.0, 30.0, Z_FIO + 1.5), (q[0] + 2.0, q[1] + 2.0, Z_FIO + 1.5),
               (q[0], q[1], q[2] + 14.5 + 3.0), (q[0], q[1], q[2] + 14.5)]
        L.append((f'capacitor {pol} -> GPIO 12 {col}', hh + housing_vertical(q), fio(pts, 1.4), C[cor]))
    return L


# ======================= fixadores =======================
def parafusos():
    ps = []
    for x, y in V.PARAF:
        zc = V.Z_BASE - 2.0
        ps.append(cil(x, y, zc - 2.6, zc, 5.4, SEG_P) + cil(x, y, zc - 0.01, zc + 10.0, 2.9, SEG_P))
    eixo = cil_y(V.XA, V.ZA, V.ORELHA1_Y[0] - 2.8, V.ORELHA1_Y[0] + 0.01, 5.4, SEG_P) + cil_y(V.XA, V.ZA, V.ORELHA1_Y[0], V.ORELHA1_Y[0] + 40.0, 2.9, SEG_P)
    bra = cil_y(V.XS, V.ZSV, V.Y_BRACO0 + 0.0, V.Y_BRACO0 + 1.2, 4.2, SEG_P).rotate([0, 0, 0])
    return [('4x M3x10 (base -> corpo)', uniao(ps), C['metal']), ('M3x40 (eixo da garra)', eixo, C['metal']),
            ('parafuso do braço do servo', bra, C['metal'])]


# ======================= conjunto =======================
def conjunto():
    """Árvore da montagem: {grupo: {item: [(sub, sólido, cor)]}}."""
    imp = {'V4-1 Base': [('V4-1_base', V.base(), C['pla_base'])],
           'V4-2 Corpo': [('V4-2_corpo', V.corpo(), C['pla_corpo'])],
           'V4-3 Tampa': [('V4-3_tampa', V.tampa(), C['pla_tampa'])],
           'V4-4 Garra': [('V4-4_garra', V.garra(0.0), C['pla_garra'])],
           'V4-5 Lingueta': [('V4-5_lingueta', V.lingueta(0.0), C['pla_ling'])],
           'V4-6 Braço': [('V4-6_braco', V.braco(-V.ANG), C['pla_braco'])]}
    cap, _ = capacitor()
    comp = {'ESP32 + expansor': expansor_e_esp32(), 'Servo MG90S': servo_mg90s(), 'Chave fim de curso YL-99': chave_yl99(),
            'Semáforo LED': semaforo(), 'Power bank ELG PB102BK': power_bank(), 'Receptor Qi + adaptador': receptor_qi(),
            'Cabo USB-A 90° / micro-USB 90°': cabo_usb(), 'Capacitor 1000 µF 16 V': cap}
    fios = {}
    for nome, hh, f, cor in fiacao():
        itens = [('fio', f, cor)]
        if hh is not None:
            itens.append(('housing Dupont', hh, C['plastico_preto']))
        fios[nome] = itens
    return {'1 Peças impressas': imp, '2 Comprados': comp, '3 Fiação': fios, '4 Fixadores': {'Parafusos': parafusos()}}


def interferencias(arv):
    """Comprados e fiação x peças impressas (e entre si, fora os encaixes esperados)."""
    imp = {k: uniao([s for _, s, _ in v]) for k, v in arv['1 Peças impressas'].items()}
    outros = {}
    for g in ('2 Comprados', '3 Fiação', '4 Fixadores'):
        for k, v in arv[g].items():
            outros[f'{g[2:]}: {k}'] = uniao([s for _, s, _ in v])
    esperado = {('Fixadores: Parafusos', 'V4-2 Corpo'): 'rosca dos parafusos nos furos-piloto',
                ('Comprados: Servo MG90S', 'V4-2 Corpo'): 'nervuras de pressão nas ranhuras das orelhas',
                ('Comprados: Servo MG90S', 'V4-6 Braço'): 'braço plástico dentro do canal do braço impresso',
                ('Fixadores: Parafusos', 'V4-6 Braço'): 'parafuso do braço no furo do braço',
                ('Fixadores: Parafusos', 'V4-1 Base'): None, ('Fixadores: Parafusos', 'V4-4 Garra'): None,
                ('Comprados: Chave fim de curso YL-99', 'V4-4 Garra'): 'alavanca da chave encostada no fundo do gancho (garra fechada)'}
    linhas, problemas = [], []
    for a, ma in outros.items():
        for b, mb in imp.items():
            v = (ma ^ mb).volume()
            if v <= 0.01:
                continue
            if (a, b) in esperado:
                if esperado[(a, b)]:
                    linhas.append(f'| INFO | {a} x {b} | {v:.1f} mm³ | {esperado[(a, b)]} |')
                continue
            bb = (ma ^ mb).bounding_box()
            problemas.append(f'| FALHA | {a} x {b} | {v:.1f} mm³ | x {bb[0]:.0f}-{bb[3]:.0f}, y {bb[1]:.0f}-{bb[4]:.0f}, z {bb[2]:.0f}-{bb[5]:.0f} |')
    nomes = list(outros)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            if a.startswith('Fiação') and b.startswith('Fiação'):
                continue                                   # fios encostam uns nos outros, como na vida real
            if ('ESP32' in a and b.startswith('Fiação')) or ('ESP32' in b and a.startswith('Fiação')):
                continue                                   # housings encaixados nos pinos
            if 'Semáforo' in a and 'semáforo' in b or 'Chave' in a and 'chave' in b or 'Capacitor' in a and 'capacitor' in b \
                    or 'Servo' in a and 'servo' in b:
                continue                                   # fio saindo do próprio componente
            if {a, b} == {'Comprados: ESP32 + expansor', 'Comprados: Cabo USB-A 90° / micro-USB 90°'}:
                linhas.append('| INFO | plugue micro-USB dentro do conector do expansor | | encaixe |')
                continue
            v = (outros[a] ^ outros[b]).volume()
            if v > 0.01:
                bb = (outros[a] ^ outros[b]).bounding_box()
                problemas.append(f'| FALHA | {a} x {b} | {v:.1f} mm³ | x {bb[0]:.0f}-{bb[3]:.0f}, y {bb[1]:.0f}-{bb[4]:.0f}, z {bb[2]:.0f}-{bb[5]:.0f} |')
    return problemas, linhas


# ======================= STEP =======================
def ascii_(txt):
    """Nomes só com ASCII: o STEP não guarda acento de forma que o Fusion leia direito."""
    import unicodedata
    txt = txt.replace('°', 'graus').replace('µ', 'u').replace('->', 'para')
    return unicodedata.normalize('NFKD', txt).encode('ascii', 'ignore').decode()


def _solido_occ(m):
    from OCP.gp import gp_Pnt
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
    from OCP.TopoDS import TopoDS
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SHELL
    from OCP.ShapeFix import ShapeFix_Solid
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    from OCP.BRep import BRep_Builder
    from OCP.TopoDS import TopoDS_Compound
    partes = m.decompose()
    comp = TopoDS_Compound()
    bld = BRep_Builder()
    bld.MakeCompound(comp)
    for p in partes:
        k = p.to_mesh()
        v = np.asarray(k.vert_properties)[:, :3]
        f = np.asarray(k.tri_verts)
        q = np.round(v / 1e-4).astype(np.int64)
        _, idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
        v = v[idx]
        f = inv.reshape(-1)[f]
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        sew = BRepBuilderAPI_Sewing(0.01)
        for a, b, c in f:
            pg = BRepBuilderAPI_MakePolygon(gp_Pnt(*v[a]), gp_Pnt(*v[b]), gp_Pnt(*v[c]), True)
            fc = BRepBuilderAPI_MakeFace(pg.Wire(), True)
            if fc.IsDone():
                sew.Add(fc.Face())
        sew.Perform()
        ex = TopExp_Explorer(sew.SewedShape(), TopAbs_SHELL)
        mk = BRepBuilderAPI_MakeSolid()
        while ex.More():
            mk.Add(TopoDS.Shell(ex.Current()))
            ex.Next()
        so = mk.Solid()
        fx = ShapeFix_Solid(so)
        fx.Perform()
        u = ShapeUpgrade_UnifySameDomain(fx.Solid(), True, True, False)
        u.Build()
        bld.Add(comp, u.Shape())
    return comp


def exportar_step(arv, caminho, nome_raiz='TagAndGo_v4'):
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
    from OCP.XCAFApp import XCAFApp_Application
    from OCP.TDataStd import TDataStd_Name
    from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
    from OCP.TopLoc import TopLoc_Location
    from OCP.BRep import BRep_Builder
    from OCP.TopoDS import TopoDS_Compound
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.STEPControl import STEPControl_AsIs
    from OCP.Interface import Interface_Static
    import matplotlib.colors as mc

    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
    app.InitDocument(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

    def nomear(lab, txt):
        TDataStd_Name.Set_s(lab, TCollection_ExtendedString(ascii_(txt)))

    def novo_conj(nome):
        b = BRep_Builder()
        c = TopoDS_Compound()
        b.MakeCompound(c)
        lab = st.AddShape(c, True)
        nomear(lab, nome)
        return lab

    raiz = novo_conj(nome_raiz)
    for grupo, itens in arv.items():
        lg = novo_conj(grupo)
        for item, subs in itens.items():
            li = novo_conj(item)
            for sub, m, cor in subs:
                sh = _solido_occ(m)
                ls = st.AddShape(sh, False)
                nomear(ls, f'{item} - {sub}' if len(subs) > 1 else item)
                r, g, b_ = mc.to_rgb(cor)
                ct.SetColor(ls, Quantity_Color(r, g, b_, Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
                comp_lab = st.AddComponent(li, ls, TopLoc_Location())
                nomear(comp_lab, f'{item} - {sub}' if len(subs) > 1 else item)
            cl = st.AddComponent(lg, li, TopLoc_Location())
            nomear(cl, item)
        cg = st.AddComponent(raiz, lg, TopLoc_Location())
        nomear(cg, grupo)
    st.UpdateAssemblies()
    Interface_Static.SetCVal_s('write.step.schema', 'AP214IS')
    Interface_Static.SetCVal_s('write.step.unit', 'MM')
    w = STEPCAFControl_Writer()
    w.SetColorMode(True)
    w.SetNameMode(True)
    w.Transfer(doc, STEPControl_AsIs)
    ok = w.Write(caminho)
    return int(ok) == 1


if __name__ == '__main__':
    import caminhos
    destino = os.path.join(caminhos.FABRICACAO, 'montagem')
    os.makedirs(destino, exist_ok=True)
    arv = conjunto()
    problemas, infos = interferencias(arv)
    n_itens = sum(len(v) for v in arv.values())
    txt = ['# Interferências da montagem realista (v4)', '',
           'Gerado por `prototipo/4-ferramentas/montagem_v4.py`. Confere os comprados modelados de forma realista, os fios, '
           'os housings Dupont e os parafusos contra as 6 peças impressas e entre si.', '',
           f'Itens na montagem: {n_itens}.', '', '| Resultado | Par | Volume | Onde / por quê |', '|---|---|---|---|']
    txt += infos + (problemas or ['| OK | nenhuma interferência inesperada | | |'])
    with open(os.path.join(destino, 'INTERFERENCIAS_v4.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(txt) + '\n')
    print('\n'.join(txt))
    caminho = os.path.join(destino, 'TagAndGo_v4_montagem.step')
    print('STEP:', exportar_step(arv, caminho), caminho)


def render(arv, caminho, sem=('V4-3 Tampa', 'V4-4 Garra'), elev=48, azim=-62, titulo=''):
    """Imagem rápida da montagem (sem a tampa e a garra, para ver o interior)."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    import matplotlib.colors as mc
    fig = plt.figure(figsize=(16, 10))
    ax = fig.add_subplot(111, projection='3d')
    tris, cores = [], []
    luz = np.array([0.3, -0.5, 0.8])
    luz = luz / np.linalg.norm(luz)
    for g, itens in arv.items():
        for item, subs in itens.items():
            if item in sem:
                continue
            for _, m, cor in subs:
                k = m.to_mesh()
                v = np.asarray(k.vert_properties)[:, :3]
                f = np.asarray(k.tri_verts)
                t = v[f]
                n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
                n = n / np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-9)
                sh = 0.45 + 0.55 * np.clip(n @ luz, 0, 1)
                base = np.array(mc.to_rgb(cor))
                if item == 'V4-2 Corpo':
                    keep = t[:, :, 1].min(1) > -0.5            # corta a parede da frente para ver dentro
                    t, sh = t[keep], sh[keep]
                tris.append(t)
                cores.append(np.clip(base[None, :] * sh[:, None], 0, 1))
    tris = np.concatenate(tris)
    cores = np.concatenate(cores)
    ax.add_collection3d(Poly3DCollection(tris, facecolors=cores, edgecolors='none'))
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    c, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r)
    ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r * 0.6, c[2] + r * 0.6)
    ax.set_box_aspect((1, 1, 0.6))
    ax.set_axis_off()
    ax.view_init(elev, azim)
    ax.set_title(titulo, fontsize=12)
    fig.tight_layout()
    fig.savefig(caminho, dpi=110)
    plt.close(fig)
