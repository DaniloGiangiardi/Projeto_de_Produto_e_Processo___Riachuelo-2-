# Revisão de qualidade da versão A (28 e 29/11/2026, 3 revisões)

A revisão foi feita em duas frentes: um revisor independente leu o projeto do zero, e eu conferi com cálculo e checagem de colisão. A checagem final de colisão da versão A (peças compradas, fios, garra de 0 a 60° e servo de 40 a 90°) **não acusou nenhum problema**. A montagem da lingueta também foi simulada peça por peça, e todas entram pelo caminho previsto.

## Versão de encaixe (29/11/2026): vale esta

A caixa passou a montar por encaixe e cunhas. Uma terceira revisão independente conferiu esse projeto novo. Onde as tabelas mais abaixo disserem outra coisa (C3, C4, C5, carcaça de PLA, cola quente, braço com 15 mm), **vale esta seção**.

| Problema | O que mudou |
|---|---|
| **A chave fim de curso do desenho não era a comprada.** Na foto da loja, ela fica atravessada na ponta da placa, e o gancho empurraria a alavanca de lado: não ia clicar. | A placa agora fica em pé embaixo do gancho. O suporte (C13) é uma peça separada, em 3 alturas. |
| O braço plástico do servo, inteiro, batia na chave na nova posição. | Cortar a 13 mm do centro do eixo. A folga até a chave fica em 3,5 mm. |
| Os pinos cônicos quase não prendiam, porque o laser abre o furo. | Furo de 4,8 mm no MDF e de 6,0 mm no plástico. |
| A trava em U do eixo podia pular para fora. | A fenda afina de 2,6 para 1,9 mm e morde o eixo. |
| O ESP32 escorregava no suporte. | Mais 2 cantos: ele fica preso para os 4 lados. |
| A placa do semáforo é em T, e a ponta dela levantava. | Pino de aba larga (C14) e apoio embaixo da faixa dos LEDs. |
| Ao puxar a garra travada, a força podia ir para a junta colada da lingueta. | A lingueta encosta na tampa com 0,4 mm, e o garfo só encostaria no trilho com 0,9 mm. |
| O pino do braço podia não entrar no furo impresso. | Furo de 3,4 mm (a junta é colada). |
| As paredes ao lado do furo da lingueta eram finas (0,65 mm). | Corpo com 6,2 mm de largura: as paredes passaram para 0,95 mm. |
| Sobrava pouco MDF nas pontas da tampa. | As espigas das pontas entraram 1 mm. |

## Corrigido

| Problema | O que mudou |
|---|---|
| A lingueta não montava. O corpo não passava entre as abas e o garfo não entrava com o servo no lugar. | As abas saíram. A haste virou peça separada (A2c, quadrada, 4 × 4 mm) e o pino do braço também (A3b). Ordem: corpo por cima, garfo de lado, haste por cima, pino por cima. |
| A coluna da chave saía como peça solta, com as abas no ar e só 0,1 mm de folga para a placa. | A coluna agora é ligada à base por uma faixa e as abas nascem da própria coluna. A placa da chave tem 0,3 mm de folga por lado. |
| A trava só engatava com pano de certa espessura (entalhe de 3 mm). | Entalhe de 5,7 mm: engata sem pano, com pano fino e com pano grosso. |
| A chave fim de curso recebia só 1,3 mm de aperto, e a micro chave precisa de uns 3 mm. | Aperto de 2,8 mm. O trilho da lingueta subiu 1 mm para a alavanca passar por baixo. |
| A garra corria 4,5 mm de lado no eixo. | A junta da garra ficou mais larga (0,3 mm de folga para as orelhas). A base da dobradiça foi de 0,3 para 0,8 mm. |
| O desenho reservava 17 mm de altura para o servo; o medidas.md pede 19. | O desenho agora reserva 19 mm, e os calços C1 sobem o servo se ele for mais baixo. |
| O braço A3 não tinha encaixe no braço plástico. | O A3 ganhou um canal com o formato do braço plástico e um furo rebaixado para o parafuso pequeno do servo. |
| Os furos do semáforo estavam numa posição não confirmada. | Os furos saíram. O semáforo é colado com cola quente e a tampa fica só com o rasgo dos fios. |
| Fundo e prateleira tinham 224 × 86 mm, sem folga. | 223,4 × 85,4 mm: cabem até com MDF de 3,3 mm. |
| Na carcaça de PLA, os cantos bloqueavam a prateleira e havia partes no ar. | Os cantos ficaram separados (C3). Cada metade nasce na mesa. Folga de 0,3 mm. O corte foi movido para depois do QR. |
| O eixo A7 em pé (46 mm sobre Ø3,2) ia balançar na impressão. | Ele agora imprime deitado, com uma face plana. |
| A tampa ficava solta nos pinos. | Os furos dos cantos foram para 3,0 mm: o pino entra justo. |
| Não dava para carregar o power bank sem desmontar. | Furo de 14 × 10 mm na parede curta esquerda, na frente do USB-C do power bank. |
| Um batente tapava uma porta USB do power bank. | O batente saiu: agora são 5. |
| A peça de teste não testava furos deitados nem o pino de 3,0 mm. | O teste agora tem furos deitados de 3,6 e 3,2 mm e pinos de 3,2 e 3,0 mm. |
| A animação trocava as mesas (base e lingueta). | Corrigido. |

