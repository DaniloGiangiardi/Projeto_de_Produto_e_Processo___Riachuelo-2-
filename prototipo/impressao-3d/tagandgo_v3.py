"""Tag&Go protótipo v3 (compacto): power bank no fundo, prateleira de MDF por cima,
mecanismo e ESP32 lado a lado na prateleira. Mesmas duas versões da v2 (A garra com
dentes, B etiqueta de loja + ímãs). O mecanismo é o da v2, girado 90° e levantado
até a prateleira, então as folgas internas dele continuam as mesmas.

Rodar: python tagandgo_v3.py
"""
import base64, json, os
import numpy as np
import trimesh
import tagandgo_v2 as M
from tagandgo_v2 import cubo, cil, cil_x, uniao, MDF, FOLGA

AQUI = os.path.dirname(os.path.abspath(__file__))

# ======================= caixa compacta =======================
LX, LY = 224.0, 86.0                        # interno (30 mm a mais: o plugue USB entra reto no expansor)
QI_E, PB_C, PB_L, PB_A = 1.0, 149.0, 69.0, 15.0
POS_PB = (40.0, 15.0, 40.0 + PB_C + 1, 15.0 + PB_L + 1)   # USB para x=40 (vão do plugue); micro-USB para y=15 (faixa de 14 mm)
Z_PRAT = POS_PB and (QI_E + PB_A + 1.0)     # base da prateleira = 17
ZS = Z_PRAT + MDF                           # topo da prateleira = 20
H = ZS + M.H                                # face de baixo da tampa = 68,5
# módulo da v2 -> caixa: gira -90° em z e sobe até a prateleira
DX, DY = -9.0, 194.0
POS_ESP = (152.0, 12.5, 152.0 + M.EXP[0] + 1, 12.5 + M.EXP[1] + 1)
POS_SEM = (18.0, 60.0)                      # semáforo embaixo da tampa (canto)
QR = (122.0, 54.0, 30.0)                    # QR na tampa (x, y, lado)
FURO_CABO = (6.0, 24.0, 34.0, 58.0)
# Base HyperX ChargePlay: pílula de 215 x 91 com 2 áreas de carga e um ressalto no meio (por onde entra o cabo).
# A caixa fica ATRAVESSADA sobre UMA área de carga, com o receptor Qi no centro do power bank em cima da bobina.
# (Se a caixa ficasse ao comprido, apoiaria no ressalto e o receptor ficaria longe demais da bobina.)
BOBINA = ((POS_PB[0] + POS_PB[2]) / 2, (POS_PB[1] + POS_PB[3]) / 2)
QI_POS = (BOBINA[0] - 37.5, BOBINA[1] - 22.5)          # receptor centrado na bobina
BASE_QI = (BOBINA[0], BOBINA[1] - 47.0)               # centro da base em x; ponta da base em y (bobina a 47 mm da ponta)          # furo na prateleira para o cabo USB subir


def P(m):
    return m.rotate([0, 0, -90]).translate([DX, DY, ZS])


def P_pt(x, y, z):
    return (y + DX, -x + DY, z + ZS)


# ======================= peças =======================
FURO_USB = (43.0, 57.0, 3.5, 13.5)          # parede curta esquerda: acesso ao USB-C do power bank (carregar / ligar o cabo)
FURO_BOTAO = (POS_PB[0] + 12.0, POS_PB[0] + 24.0, 4.5, 12.5)   # parede longa de trás: botão do power bank (medido nas fotos: 13 a 22,3 mm da ponta)


def caixa():
    """As 4 paredes e o fundo, encaixados (as espigas e os rasgos estão em caixa_encaixe.py)."""
    import caixa_encaixe as E
    return uniao([c.solido() for c in E.paredes() + [E.fundo()]])


def furo_servo_B():
    """Na B a torre do servo fica em pé no fundo e passa pela prateleira, junto da parede da frente."""
    bb = P(M.b_base()).bounding_box()
    return (bb[0] - 12, 0.0, bb[3] + 1, bb[4] + 1)


