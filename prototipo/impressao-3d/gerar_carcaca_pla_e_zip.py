"""Gera a carcaça 100% em PLA dividida em 2 metades encaixáveis (corte em x=148 mm com encaixe vertical
100% SEM OVERHANG e fundo 100% plano na mesa da Ender-3 Pro — ZERO suporte!), renderiza o print 3D limpo
e atualiza o ZIP FINAL COMPLETO.

Rodar: python gerar_carcaca_pla_e_zip.py
"""
import os, sys, zipfile
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import tagandgo_v2 as M, tagandgo_v3 as C, caixa_encaixe as E, carcacas_lisas as CL
from tagandgo_v2 import MDF as T, cubo, cil, uniao

OUT = os.path.join(AQUI, '..', 'IMPRIMIR', 'A_parafuso_M3')
PLA_CARC = os.path.join(OUT, 'PLA_CARCACA_ENCAIXAVEL')
RENDERS = os.path.join(OUT, 'renders_3d')
os.makedirs(PLA_CARC, exist_ok=True)
os.makedirs(RENDERS, exist_ok=True)

X_CORTE = 148.0   # entre mecanismo/chave e ESP32: metade esq = 151 mm, metade dir = 79 mm
FOLGA = 0.25      # folga do encaixe entre as 2 metades


def to_tm(m):
    k = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts))
    t.merge_vertices()
    return t


def split_xy_vertical(solido, x_corte=X_CORTE):
    """Divide o sólido em X com encaixe de degrau VERTICAL (no plano XY, 0% de overhang -> imprime 100% sem suporte!).
    No fundo/tampa/prateleira cria 2 linguetas planas (y=18..34 e y=52..68) e nas paredes encaixa em degrau na espessura."""
    # Máscara 2D extrudada em toda a altura Z (-20..120): ZERO overhang em Z!
    # Esquerda: x <= x_corte + 2 dentes em y=[18,34] e y=[52,68] indo até x_corte+7
    # + nas paredes (y<0 e y>LY), metade interna (1.5mm) vai até x_corte+6
    dentes_esq = (cubo(-50, -20, -20, x_corte, 120, 120)
                  + cubo(x_corte - 0.1, 18.0, -20, x_corte + 7.0, 34.0, 120)
                  + cubo(x_corte - 0.1, 52.0, -20, x_corte + 7.0, 68.0, 120)
                  + cubo(x_corte - 0.1, -T / 2, -20, x_corte + 6.0, 1.0, 120)
                  + cubo(x_corte - 0.1, C.LY - 1.0, -20, x_corte + 6.0, C.LY + T / 2, 120))
    # Direita: complemento com folga de 0,25 mm em XY
    f = FOLGA
    recorte_dir = (cubo(-50, -20, -20, x_corte + f, 120, 120)
                   + cubo(x_corte - 1, 18.0 - f, -20, x_corte + 7.0 + f, 34.0 + f, 120)
                   + cubo(x_corte - 1, 52.0 - f, -20, x_corte + 7.0 + f, 68.0 + f, 120)
                   + cubo(x_corte - 1, -T / 2 - f, -20, x_corte + 6.0 + f, 1.0 + f, 120)
                   + cubo(x_corte - 1, C.LY - 1.0 - f, -20, x_corte + 6.0 + f, C.LY + T / 2 + f, 120))
    mask_dir = cubo(-50, -20, -20, 300, 120, 120) - recorte_dir
    return solido ^ dentes_esq, solido ^ mask_dir


def pack_bed(named_meshes, caminho):
    parts = []
    for nome, m in named_meshes:
        t = to_tm(m)
        t.apply_translation(-t.bounds[0])
        assert t.is_watertight, f'Malha aberta em {nome}'
        parts.append((nome, t))
    parts.sort(key=lambda it: (it[1].extents[0], -it[1].extents[1]))
    x = y = rh = 0.0
    placed = []
    for nome, t in parts:
        w, h = float(t.extents[0]), float(t.extents[1])
        if x + w > 206.0 and x > 0:
            x, y, rh = 0.0, y + rh + 6.0, 0.0
        t.apply_translation([x, y, 0.0])
        placed.append(t)
        x += w + 6.0
        rh = max(rh, h)
    tot = trimesh.util.concatenate(placed)
    tot.apply_translation([110.0 - (tot.bounds[0][0] + tot.bounds[1][0]) / 2.0,
                           110.0 - (tot.bounds[0][1] + tot.bounds[1][1]) / 2.0, 0.0])
    assert tot.bounds[0][0] >= 4 and tot.bounds[1][0] <= 216, f'X fora da mesa em {caminho}: {tot.bounds[:,0]}'
    assert tot.bounds[0][1] >= 4 and tot.bounds[1][1] <= 216, f'Y fora da mesa em {caminho}: {tot.bounds[:,1]}'
    assert abs(tot.bounds[0][2]) < 0.05 and tot.is_watertight
    tot.export(caminho)
    print(f'  STL {os.path.basename(caminho):42s} {tot.extents[0]:5.1f} x {tot.extents[1]:5.1f} x {tot.extents[2]:4.1f} mm  {tot.volume/1000:5.1f} cm3  ok')
    return tot


