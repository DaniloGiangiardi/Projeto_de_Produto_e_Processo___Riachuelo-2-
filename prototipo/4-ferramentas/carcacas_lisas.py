"""Duas versões de carcaça 100% LISAS por fora (sem espigas salientes e sem cunhas externas):

1) ../9-historico/carcacas_descartadas/A_lisa_cola/
   - Paredes + fundo + prateleira: encaixe dedo rente (3 mm) colado com cola branca PVA (madeira).
   - Tampa (3 chapas = 9 mm): 100% lisa e removível, presa por 4 pinos cônicos baixinhos (1,2 mm)
     em 4 cantoneiras internas de PLA coladas no topo das paredes.

2) ../9-historico/carcacas_descartadas/A_lisa_encaixe/
   - Paredes + fundo + prateleira + tampa: encaixe dedo rente, ZERO cola e ZERO parafuso.
   - 4 colunas internas de PLA nos cantos internos travam as paredes e a tampa com pinos cônicos
     rentes (cabeça de 1,2 mm). Tudo desmontável puxando os pinos.

As duas versões usam o MESMO mecanismo interno, eletrônica, garra, dobradiça e suportes de ../9-historico/v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes/.
Rodar: python carcacas_lisas.py
"""
import io, os
import numpy as np
import trimesh
import ezdxf
import caminhos
from manifold3d import Manifold, CrossSection
import tagandgo_v2 as M
import tagandgo_v3 as C
import caixa_encaixe as E
import chave as K
import comprados_detalhados as KD
import maquete_v3_detalhada as MQ
from tagandgo_v2 import MDF as T, cubo, cil, cil_x, uniao

AQUI = os.path.dirname(os.path.abspath(__file__))
LX, LY, H = C.LX, C.LY, C.H
FT, FW = 0.25, 0.20                                # folga justa para encaixe dedo rente (MDF 2,8-3,2 mm)
ABA = 14.0
PE = E.PE
PE_X = E.PE_X
D_FURO_MDF = 4.8                                   # furo do pino cônico no MDF (laser abre 0,1-0,25)
D_FURO_PLA = 4.9                                   # furo no PLA onde o pino cônico (4,7 -> 5,3) crava firme
D_PASSA_PLA = 6.0
D_M3_MDF = 3.4                                     # furo passante M3 no MDF
D_M3_PILOTO = 2.7                                  # furo piloto no PLA para parafuso de metal M3 abrir rosca firme (sem porca)

# 4 pontos livres no topo para travar a tampa lisa por dentro (verificados sem colisão)
# (nome, x0, y0, x1, y1, px, py)
PONTOS_TAMPA = [
    ('frente-centro', 135.0, 0.2, 144.0, 9.2, 139.5, 4.7),
    ('frente-dir',    214.8, 0.2, 223.8, 9.2, 219.3, 4.7),
    ('tras-esq',        0.2, 76.8,  9.2, 85.8,  4.7, 81.3),
    ('tras-dir',      215.2, 76.8, 223.8, 85.8, 219.5, 81.3),
]

# 4 colunas internas para o modelo 100% encaixe sem cola (z0..z1)
# Em frente-esq, a coluna para em z=54 para deixar espaço livre para a cunha da dobradiça;
# o 4o pino da tampa usa o bloquinho 'frente-centro' preso na parede da frente por 2 pinos laterais.
COLUNAS_ENCAIXE = [
    ('col_FL',   0.2,  0.2,   9.2,  9.2, C.ZS + 0.2, 54.0, (4.7, 4.7)),
    ('col_FR', 214.8,  0.2, 223.8,  9.2, C.ZS + 0.2, H,    (219.3, 4.7)),
    ('col_BL',   0.2, 76.8,   9.2, 85.8, C.ZS + 0.2, H,    (4.7, 81.3)),
    ('col_BR', 215.2, 76.8, 223.8, 85.8, C.ZS + 0.2, H,    (219.5, 81.3)),
]
Z_PINOS_LAT = [31.0, 47.0]                         # altura dos pinos laterais nas paredes longas (modelo encaixe)

ret = E.ret


def pino_rente(comp_cone=6.5):
    """Pino cônico de perfil baixo (cabeça 1,2 mm, Ø7,5 mm): fica quase rente à face externa do MDF."""
    # Imprime de cabeça para baixo (base larga na mesa)
    # Cabeça: 0..1.2 (Ø7.5), trecho reto no MDF: 1.2..3.5 (Ø4.95), cone de aperto no PLA: 3.5..3.5+comp_cone (Ø5.25 -> 4.65)
    return (cil(0, 0, 0, 1.2, 7.5)
            + cil(0, 0, 1.1, 3.5, 4.95)
            + Manifold.cylinder(comp_cone, 5.25 / 2, 4.65 / 2, 48).translate([0, 0, 3.5]))


def pino_tampa_longo():
    """Pino cônico para atravessar as 3 chapas da tampa (9 mm) e cravar 5 mm na cantoneira interna de PLA."""
    return (cil(0, 0, 0, 1.2, 7.8)
            + cil(0, 0, 1.1, 10.2, 4.85)
            + Manifold.cylinder(5.2, 5.25 / 2, 4.65 / 2, 48).translate([0, 0, 10.2]))