def furo_servo_A():
    """Furo na prateleira embaixo do servo da A: o corpo do servo pode ter até 17 mm abaixo da orelha [medidas.md]."""
    s = M.SERVO
    bx0 = M.SX - s['eixo_ponta']
    a = P_pt(bx0 - 1, M.SY - s['corpo_l'] / 2 - 1, 0)
    b = P_pt(bx0 + s['corpo_c'] + 1, M.SY + s['corpo_l'] / 2 + 1, 0)
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


def prateleira(furo_b=False):
    import caixa_encaixe as E
    return E.prateleira(furo_b).solido()


BATENTES_PB = [(POS_PB[0] - 3.0, 16.5, 'x'), (POS_PB[2] + 0.5, 22.0, 'x'), (POS_PB[2] + 0.5, 70.0, 'x'),
               (125.0, POS_PB[1] - 3.0, 'y'), (165.0, POS_PB[1] - 3.0, 'y')]


BAT_H = Z_PRAT - 0.4                        # vai até quase a prateleira: preso entre o fundo e ela, sem cola


def batente_pb(x, y, eixo):
    """C2: placa em T de 2,5 mm. O pé (6 mm) entra num rasgo do fundo e a prateleira não deixa subir."""
    if eixo == 'x':
        return cubo(x, y, 0, x + 2.5, y + 10, BAT_H) + cubo(x, y + 2, -2.8, x + 2.5, y + 8, 0.1)
    return cubo(x, y, 0, x + 10, y + 2.5, BAT_H) + cubo(x + 2, y, -2.8, x + 8, y + 2.5, 0.1)


def batente_rasgo(x, y, eixo):
    f = 0.15
    return (x - f, y + 2 - f, x + 2.5 + f, y + 8 + f) if eixo == 'x' else (x + 2 - f, y - f, x + 8 + f, y + 2.5 + f)


def batentes_pb():
    return uniao([batente_pb(*b) for b in BATENTES_PB])


def suporte_expansor():
    """C7: moldura presa na prateleira com 3 pinos C14 (aba larga). A placa do expansor apoia na borda (2 mm acima da
    prateleira, livre das soldas), fica presa para os 4 lados pelas paredes e travada para cima pelas abas dos 3 pinos C14. Sem parafuso."""
    x0, y0 = POS_ESP[0] + 0.5, POS_ESP[1] + 0.5
    L, W = M.EXP
    x1, y1 = x0 + L, y0 + W
    f, p = 0.3, 1.2
    anel = cubo(x0 + 1.5, y0 - f - p, ZS, x1 + f + p, y1 + f + p, ZS + 2.0) - cubo(x0 + 4.0, y0 + 3.0, ZS - 1, x1 - 3.0, y1 - 3.0, ZS + 3)
    paredes = cubo(x0 + 1.5, y0 - f - p, ZS + 2.0, x1 + f + p, y1 + f + p, ZS + 4.5) - cubo(x0 - 5, y0 - f, ZS + 1, x1 + f, y1 + f, ZS + 6)
    import caixa_encaixe as E
    for px, py in E.PINO_C7:
        paredes = paredes - cil(px, py, ZS + 2.0, ZS + 6.0, 14.0)         # rebaixo na parede para a aba Ø13,4 do pino C14 passar sobre a placa
    m = anel + paredes
    for px, py in E.PINO_C7:
        m = m + (cubo(px - 5.5, py - 5.5, ZS, px + 5.5, y0 - f, ZS + 2) if py < y0 else cubo(px - 5.5, y1 + f, ZS, px + 5.5, py + 5.5, ZS + 2))
    for ya, yb in ((y0 - 1.5, y0 + 4.5), (y1 - 4.5, y1 + 1.5)):            # 2 cantos: a placa não escorrega para o lado aberto
        m = m + cubo(x0 - 1.5, ya, ZS, x0 + 4.2, yb, ZS + 2) + cubo(x0 - 1.5, ya, ZS + 1.9, x0 - 0.3, yb, ZS + 4.5)
    for px, py in E.PINO_C7:
        m = m - cil(px, py, ZS - 1, ZS + 3, E.D_PLAST)
    return m


