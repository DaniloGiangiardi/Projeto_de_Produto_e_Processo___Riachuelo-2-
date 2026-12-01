# Modelo 2 — Carcaça 100% Lisa por Encaixe (ZERO cola, ZERO parafuso, ZERO cunha externa)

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
