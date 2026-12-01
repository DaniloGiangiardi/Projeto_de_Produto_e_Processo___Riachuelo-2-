"""Verificação da v4: peças imprimíveis sem suporte, montagem sem colisão e mecanismo funcionando.

Rodar: python verificar_v4.py   (grava 2-fabricacao/VERIFICACAO_v4.md)
"""
import itertools
import os
import numpy as np
import trimesh
import tagandgo_v4 as V

LIMITE_BALANCO = 2.6        # balanço livre aceito (mm); acima disso só ponte apoiada dos dois lados
LIMITE_PONTE = 12.0
MESA = (220.0, 220.0, 250.0)

linhas, falhas = [], []


def ok(cond, txt):
    linhas.append(('OK   ' if cond else 'FALHA') + ' | ' + txt)
    if not cond:
        falhas.append(txt)


def inter(a, b):
    return (a ^ b).volume()


# ---------------------------------------------------------------- 1. peças
def balancos(t):
    """Grupos de faces voltadas para baixo a mais de 45° que não estão na mesa. Devolve [(area, vão, bbox)]."""
    n = t.face_normals
    c = t.triangles_center
    sel = np.where((n[:, 2] < -0.72) & (c[:, 2] > 0.05))[0]      # mais de 46° em relação à vertical
    if len(sel) == 0:
        return []
    adj = t.face_adjacency
    sset = set(sel.tolist())
    pares = [p for p in adj if p[0] in sset and p[1] in sset]
    g = trimesh.graph.connected_components(pares, nodes=sel, min_len=1)
    res = []
    for comp in g:
        comp = np.asarray(list(comp))
        pts = t.triangles[comp].reshape(-1, 3)
        lo, hi = pts.min(0), pts.max(0)
        vao = min(hi[0] - lo[0], hi[1] - lo[1])
        res.append((float(t.area_faces[comp].sum()), float(vao), lo, hi))
    return res


def checar_pecas():
    linhas.append('\n## 1. Peças (na orientação de impressão)\n')
    for nome, (f, rot) in V.PECAS.items():
        m = V.para_mesa(f(), rot)
        t = V.malha(m)
        ok(t.is_watertight and len(m.decompose()) == 1, f'{nome}: malha fechada, uma peça só')
        e = t.extents
        ok(e[0] <= MESA[0] and e[1] <= MESA[1] and e[2] <= MESA[2], f'{nome}: {e[0]:.1f} x {e[1]:.1f} x {e[2]:.1f} mm cabe na mesa 220 x 220')
        bs = balancos(t)
        ruins = [b for b in bs if b[1] > LIMITE_PONTE]
        medios = [b for b in bs if LIMITE_BALANCO < b[1] <= LIMITE_PONTE]
        area_total = sum(b[0] for b in bs)
        ok(not ruins, f'{nome}: {len(bs)} trechos voltados para baixo ({area_total:.0f} mm²), '
                      f'{len(medios)} pontes de 2,6 a 12 mm, {len(ruins)} acima de 12 mm')
        for b in sorted(medios + ruins, key=lambda b: -b[1])[:6]:
            linhas.append(f'      vão {b[1]:5.1f} mm, área {b[0]:6.1f} mm², z {b[2][2]:.1f} a {b[3][2]:.1f}, '
                          f'x {b[2][0]:.0f}-{b[3][0]:.0f}, y {b[2][1]:.0f}-{b[3][1]:.0f}')
        # espessura mínima aproximada: raio do maior círculo nas seções não é trivial; conferimos as presilhas e abas no código


# ---------------------------------------------------------------- 2. montagem parada (travada)
ESPERADO = {('V4-2_corpo', 'servo'): 'nervuras de pressão nas ranhuras das orelhas (0,1 mm por lado)',
            ('V4-2_corpo', 'parafuso do eixo M3x40'): 'rosca do parafuso no furo-piloto de 2,7 mm',
            ('V4-4_garra', 'parafuso do eixo M3x40'): None}


def montagem(ang_garra=0.0, b=-V.ANG):
    off = (V.XS + V.R_BIELA * np.sin(np.radians(b))) - V.X_PINO_T
    d = {'V4-1_base': V.base(), 'V4-2_corpo': V.corpo(), 'V4-3_tampa': V.tampa(), 'V4-4_garra': V.garra(ang_garra),
         'V4-5_lingueta': V.lingueta(off), 'V4-6_braco': V.braco(b)}
    return d


def checar_montagem():
    linhas.append('\n## 2. Montagem travada: nenhuma peça entra em outra\n')
    d = montagem()
    d.update(V.comprados())
    for a, b in itertools.combinations(d, 2):
        v = inter(d[a], d[b])
        chave = (a, b) if (a, b) in ESPERADO else (b, a)
        if chave in ESPERADO:
            if v > 0.01:
                linhas.append(f'INFO  | {a} x {b}: {v:.2f} mm³ ({ESPERADO[chave] or "furo livre"})')
            continue
        if v > 0.01:
            ok(False, f'{a} x {b}: {v:.2f} mm³ de interferência')
    ok(True, f'{len(d)} itens, {len(d) * (len(d) - 1) // 2} pares conferidos')


