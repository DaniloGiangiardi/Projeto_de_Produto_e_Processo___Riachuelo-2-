"""Caixa de MDF montada só por encaixe (sem cola): rasgos folgados + cunhas impressas.

Cada chapa é desenhada UMA vez em 2D. O mesmo desenho vira o sólido 3D (checagem de colisão) e o DXF/SVG do laser.

- Parede curta: 4 espigas atravessam as paredes longas; uma cunha C8 em cada uma aperta a parede longa.
- Fundo e prateleira: abas entram em rasgos fechados das 4 paredes.
- Tampa (3 chapas): 6 espigas das paredes longas atravessam as 3; uma cunha C8 em cada uma aperta tudo.
- O fundo continua no mesmo nível (distância do Qi igual); as paredes descem 4 mm só fora da base de carga.
Os rasgos têm 0,4 mm a mais que a chapa e a cunha tira a folga: serve MDF de 2,8 a 3,2 mm.
"""
import io, os
from manifold3d import Manifold, CrossSection
import tagandgo_v2 as M
import tagandgo_v3 as C
from tagandgo_v2 import MDF as T, cubo, cil, uniao

AQUI = os.path.dirname(os.path.abspath(__file__))
LX, LY, H = C.LX, C.LY, C.H
FT, FW = 0.4, 0.3                  # folga total do rasgo: na espessura e na largura
ABA = 14.0                         # largura de toda aba e espiga
ORELHA = 11.0                      # quanto a parede longa passa da parede curta
SOBRA = 6.0                        # quanto a tampa passa da parede longa
PE = 4.0                           # quanto as paredes descem abaixo do fundo, fora da base de carga
PE_X = (50.0, 175.0)               # entre estes x a parede longa não desce (ali passa a base de carga)
# cunha C8: 20 mm, altura 3,4 a 6,2, largura 5,4
CU_L, CU_H0, CU_H1, CU_W = 20.0, 3.4, 6.2, 5.4
CU_M = (CU_H0 + CU_H1) / 2         # altura no meio = vão nominal (4,8)
FURO_W, RECUO, PONTA = 5.8, 1.0, 4.5   # furo da cunha: largura, quanto entra para dentro da face, material depois do furo
AF_MDF, AF_DOB = T / 2, 1.5           # onde a cunha para: na espiga ela encosta na quina; na dobradiça fica 1,5 mm para fora
SAI = CU_M + PONTA                 # quanto a espiga passa da face apertada

ABA_LONGA_PRAT = [20.0, 105.0, 190.0]
ABA_LONGA_FUNDO = [20.0, 190.0]
ABA_CURTA = [15.0, 57.0]
ESP_Z = [26.0, 48.0]                                   # espigas da parede curta (z)
ESP_TAMPA = {0: [-8.0, 137.0, 218.0], 1: [-8.0, 156.0, 218.0]}   # espigas de cima: 0 = frente, 1 = trás
PINO_A1 = [(93.0, 50.2), (121.0, 33.0), (112.0, 59.5), (79.0, 28.0)]
PINO_CH = [(122.0, 7.5), (122.0, 18.0)]                 # suporte da chave (C13)
PINO_C7 = [(167.0, 8.0), (207.0, 8.0), (208.0, 78.0)]
PINO_SEM = [(28.0, 53.0), (64.0, 53.0), (C.POS_SEM[0] + M.SEMAFORO[0] + 5.2, C.POS_SEM[1] + M.SEMAFORO[1] / 2)]
D_FURO = 4.8                                           # furo dos pinos C9 no MDF (o laser abre mais 0,1 a 0,25)
D_PLAST = 6.0                                          # furo dos pinos C9 no plástico (a impressão fecha uns 0,2 a 0,3)


def ret(x0, y0, x1, y1):
    return CrossSection.square([x1 - x0, y1 - y0]).translate([x0, y0])