# 1) Caixa 100% PLA com FUNDO PLANO em z = -3..0 (sem pés pendurados -> 100% apoiada na mesa!)
#    + trilho interno de apoio da prateleira em z = 14..17 mm + furo USB + furo botão + furos M3
caixa_ext = cubo(-T, -T, -T, C.LX + T, C.LY + T, C.H)
caixa_int = cubo(0, 0, 0, C.LX, C.LY, C.H + 5)
caixa_pla = caixa_ext - caixa_int
# Furo USB (parede curta esquerda) e Furo Botão (parede longa trás)
u = C.FURO_USB
caixa_pla = caixa_pla - cubo(-T - 2, u[0], u[2], 2, u[1], u[3])
b = C.FURO_BOTAO
caixa_pla = caixa_pla - cubo(b[0], C.LY - 2, b[2], b[1], C.LY + T + 2, b[3])
# Rasgos dos 5 batentes no fundo
for bx, by, be in C.BATENTES_PB:
    r = C.batente_rasgo(bx, by, be)
    caixa_pla = caixa_pla - cubo(r[0], r[1], -T - 1, r[2], r[3], 1)
# Degraus internos de apoio para a prateleira (z = 14..17 mm) livres do power bank (x=40..190, y=15..85)!
caixa_pla = (caixa_pla
             + cubo(0, 0, C.Z_PRAT - 3.0, C.LX, 2.5, C.Z_PRAT)                           # parede frente (13 mm livre do PB)
             + cubo(0, C.LY - 2.5, C.Z_PRAT - 3.0, 38.0, C.LY, C.Z_PRAT)                 # parede trás (esq do PB)
             + cubo(192.0, C.LY - 2.5, C.Z_PRAT - 3.0, C.LX, C.LY, C.Z_PRAT)             # parede trás (dir do PB)
             + cubo(0, 0, C.Z_PRAT - 3.0, 2.5, C.LY, C.Z_PRAT)                           # parede esquerda
             + cubo(C.LX - 2.5, 0, C.Z_PRAT - 3.0, C.LX, C.LY, C.Z_PRAT))                # parede direita
# 4 colunas internas M3 JÁ FUNDIDAS diretamente nas paredes e no chão (z=0..H -> ZERO overhang, 0 colisão com PB/Qi/Cabo!)
for _, x0, y0, x1, y1, px, py in CL.PONTOS_TAMPA:
    xa = 0.0 if x0 < 1.0 else x0
    xb = C.LX if x1 > C.LX - 1.0 else x1
    ya = 0.0 if y0 < 1.0 else y0
    yb = C.LY if y1 > C.LY - 1.0 else y1
    caixa_pla = caixa_pla + (cubo(xa - 0.5, ya - 0.5, 0.0, xb + 0.5, yb + 0.5, C.H)
                             - cil(px, py, C.H - 9.0, C.H + 1.0, CL.D_M3_PILOTO))
    caixa_pla = caixa_pla ^ cubo(-T, -T, -T, C.LX + T, C.LY + T, C.H)

# Tampa 9 mm (mesma geometria exata da A_parafuso_M3)
tampas_m3 = CL.tampas_lisas(CL.D_M3_MDF)
for ch in tampas_m3:
    ch.furos = [(x, y, CL.D_FURO_MDF) for x, y in E.PINO_SEM] + [(px, py, CL.D_M3_MDF) for _, _, _, _, _, px, py in CL.PONTOS_TAMPA]
tampa_pla = uniao([c.solido() for c in tampas_m3])

# Prateleira 3 mm (sem abas laterais, apoia no degrau interno da caixa PLA e tem entalhes de folga 0,4 mm nas 4 colunas M3!)
rs = [C.FURO_CABO, C.furo_servo_A()]
prat_f = E.ret(0.3, 0.3, C.LX - 0.3, C.LY - 0.3)
for r in rs:
    prat_f = prat_f - E.ret(*r)
for _, x0, y0, x1, y1, _, _ in CL.PONTOS_TAMPA:
    xa = 0.0 if x0 < 1.0 else x0
    xb = C.LX if x1 > C.LX - 1.0 else x1
    ya = 0.0 if y0 < 1.0 else y0
    yb = C.LY if y1 > C.LY - 1.0 else y1
    prat_f = prat_f - E.ret(xa - 0.9, ya - 0.9, xb + 0.9, yb + 0.9)
