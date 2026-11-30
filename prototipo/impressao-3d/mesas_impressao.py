"""Gera a pasta ../IMPRIMIR/A: mesas prontas para a Ender (220 x 220) e os SVGs do laser só com o corte.

Rodar depois de tagandgo_v2.py e tagandgo_v3.py: python mesas_impressao.py
"""
import glob, io, os
import trimesh

AQUI = os.path.dirname(os.path.abspath(__file__))
IMP = os.path.join(AQUI, '..', 'IMPRIMIR', 'A', 'PLA')
LASER = os.path.join(AQUI, '..', 'IMPRIMIR', 'A', 'MDF_laser')
SRC = os.path.join(AQUI, 'stl_v3')
MESAS = {
    'mesa0_teste': ['T1_teste_de_folga'],
    'mesa1_pecas_pequenas': ['A2a_lingueta_corpo', 'A2b_lingueta_garfo', 'A2c_lingueta_haste', 'A3_braco_biela', 'A3b_pino_braco',
                             'A5_dobradica', 'A7_eixo_garra', 'C11_travas_eixo_x2'],
    'mesa2_garra_e_base_do_servo': ['A4_garra_dentes', 'A1_base_servo_e_trilho'],
    'mesa3_suportes_batentes_e_pinos': ['C7_suporte_expansor', 'C10_suporte_semaforo', 'C2_batentes_x5', 'C9_pinos_x11', 'C14_pinos_aba_x6'],
    'mesa4_cunhas': ['C8_cunhas_x20'],
    'mesa6_suporte_da_chave_3_alturas': ['C13a_suporte_chave_baixo', 'C13b_suporte_chave_medio', 'C13c_suporte_chave_alto'],
    # reposição: as peças que fazem força ou são finas (quebram primeiro). Imprimir com 100% de preenchimento.
    'mesa5_reposicao_pecas_frageis': ['A7_eixo_garra', 'A7_eixo_garra', 'A3_braco_biela', 'A3b_pino_braco', 'A3b_pino_braco', 'C11_travas_eixo_x2',
                                      'A2a_lingueta_corpo', 'A2b_lingueta_garfo', 'A2c_lingueta_haste', 'A5_dobradica'],
    'extra_calcos_do_servo_so_se_precisar': ['C1_calcos_servo'],
}


LOTES = {
    'mesa0_teste': ('Lote1_teste', 'Imprimir primeiro, junto com o corte do arquivo 0_TESTE do laser. Conferir: (1) o eixo curto gira solto no furo deitado; '
                    '(2) a trava em U entra por cima no rebaixo do eixo e fica presa; (3) a espiga de MDF passa no rasgo e a cunha entra no furo dela e aperta as duas peças; '
                    '(4) o pino atravessa o furo do plástico e trava no furo redondo do MDF. Se algo não encaixar, NÃO fazer o resto: avisar.'),
    'mesa1_pecas_pequenas': ('Lote2_pecas_pequenas', 'Conferir: a haste quadrada (4 x 4) passa no furo do corpo da lingueta; o eixo entra nas duas orelhas da dobradiça e gira; '
                             'a trava em U morde o rebaixo do eixo. A dobradiça sai deitada de lado: não virar.'),
    'mesa2_garra_e_base_do_servo': ('Lote3_garra_e_base_do_servo', 'ANTES: medir o servo (topo do braço plástico até a orelha; o desenho reserva 19 mm). '
                                    'Suporte: "em todo lugar". Tirar todo o suporte de baixo do trilho da lingueta. '
                                    'Conferir: o servo entra no berço e a lingueta corre solta no trilho.'),
    'mesa3_suportes_batentes_e_pinos': ('Lote4_suportes_batentes_pinos', 'Conferir: o expansor do ESP32 assenta no suporte e os 3 pinos de aba larga (C14) travam ele por cima; a placa do semáforo desliza no trilho; '
                                        '11 pinos cônicos C9 (3 de reserva) e 6 pinos de aba larga C14 (3 ESP32 + 1 semáforo + 2 de reserva).'),
    'mesa4_cunhas': ('Lote5_cunhas', '20 cunhas iguais: 8 nas paredes, 6 na tampa, 2 embaixo da dobradiça e 4 de reserva. Passar a unha ou um estilete na borda de baixo se tiver rebarba.'),
    'mesa6_suporte_da_chave_3_alturas': ('Lote6_suporte_da_chave_3_alturas', 'ANTES: medir a chave real. Da borda da placa (lado dos pinos) até o topo do corpo preto: o desenho usa 25 mm; largura da placa: 13,7 mm; espessura: 1,6 mm. '
                                         'Se alguma medida for diferente em mais de 0,5 mm, NÃO imprimir: avisar. São 3 suportes: 1 furinho = baixo, 2 = médio, 3 = alto. Começar pelo médio. '
                                         'Se a chave não clicar com a garra fechada, usar o alto. Se a garra não fechar até o fim, usar o baixo.'),
    'mesa5_reposicao_pecas_frageis': ('Lote7_reposicao_100porcento', 'Peças de reserva. Imprimir com 100% de preenchimento. Guardar num saquinho.'),
    'extra_calcos_do_servo_so_se_precisar': ('Extra_calcos_so_se_precisar', 'Pastilhas de 0,5 / 1 / 1,5 / 2 / 3 / 4 mm (2 de cada), uma embaixo de cada orelha do servo. Empilhar até o topo do braço plástico ficar a 35 mm da prateleira.'),
}


