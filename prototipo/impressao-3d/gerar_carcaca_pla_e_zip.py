"""Gera a carcaça 100% em PLA dividida em 2 metades encaixáveis (corte em x=148 mm com degrau/lap-joint)
para caber na mesa da Ender-3 Pro (220 x 220 mm) SEM suporte, renderiza o print 3D em PNG
e monta o ZIP FINAL COMPLETO com STLs (mecanismo + carcaça PLA), DXFs (MDF 3 mm) e todos os prints 3D.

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

X_CORTE = 148.0   # entre mecanismo/chave e ESP32: metade esq = 151 mm, metade dir = 79 mm (cabem folgado na Ender 220x220!)
FOLGA = 0.30      # folga do encaixe em degrau (lap-joint)
LAP = 6.0         # sobreposição do encaixe em degrau


def to_tm(m):
    k = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts))
    t.merge_vertices()
    return t


def split_lap_x(solido, x_corte=X_CORTE, z_mid=None, y_range=(-20, 120), z_range=(-20, 120)):
    """Divide um sólido em X com encaixe em degrau (stepped lap-joint) para alinhar e travar as 2 metades."""
    bb = solido.bounding_box()
    zm = (bb[2] + bb[5]) / 2.0 if z_mid is None else z_mid
    # Metade esquerda: tudo até x_corte, mais aba inferior de x_corte até x_corte+LAP (z < zm)
    mask_esq = (cubo(-50, y_range[0], z_range[0], x_corte, y_range[1], z_range[1])
                + cubo(x_corte - 0.1, y_range[0], z_range[0], x_corte + LAP, y_range[1], zm - FOLGA / 2))
    # Metade direita: tudo de x_corte em diante, menos a aba inferior (com folga)
    mask_dir = (cubo(x_corte + FOLGA, y_range[0], z_range[0], 300, y_range[1], z_range[1])
                - cubo(x_corte - 1, y_range[0], z_range[0], x_corte + LAP + FOLGA, y_range[1], zm + FOLGA / 2))
    return solido ^ mask_esq, solido ^ mask_dir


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
    assert tot.is_watertight
    tot.export(caminho)
    print(f'  STL {os.path.basename(caminho):42s} {tot.extents[0]:5.1f} x {tot.extents[1]:5.1f} x {tot.extents[2]:4.1f} mm  {tot.volume/1000:5.1f} cm3  ok')
    return tot


# 1) Constrói a caixa M3 completa (paredes + fundo), a tampa M3 (9 mm) e a prateleira (3 mm)
f_frente = [(4.7, z) for z in CL.Z_PINOS_LAT] + [(219.3, z) for z in CL.Z_PINOS_LAT] + [(139.5, C.H - 6.0)]
f_tras = [(4.7, z) for z in CL.Z_PINOS_LAT] + [(219.5, z) for z in CL.Z_PINOS_LAT]
f_esq = [(4.7, z) for z in CL.Z_PINOS_LAT] + [(81.3, z) for z in CL.Z_PINOS_LAT]
f_dir = [(4.7, z) for z in CL.Z_PINOS_LAT] + [(81.3, z) for z in CL.Z_PINOS_LAT]

caixa_inteira = uniao([c.solido() for c in [
    CL.parede_longa_lisa(0, f_frente, CL.D_M3_MDF), CL.parede_longa_lisa(1, f_tras, CL.D_M3_MDF),
    CL.parede_curta_lisa(0, f_esq, CL.D_M3_MDF), CL.parede_curta_lisa(1, f_dir, CL.D_M3_MDF), CL.fundo_liso()]])

tampas_m3 = CL.tampas_lisas(CL.D_M3_MDF)
for ch in tampas_m3:
    ch.furos = [(x, y, CL.D_FURO_MDF) for x, y in E.PINO_SEM] + [(px, py, CL.D_M3_MDF) for _, _, _, _, _, px, py in CL.PONTOS_TAMPA]
tampa_inteira = uniao([c.solido() for c in tampas_m3])
prat_inteira = CL.prateleira_lisa(CL.D_FURO_MDF).solido()

# Divide cada peça em 2 metades encaixáveis (degrau de 6 mm, folga 0,3 mm)
# Caixa: corte vertical com degrau na metade da altura (z=34 mm)
caixa_esq, caixa_dir = split_lap_x(caixa_inteira, X_CORTE, z_mid=34.0)
# Tampa (z=68.5..77.5): degrau no meio (z=73.0)
tampa_esq, tampa_dir = split_lap_x(tampa_inteira, X_CORTE, z_mid=C.H + 4.5)
# Prateleira (z=17..20): degrau no meio (z=18.5)
prat_esq, prat_dir = split_lap_x(prat_inteira, X_CORTE, z_mid=C.Z_PRAT + 1.5)

print('=== GERANDO CARCACA 100% PLA EM 2 METADES ENCAIXAVEIS (ENDER-3 PRO) ===')
t_m3 = pack_bed([('caixa_esq', caixa_esq)], os.path.join(PLA_CARC, 'MESA_3_CARCACA_PLA_ESQ.stl'))
t_m4 = pack_bed([('caixa_dir', caixa_dir), ('prat_esq', prat_esq), ('prat_dir', prat_dir)],
                os.path.join(PLA_CARC, 'MESA_4_CARCACA_PLA_DIR_E_PRATELEIRA.stl'))
t_m5 = pack_bed([('tampa_esq', tampa_esq), ('tampa_dir', tampa_dir)],
                os.path.join(PLA_CARC, 'MESA_5_TAMPA_PLA_2_METADES.stl'))

open(os.path.join(PLA_CARC, 'CONFIG_CURA.txt'), 'w', encoding='utf-8').write(
    '=== CARCACA 100% PLA ENCAIXAVEL (SEM USAR MDF/LASER) ===\n'
    'Corte em x = 148 mm com encaixe em degrau (folga 0,3 mm) para caber na Ender-3 Pro (220 x 220 mm).\n\n'
    '1) MESA_3_CARCACA_PLA_ESQ.stl             -> 3 paredes, 20% giroide, SEM suporte (apoio reto no fundo)\n'
    '2) MESA_4_CARCACA_PLA_DIR_E_PRATELEIRA.stl -> 3 paredes, 20% giroide, SEM suporte\n'
    '3) MESA_5_TAMPA_PLA_2_METADES.stl         -> 4 paredes, 25% giroide, SEM suporte\n\n'
    'Montagem: encaixe a metade direita na esquerda pelo degrau (pode pingar super bonder na junta se quiser permanente)\n'
    'e use normalmente as colunas M3 da MESA_2 para parafusar a tampa com os 4 parafusos M3 x 16 mm!\n'
)

# 2) Render 3D em PNG da carcaça PLA em 2 metades encaixáveis
LIGHT = np.array([0.45, -0.55, 0.70]); LIGHT /= np.linalg.norm(LIGHT)

def hex_to_rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)])

def add_tm(ax, t, col):
    norms = t.face_normals
    shade = 0.42 + 0.58 * np.clip(norms @ LIGHT, 0.0, 1.0)
    rgb = hex_to_rgb(col)
    fc = np.ones((len(t.faces), 4))
    fc[:, :3] = np.clip(rgb[None, :] * shade[:, None], 0, 1)
    ax.add_collection3d(Poly3DCollection(t.vertices[t.faces], facecolors=fc, edgecolors='none'))

fig = plt.figure(figsize=(16, 6.2), dpi=140, facecolor='#0d1218')
fig.suptitle('Carcaça 100% PLA Encaixável em 2 Metades — 3 Mesas Ender-3 Pro (220 × 220 mm)',
             color='#f59e0b', fontsize=14, fontweight='bold', y=0.97)
beds = [
    (t_m3, 'MESA 3 · Caixa PLA Esq (151×92×75 mm)', ['#f59e0b']),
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
    ax.set_xlim(0, 220); ax.set_ylim(0, 220); ax.set_zlim(0, 85)
    ax.set_box_aspect([220, 220, 85])
    ax.view_init(elev=30, azim=-52)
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

# 3) Atualiza o ZIP FINAL COMPLETO com TUDO (STLs mecanismo + STLs carcaça PLA + DXFs MDF + TODOS os 6 PNGs!)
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
print(f'ZIP FINAL COMPLETO: {zip_final} ({os.path.getsize(zip_final)//1024} KB, {len(items)} arquivos)')