def fundo_liso():
    """Fundo rente com abas de 3 mm (não passam para fora das paredes)."""
    return E.fundo()


def prateleira_lisa(d_furo=D_FURO_MDF):
    """Mesma prateleira (mesmos furos do ESP32, servo e chave) com abas rentes."""
    rs = [C.FURO_CABO, C.furo_servo_A()]
    return E.fundo_ou_prateleira('Prateleira', C.Z_PRAT, E.ABA_LONGA_PRAT, rs, [(x, y, d_furo) for x, y in E.PINO_A1 + E.PINO_C7 + E.PINO_CH])


def parede_longa_lisa(lado, furos_lat=None, d_furo=D_FURO_MDF):
    """Parede longa 100% lisa: x de -T a LX+T (rente às paredes curtas), z até H (sem espigas acima da tampa)."""
    f = ret(-T, -T, LX + T, H) + ret(-T, -T - PE, PE_X[0], 0) + ret(PE_X[1], -T - PE, LX + T, 0)
    for r in E.rasgos_abas(E.ABA_LONGA_FUNDO, -T - FT / 2) + E.rasgos_abas(E.ABA_LONGA_PRAT, C.Z_PRAT):
        f = f - r
    # Encaixe dedo rente com as paredes curtas (abas da parede curta têm 3 mm e param rentes à face externa)
    for x in (-T, LX):
        for z in E.ESP_Z:
            f = f - ret(x - 0.1, z - FW / 2, x + T + 0.1, z + ABA + FW / 2)
    if lado == 1:
        b = C.FURO_BOTAO
        f = f - ret(b[0], b[2], b[1], b[3])
    y = -T if lado == 0 else LY
    fs = [(x, z, d_furo) for x, z in (furos_lat or [])]
    return E.Chapa('Parede longa 1 (frente, lisa)' if lado == 0 else 'Parede longa 2 (trás, lisa, com furo botão)',
                   f, fs, lambda m: m.rotate([90, 0, 0]).translate([0, y + T, 0]))


def parede_curta_lisa(lado, furos_lat=None, d_furo=D_FURO_MDF):
    """Parede curta 100% lisa: abas laterais param em -T e LY+T (rentes às faces externas das paredes longas)."""
    f = ret(0, -T - PE, LY, H)
    for z in E.ESP_Z:
        f = f + ret(-T, z, LY + T, z + ABA)        # abas rentes (não saem para fora!)
    for r in E.rasgos_abas(E.ABA_CURTA, -T - FT / 2) + E.rasgos_abas(E.ABA_CURTA, C.Z_PRAT):
        f = f - r
    if lado == 0:
        u = C.FURO_USB
        f = f - ret(u[0], u[2], u[1], u[3])
    x = -T if lado == 0 else LX
    fs = [(y, z, d_furo) for y, z in (furos_lat or [])]
    return E.Chapa('Parede curta 1 (esquerda, lisa, com furo USB)' if lado == 0 else 'Parede curta 2 (direita, lisa)',
                   f, fs, lambda m: m.rotate([90, 0, 90]).translate([x, 0, 0]))


def base_tampa_lisa():
    """Tampa 100% lisa e rente às paredes (230 x 92 mm): sem abas nem rasgos de espiga."""
    f = ret(-T, -T, LX + T, LY + T)
    for r in E.rasgos_pes_dobradica() + [C.SEM_RASGO]:
        f = f - ret(*r)
    return f


def tampas_lisas(d_furo=D_FURO_MDF):
    """3 chapas da tampa lisa, com os 4 furos discretos de canto + furos do semáforo."""
    out = []
    nomes = ['Tampa 1 (de cima, lisa)', 'Tampa 2 (do meio, lisa)', 'Tampa 3 (de baixo, lisa)']
    furos_tampa = [(x, y, d_furo) for x, y in E.PINO_SEM] + [(px, py, d_furo) for _, _, _, _, _, px, py in PONTOS_TAMPA]
    for k, (z0, z1, rs, _) in enumerate(C.a_furos_global()):
        f = base_tampa_lisa()
        for r in rs:
            f = f - ret(*[float(v) for v in r])
        out.append(E.Chapa(nomes[k], f, furos_tampa, lambda m, z=z0: m.translate([0, 0, z])))
    return out


def cantoneira_cola(x0, y0, x1, y1, px, py):
    """Bloquinho interno de PLA (9 x 9 x 12 mm) colado no topo interno da parede para receber o pino da tampa."""
    return cubo(x0, y0, H - 12.0, x1, y1, H) - cil(px, py, H - 9.0, H + 1.0, D_FURO_PLA)


