"""Duas versões de carcaça 100% LISAS por fora (sem espigas salientes e sem cunhas externas):

1) ../IMPRIMIR/A_lisa_cola/
   - Paredes + fundo + prateleira: encaixe dedo rente (3 mm) colado com cola branca PVA (madeira).
   - Tampa (3 chapas = 9 mm): 100% lisa e removível, presa por 4 pinos cônicos baixinhos (1,2 mm)
     em 4 cantoneiras internas de PLA coladas no topo das paredes.

2) ../IMPRIMIR/A_lisa_encaixe/
   - Paredes + fundo + prateleira + tampa: encaixe dedo rente, ZERO cola e ZERO parafuso.
   - 4 colunas internas de PLA nos cantos internos travam as paredes e a tampa com pinos cônicos
     rentes (cabeça de 1,2 mm). Tudo desmontável puxando os pinos.

As duas versões usam o MESMO mecanismo interno, eletrônica, garra, dobradiça e suportes de ../IMPRIMIR/A/PLA/.
Rodar: python carcacas_lisas.py
"""
import io, os
import numpy as np
import trimesh
import ezdxf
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


def prateleira_lisa():
    """Mesma prateleira (mesmos furos do ESP32, servo e chave) com abas rentes."""
    return E.prateleira()


def parede_longa_lisa(lado, furos_lat=None):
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
    fs = [(x, z, D_FURO_MDF) for x, z in (furos_lat or [])]
    return E.Chapa('Parede longa 1 (frente, lisa)' if lado == 0 else 'Parede longa 2 (trás, lisa, com furo botão)',
                   f, fs, lambda m: m.rotate([90, 0, 0]).translate([0, y + T, 0]))


def parede_curta_lisa(lado, furos_lat=None):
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
    fs = [(y, z, D_FURO_MDF) for y, z in (furos_lat or [])]
    return E.Chapa('Parede curta 1 (esquerda, lisa, com furo USB)' if lado == 0 else 'Parede curta 2 (direita, lisa)',
                   f, fs, lambda m: m.rotate([90, 0, 90]).translate([x, 0, 0]))


def base_tampa_lisa():
    """Tampa 100% lisa e rente às paredes (230 x 92 mm): sem abas nem rasgos de espiga."""
    f = ret(-T, -T, LX + T, LY + T)
    for r in E.rasgos_pes_dobradica() + [C.SEM_RASGO]:
        f = f - ret(*r)
    return f


def tampas_lisas():
    """3 chapas da tampa lisa, com os 4 furos discretos dos pinos de canto + furos do semáforo."""
    out = []
    nomes = ['Tampa 1 (de cima, lisa)', 'Tampa 2 (do meio, lisa)', 'Tampa 3 (de baixo, lisa)']
    furos_tampa = [(x, y, D_FURO_MDF) for x, y in E.PINO_SEM] + [(px, py, D_FURO_MDF) for _, _, _, _, _, px, py in PONTOS_TAMPA]
    for k, (z0, z1, rs, _) in enumerate(C.a_furos_global()):
        f = base_tampa_lisa()
        for r in rs:
            f = f - ret(*[float(v) for v in r])
        out.append(E.Chapa(nomes[k], f, furos_tampa, lambda m, z=z0: m.translate([0, 0, z])))
    return out


def cantoneira_cola(x0, y0, x1, y1, px, py):
    """Bloquinho interno de PLA (9 x 9 x 12 mm) colado no topo interno da parede para receber o pino da tampa."""
    return cubo(x0, y0, H - 12.0, x1, y1, H) - cil(px, py, H - 9.0, H + 1.0, D_FURO_PLA)