class Chapa:
    """Contorno e rasgos (CrossSection) + furos redondos, no plano da chapa; para3d põe no lugar."""

    def __init__(self, nome, forma, furos, para3d):
        self.nome, self.forma, self.furos, self.para3d = nome, forma, furos, para3d

    def solido(self, t=T):
        m = Manifold.extrude(self.forma, t)
        for x, y, d in self.furos:
            m = m - cil(x, y, -1, t + 1, d)
        return self.para3d(m)


def furo_cunha(centro, face, sinal):
    """Furo da cunha numa espiga: (u0, v0, u1, v1), u = largura da espiga, v = direção em que ela sai."""
    a, b = face - sinal * RECUO, face + sinal * CU_M
    return centro - FURO_W / 2, min(a, b), centro + FURO_W / 2, max(a, b)


def fundo_ou_prateleira(nome, z, abas_longas, rasgos, furos):
    f = ret(0.3, 0.3, LX - 0.3, LY - 0.3)
    for x in abas_longas:
        f = f + ret(x, -T, x + ABA, LY + T)
    for y in ABA_CURTA:
        f = f + ret(-T, y, LX + T, y + ABA)
    for r in rasgos:
        f = f - ret(*r)
    return Chapa(nome, f, furos, lambda m: m.translate([0, 0, z]))


def fundo():
    rs = [C.batente_rasgo(*b) for b in C.BATENTES_PB]
    return fundo_ou_prateleira('Fundo', -T, ABA_LONGA_FUNDO, rs, [])


def prateleira(furo_b=False):
    rs = [C.FURO_CABO, C.furo_servo_A()] + ([C.furo_servo_B()] if furo_b else [])
    return fundo_ou_prateleira('Prateleira', C.Z_PRAT, ABA_LONGA_PRAT, rs, [(x, y, D_FURO) for x, y in PINO_A1 + PINO_C7 + PINO_CH])


def rasgos_abas(posicoes, z0):
    """Rasgos das abas do fundo/prateleira: a chapa apoia em z0 e sobra FT em cima."""
    return [ret(p - FW / 2, z0, p + ABA + FW / 2, z0 + T + FT) for p in posicoes]


def parede_longa(lado):
    """Desenhada em (x, z). lado 0 = frente (y de -T a 0), 1 = trás (y de LY a LY + T)."""
    f = ret(-ORELHA, -T, LX + ORELHA, H) + ret(-ORELHA, -T - PE, PE_X[0], 0) + ret(PE_X[1], -T - PE, LX + ORELHA, 0)
    topo = H + M.CAMADAS_A * T
    for x in ESP_TAMPA[lado]:
        f = f + ret(x, H - 1, x + ABA, topo + SAI)
        f = f - ret(*furo_cunha(x + ABA / 2, topo, 1))
    for r in rasgos_abas(ABA_LONGA_FUNDO, -T - FT / 2) + rasgos_abas(ABA_LONGA_PRAT, C.Z_PRAT):
        f = f - r
    for x in (-T, LX):                                  # espigas das paredes curtas
        for z in ESP_Z:
            f = f - ret(x - FT / 2, z - FW / 2, x + T + FT / 2, z + ABA + FW / 2)
    if lado == 1:
        b = C.FURO_BOTAO
        f = f - ret(b[0], b[2], b[1], b[3])
    y = -T if lado == 0 else LY
    return Chapa('Parede longa 1 (frente)' if lado == 0 else 'Parede longa 2 (trás, com o furo do botão)', f, [],
                 lambda m: m.rotate([90, 0, 0]).translate([0, y + T, 0]))


