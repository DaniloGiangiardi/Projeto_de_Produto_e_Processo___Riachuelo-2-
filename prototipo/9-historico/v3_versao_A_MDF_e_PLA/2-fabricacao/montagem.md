# Versão A: o que imprimir e cortar

> **Nota da reorganização (30/11/2026).** Este guia foi escrito para a caixa de MDF com cunhas, que saiu de uso e foi para `../9-historico/carcacas_descartadas/MDF_cunhas/`. Valem para as duas carcaças vigentes as medições antes de imprimir, os lotes do mecanismo (agora em `mecanismo_PLA/lotes/`), a configuração do Cura e, da montagem, os passos 7 a 10, a dobradiça e a garra do passo 11 e os passos 13 e 14. A seção do laser, o teste `0_TESTE_cortar_primeiro` e o fechamento da caixa com cunhas não valem mais. Para a caixa, siga [`carcaca_MDF_M3/LEIA-ME.md`](carcaca_MDF_M3/LEIA-ME.md) ou [`carcaca_PLA/CONFIG_CURA.txt`](carcaca_PLA/CONFIG_CURA.txt).

A caixa de MDF agora monta **por encaixe, sem cola**. As espigas de uma chapa passam pelos rasgos da outra, e uma cunha impressa aperta cada espiga. Os rasgos são um pouco folgados de propósito, e a cunha tira a folga.

| O que | Como prende |
|---|---|
| Paredes | 8 cunhas |
| Fundo e prateleira | abas nos rasgos das 4 paredes |
| Tampa (3 chapas) | 6 espigas com cunha |
| Dobradiça | 2 pés que atravessam a tampa, com uma cunha em cada um, por baixo |
| Base do servo, suporte do ESP32, suporte da chave e trilho do semáforo | pinos cônicos |
| Batentes do power bank | presos entre o fundo e a prateleira |
| Placa da chave | em pé, em 2 ranhuras + trava elástica (snap-fit) no suporte C13: presa nos 6 sentidos mesmo com a garra aberta |
| ESP32 | moldura C7 (4 lados) + 3 pinos C14 de aba larga que travam a placa por cima: preso nos 6 sentidos |
| Eixo da garra | cabeça de um lado e trava em U do outro |

**O que sobrou:**
- **Cola:** super bonder em gel só em 2 pontos: a haste da lingueta (no garfo e no corpo) e o pino do braço. São peças pequenas, que se mexem toda hora.
- **Parafusos:** só os 3 que já vêm com o servo.

Outros arquivos:
- [COMO_USAR_A_IMPRESSORA.md](COMO_USAR_A_IMPRESSORA_v3.md): passo a passo da Ender-3 Pro.
- [VERIFICACAO.md](VERIFICACAO.md): testes automáticos no computador.
- [REVISAO.md](REVISAO.md): o que foi corrigido.
- A maquete tem a montagem animada, na aba "Montar passo a passo".

## Amanhã, nesta ordem

1. **Meça a chapa de MDF** com paquímetro, em 3 pontos. Serve **de 2,8 a 3,2 mm**. Fora disso, não corte e me avise.
2. **Faça os dois testes:** imprima o `Lote1_teste` e corte `0_TESTE_cortar_primeiro.dxf`.
3. **Confira os testes:**
   - a espiga passa no rasgo com a mão;
   - a cunha entra no furo da espiga e aperta as duas peças, sem sair pelo outro lado;
   - o pino cônico passa no furo do plástico e trava no furo redondo do MDF;
   - o eixo curto gira no furo, e a trava em U entra no rebaixo dele e fica presa.
4. **Se passou tudo**, corte os arquivos 1, 2 e 3 e imprima os lotes 2 a 5 e o 7. **Se algo falhou, pare** e me mande uma foto e as medidas.
5. **Antes do lote 3, meça o servo:** do topo do braço plástico até a face de baixo da orelha. O desenho reserva 19 mm. Se der menos, use os calços da pasta Extra até o topo do braço ficar a 35 mm da prateleira.

6. **Antes do lote 6, meça a chave fim de curso:**
   - **comprimento:** da borda da placa (lado dos pinos) até o topo do corpo preto, sem contar a alavanca. O desenho usa **25 mm**;
   - **placa:** **13,7 mm** de largura e **1,6 mm** de espessura;
   - **lado da alavanca:** segure a placa com os componentes virados para você e a alavanca para cima. A ponta solta tem que ficar **à esquerda**.

   Se alguma medida der mais de 0,5 mm de diferença na largura ou no comprimento (0,2 na espessura), ou se a ponta ficar à direita, não imprima o lote 6. Me mande as medidas e uma foto. Só o suporte da chave muda, e ele é pequeno.

## Laser (`MDF_laser/`)

| Arquivo | O que tem | Tamanho do desenho |
|---|---|---|
| `0_TESTE_cortar_primeiro` | 2 pedaços de teste | 75 × 28 mm |
| `1_tampas_3_chapas` | as 3 chapas da tampa: a 1 fica em cima e a 3 embaixo | 246 × 322 mm |
| `2_prateleira_e_fundo` | prateleira (com os furos redondos) e fundo | 230 × 189 mm |
| `3_paredes` | 4 paredes: as longas têm 3 espigas em cima; as curtas têm espigas dos lados | 246 × 274 mm |