def coluna_encaixe(x0, y0, x1, y1, z0, z1, px, py, com_furo_topo=True):
    """Coluna interna de canto para o modelo 100% sem cola: recebe pinos laterais (frente/trás e lados) e pino da tampa."""
    m = cubo(x0, y0, z0, x1, y1, z1)
    if com_furo_topo:
        m = m - cil(px, py, z1 - 9.0, z1 + 1.0, D_FURO_PLA)
    # Furos horizontais para pinos laterais nas paredes longas (y=0 ou y=LY)
    cy = 0.0 if y0 < 10 else LY
    for zl in Z_PINOS_LAT:
        if z0 + 4.0 < zl < z1 - 4.0:
            y_dir = (y0 - 1, y0 + 7.5) if cy == 0.0 else (y1 - 7.5, y1 + 1)
            m = m - cil(0, 0, y_dir[0], y_dir[1], D_FURO_PLA).rotate([-90, 0, 0]).translate([px, 0, zl])
    # Furos horizontais para pinos laterais nas paredes curtas (x=0 ou x=LX)
    cx = 0.0 if x0 < 10 else LX
    for zl in Z_PINOS_LAT:
        if z0 + 4.0 < zl < z1 - 4.0:
            x_dir = (x0 - 1, x0 + 7.5) if cx == 0.0 else (x1 - 7.5, x1 + 1)
            m = m - cil_x(py, zl, x_dir[0], x_dir[1], D_FURO_PLA)
    return m


def bloco_frente_centro_encaixe():
    """Bloquinho do 4o pino da tampa (em x=135..144, y=0.2..9.2, z=56.5..68.5), preso na parede da frente por 1 pino lateral."""
    _, x0, y0, x1, y1, px, py = PONTOS_TAMPA[0]
    m = cubo(x0, y0, H - 12.0, x1, y1, H)
    m = m - cil(px, py, H - 8.5, H + 1.0, D_FURO_PLA)
    m = m - cil(0, 0, y0 - 1, y0 + 7.5, D_FURO_PLA).rotate([-90, 0, 0]).translate([px, 0, H - 6.0])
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


def exportar_modelo(pasta, paredes, tampas, extra_stls, leia_me):
    laser_dir = os.path.join(pasta, 'MDF_laser')
    pla_dir = os.path.join(pasta, 'PLA_extra')
    os.makedirs(laser_dir, exist_ok=True)
    os.makedirs(pla_dir, exist_ok=True)
    for nome, chs in (('1_tampas_3_chapas', tampas),
                      ('2_prateleira_e_fundo', [prateleira_lisa(), fundo_liso()]),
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

## O que usar da pasta principal (`../A/PLA/`)
- Todo o mecanismo interno, suportes, garra, dobradiça e pinos são **idênticos** aos de `../A/PLA/`:
  - Imprima normalmente os Lotes **1, 2, 3, 4, 6 e 7** de `../A/PLA/`.
  - Do Lote 5 (cunhas), você só precisa de **2 cunhas** (para a dobradiça escondida por baixo da tampa).

## O que muda neste modelo
- **Laser (`MDF_laser/`):** corte os 3 arquivos desta pasta em MDF `3 mm` (`2,8` a `3,2 mm`).
- **PLA extra (`PLA_extra/mesa_lisa_cola_cantoneiras_e_pinos.stl`):** 4 bloquinhos internos de canto + 6 pinos cônicos baixinhos para a tampa (4 usados + 2 reserva). Sem suporte, 20% preenchimento.

## Montagem resumida
1. Encaixe fundo + batentes + power bank + prateleira + 4 paredes (encaixes dedo rentes) e passe **cola branca de madeira (PVA)** por dentro das quinas. Deixe secar ~30 min.
2. Cole os **4 bloquinhos de PLA** no topo interno das paredes (alinhados com os 4 furos da tampa).
3. Monte ESP32, servo, chave e fios normalmente (mesmo passo a passo de `../A/LEIA-ME.md`).
4. Feche a tampa lisa de 3 chapas e trave empurrando os **4 pinos cônicos rentes** pelos 4 furos da tampa — ela continua 100% removível puxando os pinos!
"""
    exportar_modelo(os.path.join(AQUI, '..', 'IMPRIMIR', 'A_lisa_cola'), paredes_cola, tampas, stls_cola, leia_cola)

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

## O que usar da pasta principal (`../A/PLA/`)
- Todo o mecanismo interno, suportes, garra, dobradiça e pinos são **idênticos** aos de `../A/PLA/`:
  - Imprima normalmente os Lotes **1, 2, 3, 4, 6 e 7** de `../A/PLA/`.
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
    exportar_modelo(os.path.join(AQUI, '..', 'IMPRIMIR', 'A_lisa_encaixe'), paredes_enc, tampas, stls_enc, leia_enc)
    print('\nOS 2 MODELOS LISOS FORAM GERADOS E VALIDADOS COM SUCESSO!')
