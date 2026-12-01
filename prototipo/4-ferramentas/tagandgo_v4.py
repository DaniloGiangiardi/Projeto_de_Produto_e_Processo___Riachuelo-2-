"""Tag&Go protótipo v4: carcaça 100% PLA, 6 peças impressas, projetada para manufatura aditiva.

Mesmo princípio da versão A (garra com dentes + gancho travado por lingueta movida por servo),
com estas mudanças em relação à v3:
- power bank embaixo, numa bandeja (BASE); prateleira, paredes e todos os suportes numa peça só (CORPO);
- servo DEITADO (eixo em y): o braço gira num plano vertical e empurra a lingueta direto, sem garfo nem haste;
- a lingueta corre num trilho em C embaixo da TAMPA, a mesma peça que guia o gancho;
- uniões por encaixe: presilhas (expansor, chave, semáforo, tampa), ranhuras com chanfro (servo),
  nervuras com chanfro (power bank). Parafusos: 4x M3x10 (base -> corpo) e 1x M3x40 (eixo da garra).

Regras de DfAM aplicadas (conferidas por verificar_v4.py):
- nenhuma peça precisa de suporte: faces voltadas para baixo só na mesa, a 45° ou em pontes curtas;
- furos horizontais em gota (ponta para cima na orientação de impressão);
- parede mínima 1,2 mm (3 perímetros de 0,4); folga 0,3 mm em peça móvel e 0,2 a 0,3 em encaixe;
- chanfro de entrada de 45° em todo encaixe; chanfro de 0,5 mm na borda que encosta na mesa (pé de elefante);
- cada peça cabe inteira na mesa da Ender-3 Pro (220 x 220).

Coordenadas: origem no canto interno do fundo da base (face de cima do fundo). x = comprimento,
y = largura, z = altura, em mm. Medidas das peças compradas: 0-gestao/medidas-reais.md.
Rodar: python tagandgo_v4.py  (grava os STL em 1-produto, já na orientação de impressão)
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, FillRule, JoinType

SEG = 48

# ======================= peças compradas =======================
PB = (149.0, 69.0, 15.0)              # power bank ELG PB102BK [L]
QI = (75.0, 45.0, 1.0)                # receptor Qi [E][MEDIR]
EXP = (66.5, 60.0)                    # expansor do ESP32, medido nas fotos com régua
EXP_ALT = 33.0                        # do topo da prateleira ao ponto mais alto do expansor + ESP32 + plugues dos jumpers [E]
SEMAF = (56.0, 21.0, 11.0)            # módulo semáforo [F distribuidor]
CHAVE = (25.0, 13.7, 5.8)             # chave fim de curso YL-99 [L][MEDIR]
# Servo MG90S [C]: da base da orelha ao fundo 18,3 a 21; do fundo ao topo do eixo 32,5; braço plástico ~2,5.
# Base da orelha -> topo do braço plástico: 14,0 a 16,7. O berço posiciona a orelha; o pino do braço é longo o
# bastante para cobrir essa variação, então não há calço.
SV = dict(c=22.7, l=12.4, eixo_ponta=5.2, orelhas=32.5, orelha_e=2.5, braco_max=16.7, braco_min=14.0,
          fundo_max=21.0, fundo_min=18.3, topo_corpo=28.4)

# ======================= regras =======================
W = 2.0            # parede
FUNDO = 2.0        # fundo da base
PRAT = 2.4         # prateleira (fundo do corpo)
F_MOV = 0.3        # folga de peça móvel
F_ENC = 0.25       # folga de encaixe
CHF = 0.5          # chanfro da borda na mesa (corpo)
R_EXT = 4.0        # raio das 4 arestas verticais da caixa (por dentro fica R_EXT - W = 2 mm: parede constante)
CHF_BASE = 1.0     # chanfro da borda de baixo da base
CHF_TAMPA = 1.5    # chanfro da borda de cima da tampa (é a borda que o cliente toca; imprime na mesa, por isso chanfro e não raio)

# ======================= leiaute =======================
ZONA_PLUGUE = 14.0                    # plugue USB 90° do power bank e do expansor
XI = ZONA_PLUGUE + PB[0] + 1.5 + 6.0  # 170,5: interno em x (o fim tem os blocos dos parafusos)
YI = 72.0                             # interno em y
PB_X0, PB_Y0 = ZONA_PLUGUE, (YI - PB[1]) / 2
Z_BASE = PB[2] + 0.5                  # topo da base = fundo da prateleira (15,5)
ZS = Z_BASE + PRAT                    # topo da prateleira (17,9)
H_UP = 35.0                           # da prateleira à face de baixo da tampa
RIM = ZS + H_UP                       # topo do corpo (52,9)
T_PLACA = 3.0
TT = RIM + T_PLACA                    # topo da tampa (55,9)
T_BLOCO = 11.0                        # espessura da tampa na região dos dentes: os dentes descem como na v3 e
                                      # terminam 0,5 acima da face de baixo, então a lingueta passa por baixo deles
HB = TT - T_BLOCO                     # face de baixo do bloco dos dentes (46,9)

# garra: eixo na parede do fundo (x = XI), garra deitada para -x
GY = 25.5                             # linha central da garra em y
XA = XI                               # eixo da garra em x
VAO = 1.5                             # pano entre a garra fechada e a tampa
GZ0 = TT + VAO                        # fundo da garra fechada
EIXO_DZ = 4.0
ZA = GZ0 + EIXO_DZ                    # altura do eixo
DENTES_U = [18.0, 32.0, 46.0, 60.0]   # distância de cada dente ao eixo
DENTE_V, DENTE_U = 25.0, 4.0          # largura (y) e espessura (x) do dente
DENTE_FUNDO = -10.0                   # o dente desce 10 mm abaixo do fundo da garra (fica 0,5 acima da face de baixo do bloco)
FOLGA_PANO = 1.75
GANCHO_U = 72.0
GANCHO_HU, GANCHO_HV = 4.0, 4.5       # meia largura do gancho em x e em y
Z_GANCHO_BAIXO = HB - 8.8
Z_ENTALHE = (HB - 5.2, HB + 2.3)
ENT_FUNDO, ENT_HV = 2.5, 3.4          # entalhe: 2,5 de fundo, 6,8 de largura (paredes laterais de 1,1)
X_GANCHO = XA - GANCHO_U              # centro do gancho em x (98,5)
X_FACE_GANCHO = X_GANCHO + GANCHO_HU  # face do gancho voltada para a lingueta (102,5)

# lingueta (posição travada)
Z_LING = (HB - 6.6, HB - 0.4)         # corpo
Z_PONTA = (HB - 3.2, HB - 0.4)        # ponta que entra no entalhe (mesma faixa da v3)
LING_HV = 3.1
X_PONTA = X_FACE_GANCHO - ENT_FUNDO + 0.5      # entra 2,0 mm e fica 0,5 antes do fundo do entalhe
X_CORPO_LING = X_FACE_GANCHO + 0.5             # o corpo para 0,5 antes da face do gancho
X_PINO_T = X_PONTA + 20.0                      # pino do braço, travada
LING_X1 = X_PONTA + 27.0
Z_PINO = HB - 4.0

# servo deitado: biela no plano xz
R_BIELA, ANG = 5.5, 25.0                       # -25° trava, +25° solta
XS = X_PINO_T + R_BIELA * np.sin(np.radians(ANG))
ZSV = Z_PINO - R_BIELA * np.cos(np.radians(ANG))
CURSO = 2 * R_BIELA * np.sin(np.radians(ANG))
Z_GARFO = Z_PINO + R_BIELA * (1 - np.cos(np.radians(ANG))) + 1.5 + 0.3   # topo do rasgo: o pino sobe 0,5 no meio do curso
Y_LING1 = GY + LING_HV                         # face +y da lingueta
Y_BRACO0 = Y_LING1 + 0.5                       # face -y do braço impresso (caso mais alto do braço plástico)
BRACO_E, CANAL_E = 4.0, 1.6
Y_CHIFRE = Y_BRACO0 + BRACO_E - CANAL_E        # topo do braço plástico do servo (face -y)
Y_ORELHA = Y_CHIFRE + SV['braco_max']          # base da orelha (face voltada para o fundo do servo)
PINO_L = 0.5 + (SV['braco_max'] - SV['braco_min']) + 2 * LING_HV   # o pino atravessa a lingueta no pior caso

# chave: deitada sobre um pedestal, alavanca para -x embaixo do gancho
CH_X0, CH_Y = X_FACE_GANCHO + 0.5, (14.8, 28.5)
CH_Z0 = Z_GANCHO_BAIXO - 5.4                   # placa 5,4 abaixo do fundo do gancho: a microchave (5,8 com a placa) fica
                                               # abaixo do trilho da lingueta e a alavanca sobe até o gancho
# semáforo: em pé contra a parede da frente, LEDs pelos furos da parede
SEM_X0 = 98.0
# expansor
EXP_X0, EXP_Y0 = ZONA_PLUGUE + 0.5, (YI - EXP[1]) / 2
EXP_ASSENTO = 3.0
# parafusos base -> corpo
PARAF = [(4.5, 4.5), (4.5, YI - 4.5), (XI - 2.75, 3.5), (XI - 2.75, YI - 3.5)]
# dobradiça (orelhas no corpo)
ORELHA1_Y = (GY - 14.5 - 3.0, GY - 14.5)       # lado da cabeça do parafuso (passa livre)
ORELHA2_Y = (GY + 14.5, GY + 14.5 + 8.0)       # lado da rosca (furo piloto)


# ======================= utilitários =======================
def cubo(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cil(x, y, z0, z1, d, seg=SEG):
    return Manifold.cylinder(z1 - z0, d / 2, d / 2, seg).translate([x, y, z0])


def cone(x, y, z0, z1, d0, d1, seg=SEG):
    return Manifold.cylinder(z1 - z0, d0 / 2, d1 / 2, seg).translate([x, y, z0])


def cil_y(x, z, y0, y1, d, seg=SEG):
    return Manifold.cylinder(y1 - y0, d / 2, d / 2, seg).rotate([-90, 0, 0]).translate([x, y0, z])


def gota_y(x, z, y0, y1, d, cima=1):
    """Furo horizontal em y com ponta de 45° (gota): imprime sem suporte. cima=+1 ponta em +z, -1 em -z."""
    r = d / 2
    q = Manifold.cube([r * np.sqrt(2)] * 2 + [y1 - y0]).translate([-r * np.sqrt(2) / 2] * 2 + [0]).rotate([0, 0, 45])
    q = q.rotate([-90, 0, 0]).translate([x, y0, z])
    corte = cubo(x - r, y0 - 1, z, x + r, y1 + 1, z + 2 * r) if cima > 0 else cubo(x - r, y0 - 1, z - 2 * r, x + r, y1 + 1, z)
    return cil_y(x, z, y0, y1, d) + (q ^ corte)


def uniao(ms):
    ms = [m for m in ms if not m.is_empty()]
    return Manifold.batch_boolean(ms, __import__('manifold3d').OpType.Add) if len(ms) > 1 else ms[0]


def prisma_xz(pts, y0, y1):
    """Extrusão em y de um polígono no plano (x, z)."""
    cs = CrossSection([[(p[0], p[1]) for p in pts]], FillRule.NonZero)
    return Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def prisma_yz(pts, x0, x1):
    """Extrusão em x de um polígono no plano (y, z)."""
    cs = CrossSection([[(-p[1], p[0]) for p in pts]], FillRule.NonZero)
    return Manifold.extrude(cs, x1 - x0).rotate([0, 90, 0]).translate([x0, 0, 0])


def ret_arred(x0, y0, x1, y1, z0, z1, r):
    """Prisma de seção retangular com as 4 arestas verticais arredondadas (raio r)."""
    if r <= 0.01:
        return cubo(x0, y0, z0, x1, y1, z1)
    cs = CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r]).offset(r, JoinType.Round, circular_segments=SEG)
    return Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])


def caixa_ext(z0, z1, folga=0.0):
    """Contorno externo da caixa (com os cantos arredondados), encolhido de 'folga'."""
    return ret_arred(-W + folga, -W + folga, XI + W - folga, YI + W - folga, z0, z1, max(R_EXT - folga, 0.05))


def caixa_int(z0, z1, folga=0.0):
    """Contorno interno (face de dentro das paredes), encolhido de 'folga'."""
    return ret_arred(folga, folga, XI - folga, YI - folga, z0, z1, max(R_EXT - W - folga, 0.05))


def chanfro_contorno(m, z_mesa, c, para_cima=True):
    """Chanfro de c mm a 45° em todo o contorno externo (cantos arredondados incluídos), na face z_mesa.
    para_cima=True: a face fica embaixo (base, corpo); False: a face fica em cima (tampa)."""
    s = 1 if para_cima else -1
    fino = 0.01
    a = caixa_ext(min(z_mesa, z_mesa - s * fino), max(z_mesa, z_mesa - s * fino), c)
    b = caixa_ext(min(z_mesa + s * c, z_mesa + s * (c + fino)), max(z_mesa + s * c, z_mesa + s * (c + fino)))
    corte = Manifold.batch_hull([a, b])
    bb = m.bounding_box()
    resto = cubo(bb[0] - 1, bb[1] - 1, z_mesa + c, bb[3] + 1, bb[4] + 1, bb[5] + 1) if para_cima else \
        cubo(bb[0] - 1, bb[1] - 1, bb[2] - 1, bb[3] + 1, bb[4] + 1, z_mesa - c)
    return m ^ (corte + resto)


def presilha(x0, x1, y_face, sentido, z0, z_trava, lip=0.6, t=1.2, acima=1.6):
    """Presilha em balanço (plano xz): braço de espessura t que sobe de z0 até z_trava + acima, com dente de
    'lip' mm para o lado 'sentido' (+1 = +y). y_face = face onde o dente encosta (borda da placa presa).
    Dente com entrada a 45° por cima e face de retenção plana embaixo (balanço de lip <= 0,6 mm)."""
    ya = y_face - sentido * (F_ENC + t) if sentido > 0 else y_face - sentido * F_ENC
    yb = ya + t
    braco = cubo(x0, min(ya, yb), z0, x1, max(ya, yb), z_trava + acima)
    if sentido > 0:
        dente = prisma_yz([(yb, z_trava), (yb + lip, z_trava), (yb + lip, z_trava + 0.2), (yb, z_trava + acima)], x0, x1)
    else:
        dente = prisma_yz([(ya, z_trava), (ya - lip, z_trava), (ya - lip, z_trava + 0.2), (ya, z_trava + acima)], x0, x1)
    return braco + dente


# ======================= BASE =======================
def base():
    """Bandeja do power bank. Imprime como está (fundo na mesa)."""
    m = caixa_ext(-FUNDO, Z_BASE) - caixa_int(0, Z_BASE + 1)
    # receptor Qi num rebaixo de 1 mm, centrado no power bank (fica 1 mm de PLA entre ele e a base de carga)
    qx, qy = PB_X0 + PB[0] / 2, YI / 2
    m = m - cubo(qx - QI[0] / 2 - 0.25, qy - QI[1] / 2 - 0.25, -1.0, qx + QI[0] / 2 + 0.25, qy + QI[1] / 2 + 0.25, 0.1)
    m = m - cubo(PB_X0 - 4.5, qy - 4, -1.0, qx - QI[0] / 2, qy + 4, 0.1)        # canaleta do rabicho do Qi até a zona dos plugues
    # nervuras-guia do power bank nas paredes longas: 0,3 de folga, topo em rampa de 45° (entrada)
    for x in (PB_X0 + 25, PB_X0 + 75, PB_X0 + 125):
        for y_par, s in ((0.0, 1), (YI, -1)):
            e = PB_Y0 - 0.3
            pts = [(y_par, 0), (y_par + s * e, 0), (y_par + s * e, Z_BASE - 3 - e), (y_par, Z_BASE - 3)]
            m = m + prisma_yz(pts, x - 2, x + 2)
    # batentes nas pontas, também em rampa
    for y0, y1 in ((PB_Y0, PB_Y0 + 7), (YI - PB_Y0 - 7, YI - PB_Y0)):
        m = m + prisma_xz([(PB_X0 - 1.5, 0), (PB_X0 - 0.3, 0), (PB_X0 - 0.3, 8), (PB_X0 - 1.5, 9.2)], y0, y1)
    xf = PB_X0 + PB[0] + 0.3
    m = m + prisma_xz([(xf, 0), (xf + 1.5, 0), (xf + 1.5, 9.2), (xf, 8)], 12, YI - 12)
    # blocos dos 4 parafusos M3x10 (de baixo para cima, entram no corpo)
    blocos = [cubo(0, 0, 0, 9, 9, Z_BASE), cubo(0, YI - 9, 0, 9, YI, Z_BASE),
              cubo(XI - 5.5, 0, 0, XI, 7, Z_BASE), cubo(XI - 5.5, YI - 7, 0, XI, YI, Z_BASE)]
    m = m + uniao(blocos)
    for x, y in PARAF:
        m = m - cil(x, y, -FUNDO - 1, Z_BASE - 2.0, 6.2) - cil(x, y, -FUNDO - 1, Z_BASE + 1, 3.4)
    # botão do power bank (parede de trás, 12 a 24 mm da ponta dos plugues), topo em 45°
    bx0, bx1 = PB_X0 + 11.0, PB_X0 + 25.0
    m = m - prisma_xz([(bx0, 3.5), (bx1, 3.5), (bx1, 10.5), ((bx0 + bx1) / 2, 10.5 + (bx1 - bx0) / 2), (bx0, 10.5)], YI - 1, YI + W + 1)
    return chanfro_contorno(m, -FUNDO, CHF_BASE)


# ======================= CORPO =======================
def corpo():
    """Prateleira + paredes + todos os suportes. Imprime como está (prateleira na mesa)."""
    m = caixa_ext(Z_BASE, RIM) - caixa_int(ZS, RIM + 1)
    # furo do cabo USB (zona dos plugues), com chanfro na boca de cima
    m = m - cubo(2.5, 26, Z_BASE - 1, 12.0, 46, ZS + 1) - Manifold.batch_hull(
        [cubo(2.5, 26, ZS - 0.01, 12.0, 46, ZS), cubo(1.7, 25.2, ZS + 0.8, 12.8, 46.8, ZS + 0.81)])
    # ressaltos dos parafusos (furo piloto de 2,7 para M3 autoatarraxante)
    for x, y in PARAF:
        m = m + cil(x, y, ZS - 0.1, ZS + 6.5, 7.5)
        m = m - cil(x, y, Z_BASE - 1, ZS + 5.5, 2.7) - cone(x, y, Z_BASE - 0.01, Z_BASE + 0.6, 3.9, 2.7)
    m = m + expansor_presilhas() + berco_servo() + pedestal_chave() + semaforo_presilhas() + orelhas_dobradica()
    m = m - furos_leds() - janelas_tampa()
    m = m - gota_y(XA, ZA, ORELHA1_Y[0] - 1, ORELHA1_Y[1] + 0.01, 3.4) - gota_y(XA, ZA, ORELHA2_Y[0] - 0.01, ORELHA2_Y[1] + 1, 2.7)
    return chanfro_contorno(m, Z_BASE, CHF)


def expansor_presilhas():
    x0, y0 = EXP_X0, EXP_Y0
    x1, y1 = x0 + EXP[0], y0 + EXP[1]
    zt = ZS + EXP_ASSENTO + 1.6 + 0.15
    ps = []
    for xc in (x0 + 10, x1 - 10):
        ps.append(cubo(xc - 3, y0 - 0.5, ZS, xc + 3, y0 + 3.5, ZS + EXP_ASSENTO))                 # assento
        ps.append(cubo(xc - 3, y1 - 3.5, ZS, xc + 3, y1 + 0.5, ZS + EXP_ASSENTO))
        ps.append(presilha(xc - 3, xc + 3, y0, +1, ZS, zt))
        ps.append(presilha(xc - 3, xc + 3, y1, -1, ZS, zt))
    ps.append(cubo(x1 + F_ENC, y0 + 10, ZS, x1 + F_ENC + 1.6, y1 - 10, ZS + EXP_ASSENTO + 3))  # batente da ponta
    return uniao(ps)


def berco_servo():
    """Berço do servo deitado: as orelhas descem por 2 ranhuras chanfradas com nervuras de pressão; o corpo apoia
    num calço inteiriço. Sem parafuso."""
    bx0, bx1 = XS - SV['eixo_ponta'], XS - SV['eixo_ponta'] + SV['c']
    cx = (bx0 + bx1) / 2
    ox0, ox1 = cx - SV['orelhas'] / 2, cx + SV['orelhas'] / 2
    yo0, yo1 = Y_ORELHA - SV['orelha_e'] - 0.2, Y_ORELHA + 0.2
    z_corpo0 = ZSV - SV['l'] / 2
    y_fundo = Y_ORELHA + SV['fundo_max']
    apoio = cubo(bx0 + 1, Y_ORELHA + 1.0, ZS, bx1 - 1, min(y_fundo, YI), z_corpo0 - 0.25)
    postes = []
    for a, b in ((ox0 - 2.0, bx0 - 0.3), (bx1 + 0.3, ox1 + 2.0)):
        p = cubo(a, yo0 - 1.8, ZS, b, yo1 + 1.8, ZSV + SV['l'] / 2 + 1.0)
        rasgo = cubo(a - 1, yo0, z_corpo0 - 0.3, b + 1, yo1, ZSV + 20)
        entrada = Manifold.batch_hull([cubo(a - 1, yo0, ZSV + SV['l'] / 2 + 0.0, b + 1, yo1, ZSV + SV['l'] / 2 + 0.01),
                                       cubo(a - 1, yo0 - 1.0, ZSV + SV['l'] / 2 + 1.0, b + 1, yo1 + 1.0, ZSV + SV['l'] / 2 + 1.01)])
        p = p - rasgo - entrada
        xm = (a + b) / 2
        for yr, s in ((yo0, 1), (yo1, -1)):                              # nervuras de pressão: 0,1 mm de interferência por lado
            p = p + cubo(xm - 0.4, min(yr, yr + s * 0.3), z_corpo0, xm + 0.4, max(yr, yr + s * 0.3), ZSV + SV['l'] / 2 - 1)
        postes.append(p)
    return apoio + uniao(postes)


def pedestal_chave():
    """Pedestal da chave com 2 presilhas. A alavanca fica para -x, embaixo do gancho."""
    x0, x1 = CH_X0, CH_X0 + CHAVE[0]
    y0, y1 = CH_Y[1] - CHAVE[1], CH_Y[1]
    ped = cubo(x0 + 2, y0 + 0.5, ZS, x1 - 0.5, y1 - 0.5, CH_Z0)
    zt = CH_Z0 + 1.6 + 0.15
    pr = presilha(x0 + 14, x0 + 19, y0, +1, ZS, zt) + presilha(x0 + 3, x0 + 8, y1, -1, ZS, zt)
    return ped + pr


def semaforo_presilhas():
    x0, x1 = SEM_X0, SEM_X0 + SEMAF[0]
    yb = 0.5 + SEMAF[2]                                      # face de dentro da placa
    zt = ZS + SEMAF[1] + 0.15
    p = presilha(x0 + 2, x0 + 8, yb, -1, ZS, zt, lip=0.8, t=1.6) + presilha(x1 - 8, x1 - 2, yb, -1, ZS, zt, lip=0.8, t=1.6)
    guia = cubo(x0 - 1.6 - F_ENC, 0, ZS, x0 - F_ENC, yb, ZS + 5) + cubo(x1 + F_ENC, 0, ZS, x1 + F_ENC + 1.6, yb, ZS + 5)   # abaixo da barra de pinos
    return p + guia


def furos_leds():
    xc = SEM_X0 + SEMAF[0] / 2
    return uniao([gota_y(xc + dx, ZS + SEMAF[1] / 2, -W - 1, 1, 9.5) for dx in (-12.5, 0, 12.5)])


def orelhas_dobradica():
    """Orelhas da dobradiça saindo da parede do fundo (x = XI). Perfil em gota (lados a 65°): sem suporte."""
    os_ = []
    for y0, y1 in (ORELHA1_Y, ORELHA2_Y):
        disco = cil_y(XA, ZA, y0, y1, 12.0)
        alma = cubo(XA - 2.0, y0, RIM - 0.01, XA + W, y1, RIM)
        apoio = cubo(XA - 2.0, y0, RIM - 6, XA + W, y1, RIM)
        os_.append(Manifold.batch_hull([disco, alma]) + apoio)
    return uniao(os_)


def janelas_tampa():
    js = []
    for xc in (40.0, 110.0):
        for y0, y1 in ((-W - 1, 0.01), (YI - 0.01, YI + W + 1)):
            js.append(cubo(xc - 5.2, y0, RIM - 9.3, xc + 5.2, y1, RIM - 5.6))
    return uniao(js)


# ======================= TAMPA =======================
def garra_local():
    """Garra em coordenadas locais: u ao longo da garra (a partir do eixo), v em y (0 = GY), w para cima (0 = fundo)."""
    c = GANCHO_U + 6
    m = cubo(7, -13, 0, c, 13, 9)
    # junta: cilindro do eixo com flancos a 45° até o topo (na impressão a garra fica de cabeça para baixo)
    junta = Manifold.batch_hull([Manifold.cylinder(28.4, 4.5, 4.5, SEG).rotate([-90, 0, 0]).translate([0, -14.2, EIXO_DZ]),
                                 cubo(-1.3, -14.2, 8.99, 1.3, 14.2, 9)])
    m = m + cubo(0, -14.2, 0, 7, 14.2, 9) + junta
    m = m - cubo(-20, -20, -30, c + 5, 20, 0)
    for u in DENTES_U:
        d = cubo(u - DENTE_U / 2, -DENTE_V / 2, DENTE_FUNDO, u + DENTE_U / 2, DENTE_V / 2, 0.01)
        d = d + Manifold.cylinder(DENTE_V, DENTE_U / 2, DENTE_U / 2, SEG).rotate([-90, 0, 0]).translate([u, -DENTE_V / 2, DENTE_FUNDO])
        m = m + d
    gz = Z_GANCHO_BAIXO - GZ0
    m = m + cubo(GANCHO_U - GANCHO_HU, -GANCHO_HV, gz, GANCHO_U + GANCHO_HU, GANCHO_HV, 0.5)
    return m


def garra_furos_local():
    """Entalhe (paredes laterais com chanfro de entrada) e furo do eixo, em coordenadas locais."""
    e0, e1 = Z_ENTALHE[0] - GZ0, Z_ENTALHE[1] - GZ0
    u0 = GANCHO_U - GANCHO_HU                       # face voltada para o eixo (= +x global)
    ent = cubo(u0 - 1, -ENT_HV, e0, u0 + ENT_FUNDO, ENT_HV, e1)
    boca = Manifold.batch_hull([cubo(u0 - 0.01, -ENT_HV - 0.7, e0, u0, ENT_HV + 0.7, e1),
                                cubo(u0 + 0.7, -ENT_HV, e0, u0 + 0.71, ENT_HV, e1)])
    eixo = Manifold.cylinder(40, 1.75, 1.75, SEG).rotate([-90, 0, 0]).translate([0, -20, EIXO_DZ])
    gota = Manifold.cube([1.75 * np.sqrt(2)] * 2 + [40]).translate([-1.75 * np.sqrt(2) / 2] * 2 + [0]).rotate([0, 0, 45]).rotate([-90, 0, 0]).translate([0, -20, EIXO_DZ])
    gota = gota ^ cubo(-2, -21, EIXO_DZ - 3, 2, 21, EIXO_DZ)      # garra imprime de cabeça para baixo: ponta para -w
    return ent + boca + eixo + gota


def para_global(m):
    return m.mirror([1, 0, 0]).translate([XA, GY, GZ0])


def garra_global_sem_giro():
    return garra(0.0)


def garra(ang=0.0):
    g = para_global(garra_local() - garra_furos_local())
    if ang:
        g = g.translate([-XA, 0, -ZA]).rotate([0, ang, 0]).translate([XA, 0, ZA])
    return g


def varredura_furos(ang_max=60.0, passo=3.0):
    """Volume varrido pelos dentes e pelo gancho (com a folga do pano) de 0 a ang_max graus."""
    corpos = []
    for u in DENTES_U:
        corpos.append(cubo(u - DENTE_U / 2 - FOLGA_PANO, -DENTE_V / 2 - 1.5, HB - 1.0 - GZ0, u + DENTE_U / 2 + FOLGA_PANO, DENTE_V / 2 + 1.5, 0.5))   # furo passante
    gz = Z_GANCHO_BAIXO - GZ0
    corpos.append(cubo(GANCHO_U - GANCHO_HU - 0.6, -GANCHO_HV - 0.6, gz - 0.3, GANCHO_U + GANCHO_HU + 0.6, GANCHO_HV + 0.6, 0.5))
    res = []
    angs = np.arange(0.0, ang_max + passo / 2, passo)
    for c in corpos:
        g = para_global(c)
        poses = [g.translate([-XA, 0, -ZA]).rotate([0, a, 0]).translate([XA, 0, ZA]) for a in angs]
        res += [Manifold.batch_hull([poses[i], poses[i + 1]]) for i in range(len(poses) - 1)]
    return uniao(res)


def tampa():
    """Tampa. Imprime de cabeça para baixo (topo na mesa): o bloco, o trilho e as presilhas ficam para cima."""
    m = caixa_ext(RIM, TT)
    # aba de posicionamento por dentro das paredes, com chanfro de entrada
    ab = caixa_int(RIM - 3, RIM, F_ENC) - caixa_int(RIM - 4, RIM + 1, F_ENC + 1.2)
    # chanfro de entrada de 0,8 mm na borda de fora da aba
    ab = ab ^ (Manifold.batch_hull([caixa_int(RIM - 3.01, RIM - 3, F_ENC + 0.8), caixa_int(RIM - 2.2, RIM - 2.19, F_ENC)])
               + cubo(-1, -1, RIM - 2.2, XI + 1, YI + 1, RIM + 0.01))
    ab = ab.translate([0, 0, 0.01])
    for xc in (40.0, 110.0):
        ab = ab - cubo(xc - 6.5, -1, RIM - 5, xc + 6.5, YI + 1, RIM + 1)
    ab = ab - cubo(XA - 8, -1, RIM - 5, XI + 1, YI + 1, RIM + 1)                 # livra as orelhas da dobradiça
    m = m + ab
    # bloco dos dentes (9 mm, como as 3 chapas da v3) e trilho da lingueta
    vf = varredura_furos()
    bb = vf.bounding_box()
    blo = cubo(bb[0] - 2.5, GY - 16.5, HB, min(bb[3] + 2.5, XA - 7.0), GY + 16.5, RIM)
    m = m + blo + trilho_lingueta()
    for xc in (40.0, 110.0):
        m = m + presilha_tampa(xc, 0.0, -1) + presilha_tampa(xc, YI, +1)
    m = m - vf
    # entalhes para as orelhas da dobradiça
    for y0, y1 in (ORELHA1_Y, ORELHA2_Y):
        m = m - cubo(XA - 6.5, y0 - 0.4, RIM - 1, XI + W + 1, y1 + 0.4, TT + 1)
    # LEDs não passam pela tampa (ficam na parede da frente). Chanfro na borda do topo (lado da mesa).
    return chanfro_contorno(m, TT, CHF_TAMPA, para_cima=False)


def presilha_tampa(xc, y_parede, sentido):
    """Presilha que desce da tampa por dentro da parede; o dente entra na janela da parede do corpo."""
    t, lip, L = 1.2, 0.8, 9.0
    if sentido < 0:          # parede da frente (y = 0): o dente aponta para -y
        ya, yb = y_parede + F_ENC, y_parede + F_ENC + t
        braco = cubo(xc - 4.5, ya, RIM - L, xc + 4.5, yb, RIM + 0.01)
        dente = prisma_yz([(ya, RIM - 7.2), (ya, RIM - 9.0 + 0.01), (ya - 0.01, RIM - 9.0), (ya - lip - F_ENC, RIM - 7.2), (ya - lip - F_ENC, RIM - 5.8), (ya, RIM - 5.8)], xc - 4.5, xc + 4.5)
    else:
        yb, ya = y_parede - F_ENC, y_parede - F_ENC - t
        braco = cubo(xc - 4.5, ya, RIM - L, xc + 4.5, yb, RIM + 0.01)
        dente = prisma_yz([(yb, RIM - 7.2), (yb, RIM - 9.0 + 0.01), (yb + 0.01, RIM - 9.0), (yb + lip + F_ENC, RIM - 7.2), (yb + lip + F_ENC, RIM - 5.8), (yb, RIM - 5.8)], xc - 4.5, xc + 4.5)
    return braco + dente


TRILHO_X = (X_FACE_GANCHO + 1.5, LING_X1 + CURSO + 0.5 + 1.6)
JANELA_X = (XS - R_BIELA - 2.5, XS + R_BIELA + 2.5)


def trilho_lingueta():
    """Trilho em C embaixo do bloco: 2 trilhos com abas para dentro (seguram a lingueta com a tampa virada),
    batente no fim e janela para o braço e o pino do servo."""
    x0, x1 = TRILHO_X
    zb = Z_LING[0] - 0.2 - 0.6
    t = 1.6
    ya0, ya1 = GY - LING_HV - 0.2 - t, GY - LING_HV - 0.2
    yb0, yb1 = GY + LING_HV + 0.2, GY + LING_HV + 0.2 + t
    m = cubo(x0, ya0, zb, x1, ya1, HB + 0.01) + cubo(x0, yb0, zb, x1, yb1, HB + 0.01)
    # abas de 1,0 mm para dentro (na impressão, de cabeça para baixo, são um balanço curto de 1,0 mm)
    m = m + cubo(x0, ya1 - 0.3, zb, x1, ya1 + 1.0, zb + 0.6) + cubo(x0, yb0 - 1.0, zb, x1, yb0 + 0.3, zb + 0.6)
    m = m + cubo(x1 - 1.6, ya0, Z_LING[0] + 1.0, x1, yb1, HB + 0.01)                # batente
    m = m - cubo(JANELA_X[0], ya0 - 1, zb - 1, JANELA_X[1], yb1 + 1, HB - 0.01)
    return m


# ======================= LINGUETA, BRAÇO, GARRA =======================
def lingueta(off=0.0):
    """Lingueta inteiriça (perfil no plano xz). Imprime deitada de lado. off = recuo em +x."""
    z0, z1 = Z_LING
    zp0, zp1 = Z_PONTA
    pts = [(X_PONTA + 0.6, zp0), (X_CORPO_LING, zp0), (X_CORPO_LING, z0 + 0.8), (X_CORPO_LING + 0.8, z0),
           (X_PINO_T - 1.7 - 0.8, z0), (X_PINO_T - 1.7, z0 + 0.8),
           (X_PINO_T - 1.7, Z_GARFO), (X_PINO_T + 1.7, Z_GARFO), (X_PINO_T + 1.7, z0 + 0.8),
           (X_PINO_T + 1.7 + 0.8, z0), (LING_X1, z0), (LING_X1, z1), (X_PONTA, z1), (X_PONTA, zp0 + 0.6)]
    return prisma_xz(pts, GY - LING_HV, GY + LING_HV).translate([off, 0, 0])


def braco(ang=-ANG):
    """Braço da biela com o pino, uma peça só. Encaixa no braço plástico do servo (cortado a 7 mm) e prende com o
    parafuso pequeno do servo. Imprime deitado, com o pino para cima."""
    y0, y1 = Y_BRACO0, Y_BRACO0 + BRACO_E
    b = Manifold.batch_hull([cil_y(0, 0, y0, y1, 10.0), cil_y(0, R_BIELA, y0, y1, 6.0)])
    canal = Manifold.batch_hull([cil_y(0, 0, y1 - CANAL_E, y1 + 1, 7.4), cil_y(0, 7.0, y1 - CANAL_E, y1 + 1, 4.4)])
    b = b - canal - cil_y(0, 0, y0 - 1, y1 + 1, 2.2) - cil_y(0, 0, y0 - 1, y0 + 1.2, 4.6)
    pino = cil_y(0, R_BIELA, y0 - PINO_L, y0 + 0.01, 3.0)
    raiz = Manifold.batch_hull([cil_y(0, R_BIELA, y0 - 0.35, y0 + 0.01, 3.0), cil_y(0, R_BIELA, y0 - 0.01, y0, 3.7)])
    return (b + pino + raiz).rotate([0, ang, 0]).translate([XS, 0, ZSV])


# ======================= modelos das peças compradas (para conferir colisões) =======================
def servo_modelo(caso='alto'):
    """caso 'alto': braço plástico 16,7 acima da orelha (fundo a 18,3); 'baixo': 14,0 (fundo a 21)."""
    h = SV['braco_max'] if caso == 'alto' else SV['braco_min']
    fundo = SV['fundo_min'] if caso == 'alto' else SV['fundo_max']
    bx0 = XS - SV['eixo_ponta']
    cx = bx0 + SV['c'] / 2
    yo = Y_ORELHA
    corpo_ = cubo(bx0, yo - (SV['topo_corpo'] - fundo), ZSV - SV['l'] / 2, bx0 + SV['c'], yo + fundo, ZSV + SV['l'] / 2)
    orelhas = cubo(cx - SV['orelhas'] / 2, yo - SV['orelha_e'], ZSV - SV['l'] / 2, cx + SV['orelhas'] / 2, yo, ZSV + SV['l'] / 2)
    y_topo = yo - (SV['topo_corpo'] - fundo)
    y_chifre = yo - h
    torre = cil_y(XS, ZSV, y_chifre + CANAL_E + 0.8, y_topo + 0.01, 11.8)
    return corpo_ + orelhas + torre


def chifre(ang=-ANG, caso='alto'):
    h = SV['braco_max'] if caso == 'alto' else SV['braco_min']
    yc = Y_ORELHA - h
    c = Manifold.batch_hull([cil_y(0, 0, yc, yc + CANAL_E, 7.0), cil_y(0, 7.0, yc, yc + CANAL_E, 4.2)])
    return c.rotate([0, ang, 0]).translate([XS, 0, ZSV])


def comprados():
    qx, qy = PB_X0 + PB[0] / 2, YI / 2
    d = {
        'power bank': cubo(PB_X0, PB_Y0, 0, PB_X0 + PB[0], PB_Y0 + PB[1], PB[2]),
        'receptor Qi': cubo(qx - QI[0] / 2, qy - QI[1] / 2, -1.0, qx + QI[0] / 2, qy + QI[1] / 2, 0),
        'expansor + ESP32 + jumpers': cubo(EXP_X0, EXP_Y0, ZS + EXP_ASSENTO, EXP_X0 + EXP[0], EXP_Y0 + EXP[1], ZS + EXP_ASSENTO + 1.6)
        + cubo(EXP_X0 + 3, EXP_Y0 + 3, ZS + EXP_ASSENTO, EXP_X0 + EXP[0] - 3, EXP_Y0 + EXP[1] - 3, ZS + EXP_ALT),
        'semáforo': cubo(SEM_X0, 0.5, ZS, SEM_X0 + SEMAF[0], 0.5 + SEMAF[2], ZS + SEMAF[1]),
        'chave': cubo(CH_X0, CH_Y[1] - CHAVE[1], CH_Z0, CH_X0 + CHAVE[0], CH_Y[1], CH_Z0 + 1.6)
        + cubo(CH_X0, CH_Y[1] - CHAVE[1] + 2.5, CH_Z0, CH_X0 + 12.0, CH_Y[1] - 2.5, CH_Z0 + CHAVE[2]),
        'plugue USB do power bank (90°)': cubo(2.0, 26.0, 3.0, PB_X0, 46.0, 12.0),
        'plugue USB do expansor (90°)': cubo(2.0, 26.0, ZS + 3.0, EXP_X0, 46.0, ZS + 15.0),
        'servo': servo_modelo('alto') + servo_modelo('baixo'),
        'parafuso do eixo M3x40': cil_y(XA, ZA, ORELHA1_Y[0] - 2.5, ORELHA1_Y[0] + 40, 3.0),
    }
    return d


# ======================= saída =======================
AQUI = os.path.dirname(os.path.abspath(__file__))


def malha(m):
    k = m.to_mesh()
    # a malha do manifold3d já sai fechada e sem vértices repetidos; o processamento do trimesh funde vértices
    # muito próximos e pode abrir a malha, por isso fica desligado
    return trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts), process=False)


# orientação de impressão de cada peça (rotação em graus aplicada antes de pôr na mesa)
PECAS = {
    'V4-1_base': (lambda: base(), [0, 0, 0]),
    'V4-2_corpo': (lambda: corpo(), [0, 0, 0]),
    'V4-3_tampa': (lambda: tampa(), [180, 0, 0]),
    'V4-4_garra': (lambda: garra(), [180, 0, 0]),
    'V4-5_lingueta': (lambda: lingueta(), [90, 0, 0]),
    'V4-6_braco': (lambda: braco(0.0), [-90, 0, 0]),
}


def para_mesa(m, rot):
    m = m.rotate(rot)
    b = m.bounding_box()
    return m.translate([-b[0], -b[1], -b[2]])


def gerar(destino=None):
    import caminhos
    res = {}
    for nome, (f, rot) in PECAS.items():
        m = para_mesa(f(), rot)
        t = malha(m)
        caminho = caminhos.stl_v4(nome) if destino is None else os.path.join(destino, nome + '.stl')
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        t.export(caminho)
        res[nome] = t
        print(f'  {nome:16s} {t.extents[0]:6.1f} x {t.extents[1]:5.1f} x {t.extents[2]:5.1f} mm  '
              f'{t.volume / 1000:6.1f} cm³  {"ok" if t.is_watertight else "MALHA ABERTA"}')
    return res


MESAS = [
    ('MESA_1_base', [('V4-1_base', 0, 0)], 'Base. Altura de camada 0,2; 3 paredes; preenchimento 15%; SEM suporte; sem brim (a borda já tem chanfro).'),
    ('MESA_2_corpo', [('V4-2_corpo', 0, 0)], 'Corpo. Altura de camada 0,2; 3 paredes; preenchimento 15%; SEM suporte. As orelhas da dobradiça ficam para cima.'),
    ('MESA_3_tampa', [('V4-3_tampa', 0, 0)], 'Tampa, de cabeça para baixo (topo liso na mesa). Altura de camada 0,2; 3 paredes; preenchimento 20%; SEM suporte.'),
    ('MESA_4_garra_lingueta_braco', [('V4-4_garra', 0, 0), ('V4-5_lingueta', 90, 0), ('V4-5_lingueta', 90, 10), ('V4-6_braco', 125, 0), ('V4-6_braco', 125, 18)],
     'Garra (dentes para cima), 2 linguetas deitadas e 2 braços com o pino para cima (1 de reserva de cada). Altura de camada 0,16; '
     '4 paredes; preenchimento 40%; SEM suporte. Imprimir devagar (40 mm/s) por causa do pino do braço.'),
]


def gerar_mesas():
    import caminhos
    os.makedirs(caminhos.MESAS_V4, exist_ok=True)
    texto = ['Configuração do Cura para as mesas da v4 (Ender-3 Pro, PLA, bico 0,4)', '',
             'Comum a todas: bico 205 °C, mesa 60 °C, ventoinha 100% a partir da camada 3, suporte DESLIGADO,',
             'aderência "Nenhuma" ou "Saia" (as bordas na mesa têm chanfro de 0,5 mm contra o pé de elefante).', '']
    for nome, itens, cfg in MESAS:
        ms = []
        for peca, dx, dy in itens:
            f, rot = PECAS[peca]
            ms.append(para_mesa(f(), rot).translate([dx, dy, 0]))
        m = uniao(ms) if len(ms) > 1 else ms[0]
        b = m.bounding_box()
        m = m.translate([(220 - (b[3] - b[0])) / 2 - b[0], (220 - (b[4] - b[1])) / 2 - b[1], 0])
        assert len(m.decompose()) == len(itens), nome + ': peças encostando na mesa'
        t = malha(m)
        assert t.extents[0] <= 215 and t.extents[1] <= 215, nome + ' não cabe na mesa'
        t.export(os.path.join(caminhos.MESAS_V4, nome + '.stl'))
        texto.append(f'{nome}.stl  ({t.extents[0]:.0f} x {t.extents[1]:.0f} x {t.extents[2]:.0f} mm, {t.volume / 1000:.0f} cm³ de peça)')
        texto.append('  ' + cfg)
        texto.append('')
        print(f'  {nome:30s} {t.extents[0]:6.1f} x {t.extents[1]:5.1f} x {t.extents[2]:5.1f} mm')
    with open(os.path.join(caminhos.MESAS_V4, 'CONFIG_CURA.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(texto))


if __name__ == '__main__':
    print(f'Caixa: {XI + 2 * W:.1f} x {YI + 2 * W:.1f} x {TT + FUNDO:.1f} mm (até o topo da tampa); '
          f'com a garra: {GZ0 + 9 + FUNDO:.1f} mm')
    print(f'Curso da lingueta: {CURSO:.2f} mm; pino do braço: {PINO_L:.1f} mm')
    gerar()
    gerar_mesas()
