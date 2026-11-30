"""Bateria de testes da versão A antes de imprimir. Rodar: python verificar.py

1. Folgas de cada encaixe (medidas do desenho).
2. Trava: quanto a lingueta entra no entalhe, com e sem pano; quanto a garra sobe travada; quanto a chave é apertada.
3. Movimento: garra 0 a 60°, servo 40 a 90° (sem colisão).
4. Montagem da lingueta: cada peça entra pelo caminho previsto.
5. Pior caso: peças compradas 0,6 mm maiores que o anunciado em cada medida.
6. Impressão: tudo cabe na mesa, peças inteiras (um corpo), sem malha aberta.
Gera verificacao.json (para a maquete) e ../IMPRIMIR/A/VERIFICACAO.md.
"""
import glob, io, json, os, subprocess, sys
import numpy as np
import trimesh
import tagandgo_v2 as M
import tagandgo_v3 as C
import chave as K
import comprados_detalhados as KD
import maquete_v3_detalhada as MQ
import caixa_encaixe as E
from tagandgo_v2 import uniao, cubo

AQUI = os.path.dirname(os.path.abspath(__file__))
P = C.P
v = lambda a, b: (a ^ b).volume()
testes = []


def teste(titulo, ok, linhas, anim=None):
    testes.append({'titulo': titulo, 'ok': bool(ok), 'linhas': linhas, 'anim': anim})
    print(('OK   ' if ok else 'FALHA') + ' ' + titulo)
    for l in linhas:
        print('       ' + l)


# ---------- 1. folgas ----------
def folga(nome, furo, peca, minimo, maximo, obs=''):
    f = round((furo - peca) / 2, 2)
    return (minimo <= f <= maximo), f'{nome}: {furo:.2f} para {peca:.2f} → folga {f:+.2f} mm por lado {obs}'.strip()


ly = (M.HOOK[1] + 0.4 + 3) - (M.HOOK[1] - 3 - 0.4)
lista = [
    folga('Eixo A7 na garra e na dobradiça', 3.6, 3.2, 0.15, 0.3, '(gira solto)'),
    folga('Eixo A7 no fundo do U da trava C11', 1.9, 2.0, -0.1, 0.0, '(morde)'),
    folga('Pino C9 no furo do plástico', E.D_PLAST, 5.3, 0.3, 0.4, '(a impressão fecha ~0,1 por lado)'),
    folga('Ponta fina do pino C9 no furo do MDF (laser abre 0,1)', E.D_FURO + 0.1, 4.7, 0.05, 0.2, '(entra)'),
    folga('Base do cone do pino C9 no furo do MDF (laser abre 0,25)', E.D_FURO + 0.25, 5.3, -0.25, -0.1, '(trava)'),
    folga('Placa da chave na ranhura do C13 (espessura)', 1.9, 1.6, 0.1, 0.2),
    folga('Espigas e abas nos rasgos (espessura)', M.MDF + E.FT, M.MDF, 0.15, 0.3, '(a cunha tira a folga)'),
    folga('Espigas e abas nos rasgos (largura)', E.ABA + E.FW, E.ABA, 0.1, 0.25),
    folga('Cunha C8 no furo da espiga (largura)', E.FURO_W, E.CU_W, 0.15, 0.3),
    folga('Cunha C8 no furo do pé da dobradiça (largura)', 6.0, E.CU_W, 0.2, 0.4),
    folga('Pés da dobradiça nos rasgos da tampa', 12.5, 12.0, 0.15, 0.3),
    folga('Placa do semáforo no trilho C10 (largura)', M.SEMAFORO[1] + 2 * E.SEM_F, M.SEMAFORO[1], 0.3, 0.5),
    folga('Haste A2c no corpo e no garfo', 4.3, 4.0, 0.1, 0.25),
    folga('Haste A2c no rasgo do chão (largura)', 6 - 1.2, 4.0, 0.2, 0.6),
    folga('Pino A3b no rasgo do garfo', 3.4, 3.0, 0.1, 0.3),
    folga('Pino A3b no furo do A3 (colar)', 3.4, 3.0, 0.15, 0.25),
    folga('Corpo A2a entre as paredes do trilho', ly, 6.2, 0.25, 0.5),
    folga('Garra entre as orelhas da dobradiça', 29.0, 28.4, 0.2, 0.4),
    folga('Placa da chave no trilho (largura)', 14.3, 13.7, 0.2, 0.4),
    folga('Corpo do servo no berço (largura)', M.SERVO['corpo_l'] + 0.6, M.SERVO['corpo_l'], 0.2, 0.4),
    folga('Corpo do servo no berço (comprimento)', M.SERVO['corpo_c'] + 0.6, M.SERVO['corpo_c'], 0.2, 0.4),
    folga('Expansor no suporte C7 (largura)', M.EXP[1] + 0.6, M.EXP[1], 0.2, 0.4),
    folga('Prateleira na caixa (comprimento)', C.LX, C.LX - 0.6, 0.2, 0.4),
    folga('Prateleira na caixa (largura)', C.LY, C.LY - 0.6, 0.2, 0.4),
    folga('Power bank entre os batentes (comprimento)', C.BATENTES_PB[2][0] - (C.BATENTES_PB[0][0] + 2.5), M.PB[0], 0.5, 1.5),
]
teste('Folgas dos encaixes', all(o for o, _ in lista), [l for _, l in lista], 'folgas')

