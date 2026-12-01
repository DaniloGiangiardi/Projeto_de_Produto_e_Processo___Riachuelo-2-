# Estrutura do produto do protótipo (PT-000, v4)

A v4 substituiu a v3 em 01/12/2026. O princípio continua o da versão A: a garra com dentes prende a roupa, e uma lingueta movida pelo servo trava o gancho da garra. O que mudou foi o projeto das peças. Elas foram redesenhadas para manufatura aditiva (DfAM), com menos peças, montagem por encaixe e o menor volume que o power bank permite. A estrutura anterior está em [`9-historico/v3_versao_A_MDF_e_PLA/ESTRUTURA_DO_PRODUTO_v3.md`](9-historico/v3_versao_A_MDF_e_PLA/ESTRUTURA_DO_PRODUTO_v3.md).

A decomposição segue os critérios usados em aula e na seção 17 do relatório (Rozenfeld et al., 2006, cap. 8):

- **Níveis.** O nível 0 é o protótipo montado, o nível 1 reúne os sistemas, definidos pela função, e o nível 2 reúne os componentes. Na v4 não há subsistema montado à parte: cada peça impressa já entra pronta no protótipo.
- **Código.** PT-XYZ. Ao lado vai o nome do arquivo (V4-1 a V4-6).
- **Quantidade.** É o que se gasta para montar uma unidade do item imediatamente superior.
- **Origem.** F para item fabricado sob desenho da equipe (impressão 3D), C para item comprado. Um conjunto recebe F quando tem ao menos um componente fabricado.
- **Parada.** A decomposição para no item comprado.

## Decisões de projeto (DfAM)

- **Integração.** O corpo absorve tudo o que na v3 eram suportes soltos: a prateleira, as paredes, o berço do servo, o pedestal da chave, as presilhas do expansor e do semáforo e as orelhas da dobradiça. A tampa absorve o bloco dos dentes e o trilho da lingueta. Com isso, as peças impressas caem de 49 para 6. A troca é intencional: perde-se a modularidade, mas ganha-se montagem e alinhamento. Os itens que alinham uns com os outros saem da mesma peça, como o furo do gancho e o trilho da lingueta, ambos na tampa.
- **Servo deitado.** O braço gira num plano vertical e empurra a lingueta direto pelo pino, sem garfo nem haste. A caixa perde ~20 mm de altura. A diferença de altura do braço plástico entre servos (14,0 a 16,7 mm acima da orelha) é absorvida pelo comprimento do pino, por isso não há calço.
- **Sem suporte e sem cola.** Todas as peças imprimem sem suporte: os balanços ficam em até 45°, as pontes são curtas e os furos horizontais são em gota. Nenhuma junta é colada, e a lingueta e o braço, que na v3 eram 5 peças coladas, agora são 2 inteiriças.
- **Montagem guiada.** Os encaixes têm chanfro de entrada de 45°: as nervuras do power bank, as ranhuras das orelhas do servo, a aba da tampa, a boca do garfo da lingueta e as paredes do entalhe do gancho. As presilhas foram dimensionadas para deformar no máximo ~2% do PLA.
- **Cantos arredondados.** As 4 arestas verticais da caixa (base, corpo e tampa) têm raio de 4 mm por fora e de 2 mm por dentro, então a parede fica com 2 mm também no canto. O raio evita machucar a mão e enroscar na roupa, distribui a tensão e reduz o descolamento dos cantos na mesa. As bordas que imprimem encostadas na mesa levam chanfro, e não raio, porque um raio ali criaria balanço nas primeiras camadas. O topo da tampa, que é a borda que o cliente toca, tem chanfro de 1,5 mm; o fundo da base, de 1,0 mm. A aba da tampa acompanha o raio de dentro, e as emendas entre as peças ficam retas para alinhar.
- **Tamanho.** O power bank (149 × 69 × 15 mm) fica embaixo, e o resto vai por cima dele. Na ponta ficam só 14 mm para os plugues, e para isso o cabo de alimentação precisa ser de 90° nas duas pontas.
- **Fora da fronteira:** a base de carga Qi, o servidor Flask e o celular do cliente. O software fica em `3-software/`.

## Árvore

```
PT-000  Protótipo Tag&Go v4
├── PT-100  Estrutura e fechamento ... abrigar, posicionar, impedir o acesso ao mecanismo
├── PT-200  Retenção ................. prender a peça de roupa
├── PT-300  Liberação ................ desfazer a retenção depois do pagamento
├── PT-400  Indicação ................ mostrar o estado: livre, travado, liberado
└── PT-500  Controle e energia ....... decidir, comunicar, sentir e alimentar
```

## Lista estruturada