prat_pla = E.Chapa('Prateleira PLA', prat_f, [(x, y, CL.D_FURO_MDF) for x, y in E.PINO_A1 + E.PINO_C7 + E.PINO_CH],
                   lambda m: m.translate([0, 0, C.Z_PRAT])).solido()

caixa_esq, caixa_dir = split_xy_vertical(caixa_pla)
tampa_esq, tampa_dir = split_xy_vertical(tampa_pla)
prat_esq, prat_dir = split_xy_vertical(prat_pla)

print('=== GERANDO CARCACA 100% PLA EM 2 METADES ENCAIXAVEIS (FUNDO PLANO, 0% OVERHANG) ===')
t_m3 = pack_bed([('caixa_esq', caixa_esq)], os.path.join(PLA_CARC, 'MESA_3_CARCACA_PLA_ESQ.stl'))
t_m4 = pack_bed([('caixa_dir', caixa_dir), ('prat_dir', prat_dir), ('prat_esq', prat_esq)],
                os.path.join(PLA_CARC, 'MESA_4_CARCACA_PLA_DIR_E_PRATELEIRA.stl'))
t_m5 = pack_bed([('tampa_esq', tampa_esq), ('tampa_dir', tampa_dir)],
                os.path.join(PLA_CARC, 'MESA_5_TAMPA_PLA_2_METADES.stl'))

open(os.path.join(PLA_CARC, 'CONFIG_CURA.txt'), 'w', encoding='utf-8').write(
    '=== CARCACA 100% PLA ENCAIXAVEL (SEM USAR MDF/LASER) ===\n'
    'Fundo 100% plano na mesa (z=0), corte em x=148 mm com encaixe vertical tipo quebra-cabeca (folga 0,25 mm).\n'
    'As 4 colunas com furo piloto M3 (2,7 mm) JA VEM INTEGRADAS por dentro da carcaca PLA!\n\n'
    '1) MESA_3_CARCACA_PLA_ESQ.stl             -> 3 paredes, 20% giroide, SEM suporte\n'
    '2) MESA_4_CARCACA_PLA_DIR_E_PRATELEIRA.stl -> 3 paredes, 20% giroide, SEM suporte\n'
    '3) MESA_5_TAMPA_PLA_2_METADES.stl         -> 4 paredes, 25% giroide, SEM suporte\n\n'
    'Montagem: encaixe as 2 metades (pode dar gotinha de super bonder na junta) e feche a tampa com 4x M3 x 16 mm!\n'
)

# 2) Render 3D limpo (vista de cima + isométrica limpa)
LIGHT = np.array([0.45, -0.55, 0.70]); LIGHT /= np.linalg.norm(LIGHT)

def hex_to_rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)])

def add_tm(ax, t, col):
    norms = t.face_normals
    shade = 0.45 + 0.55 * np.clip(norms @ LIGHT, 0.0, 1.0)
    rgb = hex_to_rgb(col)
    fc = np.ones((len(t.faces), 4))
    fc[:, :3] = np.clip(rgb[None, :] * shade[:, None], 0, 1)
    ax.add_collection3d(Poly3DCollection(t.vertices[t.faces], facecolors=fc, edgecolors='none'))

fig = plt.figure(figsize=(16, 6.2), dpi=140, facecolor='#0d1218')
fig.suptitle('Carcaça 100% PLA Encaixável (Fundo Plano + Encaixe Vertical Sem Suporte) — 3 Mesas Ender-3 Pro',
             color='#f59e0b', fontsize=13.5, fontweight='bold', y=0.97)
beds = [
    (t_m3, 'MESA 3 · Caixa PLA Esq (158×92×71,5 mm)', ['#f59e0b']),
    (t_m4, 'MESA 4 · Caixa Dir + Prateleira 2p', ['#0284c7', '#16a34a', '#a855f7']),
    (t_m5, 'MESA 5 · Tampa PLA 9mm (2 metades)', ['#ec4899', '#38bdf8']),
]
for idx, (tm, tit, cols) in enumerate(beds, 1):
    ax = fig.add_subplot(1, 3, idx, projection='3d')
    for g in range(0, 221, 20):
        ax.plot([g, g], [0, 220], [0, 0], color='#334155', lw=0.4)
        ax.plot([0, 220], [g, g], [0, 0], color='#334155', lw=0.4)
    for k, c in enumerate(tm.split(only_watertight=False)):
        add_tm(ax, c, cols[k % len(cols)])
    ax.set_xlim(0, 220); ax.set_ylim(0, 220); ax.set_zlim(0, 80)
    ax.set_box_aspect([220, 220, 80])
    ax.view_init(elev=35, azim=-50)
    ax.set_facecolor('#111821')
    ax.xaxis.pane.set_facecolor('#161e27'); ax.yaxis.pane.set_facecolor('#161e27'); ax.zaxis.pane.set_facecolor('#1f2937')
    ax.xaxis.pane.set_edgecolor('#28323e'); ax.yaxis.pane.set_edgecolor('#28323e'); ax.zaxis.pane.set_edgecolor('#28323e')
    ax.tick_params(colors='#93a1b1', labelsize=7)
    ax.set_title(tit, color='#f8fafc', fontsize=10.5, fontweight='bold', pad=8)