# ---------- 2. trava e chave ----------
x_face = M.HOOK[0] - M.GANCHO_X                     # face do gancho do lado da lingueta
ponta_40 = M.HOOK[0] - M.GANCHO_X + M.ENTALHE_FUNDO - 0.5 + M.ling_off(M.ANG_TRAVA)
ponta_90 = M.HOOK[0] - M.GANCHO_X + M.ENTALHE_FUNDO - 0.5 + M.ling_off(M.ANG_SOLTA)
entra = ponta_40 - x_face
fundo = M.ENTALHE_FUNDO - entra
sobra_90 = x_face - ponta_90
zl, ze = M.Z_LING, M.Z_ENTALHE
degrau = ze[0] - M.Z_GANCHO_BAIXO                 # parte do gancho embaixo do entalhe: é ela que segura o puxão
sobe = zl[0] - ze[0]                              # quanto a garra sobe travada até o degrau bater na lingueta
cima = ze[1] - zl[1]                              # sem pano a garra desce VAO; a lingueta ainda cabe se cima >= VAO
largura = 2 * M.GANCHO_X - M.ENTALHE_FUNDO
ok = 1.5 <= entra <= 2.2 and fundo >= 0.3 and sobra_90 >= 1.5 and cima >= M.VAO + 0.3 and degrau >= 3.0 and largura >= 5.0
teste('Trava: lingueta no entalhe', ok, [
    f'Servo em {M.ANG_TRAVA:.0f}°: a lingueta entra {entra:.1f} mm no gancho e fica {fundo:.1f} mm antes do fundo do entalhe (não empurra o gancho)',
    f'Servo em {M.ANG_SOLTA:.0f}°: a lingueta fica {sobra_90:.1f} mm longe do gancho (a garra abre livre)',
    f'Puxando a garra travada: ela sobe {sobe:.1f} mm e o degrau de {degrau:.1f} × {largura:.1f} mm do gancho bate embaixo da lingueta',
    f'Sem pano a garra desce {M.VAO:.1f} mm: a lingueta ainda entra (sobra {cima - M.VAO:.1f} mm)',
    f'Com pano mais grosso a garra fica mais alta: a lingueta cabe até {sobe:.1f} mm a mais de pano'], 'trava')
