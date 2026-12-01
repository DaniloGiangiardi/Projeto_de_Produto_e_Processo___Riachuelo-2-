# Fabricação e montagem do protótipo (v4)

São 6 peças em PLA, distribuídas em 4 mesas da Ender-3 Pro, todas **sem suporte**. A versão anterior (v3, com caixa de MDF ou de PLA em 2 metades) está em [`9-historico/v3_versao_A_MDF_e_PLA/`](../9-historico/v3_versao_A_MDF_e_PLA/).

## O que imprimir

| Mesa | Peças | Arquivo |
|---|---|---|
| 1ª: **MESA_4** | garra, 2 linguetas e 2 braços (1 de cada é reserva) | [`mesas/MESA_4_garra_lingueta_braco.stl`](mesas/MESA_4_garra_lingueta_braco.stl) |
| 2ª: MESA_1 | base | [`mesas/MESA_1_base.stl`](mesas/MESA_1_base.stl) |
| 3ª: MESA_2 | corpo | [`mesas/MESA_2_corpo.stl`](mesas/MESA_2_corpo.stl) |
| 4ª: MESA_3 | tampa (de cabeça para baixo) | [`mesas/MESA_3_tampa.stl`](mesas/MESA_3_tampa.stl) |

A configuração do Cura de cada mesa está em [`mesas/CONFIG_CURA.txt`](mesas/CONFIG_CURA.txt). Comece pelas peças pequenas: se o pino do braço não entrar no garfo da lingueta, ajuste a "Expansão horizontal" do Cura antes de gastar filamento nas peças grandes. O passo a passo da impressora está em [`COMO_USAR_A_IMPRESSORA.md`](COMO_USAR_A_IMPRESSORA.md).

## O que comprar além do pedido v2

- 1 parafuso M3 × 40 (eixo da garra).
- 1 cabo USB-A 90° para micro-USB 90°, ~25 cm. Se o grupo alimenta o expansor pelo USB-C, compre USB-A 90° para USB-C 90°.
- 1 adaptador micro-USB fêmea para USB-C macho 90°, para o receptor Qi carregar o power bank pela entrada USB-C. Antes, confirme que essa entrada aceita carga.
- Os 4 parafusos M3 × 10 já estão no pedido.

## Montagem

1. **Base.** Deite o receptor Qi no rebaixo do fundo e passe o rabicho pela canaleta até a ponta dos plugues. Encaixe o power bank entre as nervuras, com os plugues para a ponta livre de 14 mm. O chanfro das nervuras guia a entrada. Ligue o cabo USB de 90° na USB-A do power bank e o rabicho do Qi, com o adaptador de 90°, na USB-C.
2. **Expansor.** Encaixe o ESP32 no expansor. Apoie o expansor nos 4 assentos do corpo e empurre para baixo até as 4 presilhas estalarem.
3. **Semáforo.** Ponha o módulo em pé contra a parede da frente, com os LEDs nos 3 furos, e empurre até as 2 presilhas estalarem.
4. **Chave.** Deite a placa no pedestal, com a alavanca para o lado do gancho (para a ponta do expansor), e empurre até as 2 presilhas estalarem.
5. **Servo.**
   1. Corte o braço plástico de uma ponta a **7 mm** do centro do eixo.
   2. Ligue o servo e mande para **90°**.
   3. Encaixe o braço plástico com a ponta **para cima**.
   4. Ponha o braço impresso (V4-6) por cima, com o pino apontando para longe do servo, e prenda com o parafuso pequeno do servo.
   5. Desça o servo no berço, com o eixo voltado para a frente: as orelhas entram nas 2 ranhuras chanfradas e ficam presas pelas nervuras.
6. **Fios.** Ligue os jumpers e o capacitor como em [`LIGACOES.md`](../1-produto/PT-500_controle_e_energia/LIGACOES.md). Passe os fios longe do braço do servo.
7. **Corpo na base.**
   1. Passe o cabo USB pelo furo da prateleira, na ponta dos plugues.
   2. Assente o corpo na base e aperte os 4 parafusos M3 × 10 por baixo.
   3. Ligue o cabo no expansor.
8. **Teste de bancada.** Grave o firmware de `teste_bancada` e confira os LEDs, a chave e o sentido do servo (`t` e `l`). Se `t` levar o pino para o lado errado, troque 65 e 115 no firmware.
9. **Tampa.**
   1. Deixe o servo em **115°** (liberado).
   2. Vire a tampa e deslize a lingueta no trilho, com a ponta virada para o furo do gancho, até o batente do fim.
   3. Desça a tampa sobre o corpo. O chanfro do garfo da lingueta centraliza no pino do braço, e as 4 presilhas estalam nas janelas das paredes.
10. **Garra.** Encaixe a garra entre as 2 orelhas da dobradiça. Passe o parafuso M3 × 40 pela orelha da frente e pela garra, e rosqueie na orelha de trás.
11. **Teste final.** Feche a garra: o gancho aperta a chave e o servo trava (LED vermelho). Puxe a garra: ela não abre. Digite `l`: o servo libera (LED verde) e a garra abre.

Para abrir a tampa, empurre as 4 presilhas pelas janelas das paredes com uma chave de fenda fina.

## Arquivos

| Arquivo | Para quê |
|---|---|
| `mesas/` | as 4 mesas e a configuração do Cura |
| [`montagem/`](montagem/) | **montagem de conjunto em STEP para o Fusion**, com comprados realistas, fiação e parafusos, e o relatório de interferências |
| [`VERIFICACAO_v4.md`](VERIFICACAO_v4.md) | resultado de `4-ferramentas/verificar_v4.py`: peças sem suporte, montagem sem colisão, mecanismo e folgas |
| `renders/` | imagens das peças na mesa, da montagem explodida e do corte do mecanismo |
| [`../4-ferramentas/visualizador_v4.html`](../4-ferramentas/visualizador_v4.html) | modelo 3D interativo: explodir, travar e liberar, abrir a garra |
| [`COMO_USAR_A_IMPRESSORA.md`](COMO_USAR_A_IMPRESSORA.md) | passo a passo da Ender-3 Pro do laboratório |