def mesa(nome, pecas):
    ms = sorted([trimesh.load(os.path.join(SRC, p + '.stl')) for p in pecas], key=lambda m: -m.extents[1])
    x = y = linha = 0.0
    out = []
    for m in ms:
        m = m.copy()
        m.apply_translation(-m.bounds[0])
        if x + m.extents[0] > 200:
            x, y, linha = 0.0, y + linha + 8, 0.0
        m.apply_translation([x, y, 0])
        out.append(m)
        x += m.extents[0] + 8
        linha = max(linha, m.extents[1])
    t = trimesh.util.concatenate(out)
    t.apply_translation([110 - (t.bounds[0][0] + t.bounds[1][0]) / 2, 110 - (t.bounds[0][1] + t.bounds[1][1]) / 2, 0])
    assert t.bounds[0][0] >= 5 and t.bounds[0][1] >= 5 and t.bounds[1][0] <= 215 and t.bounds[1][1] <= 215, nome
    pasta, nota = LOTES[nome]
    d = os.path.join(IMP, pasta)
    os.makedirs(d, exist_ok=True)
    t.export(os.path.join(d, nome + '.stl'))
    io.open(os.path.join(d, 'O_QUE_CONFERIR.txt'), 'w', encoding='utf-8').write(nota + chr(10))
    print(f'  {nome:42s} {t.extents[0]:6.1f} x {t.extents[1]:5.1f} x {t.extents[2]:5.1f} mm  {t.volume / 1000:5.1f} cm3')


def laser():
    import caixa_encaixe as E
    for nome, chapas in (('0_TESTE_cortar_primeiro', E.teste_laser()), ('1_tampas_3_chapas', E.tampas()),
                         ('2_prateleira_e_fundo', [E.prateleira(), E.fundo()]), ('3_paredes', E.paredes())):
        E.exportar(chapas, os.path.join(LASER, nome), 260.0)


if __name__ == '__main__':
    os.makedirs(IMP, exist_ok=True)
    os.makedirs(LASER, exist_ok=True)
    import shutil
    for f in glob.glob(os.path.join(IMP, '*.stl')) + glob.glob(os.path.join(LASER, '*.svg')) + glob.glob(os.path.join(LASER, '*.dxf')):
        os.remove(f)
    for d in glob.glob(os.path.join(IMP, 'Lote*')) + glob.glob(os.path.join(IMP, 'Extra*')):
        shutil.rmtree(d)
    for n, p in MESAS.items():
        mesa(n, p)
    laser()