lingueta_sobe = M.H - zl[1]
garfo_sobe = 43.0 - M.a_lingueta_garfo().bounding_box()[5]
# conferência com os sólidos: subindo a lingueta inteira, quem ela toca primeiro (prateleira de 2,8 mm = mecanismo 0,2 mais baixo)
pecas_l, tampa_m, base_m = M.a_lingueta(0), C.a_tampa(), P(M.a_base_mecanismo())
toca_tampa = next((d / 100 for d in range(0, 200, 2) if v(P(pecas_l).translate([0, 0, d / 100 - 0.2]), tampa_m) > 0.05), 9)
toca_base = next((d / 100 for d in range(0, 200, 2) if v(P(pecas_l).translate([0, 0, d / 100]), base_m) > 0.05), 9)
teste('Puxão na garra travada: quem segura', 0.2 <= lingueta_sobe and toca_tampa + 0.2 <= toca_base, [
    f'A lingueta sobe {lingueta_sobe:.1f} mm e apoia na tampa de MDF; o garfo só bateria no trilho com {garfo_sobe:.1f} mm',
    f'Com a prateleira mais fina (2,8 mm): encosta na tampa com {toca_tampa:.1f} mm e bateria no trilho com {toca_base:.1f} mm',
    'A força fecha entre a dobradiça, a tampa e a lingueta: não passa pela haste colada nem pela base do servo'], 'trava')
vaos = [K.vao_gancho(z) for z in K.ALTURAS]
teste('Chave fim de curso (refeita pelas fotos da loja)', vaos[-1] >= 0.4 and vaos[-1] <= 0.6 and vaos[0] >= 1.5 and min(K.curso(z) for z in K.ALTURAS) >= 2.0, [
    'A placa fica em pé embaixo do gancho, com a alavanca para cima: o gancho aperta no sentido certo',
    *[f'Suporte {n}: o gancho aperta a alavanca {K.curso(z):.1f} mm e para a {K.vao_gancho(z):.1f} mm do corpo da chave' for n, z in zip(('baixo', 'médio', 'alto'), K.ALTURAS)],
    'A ficha de uma chave do mesmo padrão diz que o clique acontece entre 0,6 e 3,0 mm acima do corpo: por isso são 3 alturas',
    'Falta medir a chave real antes do lote 6 (o desenho usa 25 × 13,7 × 1,6 mm)'], 'chave')

# ---------- 3. movimento (usa a checagem completa da maquete) ----------
r = subprocess.run([sys.executable, os.path.join(AQUI, 'maquete_v3_detalhada.py')], capture_output=True, text=True, encoding='utf-8',
                   env=dict(os.environ, PYTHONIOENCODING='utf-8'), cwd=AQUI)
linhas = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith('- A:')]
teste('Movimento sem colisão (garra 0 a 60°, servo 40 a 90°, fios, peças compradas)', not linhas,
      linhas or ['Garra de 3 em 3° e servo de 5 em 5°: nenhuma peça encosta em outra', 'Alavanca solta com a garra aberta e apertada com a garra fechada'], 'movimento')

# ---------- 4. montagem da lingueta ----------
base = M.a_base_mecanismo()
servo = M.servo_modelo(M.Z_ORELHA - 15.6)


def rot(m, a):
    return m.translate([-M.SX, -M.SY, 0]).rotate([0, 0, a]).translate([M.SX, M.SY, 0])


ang = M.ANG_SOLTA
horn = rot(uniao([m for _, m in KD.braco_plastico()]).translate([M.SX, M.SY, M.Z_BRACO]), ang)
A3 = rot(M.a_braco_peca().translate([M.SX, M.SY, M.Z_BRACO]), ang)
pino = rot(M.a_braco_pino().translate([M.SX, M.SY, M.Z_BRACO]), ang)
off = M.ling_off(ang)
corpo, garfo, haste = M.a_lingueta_corpo(off), M.a_lingueta_garfo(off), M.a_lingueta_haste(off)
fixos = {'base': base, 'servo': servo, 'braço plástico': horn, 'braço A3': A3}


def livre(m, vec, obst, dist=40, n=80):
    for k in range(n + 1):
        t = dist * k / n
        mm = m.translate([vec[0] * t, vec[1] * t, vec[2] * t])
        for on, o in obst.items():
            if v(mm, o) > 0.05:
                return False, f'bate em {on} a {t:.1f} mm do fim'
    return True, 'entra sem encostar'


