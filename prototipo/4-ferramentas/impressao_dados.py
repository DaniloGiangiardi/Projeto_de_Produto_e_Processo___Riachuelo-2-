"""Dados da aba "Arquivos para imprimir" da maquete: cada mesa da Ender (peças na posição de impressão)
e as chapas do laser. Lê os arquivos de ../9-historico/v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes, então mostra exatamente o que vai para a impressora.

Rodar depois de gerar as mesas: python impressao_dados.py  (gera impressao.js)
"""
import base64, glob, json, os
import numpy as np
import trimesh

AQUI = os.path.dirname(os.path.abspath(__file__))
import caminhos
IMP = caminhos.LOTES_PLA
PASTA_LASER = caminhos.LASER_CUNHAS   # caixa de cunhas, fora de uso
CORES = ['#db2777', '#ea580c', '#0284c7', '#16a34a', '#7c3aed', '#ca8a04', '#0d9488', '#be185d', '#2563eb', '#65a30d']

MESAS = [
    ('Lote1_teste/mesa0_teste', 'Lote 1 · teste (primeiro)', 'Mecanismo e encaixes (PLA)', 'não', ['T1_teste_de_folga']),
    ('Lote2_pecas_pequenas/mesa1_pecas_pequenas', 'Lote 2 · peças pequenas', 'Mecanismo e encaixes (PLA)', 'não', ['A2a_lingueta_corpo', 'A2b_lingueta_garfo', 'A2c_lingueta_haste', 'A3_braco_biela', 'A3b_pino_braco', 'A5_dobradica', 'A7_eixo_garra', 'C11_travas_eixo_x2']),
    ('Lote3_garra_e_base_do_servo/mesa2_garra_e_base_do_servo', 'Lote 3 · garra e base do servo', 'Mecanismo e encaixes (PLA)', 'sim, em todo lugar', ['A4_garra_dentes', 'A1_base_servo_e_trilho']),
    ('Lote4_suportes_batentes_pinos/mesa3_suportes_batentes_e_pinos', 'Lote 4 · suportes, batentes e pinos', 'Mecanismo e encaixes (PLA)', 'não', ['C7_suporte_expansor', 'C10_suporte_semaforo', 'C2_batentes_x5', 'C9_pinos_x11', 'C14_pinos_aba_x6']),
    ('Lote5_cunhas/mesa4_cunhas', 'Lote 5 · 20 cunhas', 'Mecanismo e encaixes (PLA)', 'não', ['C8_cunhas_x20']),
    ('Lote6_suporte_da_chave_3_alturas/mesa6_suporte_da_chave_3_alturas', 'Lote 6 · suporte da chave em 3 alturas', 'Mecanismo e encaixes (PLA)', 'não', ['C13a_suporte_chave_baixo', 'C13b_suporte_chave_medio', 'C13c_suporte_chave_alto']),
    ('Lote7_reposicao_100porcento/mesa5_reposicao_pecas_frageis', 'Lote 7 · reposição (100% de preenchimento)', 'Reposição (PLA)', 'não', ['A7_eixo_garra', 'A3_braco_biela', 'A3b_pino_braco', 'C11_travas_eixo_x2', 'A2a_lingueta_corpo', 'A2b_lingueta_garfo', 'A2c_lingueta_haste', 'A5_dobradica']),
    ('Extra_calcos_so_se_precisar/extra_calcos_do_servo_so_se_precisar', 'Extra · calços do servo (só se precisar)', 'Reposição (PLA)', 'não', ['C1_calcos_servo']),
]
NOMES_PECAS = {'A1_base_servo_e_trilho': 'Base do servo e trilho', 'A2a_lingueta_corpo': 'Lingueta (corpo)', 'A2b_lingueta_garfo': 'Lingueta (garfo)',
               'A2c_lingueta_haste': 'Lingueta (haste)', 'A3_braco_biela': 'Braço do servo', 'A3b_pino_braco': 'Pino do braço',
               'A4_garra_dentes': 'Garra com dentes', 'A5_dobradica': 'Dobradiça com pés', 'A7_eixo_garra': 'Eixo da garra',
               'C1_calcos_servo': 'Calços do servo', 'C2_batentes_x5': 'Batentes do power bank', 'C7_suporte_expansor': 'Suporte do ESP32',
               'C8_cunhas_x20': 'Cunhas (20)', 'C9_pinos_x11': 'Pinos cônicos (11)', 'C10_suporte_semaforo': 'Trilho do semáforo',
               'C11_travas_eixo_x2': 'Travas do eixo (2)', 'C13a_suporte_chave_baixo': 'Suporte baixo (1 furinho)', 'C13b_suporte_chave_medio': 'Suporte médio (2 furinhos)',
               'C13c_suporte_chave_alto': 'Suporte alto (3 furinhos)', 'C14_pinos_aba_x6': 'Pinos de aba larga (6)', 'T1_teste_de_folga': 'Teste'}