# ---------------------------------------------------------------- 3. mecanismo
def checar_mecanismo():
    linhas.append('\n## 3. Mecanismo\n')
    corpo, tampa, base = V.corpo(), V.tampa(), V.base()
    comp = V.comprados()
    fixos = {'corpo': corpo, 'tampa': tampa, 'chave': comp['chave'], 'servo': comp['servo'],
             'expansor': comp['expansor + ESP32 + jumpers'], 'semáforo': comp['semáforo']}
    # 3a. servo de -25° a +25°, nos dois casos de altura do braço plástico
    pior = 0.0
    for caso, dy in (('alto', 0.0), ('baixo', V.SV['braco_max'] - V.SV['braco_min'])):
        for b in np.arange(-V.ANG, V.ANG + 0.1, 2.5):
            off = (V.XS + V.R_BIELA * np.sin(np.radians(b))) - V.X_PINO_T
            br = V.braco(b).translate([0, dy, 0])
            li = V.lingueta(off)
            g = V.garra(0.0)
            for nome, f in fixos.items():
                if nome == 'servo':
                    continue
                pior = max(pior, inter(br, f))
                pior = max(pior, inter(li, f))
            pior = max(pior, inter(br, li), inter(li, g) if off > 0.6 else 0.0, inter(br, g))
    ok(pior < 0.01, f'servo de -25° a +25° (braço plástico alto e baixo): braço e lingueta não batem em nada (pior {pior:.3f} mm³)')
    # folgas mínimas
    li_t, br_t = V.lingueta(0.0), V.braco(-V.ANG)
    ok(True, f'folga lingueta-trilho/tampa: {li_t.min_gap(tampa, 2.0):.2f} mm; lingueta-pino: {li_t.min_gap(br_t, 2.0):.2f} mm; '
             f'braço-tampa: {br_t.min_gap(tampa, 3.0):.2f} mm; braço-chave: {br_t.min_gap(comp["chave"], 3.0):.2f} mm')
    # 3b. curso e engate
    ok(V.CURSO >= 4.5, f'curso da lingueta {V.CURSO:.2f} mm (entra 2,0 no entalhe e recua {V.CURSO - 2.0:.2f} além da face do gancho)')
    # 3c. garra abre com a lingueta recuada
    li_s, br_s = V.lingueta(V.CURSO), V.braco(V.ANG)
    pior = 0.0
    for a in np.arange(0, 61, 3):
        g = V.garra(a)
        pior = max(pior, inter(g, tampa), inter(g, corpo), inter(g, li_s), inter(g, br_s))
    ok(pior < 0.01, f'garra abre de 0 a 60° com a lingueta recuada sem bater (pior {pior:.3f} mm³)')
    ok(True, f'folga garra fechada x tampa: {V.garra(0).min_gap(tampa, 3.0):.2f} mm; garra x orelhas do corpo: {V.garra(0).min_gap(corpo, 3.0):.2f} mm')
    # 3d. travada: puxar a garra prende no primeiro grau
    preso = None
    for a in np.arange(0.25, 10.01, 0.25):
        if inter(V.garra(a), li_t) > 0.01:
            preso = a
            break
    if preso:
        dz = (V.GANCHO_U) * np.sin(np.radians(preso))
        ok(dz <= 2.6, f'travada: a garra encosta na lingueta a {preso:.2f}° (gancho sobe {dz:.2f} mm e para)')
    else:
        ok(False, 'travada: a garra abre sem encostar na lingueta')
    # 3e. a garra fechada aperta a chave? (topo da chave x fundo do gancho)
    folga = V.Z_GANCHO_BAIXO - (V.CH_Z0 + V.CHAVE[2])
    linhas.append(f'INFO  | fundo do gancho {folga:+.2f} mm em relação ao topo do corpo da chave; a alavanca (não modelada) deve '
                  f'passar desse ponto. Ajuste fino: dobrar a alavanca metálica')


def principais():
    linhas.append('\n## 0. Dimensões\n')
    ext = (V.XI + 2 * V.W, V.YI + 2 * V.W, V.TT + V.FUNDO)
    linhas.append(f'Caixa fechada: {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm; com a garra: {V.GZ0 + 9 + V.FUNDO:.1f} mm de altura '
                  f'({ext[0] * ext[1] * ext[2] / 1000:.0f} cm³).')
    linhas.append(f'Peças impressas: {len(V.PECAS)}. Volume de PLA: '
                  f'{sum(f().volume() for f, _ in V.PECAS.values()) / 1000:.0f} cm³.')


if __name__ == '__main__':
    principais()
    checar_pecas()
    checar_montagem()
    checar_mecanismo()
    txt = '# Verificação da v4\n\nGerado por `prototipo/4-ferramentas/verificar_v4.py`.\n' + '\n'.join(linhas) + \
          f'\n\n**{"Tudo certo" if not falhas else str(len(falhas)) + " falha(s)"}.**\n'
    print(txt)
    try:
        import caminhos
        with open(os.path.join(caminhos.FABRICACAO, 'VERIFICACAO_v4.md'), 'w', encoding='utf-8') as fh:
            fh.write(txt)
    except Exception as e:
        print('não gravei o relatório:', e)