passos, ok_m = [], True
ob = dict(fixos)
for nome, m, vec in (('Corpo A2a, por cima', corpo, (0, 0, 1)), ('Garfo A2b, de lado (+x)', garfo, (1, 0, 0)),
                     ('Haste A2c, por cima', haste, (0, 0, 1)), ('Pino A3b, por cima', pino, (0, 0, 1))):
    o, t = livre(m, vec, ob)
    ok_m &= o
    passos.append(f'{nome}: {t}')
    ob[nome] = m
teste('Montagem da lingueta (na ordem)', ok_m, passos, 'montagem')

# ---------- 4b. caixa de encaixe ----------
PAR = dict(zip(('parede da frente', 'parede de trás', 'parede esquerda', 'parede direita'), [c.solido() for c in E.paredes()]))
FUNDO, PRAT, TAMPA = E.fundo().solido(), E.prateleira().solido(), C.a_tampa()
TRAVAS = C.travas()
cunhas_p = {n: m for n, m in TRAVAS.items() if n.startswith('cunha da parede')}
cunhas_t = {n: m for n, m in TRAVAS.items() if n.startswith('cunha da tampa')}
cunhas_d = {n: m for n, m in TRAVAS.items() if n.startswith('cunha da dobradiça')}
BAT = {f'batente {i + 1}': C.batente_pb(*b) for i, b in enumerate(C.BATENTES_PB)}
A1, C7, A5 = P(M.a_base_mecanismo()), C.suporte_expansor(), P(M.a_dobradica())
tudo = {**PAR, 'fundo': FUNDO, 'prateleira': PRAT, 'tampa': TAMPA, 'base do servo': A1, 'suporte do ESP32': C7, 'dobradiça': A5, **BAT, **TRAVAS}
# 1) nada se atravessa (pinos cônicos apertam o MDF de propósito)
nomes, bate = list(tudo), []
for i in range(len(nomes)):
    for k in range(i + 1, len(nomes)):
        x = v(tudo[nomes[i]], tudo[nomes[k]])
        if x > 0.05 and not (('pino d' in nomes[i] or 'pino d' in nomes[k]) and x < 5.0 and ({nomes[i], nomes[k]} & {'prateleira', 'tampa'})):
            bate.append(f'{nomes[i]} atravessa {nomes[k]} ({x:.1f} mm3)')
teste('Caixa de encaixe: nenhuma peça atravessa outra', not bate, bate or [f'{len(nomes)} peças comparadas duas a duas (chapas, cunhas, pinos, suportes)'], 'movimento')
# 2) cada peça está presa: empurrada 1,5 mm para qualquer lado, bate em outra
DIRS = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}
lin, ok_e = [], True
for n in list(PAR) + ['fundo', 'prateleira', 'tampa', 'dobradiça', 'base do servo', 'suporte do ESP32', 'suporte da chave', 'suporte do semáforo']:
    solto = []
    for d, vec in DIRS.items():
        mm = tudo[n].translate([1.5 * t for t in vec])
        if not any(v(mm, o) > 0.3 + v(tudo[n], o) for on, o in tudo.items() if on != n):
            solto.append(d)
    ok_e &= not solto
    lin.append(f'{n}: ' + ('presa nos 6 sentidos' if not solto else 'SOLTA em ' + ', '.join(solto)))
for n, m in BAT.items():
    solto = [d for d, vec in DIRS.items() if not any(v(m.translate([1.5 * t for t in vec]), o) > 0.1 for on, o in tudo.items() if on != n)]
    ok_e &= not solto
    if solto:
        lin.append(f'{n}: SOLTO em ' + ', '.join(solto))
lin.append('Batentes do power bank: presos entre o fundo e a prateleira')
lin.append('As cunhas e os pinos se seguram só pelo aperto (atrito). Se alguma cunha afrouxar, empurrar de novo')
teste('Caixa de encaixe: cada peça está presa sem cola', ok_e, lin, 'movimento')
# 3) dá para montar: cada peça entra pelo caminho previsto, na ordem
lin, ok_s = [], True


def entra_peca(nome, m, vec, obst, dist=40, n=40, lim=0.05):
    global ok_s
    for k in range(1, n + 1):
        t = dist * k / n
        mm = m.translate([vec[0] * t, vec[1] * t, vec[2] * t])
        for on, o in obst.items():
            if v(mm, o) > lim:
                ok_s = False
                lin.append(f'{nome}: BATE em {on} a {t:.1f} mm do fim')
                return
    lin.append(f'{nome}: entra sem bater')