def coluna_encaixe(x0, y0, x1, y1, z0, z1, px, py, com_furo_topo=True, d_piloto=D_FURO_PLA):
    """Coluna interna de canto: recebe pinos cônicos ou parafusos M3 (furo piloto 2,7 mm) nas paredes e na tampa."""
    m = cubo(x0, y0, z0, x1, y1, z1)
    if com_furo_topo:
        m = m - cil(px, py, z1 - 9.0, z1 + 1.0, d_piloto)
    cy = 0.0 if y0 < 10 else LY
    for zl in Z_PINOS_LAT:
        if z0 + 4.0 < zl < z1 - 4.0:
            y_dir = (y0 - 1, y0 + 7.5) if cy == 0.0 else (y1 - 7.5, y1 + 1)
            m = m - cil(0, 0, y_dir[0], y_dir[1], d_piloto).rotate([-90, 0, 0]).translate([px, 0, zl])
    cx = 0.0 if x0 < 10 else LX
    for zl in Z_PINOS_LAT:
        if z0 + 4.0 < zl < z1 - 4.0:
            x_dir = (x0 - 1, x0 + 7.5) if cx == 0.0 else (x1 - 7.5, x1 + 1)
            m = m - cil_x(py, zl, x_dir[0], x_dir[1], d_piloto)
    return m


def bloco_frente_centro_encaixe(d_piloto=D_FURO_PLA):
    """Bloquinho do 4o ponto da tampa (em x=135..144, y=0.2..9.2, z=56.5..68.5), preso na parede da frente."""
    _, x0, y0, x1, y1, px, py = PONTOS_TAMPA[0]
    m = cubo(x0, y0, H - 12.0, x1, y1, H)
    m = m - cil(px, py, H - 8.5, H + 1.0, d_piloto)
    m = m - cil(0, 0, y0 - 1, y0 + 7.5, d_piloto).rotate([-90, 0, 0]).translate([px, 0, H - 6.0])
    return m


def salvar_stl(ms, caminho):
    """Arruma uma lista de sólidos na mesa da Ender (220x220) e salva STL verificado."""
    parts = []
    for m in ms:
        k = m.to_mesh()
        t = trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts))
        t.merge_vertices()
        t.apply_translation(-t.bounds[0])
        assert t.is_watertight, f'Malha aberta em {caminho}'
        parts.append(t)
    parts.sort(key=lambda t: -t.extents[1])
    x = y = linha = 0.0
    out = []
    for t in parts:
        if x + t.extents[0] > 195:
            x, y, linha = 0.0, y + linha + 6.0, 0.0
        t.apply_translation([x, y, 0])
        out.append(t)
        x += t.extents[0] + 6.0
        linha = max(linha, t.extents[1])
    tot = trimesh.util.concatenate(out)
    tot.apply_translation([110 - (tot.bounds[0][0] + tot.bounds[1][0]) / 2,
                           110 - (tot.bounds[0][1] + tot.bounds[1][1]) / 2, 0])
    assert tot.bounds[0][0] >= 5 and tot.bounds[1][0] <= 215 and tot.bounds[0][1] >= 5 and tot.bounds[1][1] <= 215
    assert tot.is_watertight
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    tot.export(caminho)
    print(f'  STL {os.path.basename(caminho):44s} {tot.extents[0]:5.1f} x {tot.extents[1]:5.1f} x {tot.extents[2]:4.1f} mm  ok ({len(parts)} pecas)')


def checar_dxf(caminho, chapas):
    doc = ezdxf.readfile(caminho + '.dxf')
    ms = doc.modelspace()
    assert doc.header.get('$INSUNITS', 0) == 4
    assert all(e.closed for e in ms.query('LWPOLYLINE'))
    assert all(len(c.forma.decompose()) == 1 for c in chapas)


def exportar_modelo(pasta, paredes, tampas, extra_stls, leia_me, d_prat=D_FURO_MDF):
    laser_dir = os.path.join(pasta, 'MDF_laser')
    pla_dir = os.path.join(pasta, 'PLA_extra')
    os.makedirs(laser_dir, exist_ok=True)
    os.makedirs(pla_dir, exist_ok=True)
    for nome, chs in (('1_tampas_3_chapas', tampas),
                      ('2_prateleira_e_fundo', [prateleira_lisa(d_prat), fundo_liso()]),
                      ('3_paredes', paredes)):
        p = os.path.join(laser_dir, nome)
        E.exportar(chs, p, 260.0)
        checar_dxf(p, chs)
    for stl_nome, ms in extra_stls:
        salvar_stl(ms, os.path.join(pla_dir, stl_nome))
    io.open(os.path.join(pasta, 'LEIA-ME.md'), 'w', encoding='utf-8').write(leia_me)