SEM_FUROS = [(POS_SEM[0] + 3.5, POS_SEM[1] + 10.5), (POS_SEM[0] + 52.5, POS_SEM[1] + 10.5)]
SEM_RASGO = (POS_SEM[0] - 10, POS_SEM[1] + 4, POS_SEM[0] - 3, POS_SEM[1] + 17)


def janela_leds(z0, z1):
    """Semáforo parafusado em cima da tampa (2 furos M3) + rasgo para os 4 fios descerem."""
    r = SEM_RASGO
    return cubo(r[0], r[1], z0, r[2], r[3], z1)          # o semáforo é colado com cola quente; só o rasgo dos fios


def a_furos_global():
    """Furos de cada chapa já na caixa: lista por chapa de retângulos (x0, y0, x1, y1)."""
    out = []
    for z0, z1, linha in M.a_furos_por_camada():
        rs = []
        for i, (y0, y1) in enumerate(linha):
            w = M.DENTE_C / 2 + 1.5 if i < len(M.DENTES_U) else M.GANCHO_X + 0.6
            xa, ya, _ = P_pt(M.A_GX - w, y0, 0)
            xb, yb, _ = P_pt(M.A_GX + w, y1, 0)
            rs.append((min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)))
        px, py, _ = P_pt(*M.PLUNGER, 0)
        out.append((z0 + ZS, z1 + ZS, rs, (px, py)))
    return out


def a_tampa():
    import caixa_encaixe as E
    return uniao([c.solido() for c in E.tampas()])


def b_tampa():
    import caixa_encaixe as E
    from manifold3d import Manifold
    t = Manifold.extrude(E.base_tampa(), M.CAMADAS_A * MDF).translate([0, 0, H])
    return t - P(M.b_tampa_cortes())


def travas():
    """Peças soltas que prendem tudo: cunhas C8, pinos C9 e C14, trava C11, suporte do semáforo C10 e suporte da chave C13."""
    import caixa_encaixe as E
    tz = H + M.CAMADAS_A * MDF
    d = {f'cunha da parede {i + 1}': c for i, c in enumerate(E.cunhas_paredes())}
    d.update({f'cunha da tampa {i + 1}': c for i, c in enumerate(E.cunhas_tampa())})
    d.update({f'cunha da dobradiça {i + 1}': c for i, c in enumerate(E.cunhas_dobradica())})
    d.update({f'pino da base {i + 1}': E.pino_posto(x, y, ZS) for i, (x, y) in enumerate(E.PINO_A1)})
    d.update({f'pino do ESP32 {i + 1}': E.pino_aba_posto(x, y, ZS) for i, (x, y) in enumerate(E.PINO_C7)})
    d.update({f'pino do semáforo {i + 1}': E.pino_posto(x, y, tz) for i, (x, y) in enumerate(E.PINO_SEM[:2])})
    d['pino do semáforo 3'] = E.pino_semaforo_posto()
    d.update({f'pino da chave {i + 1}': E.pino_posto(x, y, ZS) for i, (x, y) in enumerate(E.PINO_CH)})
    d['suporte do semáforo'] = E.suporte_semaforo()
    d['trava do eixo'] = E.trava_eixo_posta()
    import chave as K
    d['suporte da chave'] = P(K.suporte())
    return d