pb_m = uniao([m for _, m in KD.power_bank()])
ob = {'fundo': FUNDO}
for n, m in BAT.items():
    entra_peca(n, m, (0, 0, 1), {**ob, 'power bank': pb_m})
ob.update(BAT)
entra_peca('Parede esquerda', PAR['parede esquerda'], (-1, 0, 0), ob)
ob['parede esquerda'] = PAR['parede esquerda']
entra_peca('Power bank, por cima', pb_m, (0, 0, 1), ob)
ob['power bank'] = pb_m
entra_peca('Prateleira, pela direita', PRAT, (1, 0, 0), ob)
ob['prateleira'] = PRAT
for nome, vec in (('parede direita', (1, 0, 0)), ('parede da frente', (0, -1, 0)), ('parede de trás', (0, 1, 0))):
    entra_peca(nome.capitalize(), PAR[nome], vec, ob)
    ob[nome] = PAR[nome]
for n, m in cunhas_p.items():
    entra_peca(n.capitalize(), m, (1, 0, 0), ob, 25)
    ob[n] = m
entra_peca('Power bank, por trás (troca, sem a parede de trás)', pb_m, (0, 1, 0), {k: o for k, o in ob.items() if k not in ('power bank', 'parede de trás')}, 80)
entra_peca('Base do servo, por cima', A1, (0, 0, 1), ob)
ob['Base do servo'] = A1
for n, p in TRAVAS.items():
    if n.startswith('pino da base'):
        entra_peca(n.capitalize(), p, (0, 0, 1), {k: o for k, o in ob.items() if k != 'prateleira'}, 60)
        ob[n] = p
entra_peca('Suporte do ESP32, por cima', C7, (0, 0, 1), ob)
ob['Suporte do ESP32'] = C7
exp = uniao([m for _, m in KD.esp32_expansor()])
entra_peca('Expansor do ESP32, por cima', exp, (0, 0, 1), ob, 50)
ob['expansor'] = exp
for n, p in TRAVAS.items():
    if n.startswith('pino do ESP32'):
        entra_peca(n.capitalize(), p, (0, 0, 1), {k: o for k, o in ob.items() if k != 'prateleira'}, 60)
        ob[n] = p
entra_peca('Suporte da chave, deslizando na prateleira por baixo do trilho (14 mm)', TRAVAS['suporte da chave'], (1, 0, 0), ob, 14)
entra_peca('Suporte da chave, descendo até a prateleira ao lado do trilho', TRAVAS['suporte da chave'].translate([14, 0, 0]), (0, 0, 1), ob, 50)
ob['suporte da chave'] = TRAVAS['suporte da chave']
for n in ('pino da chave 1', 'pino da chave 2'):
    entra_peca(n.capitalize(), TRAVAS[n], (0, 0, 1), {k: o for k, o in ob.items() if k != 'prateleira'}, 60)
    ob[n] = TRAVAS[n]