LASER = [('0_TESTE_cortar_primeiro', 'Laser 0 · TESTE (cortar primeiro)'), ('1_tampas_3_chapas', 'Laser 1 · 3 chapas da tampa'),
         ('2_prateleira_e_fundo', 'Laser 2 · prateleira e fundo'), ('3_paredes', 'Laser 3 · 4 paredes')]


def pack(t):
    v = np.round(np.asarray(t.vertices) * 20).astype(np.int16)
    return {'v': base64.b64encode(v.tobytes()).decode(), 'f': base64.b64encode(np.asarray(t.faces).astype(np.uint32).tobytes()).decode()}


def assinatura(t):
    return tuple(np.round(sorted(t.extents), 1))


def main():
    fontes = {}
    for f in caminhos.stls_do_produto() + [caminhos.stl('T1_teste_de_folga')]:
        n = os.path.splitext(os.path.basename(f))[0]
        fontes[n] = [assinatura(c) for c in trimesh.load(f).split(only_watertight=False)]
    mesas = []
    for arq, titulo, grupo, suporte, pecas in MESAS:
        t = trimesh.load(os.path.join(IMP, arq + '.stl'))
        comps = t.split(only_watertight=False)
        partes = {}
        for k, c in enumerate(sorted(comps, key=lambda c: (c.bounds[0][1], c.bounds[0][0]))):
            nome = next((NOMES_PECAS[p] for p in pecas if any(np.allclose(assinatura(c), s, atol=0.12) for s in fontes[p])), 'Peça')
            partes.setdefault(nome, []).append(c)
        lista = []
        for i, (nome, cs) in enumerate(partes.items()):
            lista.append({'nome': nome, 'cor': CORES[i % len(CORES)], **pack(trimesh.util.concatenate(cs))})
        mesas.append({'arquivo': arq + '.stl', 'titulo': titulo, 'grupo': grupo, 'suporte': suporte,
                      'tam': [round(x, 1) for x in t.extents], 'vol': round(t.volume / 1000, 1), 'partes': lista})
    laser = []
    for arq, titulo in LASER:
        s = open(os.path.join(PASTA_LASER, arq + '.svg'), encoding='utf-8').read()
        laser.append({'arquivo': arq + '.svg', 'titulo': titulo, 'grupo': 'Carcaça (MDF, laser)', 'svg': s})
    js = 'window.IMPRESSAO=' + json.dumps({'mesas': mesas, 'laser': laser}).replace('</', '<\\/') + ';'
    open(os.path.join(AQUI, 'impressao.js'), 'w', encoding='utf-8').write(js)
    for m in mesas:
        print(f"  {m['arquivo']:52s} {[p['nome'] for p in m['partes']]}")
    print('impressao.js', os.path.getsize(os.path.join(AQUI, 'impressao.js')) // 1024, 'KB')


if __name__ == '__main__':
    main()