def checar_colisoes(nome_modelo, pecas_novas):
    P = C.P
    v = lambda a, b: (a ^ b).volume()
    obs = {
        'prateleira': C.prateleira(), 'batentes': C.batentes_pb(), 'suporte_expansor': C.suporte_expansor(),
        'base_servo': P(M.a_base_mecanismo()), 'dobradica': P(M.a_dobradica()),
        'garra_0': P(M.a_garra_ang(0)), 'garra_60': P(M.a_garra_ang(60)),
        'power_bank': uniao([m for _, m in KD.power_bank()]), 'esp32': uniao([m for _, m in KD.esp32_expansor()]),
        'servo': uniao([m for _, m in MQ.servo]), 'chave': uniao([m for _, m in K.A_estaticas()]),
        'cabo_usb': uniao([m for _, m in MQ.L.cabo_usb()]), 'capacitor': uniao([m for _, m in MQ.L.capacitor()]),
        'servo_cabo': uniao([m for _, m in MQ.L.servo_cabo()]),
        'sem_fios': uniao([m for _, m in MQ.L.semaforo_fios(MQ.TZ_A + E.SEM_ALT)]),
        'chave_fios': uniao([m for _, m in MQ.L.chave_a_fios()]),
        **{k: m for k, m in C.travas().items() if 'cunha da parede' not in k and 'cunha da tampa' not in k}
    }
    erros = []
    for pn, pm in pecas_novas.items():
        for on, om in obs.items():
            vol = v(pm, om)
            if vol > 0.05:
                erros.append(f'{pn} x {on} = {vol:.2f} mm3')
    print(f'Colisoes [{nome_modelo}]:', 'NENHUMA!' if not erros else erros)
    assert not erros, f'Colisao em {nome_modelo}: {erros}'