placa = uniao([m for _, m in K.A_estaticas()] + [m for _, m in K.A_alavanca(False)])
moveis = {'lingueta': P(M.a_lingueta(M.ling_off(M.ANG_SOLTA))), 'braço': P(M.a_braco(M.ANG_SOLTA)), 'servo': uniao([m for _, m in MQ.servo])}
entra_peca('Placa da chave, por cima (lingueta recuada; passa pela trava elástica)', placa, (0, 0, 1), {**{k: o for k, o in ob.items() if k != 'suporte da chave'}, **moveis}, 60, 60)
presa_ch = all(v(placa.translate(d), TRAVAS['suporte da chave']) > 0.05 for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
ok_s &= presa_ch
lin.append('Placa da chave: ' + ('presa nos 6 sentidos pelo suporte C13 (ranhura + trava elástica, mesmo com a garra aberta)' if presa_ch else 'SOLTA'))
for zb in K.ALTURAS:
    sup, pl = P(K.suporte(zb)), uniao([m for _, m in K.A_estaticas(zb)])
    bt = [n for n, o in {**{k: x for k, x in ob.items() if k not in ('suporte da chave', 'placa da chave')}, **moveis}.items() if v(sup, o) > (5.0 if 'pino' in n else 0.05) or v(pl, o) > 0.05]
    bt += ['gancho fechado'] if v(pl, P(M.a_garra_ang(0))) > 0.01 else []
    ok_s &= not bt and v(sup, pl) < 0.05
    lin.append(f'Suporte com a placa a {zb:.1f} mm: ' + ('não bate em nada' if not bt and v(sup, pl) < 0.05 else 'BATE em ' + ', '.join(bt)))
ob['placa da chave'] = placa
pinos_esp = uniao([TRAVAS[f'pino do ESP32 {i + 1}'] for i in range(3)])
presa_e = all(v(exp.translate(d), C7) > 0.05 for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1))) and v(exp.translate([0, 0, 0.8]), pinos_esp) > 0.05
ok_s &= presa_e
lin.append('Expansor do ESP32: ' + ('preso nos 6 sentidos (moldura C7 + 3 pinos C14 de aba larga)' if presa_e else 'SOLTO'))
# tampa montada na bancada
tb = {'tampa': TAMPA}
entra_peca('Dobradiça, por cima da tampa', A5, (0, 0, 1), tb)
tb['dobradiça'] = A5
for n, m in cunhas_d.items():
    entra_peca(n.capitalize(), m, (1, 0, 0), tb, 25)
    tb[n] = m
ez = M.A_GZ0 + M.A_EIXO_DZ
eixo = P(M.a_eixo().translate([M.A_GX, M.A_EIXO_Y, ez]))
tb['garra'] = P(M.a_garra_ang(60))
entra_peca('Eixo da garra, pela frente', eixo, (0, -1, 0), tb, 45)
tb['eixo'] = eixo
entra_peca('Trava do eixo, por cima (aperta o eixo no fim)', TRAVAS['trava do eixo'], (0, 0, 1), tb, 15, 40, 0.6)
tb['trava do eixo'] = TRAVAS['trava do eixo']
for n, m in tb.items():
    entra_peca(f'Descer a tampa: {n}', m, (0, 0, 1), {**ob, **moveis}, 30)
ob.update(tb)
for n, m in cunhas_t.items():
    entra_peca(n.capitalize(), m, (0, 1, 0), ob, 25)
    ob[n] = m
C10 = TRAVAS['suporte do semáforo']
entra_peca('Trilho do semáforo, por cima', C10, (0, 0, 1), ob)
ob['trilho do semáforo'] = C10
for n in ('pino do semáforo 1', 'pino do semáforo 2'):
    entra_peca(n.capitalize(), TRAVAS[n], (0, 0, 1), {k: o for k, o in ob.items() if k != 'tampa'}, 30)
    ob[n] = TRAVAS[n]
entra_peca('Placa do semáforo, deslizando no trilho', uniao([m for _, m in MQ.L.semaforo(MQ.TZ_A + E.SEM_ALT)]), (1, 0, 0), ob, 75, 75)
sem = uniao([m for _, m in MQ.L.semaforo(MQ.TZ_A + E.SEM_ALT)])
entra_peca('Pino do semáforo 3 (aba larga), por cima', TRAVAS['pino do semáforo 3'], (0, 0, 1), {'placa do semáforo': sem}, 20)
presa = v(sem.translate([0, 0, 0.5]), TRAVAS['pino do semáforo 3']) > 0.05 and v(uniao([m for _, m in MQ.L.semaforo(MQ.TZ_A + E.SEM_ALT)]).translate([2.0, 0, 0]), TRAVAS['pino do semáforo 3']) > 0.05
ok_s &= presa
lin.append('Pino do semáforo 3: ' + ('fecha a saída e segura a ponta da placa' if presa else 'NÃO segura a placa'))
teste('Caixa de encaixe: dá para montar na ordem', ok_s, lin, 'montagem')
# 4) espessura real da chapa
lin, ok_t = [], True
for t in (2.8, 2.9, 3.0, 3.1, 3.2):
    vp, vt = E.CU_M + (3.0 - t), E.CU_M + 3 * (3.0 - t)          # vão que a cunha enche na parede e na tampa
    av = [(h - E.CU_M) / (E.CU_H1 - E.CU_H0) * E.CU_L for h in (vp, vt)]
    dz = 3 * (t - 3.0)                                           # a garra sobe ou desce com a tampa
    cabe = t <= 3.0 + E.FT - 0.15
    trava_ok = (cima + dz - M.VAO) >= 0.2 and (sobe - dz) >= 1.0
    o = all(E.CU_H0 + 0.3 <= h <= E.CU_H1 - 0.3 for h in (vp, vt)) and cabe and trava_ok and 3 * (3.0 - t) <= E.RECUO - 0.2
    ok_t &= o
    lin.append(f'Chapa de {t:.1f} mm: cunha da parede anda {av[0]:+.1f} mm e a da tampa {av[1]:+.1f} mm; trava ' + ('funciona' if trava_ok else 'FALHA') + (' → serve' if o else ' → NÃO serve'))