def parede_curta(lado):
    """Desenhada em (y, z). lado 0 = esquerda (x de -T a 0), 1 = direita."""
    f = ret(0, -T - PE, LY, H)
    for z in ESP_Z:
        f = f + ret(-T - SAI, z, LY + T + SAI, z + ABA)
        for face, s in ((-T, -1), (LY + T, 1)):
            z0, a, z1, b = furo_cunha(z + ABA / 2, face, s)
            f = f - ret(a, z0, b, z1)
    for r in rasgos_abas(ABA_CURTA, -T - FT / 2) + rasgos_abas(ABA_CURTA, C.Z_PRAT):
        f = f - r
    if lado == 0:
        u = C.FURO_USB
        f = f - ret(u[0], u[2], u[1], u[3])
    x = -T if lado == 0 else LX
    return Chapa('Parede curta 1 (esquerda, com o furo do USB)' if lado == 0 else 'Parede curta 2 (direita)', f, [],
                 lambda m: m.rotate([90, 0, 90]).translate([x, 0, 0]))


def rasgos_pes_dobradica():
    out = []
    for a, b in M.PES_DOB_X:
        p, q = C.P_pt(a, M.PES_DOB_Y[0], 0), C.P_pt(b, M.PES_DOB_Y[1], 0)
        out.append((min(p[0], q[0]) - 0.25, min(p[1], q[1]) - 0.25, max(p[0], q[0]) + 0.25, max(p[1], q[1]) + 0.25))
    return out


def base_tampa():
    """O que é igual nas 3 chapas da tampa."""
    f = ret(-ORELHA, -T - SOBRA, LX + ORELHA, LY + T + SOBRA)
    for lado, y in ((0, -T), (1, LY)):
        for x in ESP_TAMPA[lado]:
            f = f - ret(x - FW / 2, y - FT / 2, x + ABA + FW / 2, y + T + FT / 2)
    for r in rasgos_pes_dobradica() + [C.SEM_RASGO]:
        f = f - ret(*r)
    return f


def tampas():
    """As 3 chapas da tampa A, de cima para baixo."""
    out = []
    nomes = ['Tampa 1 (de cima)', 'Tampa 2 (do meio)', 'Tampa 3 (de baixo)']
    for k, (z0, z1, rs, _) in enumerate(C.a_furos_global()):
        f = base_tampa()
        for r in rs:
            f = f - ret(*[float(v) for v in r])
        out.append(Chapa(nomes[k], f, [(x, y, D_FURO) for x, y in PINO_SEM], lambda m, z=z0: m.translate([0, 0, z])))
    return out


def paredes():
    return [parede_longa(0), parede_longa(1), parede_curta(0), parede_curta(1)]


# ======================= peças impressas do encaixe =======================
def cunha():
    """C8: cunha universal, deitada de lado (perfil na mesa)."""
    return Manifold.extrude(CrossSection([[[0, 0], [CU_L, 0], [CU_L, CU_H1], [0, CU_H0]]]), CU_W)


def pino_conico():
    """C9: pino que prende a base do servo, o suporte do ESP32 e o do semáforo no MDF. Passa 2 mm de plástico e entra
    no furo da chapa (4,8 no desenho); a ponta cônica (5,3 a 4,7) trava sozinha."""
    return cil(0, 0, 0, 2.0, 8.0) + cil(0, 0, 1.9, 4.0, 5.3) + Manifold.cylinder(2.9, 5.3 / 2, 4.7 / 2, 48).translate([0, 0, 4.0])


def pino_posto(x, y, z):
    """C9 no lugar: z = face de cima da chapa de MDF (os 2 mm de plástico ficam por cima dela)."""
    return pino_conico().rotate([180, 0, 0]).translate([x, y, z + 4.0])


def cunha_posta(centro, face, eixo_aperta, sinal, eixo_cunha, afunda=0.0):
    """Cunha no lugar: encostada em 'face' no eixo que aperta; comprida no eixo_cunha."""
    m = cunha().translate([-CU_L / 2 + afunda, 0, -CU_W / 2])     # x = comprimento, y = altura, z = largura
    i = {'x': 0, 'y': 1, 'z': 2}
    a, b = i[eixo_aperta], i[eixo_cunha]
    c = 3 - a - b
    perm = 1 if (b, a, c) in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1
    mat = [[0.0] * 4 for _ in range(3)]
    mat[b][0] = 1.0
    mat[a][1] = float(sinal)
    mat[c][2] = float(perm * sinal)                               # mantém a orientação (sem espelhar)
    p = list(centro)
    p[a] = face
    for k in range(3):
        mat[k][3] = float(p[k])
    return m.transform(mat)