| Nível | Código | Item | Qtd. | Origem | Arquivo / observação |
|---|---|---|---|---|---|
| 0 | PT-000 | **Protótipo Tag&Go v4** | 1 | F | 174,5 × 76 × 58 mm fechado; 68 mm com a garra |
| 1 | PT-100 | **Estrutura e fechamento** | 1 | F | |
| 2 | PT-110 | Base (bandeja do power bank e do receptor Qi) | 1 | F | `V4-1_base` |
| 2 | PT-120 | Corpo (prateleira, paredes, berço do servo, pedestal da chave, presilhas do expansor e do semáforo, orelhas da dobradiça) | 1 | F | `V4-2_corpo` |
| 2 | PT-130 | Tampa (bloco dos dentes, trilho da lingueta, presilhas) | 1 | F | `V4-3_tampa` |
| 2 | PT-140 | Parafuso M3 × 10 mm (base → corpo, por baixo) | 4 | C | autoatarraxante no furo de 2,7 mm |
| 1 | PT-200 | **Retenção** | 1 | F | |
| 2 | PT-210 | Garra com dentes e gancho | 1 | F | `V4-4_garra` |
| 2 | PT-220 | Eixo da garra: parafuso M3 × 40 mm | 1 | C | passa livre na 1ª orelha e na garra, rosqueia na 2ª |
| 2 | PT-230 | Lingueta | 1 | F | `V4-5_lingueta` |
| 1 | PT-300 | **Liberação** | 1 | F | |
| 2 | PT-310 | Microsservo MG90S | 1 | C | braço plástico de uma ponta cortado a 7 mm do eixo |
| 2 | PT-320 | Braço da biela com pino | 1 | F | `V4-6_braco`, preso com o parafuso pequeno do servo |
| 1 | PT-400 | **Indicação** | 1 | C | |
| 2 | PT-410 | Módulo semáforo LED 8 mm | 1 | C | preso no corpo por 2 presilhas |
| 1 | PT-500 | **Controle e energia** | 1 | C | |
| 2 | PT-510 | ESP32 DevKit V1, 30 pinos, com o firmware | 1 | C | `PT-500_controle_e_energia/firmware` |
| 2 | PT-520 | Expansor do ESP32 | 1 | C | preso no corpo por 4 presilhas |
| 2 | PT-530 | Módulo chave fim de curso | 1 | C | preso no pedestal por 2 presilhas |
| 2 | PT-540 | Capacitor eletrolítico 1000 µF 16 V | 1 | C | |
| 2 | PT-550 | Jumper fêmea-fêmea 20 cm | 6 | C | 2 da chave e 4 do semáforo |
| 2 | PT-560 | Power bank 10.000 mAh | 1 | C | |
| 2 | PT-570 | Receptor Qi | 1 | C | no rebaixo do fundo da base |
| 2 | PT-580 | Cabo USB-A 90° para micro-USB 90°, ~25 cm | 1 | C | **compra nova**: o cabo reto da v3 não cabe na zona de 14 mm |
| 2 | PT-590 | Adaptador micro-USB fêmea para USB-C macho 90° (Qi → entrada do power bank) | 1 | C | **compra nova**, se o USB-C do power bank aceitar carga |

## v3 → v4

| | v3 (carcaça 100% PLA) | v4 |
|---|---|---|
| Peças impressas | 49 (+ 2 cunhas) | 6 (+ 1 lingueta e 1 braço de reserva) |
| Parafusos | 4 (tampa) | 5 (4 da base, 1 do eixo da garra) |
| Juntas coladas | 3 | 0 |
| Caixa | ~230 × 92 × 80 mm (~1.690 cm³, aproximado pelas medidas internas da v3) | 174,5 × 76 × 58 mm (768 cm³) |
| PLA (volume das peças) | 531 cm³ | 194 cm³ |
| Mesas de impressão | 5 | 4 |
| Suporte de impressão | 1 mesa com suporte | nenhuma |

## Pendências

- **Alavanca da chave:** o modelo da chave é uma caixa. O fundo do gancho fecha 1,4 mm abaixo do topo do corpo da chave, mas a posição exata da alavanca precisa ser medida. O ajuste fino é dobrar a alavanca metálica.
- **Braço plástico do servo:** medir a altura dele acima da orelha no servo comprado. O projeto aceita de 14,0 a 16,7 mm.
- **Furos dos LEDs:** o passo de 12,5 mm entre os LEDs do semáforo é estimado. Os furos são de 9,5 mm para dar folga.
- **Carga do power bank:** a montagem realista (`2-fabricacao/montagem/`) mostrou que o plugue do receptor Qi não cabe na entrada micro-USB da lateral do power bank. A v4 usa a entrada USB-C da face curta, com um adaptador de 90°. Falta conferir se esse USB-C aceita carga; se não aceitar, a base precisa de ~10 mm a mais de largura.
- **Pinos do expansor:** a montagem supõe a fileira EN…VIN do lado da frente. Confira na serigrafia antes de cortar os jumpers.
- **Cabo USB de 90°:** é compra nova. Confirmar qual entrada do expansor o grupo usa (micro-USB ou USB-C) e comprar o cabo com a ponta certa.
- **Primeira impressão:** imprimir antes a `MESA_4`, com as peças pequenas. Ela confere as folgas da lingueta e do pino antes das peças grandes.