for t in (2.8, 3.2):                                             # a cunha da dobradiça anda: não pode bater na parede nem nos dentes
    anda = 3 * (t - 3.0) / (E.CU_H1 - E.CU_H0) * E.CU_L
    for c in E.cunhas_dobradica():
        cc = c.translate([anda, 0, 0])
        bate = v(cc, PAR['parede esquerda']) > 0.01 or any(v(cc, P(M.a_garra_ang(a))) > 0.01 for a in range(0, 61, 3))
        ok_t &= not bate
    lin.append(f'Cunha da dobradiça com chapa de {t:.1f} mm: ' + ('BATE' if bate else 'não encosta na parede nem nos dentes'))
lin.append('Medir a chapa antes de cortar. Fora de 2,8 a 3,2 mm, não cortar')
teste('Espessura do MDF: de 2,8 a 3,2 mm', ok_t, lin, 'pior')

# ---------- 5. pior caso ----------
def maior(m, d=0.6):
    b = m.bounding_box()
    c = np.array([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2])
    s = [(b[3] - b[0] + d) / (b[3] - b[0]), (b[4] - b[1] + d) / (b[4] - b[1]), (b[5] - b[2] + d) / (b[5] - b[2])]
    return m.translate((-c).tolist()).scale(s).translate(c.tolist())


est = {'caixa': C.caixa(), 'prateleira': C.prateleira(), 'batentes': C.batentes_pb(), 'suporte do expansor': C.suporte_expansor(),
       'tampa': C.a_tampa(), 'base do servo': P(M.a_base_mecanismo()),
       'dobradiça': P(M.a_dobradica()), 'lingueta travada': P(M.a_lingueta(0)), 'garra fechada': P(M.a_garra_ang(0)), **C.travas()}
compradas = {'Power bank': KD.power_bank(), 'ESP32 no expansor': KD.esp32_expansor(), 'Servo SG90': MQ.servo,
             'Chave fim de curso': K.A_estaticas(), 'Semáforo': MQ.L.semaforo(MQ.TZ_A + E.SEM_ALT), 'Receptor Qi': KD.receptor_qi()}
lin, ok_p = [], True
LIBERA = {('Servo SG90', 'base do servo'), ('Chave fim de curso', 'base do servo'), ('ESP32 no expansor', 'suporte do expansor'),
          ('Semáforo', 'suporte do semáforo'), ('Chave fim de curso', 'suporte da chave'), ('Receptor Qi', 'caixa'), ('Power bank', 'batentes')}
for n, ps in compradas.items():
    m = maior(uniao([mm for _, mm in ps]))
    bate = [e for e, me in est.items() if (n, e) not in LIBERA and v(m, me) > 0.05]
    ok_p &= not bate
    lin.append(f'{n} 0,6 mm maior: ' + ('cabe' if not bate else 'BATE em ' + ', '.join(bate)))