def cunhas_paredes():
    out = []
    for x in (-T / 2, LX + T / 2):
        for z in ESP_Z:
            for face, s in ((-T, -1), (LY + T, 1)):
                out.append(cunha_posta((x, 0, z + ABA / 2), face, 'y', s, 'x', AF_MDF))
    return out


def cunhas_tampa():
    topo = H + M.CAMADAS_A * T
    return [cunha_posta((x + ABA / 2, y, 0), topo, 'z', 1, 'y', AF_MDF)
            for lado, y in ((0, -T / 2), (1, LY + T / 2)) for x in ESP_TAMPA[lado]]


def cunhas_dobradica():
    out = []
    for a, b in M.PES_DOB_X:
        x, y, _ = C.P_pt((a + b) / 2, sum(M.PES_DOB_Y) / 2, 0)
        out.append(cunha_posta((x, y, 0), H, 'z', -1, 'x', AF_DOB))
    return out


SEM_F, SEM_P = 0.4, 2.0                       # folga e parede do suporte do semáforo
SEM_ALT = 2.0                                 # a placa do semáforo fica 2 mm acima da tampa


def suporte_semaforo():
    """C10: trilho do semáforo. A placa entra deslizando pelo lado direito e um pino C9 fecha a saída.
    A placa apoia só nas bordas (as soldas ficam no vão do meio)."""
    tz = H + M.CAMADAS_A * T
    x0, y0 = C.POS_SEM
    L, W = M.SEMAFORO[:2]
    f, p = SEM_F, SEM_P
    xa, xb, ya, yb = x0 - f - p, x0 + L + 10.5, y0 - f, y0 + W + f
    m = cubo(xa, ya - p, tz, xb, yb + p, tz + 2) - cubo(x0 + 3, y0 + W / 2 - 4.3, tz - 1, x0 + L - 2, y0 + W / 2 + 4.3, tz + 3)
    for a, b, l0, l1 in ((ya - p, ya, ya - p, ya + f + 1.0), (yb, yb + p, yb - f - 1.0, yb + p)):
        m = m + cubo(xa, a, tz + 1.9, x0 + L, b, tz + 5.3) + cubo(xa, l0, tz + 3.95, x0 + L, l1, tz + 5.3)
    for a, b in ((ya - 0.1, ya + 4.0), (yb - 4.0, yb + 0.1)):            # batente do lado dos pinos (o meio fica aberto)
        m = m + cubo(xa, a, tz + 1.9, xa + p, b, tz + 5.3)
    for x, y in PINO_SEM[:2]:
        m = m + cubo(x - 5.5, y - 5.5, tz, x + 5.5, ya, tz + 2)
    for x, y in PINO_SEM:
        m = m - cil(x, y, tz - 1, tz + 3, D_PLAST)
    return m


def pino_semaforo():
    """C14: pino do fim do trilho do semáforo. O degrau de Ø8 fecha a saída da placa e a aba de Ø13,4 passa 1,5 mm por
    cima da ponta dela, para a ponta não levantar (a placa real é em T e só a cabeça fica presa no trilho)."""
    return cil(0, 0, 0, 2.0, 13.4) + pino_conico().translate([0, 0, 1.85]) + cil(0, 0, 1.9, 3.85, 8.0)


def pino_aba_posto(x, y, z):
    """C14 no lugar: z = face de cima da chapa de MDF (prende o suporte de 2 mm e a aba de Ø13,4 segura a placa em +z)."""
    return pino_semaforo().rotate([180, 0, 0]).translate([x, y, z + 2.0 + 3.85])


def pino_semaforo_posto():
    tz = H + M.CAMADAS_A * T
    x, y = PINO_SEM[2]
    return pino_aba_posto(x, y, tz)