def comprados():
    pb, e = POS_PB, POS_ESP
    return [
        ('Power bank 149 × 69 × 15', 'comprada', '#1f2937', cubo(pb[0] + .5, pb[1] + .5, QI_E, pb[2] - .5, pb[3] - .5, QI_E + PB_A)),
        ('Receptor Qi', 'comprada', '#475569', cubo(QI_POS[0], QI_POS[1], 0, QI_POS[0] + 75, QI_POS[1] + 45, QI_E)),
        ('Plugue USB (espaço)', 'comprada', '#64748b', cubo(8, 44, 3, 40, 56, 13)),
        ('Expansor + ESP32', 'comprada', '#15803d', cubo(e[0] + .5, e[1] + .5, ZS, e[2] - .5, e[3] - .5, ZS + 11) + cubo(e[0] + 9, e[1] + 12, ZS + 11, e[0] + 61, e[1] + 41, ZS + 17)),
        ('Fios do ESP32 (espaço)', 'comprada', '#86efac', cubo(e[0] + 2, e[1] + 2, ZS + 11, e[0] + 66, e[1] + 10, ZS + 38) + cubo(e[0] + 2, e[3] - 10, ZS + 11, e[0] + 66, e[3] - 2, ZS + 38)),
    ]


def checar():
    erros = []

    def v(a, b):
        return (a ^ b).volume()
    comuns = {'caixa': caixa(), 'prateleira': prateleira()}
    for n, _g, _c, m in comprados():
        comuns[n] = m
    # comprados x estrutura
    nomes = list(comuns)
    for i in range(len(nomes)):
        for j in range(i + 1, len(nomes)):
            if v(comuns[nomes[i]], comuns[nomes[j]]) > 0.05:
                erros.append(f'parado: {nomes[i]} x {nomes[j]}')
    # ---- A
    fa = dict(comuns)
    fa.update({'tampa A': a_tampa(), 'dobradiça': P(M.a_dobradica()), 'base mecanismo': P(M.a_base_mecanismo())})
    servo = P(M.servo_modelo(M.Z_ORELHA - 15.6))
    for n, m in fa.items():
        if n != 'base mecanismo' and v(servo, m) > 0.05:
            erros.append(f'A servo x {n}')
    ks = list(fa)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            if ks[i] in comuns and ks[j] in comuns:
                continue
            if v(fa[ks[i]], fa[ks[j]]) > 0.05:
                erros.append(f'A parado: {ks[i]} x {ks[j]}')
    for ang in range(0, 61, 3):
        g = P(M.a_garra_ang(ang))
        for n in ('tampa A', 'dobradiça', 'base mecanismo', 'caixa'):
            if v(g, fa[n]) > 0.05:
                erros.append(f'A garra {ang}° x {n}')
    for ang in range(int(M.ANG_TRAVA), int(M.ANG_SOLTA) + 1, 5):
        li, br = P(M.a_lingueta(M.ling_off(ang))), P(M.a_braco(ang))
        for n, m in fa.items():
            if n == 'base mecanismo':
                continue
            for pn, p in (('lingueta', li), ('braço', br)):
                if v(p, m) > 0.05:
                    erros.append(f'A servo {ang}°: {pn} x {n}')
    # ---- B
    fb = dict(comuns)
    fb['prateleira'] = prateleira(True)
    fb.update({'tampa B': b_tampa(), 'dobradiça': P(M.a_dobradica()), 'torre do servo': P(M.b_base()), 'berço da etiqueta': P(M.b_berco())})
    ks = list(fb)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            if ks[i] in comuns and ks[j] in comuns:
                continue
            if v(fb[ks[i]], fb[ks[j]]) > 0.05:
                erros.append(f'B parado: {ks[i]} x {ks[j]} = {v(fb[ks[i]], fb[ks[j]]):.1f}')
    for ang in range(0, 61, 3):
        g = P(M.b_garra_ang(ang))
        for n in ('tampa B', 'dobradiça', 'berço da etiqueta', 'caixa'):
            if v(g, fb[n]) > 0.05:
                erros.append(f'B garra {ang}° x {n}')
    for ang in range(0, int(M.ANG_SOLTAR) - 1, -5):
        br, _ = M.b_braco(ang)
        for pn, p in (('braço', P(br)), ('ímãs', P(M.b_imas(ang)))):
            for n, m in fb.items():
                if v(p, m) > 0.05:
                    erros.append(f'B servo {ang}°: {pn} x {n} = {v(p, m):.1f}')
    return erros