lin.append('Encaixes justos de propósito (servo no berço, chave nas abas, expansor no suporte, power bank nos batentes) estão nas folgas acima')
teste('Pior caso: peças compradas 0,6 mm maiores', ok_p, lin, 'pior')

# ---------- 6. laser: relê o DXF gravado e compara com o desenho ----------
import ezdxf
from ezdxf import bbox as _bb
lin, ok_l = [], True
for arq, chs in (('0_TESTE_cortar_primeiro', E.teste_laser()), ('1_tampas_3_chapas', E.tampas()), ('2_prateleira_e_fundo', [E.prateleira(), E.fundo()]), ('3_paredes', E.paredes())):
    doc = ezdxf.readfile(os.path.join(AQUI, '..', 'IMPRIMIR', 'A', 'MDF_laser', arq + '.dxf'))
    ms = doc.modelspace()
    ext = _bb.extents(ms).size
    n_esp = sum(len(c.forma.to_polygons()) + len(c.furos) for c in chs)
    pols, circs, W, A, pos = E.folha(chs, 260.0)
    o = len(ms) == n_esp and abs(ext.x - (W - 10)) < 0.01 and abs(ext.y - (A - 10)) < 0.01 and all(e.closed for e in ms.query('LWPOLYLINE')) and doc.header.get('$INSUNITS', 0) == 4
    o &= all(len(c.forma.decompose()) == 1 for c in chs)         # cada chapa é um pedaço só
    ok_l &= o
    lin.append(f'{arq}.dxf: {ext.x:.1f} × {ext.y:.1f} mm, {len(ms)} cortes fechados, em mm, {len(chs)} chapas' + ('' if o else ' → PROBLEMA'))
teste('Arquivos do laser (DXF relido)', ok_l, lin, 'impressao')

# ---------- 7. impressão ----------
lin, ok_i = [], True
for f in sorted(glob.glob(os.path.join(AQUI, '..', 'IMPRIMIR', 'A', 'PLA', '*', '*.stl'))):
    t = trimesh.load(f)
    nome = os.path.relpath(f, os.path.join(AQUI, '..', 'IMPRIMIR', 'A', 'PLA')).replace('\\', '/')
    cabe = t.bounds[0][0] >= 0 and t.bounds[0][1] >= 0 and t.bounds[1][0] <= 220 and t.bounds[1][1] <= 220 and t.extents[2] <= 250
    o = cabe and t.is_watertight
    ok_i &= o
    lin.append(f'{nome}: {t.extents[0]:.0f} × {t.extents[1]:.0f} × {t.extents[2]:.0f} mm, ' + ('cabe na mesa, malha fechada' if o else 'PROBLEMA'))
for f in sorted(glob.glob(os.path.join(AQUI, 'stl_v3', 'A*.stl')) + glob.glob(os.path.join(AQUI, 'stl_v3', 'C*.stl'))):
    t = trimesh.load(f)
    nb = len(t.split(only_watertight=False))
    n = os.path.splitext(os.path.basename(f))[0]
    esperado = int(n.split('_x')[-1]) if '_x' in n else (12 if n == 'C1_calcos_servo' else 1)
    if nb != esperado:
        ok_i = False
        lin.append(f'{n}: {nb} pedaços (esperado {esperado})')
lin.append('Cada peça sai inteira (um pedaço só por peça)')
teste('Arquivos de impressão', ok_i, lin, 'impressao')

json.dump({'testes': testes}, open(os.path.join(AQUI, 'verificacao.json'), 'w', encoding='utf-8'), ensure_ascii=False)
md = ['# Verificação automática da versão A', '', 'Gerado por `prototipo/impressao-3d/verificar.py`. Rodar de novo depois de qualquer mudança.', '']
for t in testes:
    md.append(f"## {'✅' if t['ok'] else '❌'} {t['titulo']}")
    md.append('')
    md += [f'- {l}' for l in t['linhas']]
    md.append('')
io.open(os.path.join(AQUI, '..', 'IMPRIMIR', 'A', 'VERIFICACAO.md'), 'w', encoding='utf-8').write('\n'.join(md))
print('\nTOTAL:', sum(t['ok'] for t in testes), 'de', len(testes), 'testes passaram')