if __name__ == '__main__':
    tampas = tampas_lisas()

    # ==================== MODELO 1: LISA COM COLA PVA ====================
    print('\n=== MODELO 1: A_lisa_cola (100% lisa por fora, cola PVA nas paredes + 4 pinos na tampa) ===')
    cantoneiras = {n: cantoneira_cola(x0, y0, x1, y1, px, py) for n, x0, y0, x1, y1, px, py in PONTOS_TAMPA}
    checar_colisoes('A_lisa_cola', cantoneiras)
    paredes_cola = [parede_longa_lisa(0), parede_longa_lisa(1), parede_curta_lisa(0), parede_curta_lisa(1)]
    stls_cola = [
        ('mesa_lisa_cola_cantoneiras_e_pinos.stl',
         list(cantoneiras.values()) + [pino_tampa_longo() for _ in range(6)]),
    ]
    leia_cola = """# Modelo 1 — Carcaça 100% Lisa com Cola Branca (PVA) + Tampa Removível

**Visual externo:** caixa retangular limpa (`230 × 92 × 80,5 mm`), **sem nenhuma espiga saindo para fora e sem cunhas externas**.

## O que usar da pasta principal (`../../v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes/`)
- Todo o mecanismo interno, suportes, garra, dobradiça e pinos são **idênticos** aos de `../../v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes/`:
  - Imprima normalmente os Lotes **1, 2, 3, 4, 6 e 7** de `../../v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes/`.
  - Do Lote 5 (cunhas), você só precisa de **2 cunhas** (para a dobradiça escondida por baixo da tampa).

## O que muda neste modelo
- **Laser (`MDF_laser/`):** corte os 3 arquivos desta pasta em MDF `3 mm` (`2,8` a `3,2 mm`).
- **PLA extra (`PLA_extra/mesa_lisa_cola_cantoneiras_e_pinos.stl`):** 4 bloquinhos internos de canto + 6 pinos cônicos baixinhos para a tampa (4 usados + 2 reserva). Sem suporte, 20% preenchimento.

## Montagem resumida
1. Encaixe fundo + batentes + power bank + prateleira + 4 paredes (encaixes dedo rentes) e passe **cola branca de madeira (PVA)** por dentro das quinas. Deixe secar ~30 min.
2. Cole os **4 bloquinhos de PLA** no topo interno das paredes (alinhados com os 4 furos da tampa).
3. Monte ESP32, servo, chave e fios normalmente (mesmo passo a passo de `../../v3_versao_A_MDF_e_PLA/2-fabricacao/montagem.md`).
4. Feche a tampa lisa de 3 chapas e trave empurrando os **4 pinos cônicos rentes** pelos 4 furos da tampa — ela continua 100% removível puxando os pinos!
"""
    exportar_modelo(caminhos.LISA_COLA, paredes_cola, tampas, stls_cola, leia_cola)

    # ==================== MODELO 2: LISA POR ENCAIXE SEM COLA ====================
    print('\n=== MODELO 2: A_lisa_encaixe (100% lisa por fora, ZERO cola, colunas internas + pinos rentes) ===')
    colunas = {}
    for nm, x0, y0, x1, y1, z0, z1, (px, py) in COLUNAS_ENCAIXE:
        colunas[nm] = coluna_encaixe(x0, y0, x1, y1, z0, z1, px, py, com_furo_topo=(nm != 'col_FL'))
    colunas['bloco_frente_centro'] = bloco_frente_centro_encaixe()
    checar_colisoes('A_lisa_encaixe', colunas)

    # Furos discretos nas paredes para travar as colunas internas sem cola
    furos_frente = [(4.7, z) for z in Z_PINOS_LAT] + [(219.3, z) for z in Z_PINOS_LAT] + [(139.5, H - 6.0)]
    furos_tras = [(4.7, z) for z in Z_PINOS_LAT] + [(219.5, z) for z in Z_PINOS_LAT]
    furos_esq = [(4.7, z) for z in Z_PINOS_LAT] + [(81.3, z) for z in Z_PINOS_LAT]
    furos_dir = [(4.7, z) for z in Z_PINOS_LAT] + [(81.3, z) for z in Z_PINOS_LAT]
    paredes_enc = [
        parede_longa_lisa(0, furos_frente),
        parede_longa_lisa(1, furos_tras),
        parede_curta_lisa(0, furos_esq),
        parede_curta_lisa(1, furos_dir),
    ]
    # 17 pinos laterais usados (+ 4 reserva = 21) + 4 pinos longos da tampa (+ 2 reserva = 6)
    stls_enc = [
        ('mesa_lisa_encaixe_colunas.stl', list(colunas.values())),
        ('mesa_lisa_encaixe_pinos_rentes.stl', [pino_rente() for _ in range(21)] + [pino_tampa_longo() for _ in range(6)]),
    ]
    leia_enc = """# Modelo 2 — Carcaça 100% Lisa por Encaixe (ZERO cola, ZERO parafuso, ZERO cunha externa)

**Visual externo:** caixa retangular limpa (`230 × 92 × 80,5 mm`), **sem espigas salientes e sem cunhas vermelhas** — apenas cabeças redondas baixinhas (`1,2 mm`) dos pinos cônicos rentes nos cantos.

## O que usar da pasta principal (`../../v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes/`)
- Todo o mecanismo interno, suportes, garra, dobradiça e pinos são **idênticos** aos de `../../v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes/`:
  - Imprima normalmente os Lotes **1, 2, 3, 4, 6 e 7** de `../../v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes/`.
  - Do Lote 5 (cunhas), você só precisa de **2 cunhas** (para a dobradiça escondida por baixo da tampa).

## O que muda neste modelo
- **Laser (`MDF_laser/`):** corte os 3 arquivos desta pasta em MDF `3 mm` (`2,8` a `3,2 mm`).
- **PLA extra (`PLA_extra/`):**
  - `mesa_lisa_encaixe_colunas.stl`: 4 colunas de canto internas + 1 bloquinho superior frontal (sem suporte, 25% preenchimento).
  - `mesa_lisa_encaixe_pinos_rentes.stl`: 21 pinos cônicos laterais baixinhos (17 usados + 4 reserva) + 6 pinos cônicos da tampa (4 usados + 2 reserva). Sem suporte, 20% preenchimento.

## Montagem resumida (100% desmontável, sem cola)
1. Encaixe fundo + batentes + power bank + prateleira + 4 paredes (encaixes dedo rentes).
2. Posicione as **4 colunas internas** nos 4 cantos acima da prateleira (a mais curta vai no canto frente-esquerda, abaixo da dobradiça) e o bloquinho superior em `x=139,5 mm` na parede da frente.
3. Empurre os **17 pinos cônicos laterais** pelos furos externos das paredes — eles cravam nas colunas internas e travam as 4 paredes sem cola!
4. Monte ESP32, servo, chave e fios normalmente.
5. Desça a tampa lisa de 3 chapas e trave com os **4 pinos cônicos longos** por cima.
"""
    exportar_modelo(caminhos.LISA_ENCAIXE, paredes_enc, tampas, stls_enc, leia_enc)

    # ==================== MODELO 3: 100% PARAFUSADA COM M3 REAL ====================
    print('\n=== MODELO 3: A_parafuso_M3 (100% lisa, tudo apertado com chave de fenda + parafuso M3 real!) ===')
    colunas_m3 = {}
    for nm, x0, y0, x1, y1, z0, z1, (px, py) in COLUNAS_ENCAIXE:
        colunas_m3[nm] = coluna_encaixe(x0, y0, x1, y1, z0, z1, px, py, com_furo_topo=(nm != 'col_FL'), d_piloto=D_M3_PILOTO)
    colunas_m3['bloco_frente_centro'] = bloco_frente_centro_encaixe(d_piloto=D_M3_PILOTO)
    checar_colisoes('A_parafuso_M3', colunas_m3)
    tampas_m3 = tampas_lisas(d_furo=D_M3_MDF)
    # Semáforo na tampa continua com furos Ø4,8 mm para os pinos C9/C14 do Lote 4; os 4 cantos da tampa são Ø3,4 mm (M3)
    for ch in tampas_m3:
        ch.furos = [(x, y, D_FURO_MDF) for x, y in E.PINO_SEM] + [(px, py, D_M3_MDF) for _, _, _, _, _, px, py in PONTOS_TAMPA]
    paredes_m3 = [
        parede_longa_lisa(0, furos_frente, d_furo=D_M3_MDF),
        parede_longa_lisa(1, furos_tras, d_furo=D_M3_MDF),
        parede_curta_lisa(0, furos_esq, d_furo=D_M3_MDF),
        parede_curta_lisa(1, furos_dir, d_furo=D_M3_MDF),
    ]
    # Arruelas de PLA opcionais (Ø10mm, furo Ø3,4mm) para travar ESP32 e semáforo por cima com M3 sem danificar a placa
    arruela_m3 = cil(0, 0, 0, 2.0, 12.0) - cil(0, 0, -1, 3, D_M3_MDF)
    stls_m3 = [
        ('mesa_M3_colunas_e_arruelas.stl', list(colunas_m3.values()) + [arruela_m3 for _ in range(12)]),
    ]
    leia_m3 = """# Modelo 3 — Carcaça 100% Lisa com Parafusos M3 Reais (zero dor de cabeça!)

**Visual externo:** caixa retangular limpa (`230 × 92 × 80,5 mm`), **sem cunhas externas e sem cola**. Toda a carcaça e a tampa são apertadas com **uma chave de fenda / Phillips** e parafusos de metal M3 comuns — e na prateleira continuam os pinos cônicos `C9`/`C14` porque **não passam por baixo da prateleira (não encostam nem arranham o power bank!)**.

## Lista única de parafusos M3 (qualquer loja de ferragens / lab)
- **17× Parafuso M3 × 10 mm** (laterais da caixa, abrindo rosca direto nas 4 colunas internas de PLA — sem porca!).
- **4× Parafuso M3 × 16 mm** (4 cantos da tampa, abrindo rosca direto nas colunas de PLA — abre e fecha em segundos!).
- **3× Mini-parafusos do servo MG90S** (já vêm no saquinho do servo).

## O que imprimir / cortar
- **Laser (`MDF_laser/`):** corte os 3 arquivos desta pasta em MDF `3 mm` (`2,8` a `3,2 mm`). Paredes e tampa já vêm com furos **`Ø3,4 mm`** (passante M3); a prateleira mantém **`Ø4,8 mm`** para os pinos `C9`/`C14` (zero saliência embaixo, 100% seguro sobre o power bank).
- **PLA extra (`PLA_extra/mesa_M3_colunas.stl`):** 4 colunas internas de canto + 1 bloquinho frontal (furo piloto **`Ø2,7 mm`** para o parafuso M3 abrir rosca firme direto no PLA, sem porca!). Imprimir com **4 paredes e 25% preenchimento**, sem suporte.
- **Mecanismo interno (`../mecanismo_PLA/lotes/`):** use os Lotes **1, 2, 3, 4, 6 e 7** + apenas **2 cunhas** do Lote 5 (escondidas embaixo da tampa, na dobradiça).
"""
    exportar_modelo(caminhos.CARCACA_M3, paredes_m3, tampas_m3, [('mesa_M3_colunas.stl', list(colunas_m3.values()))], leia_m3, d_prat=D_FURO_MDF)

    # ==================== PREVIEW 3D INTERATIVO ====================
    import base64, json
    P = C.P

    def pack(m):
        k = m.to_mesh()
        vv = np.round(np.asarray(k.vert_properties)[:, :3] * 20).astype(np.int16)
        return {'v': base64.b64encode(vv.tobytes()).decode(), 'f': base64.b64encode(np.asarray(k.tri_verts).astype(np.uint32).tobytes()).decode()}

    def parte(nome, cor, m, casca=False):
        return {'nome': nome, 'cor': cor, 'casca': casca, **pack(m)}

    internos = [
        parte('Prateleira (MDF)', '#b08d5e', C.prateleira(), True),
        parte('Power bank ELG', '#111827', uniao([m for _, m in KD.power_bank()])),
        parte('ESP32 + Expansor', '#1e3a8a', uniao([m for _, m in KD.esp32_expansor()])),
        parte('Suporte ESP32 (C7)', '#a16207', C.suporte_expansor()),
        parte('Servo MG90S', '#1d4ed8', uniao([m for _, m in MQ.servo])),
        parte('Base servo e trilho (A1)', '#ea580c', P(M.a_base_mecanismo())),
        parte('Lingueta + Biela', '#f59e0b', P(M.a_lingueta(0) + M.a_braco(M.ANG_TRAVA))),
        parte('Chave YL-99 + Suporte C13', '#0ea5e9', uniao([m for _, m in K.A_estaticas()]) + P(K.suporte())),
        parte('Garra com dentes (A4)', '#db2777', P(M.a_garra_ang(0))),
        parte('Dobradiça (A5)', '#be185d', P(M.a_dobradica())),
        parte('Semáforo + Trilho C10', '#16a34a', uniao([m for _, m in MQ.L.semaforo(MQ.TZ_A + E.SEM_ALT)]) + E.suporte_semaforo()),
    ]
    tz = C.H + M.CAMADAS_A * M.MDF
    p_cola_m = uniao([c.solido() for c in paredes_cola + [fundo_liso()]])
    t_lisa_m = uniao([c.solido() for c in tampas])
    pinos_tampa_m = uniao([pino_tampa_longo().rotate([180, 0, 0]).translate([px, py, tz + 1.2]) for _, _, _, _, _, px, py in PONTOS_TAMPA])
    m_cola = internos + [
        parte('Caixa lisa (MDF cola PVA)', '#c8a77a', p_cola_m, True),
        parte('Tampa lisa (3 chapas MDF)', '#d9bc8c', t_lisa_m, True),
        parte('4 bloquinhos internos (PLA)', '#0284c7', uniao(list(cantoneiras.values()))),
        parte('4 pinos rentes da tampa (PLA)', '#111827', pinos_tampa_m),
    ]
    p_enc_m = uniao([c.solido() for c in paredes_enc + [fundo_liso()]])
    pinos_lat = []
    for px, pz in furos_frente:
        pinos_lat.append(pino_rente().rotate([-90, 0, 0]).translate([px, -M.MDF - 1.2, pz]))
    for px, pz in furos_tras:
        pinos_lat.append(pino_rente().rotate([90, 0, 0]).translate([px, C.LY + M.MDF + 1.2, pz]))
    for py, pz in furos_esq:
        pinos_lat.append(pino_rente().rotate([0, 90, 0]).translate([-M.MDF - 1.2, py, pz]))
    for py, pz in furos_dir:
        pinos_lat.append(pino_rente().rotate([0, -90, 0]).translate([C.LX + M.MDF + 1.2, py, pz]))
    m_encaixe = internos + [
        parte('Caixa lisa (MDF encaixe)', '#c8a77a', p_enc_m, True),
        parte('Tampa lisa (3 chapas MDF)', '#d9bc8c', t_lisa_m, True),
        parte('4 colunas + bloco interno (PLA)', '#0284c7', uniao(list(colunas.values()))),
        parte('Pinos cônicos rentes (PLA)', '#111827', uniao(pinos_lat + [pinos_tampa_m])),
    ]
    p_m3_m = uniao([c.solido() for c in paredes_m3 + [fundo_liso()]])
    t_m3_m = uniao([c.solido() for c in tampas_m3])
    paraf_m3_cab = cil(0, 0, 0, 1.8, 5.5) + cil(0, 0, 1.7, 10.0, 3.0)
    paraf_m3_tampa = cil(0, 0, 0, 1.8, 5.5) + cil(0, 0, 1.7, 16.0, 3.0)
    ps_m3 = [paraf_m3_tampa.rotate([180, 0, 0]).translate([px, py, tz + 1.8]) for _, _, _, _, _, px, py in PONTOS_TAMPA]
    for px, pz in furos_frente:
        ps_m3.append(paraf_m3_cab.rotate([-90, 0, 0]).translate([px, -M.MDF - 1.8, pz]))
    for px, pz in furos_tras:
        ps_m3.append(paraf_m3_cab.rotate([90, 0, 0]).translate([px, C.LY + M.MDF + 1.8, pz]))
    for py, pz in furos_esq:
        ps_m3.append(paraf_m3_cab.rotate([0, 90, 0]).translate([-M.MDF - 1.8, py, pz]))
    for py, pz in furos_dir:
        ps_m3.append(paraf_m3_cab.rotate([0, -90, 0]).translate([C.LX + M.MDF + 1.8, py, pz]))
    m_m3 = internos + [
        parte('Caixa lisa (MDF furos M3)', '#c8a77a', p_m3_m, True),
        parte('Tampa lisa (3 chapas MDF M3)', '#d9bc8c', t_m3_m, True),
        parte('4 colunas + bloco M3 (PLA piloto 2,7)', '#0284c7', uniao(list(colunas_m3.values()))),
        parte('Parafusos de metal M3', '#94a3b8', uniao(ps_m3)),
    ]
    data = {'centro': [C.LX / 2, C.LY / 2, C.H / 2], 'cola': m_cola, 'encaixe': m_encaixe, 'm3': m_m3}
    html = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Carcaças 100% Lisas — Comparação 3D</title>