plt.tight_layout(rect=[0, 0, 1, 0.92])
r5 = os.path.join(RENDERS, '05_carcaca_PLA_2_metades_3d.png')
fig.savefig(r5, dpi=140, facecolor='#0d1218')
plt.close(fig)
print('Render salvo:', r5)

# 3) Atualiza ZIP FINAL COMPLETO
zip_final = os.path.join(OUT, 'TagAndGo_M3_PRONTO_PARA_FABRICAR.zip')
items = [
    (os.path.join(OUT, 'PLA_2_MESAS', 'MESA_1_COM_SUPORTE.stl'), '1_PLA_MECANISMO/MESA_1_COM_SUPORTE.stl'),
    (os.path.join(OUT, 'PLA_2_MESAS', 'MESA_2_SEM_SUPORTE_TUDO.stl'), '1_PLA_MECANISMO/MESA_2_SEM_SUPORTE_TUDO.stl'),
    (os.path.join(OUT, 'PLA_2_MESAS', 'CONFIG_CURA.txt'), '1_PLA_MECANISMO/CONFIG_CURA.txt'),
    (os.path.join(PLA_CARC, 'MESA_3_CARCACA_PLA_ESQ.stl'), '2_PLA_CARCACA_ENCAIXAVEL/MESA_3_CARCACA_PLA_ESQ.stl'),
    (os.path.join(PLA_CARC, 'MESA_4_CARCACA_PLA_DIR_E_PRATELEIRA.stl'), '2_PLA_CARCACA_ENCAIXAVEL/MESA_4_CARCACA_PLA_DIR_E_PRATELEIRA.stl'),
    (os.path.join(PLA_CARC, 'MESA_5_TAMPA_PLA_2_METADES.stl'), '2_PLA_CARCACA_ENCAIXAVEL/MESA_5_TAMPA_PLA_2_METADES.stl'),
    (os.path.join(PLA_CARC, 'CONFIG_CURA.txt'), '2_PLA_CARCACA_ENCAIXAVEL/CONFIG_CURA.txt'),
    (os.path.join(OUT, 'MDF_laser', 'TUDO_JUNTO_M3_3mm.dxf'), '3_MDF_LASER_3mm/TUDO_JUNTO_M3_3mm.dxf'),
    (os.path.join(OUT, 'MDF_laser', '1_tampas_3_chapas.dxf'), '3_MDF_LASER_3mm/1_tampas_3_chapas.dxf'),
    (os.path.join(OUT, 'MDF_laser', '2_prateleira_e_fundo.dxf'), '3_MDF_LASER_3mm/2_prateleira_e_fundo.dxf'),
    (os.path.join(OUT, 'MDF_laser', '3_paredes.dxf'), '3_MDF_LASER_3mm/3_paredes.dxf'),
    (os.path.join(RENDERS, '01_mesa1_PLA_3d.png'), '4_PRINTS_3D/01_mesa1_PLA_3d.png'),
    (os.path.join(RENDERS, '02_mesa2_PLA_3d.png'), '4_PRINTS_3D/02_mesa2_PLA_3d.png'),
    (os.path.join(RENDERS, '03_carcaca_M3_montada_3d.png'), '4_PRINTS_3D/03_carcaca_M3_montada_3d.png'),
    (os.path.join(RENDERS, '04_carcaca_M3_transparente_3d.png'), '4_PRINTS_3D/04_carcaca_M3_transparente_3d.png'),
    (r5, '4_PRINTS_3D/05_carcaca_PLA_2_metades_3d.png'),
    (os.path.join(OUT, 'todas_as_pecas_molde.png'), '4_PRINTS_3D/00_todas_as_pecas_molde.png'),
    (os.path.join(OUT, 'LEIA-ME.md'), 'LEIA-ME.md'),
]
with zipfile.ZipFile(zip_final, 'w', zipfile.ZIP_DEFLATED) as zf:
    for src, arc in items:
        zf.write(src, arc)
print(f'ZIP FINAL ATUALIZADO: {zip_final} ({os.path.getsize(zip_final)//1024} KB, {len(items)} arquivos)')