def salvar(m, nome):
    k = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts))
    t.merge_vertices()
    t.apply_translation(-t.bounds[0])
    os.makedirs(os.path.join(AQUI, 'stl_v3'), exist_ok=True)
    t.export(os.path.join(AQUI, 'stl_v3', nome + '.stl'))
    assert max(t.extents[:2]) <= 220 and t.extents[2] <= 250, nome
    print(f'  {nome:28s} {t.extents[0]:6.1f} x {t.extents[1]:5.1f} x {t.extents[2]:5.1f} mm  {"ok" if t.is_watertight else "MALHA ABERTA"}')


if __name__ == '__main__':
    print(f'Caixa interna {LX:.0f} x {LY:.0f} x {H:.1f}; externa {LX + 2 * MDF:.0f} x {LY + 2 * MDF:.0f} x {H + MDF:.1f} (+ tampa A {M.CAMADAS_A * MDF:.0f} / B {MDF:.0f})')
    print(f'Prateleira de MDF a {Z_PRAT:.0f}-{ZS:.0f} mm, presa nas 4 paredes; power bank embaixo')
    erros = checar()
    print('Checagem de colisões:', 'nenhuma' if not erros else '')
    for e in erros:
        print('  -', e)
    import shutil
    os.makedirs(os.path.join(AQUI, 'stl_v3'), exist_ok=True)
    # peças do mecanismo: iguais às da v2
    for n in ['A1_base_servo_e_trilho', 'A2a_lingueta_corpo', 'A2b_lingueta_garfo', 'A2c_lingueta_haste', 'A3_braco_biela', 'A3b_pino_braco', 'A4_garra_dentes',
              'A5_dobradica', 'A7_eixo_garra', 'B1_torre_servo', 'B2_braco_imas', 'B3_berco_etiqueta',
              'B4_garra_pino', 'B5_teste_encaixe_etiqueta', 'B6_suporte_chave', 'B7_tampinha_pino', 'C1_calcos_servo']:
        shutil.copy(os.path.join(AQUI, 'stl_v2', n + '.stl'), os.path.join(AQUI, 'stl_v3', n + '.stl'))
    import caixa_encaixe as E
    salvar(uniao([batente_pb(0, 0, 'x').rotate([0, 90, 0]).translate([0, k * 14, 0]) for k in range(5)]), 'C2_batentes_x5')   # deitados
    salvar(suporte_expansor(), 'C7_suporte_expansor')
    salvar(uniao([E.cunha().translate([(k % 5) * 25, (k // 5) * 11, 0]) for k in range(20)]), 'C8_cunhas_x20')       # 16 + 4 de reserva
    salvar(uniao([E.pino_conico().translate([(k % 6) * 13, (k // 6) * 13, 0]) for k in range(11)]), 'C9_pinos_x11')  # 8 + 3 de reserva
    salvar(E.suporte_semaforo(), 'C10_suporte_semaforo')
    salvar(uniao([E.trava_eixo().translate([k * 12, 0, 0]) for k in range(2)]), 'C11_travas_eixo_x2')
    import chave as K
    for zb, nome in zip(K.ALTURAS, ('C13a_suporte_chave_baixo', 'C13b_suporte_chave_medio', 'C13c_suporte_chave_alto')):
        salvar(K.suporte(zb), nome)
    salvar(uniao([E.pino_semaforo().translate([(k % 3) * 17, (k // 3) * 17, 0]) for k in range(6)]), 'C14_pinos_aba_x6')  # 3 ESP32 + 1 semáforo + 2 reserva
    # teste: furo deitado do eixo, eixo curto com a trava, cunha e pino (a cunha e o pino entram nas peças do teste do laser)
    bloco_t = cubo(0, 0, 0, 10, 16, 12) - cil_x(8, 6, -1, 11, 3.6) + cubo(9.9, 0, 0, 24, 16, 2) - cil(17, 8, -1, 3, E.D_PLAST)
    eixo_t = cil_x(0, 0, 0, 16, 3.2) - cubo(12, 1.0, -5, 13.9, 5, 5) - cubo(12, -5, -5, 13.9, -1.0, 5) - cubo(-1, -5, -5, 20, 5, -1.35)
    salvar(uniao([bloco_t, eixo_t.translate([0, 24, 1.35]), E.trava_eixo().translate([30, 25, 0]), E.cunha().translate([0, 36, 0]),
                  E.pino_conico().translate([34, 8, 0])]), 'T1_teste_de_folga')

    def pack(m):
        k = m.to_mesh()
        vv = np.round(np.asarray(k.vert_properties)[:, :3] * 20).astype(np.int16)
        return {'v': base64.b64encode(vv.tobytes()).decode(), 'f': base64.b64encode(np.asarray(k.tri_verts).astype(np.uint32).tobytes()).decode()}

    def loc(m, piv):
        return m.translate([-piv[0], -piv[1], -piv[2]])
    comuns = [('Caixa (MDF)', 'casca', '#c8a77a', caixa(), None), ('Prateleira (MDF)', 'casca', '#b08d5e', prateleira(), None),
              ] + [(n, g, c, m, None) for n, g, c, m in comprados()] + \
             [('Servo SG90', 'comprada', '#1d4ed8', P(M.servo_modelo(M.Z_ORELHA - 15.6)), None)]
    pb = P_pt(M.SX, M.SY, M.Z_BRACO)
    pg = P_pt(M.A_GX, M.A_EIXO_Y, M.A_GZ0 + M.A_EIXO_DZ)
    A = comuns + [('Tampa (3 chapas MDF)', 'casca', '#d9bc8c', a_tampa(), None),
                  ('Garra com dentes', 'impressa', '#db2777', loc(P(M.a_garra()), pg), 'garra'),
                  ('Dobradiça', 'impressa', '#be185d', P(M.a_dobradica()), None),
                  ('Base do servo e trilho', 'impressa', '#ea580c', P(M.a_base_mecanismo()), None),
                  ('Lingueta', 'impressa', '#f59e0b', P(M.a_lingueta()), 'lingueta'),
                  ('Braço do servo (biela)', 'impressa', '#2563eb', loc(P(M.a_braco(0)), pb), 'braco'),]
    B = comuns + [('Tampa (3 chapas MDF)', 'casca', '#d9bc8c', b_tampa(), None)]
    furos0 = a_furos_global()[0][2][:4]
    gy = P_pt(M.A_GX, 0, 0)[1]
    dados = {'centro': [LX / 2, LY / 2, H / 2],
             'A': {'pivo_braco': list(pb), 'pivo_garra': list(pg), 'biela': [M.SX, M.R_BIELA, M.PINO_X_TRAVA],
                   'tz': H + M.CAMADAS_A * MDF, 'gy': gy, 'furos': [[x0, x1] for x0, y0, x1, y1 in furos0], 'fundo_furo': H - 1.5,
                   'partes': [dict(nome=n, grupo=g, cor=c, mov=mv, **pack(m)) for n, g, c, m, mv in A]},
             'B': {'pivo_braco': list(pb), 'partes': [dict(nome=n, grupo=g, cor=c, mov=mv, **pack(m)) for n, g, c, m, mv in B]}}
    open(os.path.join(AQUI, 'maquete_v3.js'), 'w', encoding='utf-8').write('window.MAQ=' + json.dumps(dados) + ';')
    print('maquete_v3.js ok')