<style>
:root{--bg:#0d1218;--panel:#161e27;--fg:#e4e9ef;--muted:#93a1b1;--line:#28323e;--accent:#f59e0b}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,sans-serif;overflow:hidden}
.wrap{display:grid;grid-template-rows:auto 1fr;height:100%}
header{padding:12px 16px;background:var(--panel);border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between}
h1{font-size:16px;margin:0} .sub{font-size:12.5px;color:var(--muted);margin:2px 0 0}
.btns{display:flex;gap:8px;flex-wrap:wrap}
button{font:inherit;padding:7px 13px;border-radius:8px;border:1px solid var(--line);background:#0d1218;color:var(--fg);cursor:pointer}
button[aria-pressed=true]{background:var(--accent);color:#1a1205;border-color:var(--accent);font-weight:600}
#stage{position:relative;width:100%;height:100%}
#stage canvas{display:block;width:100%;height:100%;cursor:grab}
.info{position:absolute;left:14px;bottom:14px;max-width:480px;background:rgba(22,30,39,.92);border:1px solid var(--line);border-radius:10px;padding:10px 14px;font-size:13px}
.info b{color:var(--accent)}
</style>
<div class="wrap">
<header>
  <div><h1>Carcaças 100% Lisas (sem espigas e sem cunhas externas)</h1><div class="sub">Arraste para girar 360° em qualquer ângulo · Scroll para zoom · Botão direito para mover</div></div>
  <div class="btns">
    <button id="b_m3" aria-pressed="true">★ 3 · Lisa com Parafusos M3 (recomendado)</button>
    <button id="b_cola" aria-pressed="false">1 · Lisa com Cola PVA + 4 pinos</button>
    <button id="b_enc" aria-pressed="false">2 · Lisa 100% Encaixe (sem cola)</button>
    <button id="b_transp" aria-pressed="false">MDF Transparente</button>
    <button id="b_orig" onclick="location.href='/maquete_v3.html'">↩ Voltar à simulação completa</button>
  </div>
</header>
<div id="stage"><div class="info" id="info"></div></div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>window.DATA=""" + json.dumps(data) + """;</script>
<script>
const stage=document.getElementById('stage'),info=document.getElementById('info');
const ren=new THREE.WebGLRenderer({antialias:true});ren.setPixelRatio(Math.min(devicePixelRatio,2));ren.setClearColor(0x111821);stage.appendChild(ren.domElement);
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(32,1,1,4000),ctl=new THREE.OrbitControls(cam,ren.domElement);
ctl.enableDamping=true;ctl.maxPolarAngle=Math.PI;ctl.minDistance=40;ctl.maxDistance=1200;ctl.screenSpacePanning=true;
scene.add(new THREE.AmbientLight(0xffffff,.65));
const dl=new THREE.DirectionalLight(0xffffff,.75);dl.position.set(220,320,260);scene.add(dl);
const dl2=new THREE.DirectionalLight(0xffffff,.35);dl2.position.set(-200,-120,-220);scene.add(dl2);
const root=new THREE.Group();root.rotation.x=-Math.PI/2;scene.add(root);
const C=window.DATA.centro;
let transp=false,matsCasca=[];
function dec(p){
  const vb=Uint8Array.from(atob(p.v),c=>c.charCodeAt(0)),vi=new Int16Array(vb.buffer);
  const pos=new Float32Array(vi.length);for(let i=0;i<vi.length;i++)pos[i]=vi[i]/20;
  const fb=Uint8Array.from(atob(p.f),c=>c.charCodeAt(0)),idx=new Uint32Array(fb.buffer);
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(new THREE.BufferAttribute(idx,1));g.computeVertexNormals();
  return g;
}
function show(k){
  while(root.children.length)root.remove(root.children[0]);matsCasca=[];
  const g=new THREE.Group();g.position.set(-C[0],-C[1],-C[2]);root.add(g);
  for(const p of window.DATA[k]){
    const m=new THREE.MeshStandardMaterial({color:p.cor,roughness:.55,metalness:.08,transparent:p.casca&&transp,opacity:(p.casca&&transp)?.22:1,depthWrite:!(p.casca&&transp)});
    if(p.casca)matsCasca.push(m);
    g.add(new THREE.Mesh(dec(p),m));
  }
  document.getElementById('b_m3').setAttribute('aria-pressed',k==='m3');
  document.getElementById('b_cola').setAttribute('aria-pressed',k==='cola');
  document.getElementById('b_enc').setAttribute('aria-pressed',k==='encaixe');
  info.innerHTML=k==='m3'
    ?'<b>Modelo 3 · Lisa com Parafusos M3 (A_parafuso_M3):</b> zero dor de cabeça! Parafusos reais M3×10 (laterais) e M3×16 (tampa) abrem rosca direto nas colunas internas de PLA (furo piloto 2,7 mm) com chave de fenda/Phillips — 100% lisa, rígida e desmontável!'
    :k==='cola'
    ?'<b>Modelo 1 · Lisa com Cola PVA (A_lisa_cola):</b> paredes e fundo 100% lisos colados por dentro com cola branca; tampa lisa e removível presa por <b>4 pinos pretos rentes</b> (1,2 mm) nos bloquinhos internos azuis.'
    :'<b>Modelo 2 · Lisa 100% Encaixe sem cola (A_lisa_encaixe):</b> ZERO cola e ZERO cunha externa. 4 colunas internas azuis nos cantos travam as paredes e a tampa com <b>pinos cônicos pretos rentes</b> (1,2 mm) — tudo desmontável!';
}
document.getElementById('b_m3').onclick=()=>show('m3');
document.getElementById('b_cola').onclick=()=>show('cola');
document.getElementById('b_enc').onclick=()=>show('encaixe');
document.getElementById('b_transp').onclick=()=>{
  transp=!transp;document.getElementById('b_transp').setAttribute('aria-pressed',transp);
  for(const m of matsCasca){m.transparent=transp;m.opacity=transp?.22:1;m.depthWrite=!transp;m.needsUpdate=true;}
};
cam.position.set(220,210,290);ctl.target.set(0,18,0);ctl.update();
function resize(){const w=stage.clientWidth,h=stage.clientHeight;ren.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();}
new ResizeObserver(resize).observe(stage);resize();
show('m3');
(function loop(){ctl.update();ren.render(scene,cam);requestAnimationFrame(loop);})();
</script>"""
    prev_path = os.path.join(AQUI, 'carcacas_lisas_preview.html')
    io.open(prev_path, 'w', encoding='utf-8').write(html)
    print(f'Preview 3D salvo: {prev_path} ({os.path.getsize(prev_path) // 1024} KB)')
    print('\nOS 2 MODELOS LISOS FORAM GERADOS E VALIDADOS COM SUCESSO!')