- Use o `.dxf` (em milímetros, camada CORTE). O `.svg` é o mesmo desenho, de reserva. Tudo é linha de corte.
- **Escala:** cada chapa da tampa tem que medir **246 × 104 mm**.
- **Não corrija a largura do corte (kerf):** o desenho já conta com ela.
- **Corte os furos de dentro antes do contorno** e marque cada chapa a lápis logo que sair. As 3 chapas da tampa são parecidas. No arquivo, de baixo para cima, elas são a 1 (de cima), a 2 (do meio) e a 3 (de baixo).

## Impressora (`PLA/`)

Cada pasta tem um `.stl` com as peças já viradas e arrumadas, e um `O_QUE_CONFERIR.txt`.

| Lote | O que tem | Suporte |
|---|---|---|
| `Lote1_teste` | teste do eixo, da trava em U, da cunha e do pino | não |
| `Lote2_pecas_pequenas` | lingueta (3 peças), braço e pino, dobradiça, eixo, travas em U | não |
| `Lote3_garra_e_base_do_servo` | garra com dentes; base do servo com o trilho da lingueta | **sim, "em todo lugar"** |
| `Lote4_suportes_batentes_pinos` | suporte do ESP32, trilho do semáforo, 5 batentes, 11 pinos cônicos C9 (3 de reserva), 6 pinos de aba larga C14 (3 ESP32 + 1 semáforo + 2 de reserva) | não |
| `Lote5_cunhas` | 20 cunhas (4 de reserva) | não |
| `Lote6_suporte_da_chave_3_alturas` | o mesmo suporte em 3 alturas: 1 furinho = baixo, 2 = médio, 3 = alto. **Medir a chave antes** | não |
| `Lote7_reposicao_100porcento` | reserva das peças que quebram primeiro | não |
| `Extra_calcos_so_se_precisar` | 12 pastilhas para baixo das orelhas do servo | não |

**Cura:** impressora "Creality Ender-3 Pro", PLA, camada de 0,2 mm e aderência "saia" (skirt).

| Lotes | Paredes | Preenchimento | Outros |
|---|---|---|---|
| 1 e 4 | 3 | 20% | padrão |
| 2, 3, 5 e 6 (fazem força) | 5 | 40% giroide (gyroid) | bico a 210 °C, ventoinha a 50%, 40 mm/s |
| 7 | 3 | 100% | igual aos lotes 2, 3, 5 e 6 |

- **Pé de elefante:** se a primeira camada sair alargada, ligue no Cura a "Expansão horizontal da camada inicial" (Initial Layer Horizontal Expansion) em −0,2 mm.

## Montagem

1. Encaixe os 5 batentes nos rasgos do fundo.
2. Encaixe a parede esquerda (a do furo do USB) nas abas do fundo.
3. Deite o receptor Qi e, por cima dele, o power bank. Ligue os dois cabos.
4. Passe o cabo USB pelo furo da prateleira. Encaixe a prateleira na parede esquerda e depois a parede direita.
5. Encaixe a parede da frente e a de trás (a do furo do botão).
6. Ponha as 8 cunhas das paredes com o lado fino primeiro. Aperte **com o dedo**, alternando os cantos. Martelo racha o MDF.
7. Apoie o suporte do ESP32 na prateleira, encaixe o expansor do ESP32 dentro dele e trave com os **3 pinos de aba larga (C14)**. Prenda a base do servo (4 pinos C9), coloque o capacitor e o servo.
8. Monte a chave:
   - com um alicate, dobre os pinos OUT e GND em 90°, a uns 3 mm da placa, **para o lado sem componentes**. Segure o pé do pino com outro alicate, para não soltar a solda. O VCC não é usado: corte curto;
   - pegue o **suporte médio** (2 furinhos), desça ao lado do trilho e deslize por baixo dele. Prenda com 2 pinos;
   - com a lingueta recuada, desça a placa em pé nas ranhuras. A alavanca fica para cima e os componentes ficam virados para o servo.
9. Corte o braço plástico do servo **a 13 mm do centro do eixo**, porque inteiro ele bate na chave. Monte o braço e a lingueta nesta ordem: corpo, garfo, haste, pino. Pingue a cola nos 2 pontos, sem deixar escorrer para o trilho.
10. Ligue os fios e **teste a trava com o firmware antes de fechar**.
11. Na bancada, empilhe as 3 chapas da tampa e passe os pés da dobradiça. Ponha as 2 cunhas por baixo, **entrando pelo lado dos furos dos dentes, com a ponta fina virada para a borda curta**. Monte a garra, o eixo (pela frente) e a trava em U.
12. Com a garra aberta, desça a tampa nas 6 espigas e ponha as 6 cunhas.
13. Prenda o trilho do semáforo com 2 pinos, deslize a placa pela direita e feche com o pino de aba larga. Ligue os fios.
14. Feche a garra e escute o clique. Se não clicar, troque pelo suporte alto. Se a garra não fechar até o fim, troque pelo baixo.

**Para abrir a caixa:** tire as 6 cunhas da tampa e levante. Se alguma cunha afrouxar com o uso, empurre de novo.
