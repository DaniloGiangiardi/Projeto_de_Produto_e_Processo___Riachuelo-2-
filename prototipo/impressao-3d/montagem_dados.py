"""Chapas soltas da caixa de MDF e o eixo, na posição montada, para a animação de montagem.

Rodar: python montagem_dados.py  (gera montagem.js)
"""
import base64, json, os
import numpy as np
import tagandgo_v2 as M
import tagandgo_v3 as C
import caixa_encaixe as E
from tagandgo_v2 import cubo, cil, cil_x, uniao

AQUI = os.path.dirname(os.path.abspath(__file__))


def pack(m):
    k = m.to_mesh()
    v = np.round(np.asarray(k.vert_properties)[:, :3] * 20).astype(np.int16)
    return {'v': base64.b64encode(v.tobytes()).decode(), 'f': base64.b64encode(np.asarray(k.tri_verts).astype(np.uint32).tobytes()).decode()}


def parte(nome, cor, m, casca=False):
    return {'nome': nome, 'cor': cor, 'casca': casca, **pack(m)}


def main():
    import carcacas_lisas as CL
    H, madeira = C.H, '#c8a77a'
    f_frente = [(4.7, z) for z in CL.Z_PINOS_LAT] + [(219.3, z) for z in CL.Z_PINOS_LAT] + [(139.5, C.H - 6.0)]
    f_tras = [(4.7, z) for z in CL.Z_PINOS_LAT] + [(219.5, z) for z in CL.Z_PINOS_LAT]
    f_esq = [(4.7, z) for z in CL.Z_PINOS_LAT] + [(81.3, z) for z in CL.Z_PINOS_LAT]
    f_dir = [(4.7, z) for z in CL.Z_PINOS_LAT] + [(81.3, z) for z in CL.Z_PINOS_LAT]
    paredes_m3 = [
        CL.parede_longa_lisa(0, f_frente, CL.D_M3_MDF), CL.parede_longa_lisa(1, f_tras, CL.D_M3_MDF),
        CL.parede_curta_lisa(0, f_esq, CL.D_M3_MDF), CL.parede_curta_lisa(1, f_dir, CL.D_M3_MDF),
    ]
    tampas_m3 = CL.tampas_lisas(CL.D_M3_MDF)
    for ch in tampas_m3:
        ch.furos = [(x, y, CL.D_FURO_MDF) for x, y in E.PINO_SEM] + [(px, py, CL.D_M3_MDF) for _, _, _, _, _, px, py in CL.PONTOS_TAMPA]
    mdf = [parte('Fundo (MDF)', madeira, CL.fundo_liso().solido(), True)]
    for c, n in zip(paredes_m3, ('Parede longa 1 (MDF)', 'Parede longa 2 (MDF)', 'Parede curta 1 (MDF)', 'Parede curta 2 (MDF)')):
        mdf.append(parte(n, madeira, c.solido(), True))
    mdf.append(parte('Prateleira (MDF)', '#b08d5e', C.prateleira(), True))
    for c, n in zip(tampas_m3[::-1], ('Tampa: chapa 3 (de baixo)', 'Tampa: chapa 2 (meio)', 'Tampa: chapa 1 (de cima)')):
        mdf.append(parte(n, '#d9bc8c', c.solido(), True))
    extras = []
    # teste de montagem da lingueta: peças soltas com o servo em 90° e o caminho de cada uma (no referencial da caixa)
    ang = M.ANG_SOLTA
    rot = lambda m: m.translate([-M.SX, -M.SY, 0]).rotate([0, 0, ang]).translate([M.SX, M.SY, 0])
    off = M.ling_off(ang)
    teste = [dict(parte('Teste: braço A3 (sem o pino)', '#0284c7', C.P(rot(M.a_braco_peca().translate([M.SX, M.SY, M.Z_BRACO])))), vec=None),
             dict(parte('Teste: corpo A2a', '#f59e0b', C.P(M.a_lingueta_corpo(off))), vec=[0, 0, 40]),
             dict(parte('Teste: garfo A2b', '#facc15', C.P(M.a_lingueta_garfo(off))), vec=[0, -40, 0]),
             dict(parte('Teste: haste A2c', '#ea580c', C.P(M.a_lingueta_haste(off))), vec=[0, 0, 40]),
             dict(parte('Teste: pino A3b', '#0ea5e9', C.P(rot(M.a_braco_pino().translate([M.SX, M.SY, M.Z_BRACO])))), vec=[0, 0, 40])]
    js = 'window.MONTAGEM=' + json.dumps({'mdf': mdf, 'pla': [], 'extras': extras, 'teste': teste}) + ';'
    js += chr(10) + 'window.VERIF=' + open(os.path.join(AQUI, 'verificacao.json'), encoding='utf-8').read() + ';'
    open(os.path.join(AQUI, 'montagem.js'), 'w', encoding='utf-8').write(js)
    print('montagem.js', os.path.getsize(os.path.join(AQUI, 'montagem.js')) // 1024, 'KB')


if __name__ == '__main__':
    main()