## Corrigido na 2ª revisão

| Problema | O que mudou |
|---|---|
| Quando alguém puxava a garra travada, quem segurava era um degrau de 0,7 mm do gancho (quebrava com uns 3 kgf). | O gancho tem 8 mm de largura e o degrau embaixo do entalhe tem 3,6 × 5,5 mm. |
| A lingueta encostava no fundo do entalhe e o servo forçava o gancho. | A lingueta entra 2,0 mm e para 0,5 mm antes do fundo. |
| A chave fim de curso podia não clicar (a alavanca é longa e pede mais curso) e a placa podia tombar. | Aperto de 4,4 mm; a placa encaixa num pino e entre abas e leva cola quente. |
| A tampa podia apoiar nas paredes do trilho. | Paredes do trilho até 47,9 mm (0,6 mm abaixo da tampa). |
| O chão do trilho imprimia no ar. | O lote 3 usa suporte "em todo lugar". |
| Os calços não encaixavam no servo. | 12 pastilhas, uma por orelha, de 0,5 a 4 mm. |
| O braço plástico real pode bater no trilho. | Cortar o braço plástico com 15 mm (está no passo da montagem). |
| O pino do braço e a haste, impressos em pé, quebravam fácil. | Os dois imprimem deitados. A haste é colada no garfo e no corpo. |
| As pontas do degrau da carcaça de PLA tinham folga zero. | 0,3 mm também nas pontas. |
| O botão do power bank ficava inacessível. | Furo na parede longa de trás para apertar com uma caneta. |
| A peça de teste não tinha pino deitado. | O teste ganhou um pino de 3,2 deitado, igual ao eixo. |

## Ainda depende de vocês

1. **Testes primeiro:** Lote 1 e arquivo 0 do laser. Eles mostram se os encaixes funcionam nessa impressora e nesse laser.
2. **Espessura do MDF:** de 2,8 a 3,2 mm.
3. **Servo:** medir antes do lote 3 (o desenho reserva 19 mm).
4. **Chave fim de curso:** medir antes do lote 6 e, depois de montar, confirmar o clique com a garra fechada.
5. **Semáforo:** conferir se a placa tem cerca de 56 × 21 mm antes de imprimir o lote 4. As medidas vêm de placas do mesmo tipo, de outras lojas.
6. **Sentido do servo:** antes de pôr o garfo, testar com o firmware. O comando `t` (40°) tem que levar o pino do braço na direção do gancho. Se for para o outro lado, usar `ANG_TRAVA = 140` e `ANG_SOLTA = 90`. Se a lingueta encostar no fundo do entalhe, ajustar `ANG_TRAVA`: cada grau move 0,07 mm.
7. **Rabicho do receptor Qi:** precisa alcançar uns 25 a 30 mm até o micro-USB do power bank.
8. **Power bank:** testar 1 hora com o ESP32 ligado, porque alguns desligam sozinhos com pouca corrente.
9. **Destravar sem bateria:** ligar um cabo USB no power bank pelo furo da parede e mandar liberar.
10. **Força:** só dá para saber quanto a garra e as cunhas aguentam puxando com a peça pronta. Puxem aos poucos.
11. **Versão B:** continua parada. As chapas dela ainda não foram refeitas para a caixa de encaixe.