def trava_eixo():
    """C11: U que cai por cima do rebaixo do eixo A7 e não deixa o eixo sair."""
    # a fenda afina de 2,6 (boca) a 1,9 (fundo): entra fácil e morde o rebaixo de 2,0 do eixo
    fenda = Manifold.extrude(CrossSection([[[-1.35, -5.0], [1.35, -5.0], [0.95, 1.6], [-0.95, 1.6]]]), 4).translate([0, 0, -1])
    return cubo(-4, -4.0, 0, 4, 4.5, 1.5) - fenda


def trava_eixo_posta():
    ez = M.A_GZ0 + M.A_EIXO_DZ
    return C.P(trava_eixo().rotate([90, 0, 90]).translate([M.A_GX - 20.1, M.A_EIXO_Y, ez]))


# ======================= saída do laser =======================
def folha(chapas, largura=400.0, esp=5.0):
    """Arruma as chapas em linhas. Devolve (polilinhas, círculos, largura, altura, posições)."""
    x = y = esp
    lin = wmax = 0.0
    pols, circs, pos = [], [], []
    for ch in chapas:
        x0, y0, x1, y1 = ch.forma.bounds()
        w, h = x1 - x0, y1 - y0
        if x + w + esp > largura and x > esp:
            x, y, lin = esp, y + lin + esp, 0.0
        pols += [[(float(px) - x0 + x, float(py) - y0 + y) for px, py in pol] for pol in ch.forma.to_polygons()]
        circs += [(cx - x0 + x, cy - y0 + y, d) for cx, cy, d in ch.furos]
        pos.append((ch.nome, x, y, w, h))
        wmax = max(wmax, x + w + esp)
        x += w + esp
        lin = max(lin, h)
    return pols, circs, wmax, y + lin + esp, pos


def exportar(chapas, caminho, largura=400.0):
    import ezdxf
    pols, circs, W, A, pos = folha(chapas, largura)
    doc = ezdxf.new('R2000')
    doc.units = 4                  # mm
    doc.layers.add('CORTE', color=1)
    msp = doc.modelspace()
    for p in pols:
        msp.add_lwpolyline(p, close=True, dxfattribs={'layer': 'CORTE'})
    for cx, cy, d in circs:
        msp.add_circle((cx, cy), d / 2, dxfattribs={'layer': 'CORTE'})
    doc.saveas(caminho + '.dxf')
    st = 'fill="none" stroke="#ff0000" stroke-width="0.1"'
    els = ['<path d="M' + ' L'.join(f'{x:.3f},{A - y:.3f}' for x, y in p) + f' Z" {st}/>' for p in pols]
    els += [f'<circle cx="{cx:.3f}" cy="{A - cy:.3f}" r="{d / 2:.3f}" {st}/>' for cx, cy, d in circs]
    io.open(caminho + '.svg', 'w', encoding='utf-8').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.1f}mm" height="{A:.1f}mm" viewBox="0 0 {W:.1f} {A:.1f}">' + chr(10)
        + '<!-- MDF 3 mm. Só linhas de corte. -->' + chr(10) + chr(10).join(els) + chr(10) + '</svg>')
    print(f'  {os.path.basename(caminho):28s} {W:.0f} x {A:.0f} mm, {len(chapas)} chapas, {len(pols) + len(circs)} cortes')
    return W, A, pos


def teste_laser():
    """Teste rápido: pedaço de parede com espiga e furo de cunha + pedaço com rasgo e furo de 5 mm."""
    a = ret(0, 0, 30, 15) + ret(8, 14, 22, 15 + T + SAI)
    a = a - ret(*furo_cunha(15, 15 + T, 1))
    b = ret(0, 0, 40, 25) - ret(5 - FW / 2, 10 - FT / 2, 5 + ABA + FW / 2, 10 + T + FT / 2)
    return [Chapa('teste: espiga', a, [], None), Chapa('teste: rasgo', b, [(31, 12, D_FURO)], None)]
