# Ligações do protótipo (v4)

Tudo sem solda, com os jumpers fêmea-fêmea do pedido e o cabo do próprio servo.
O expansor tem, para cada GPIO, uma coluna de 3 pinos: **S** (sinal), **V** (tensão) e **G** (terra).

## Antes de ligar

1. **Jumper de tensão do expansor em 5 V.** É o V que alimenta o servo.
2. **O power bank liga na entrada do expansor (micro-USB)**, e não no ESP32. O expansor alimenta o ESP32 e o 5 V do servo.
3. **A fileira de cada pino:** confira na serigrafia do expansor qual é S, V e G. Em geral a ordem, de dentro para fora, é S, V, G.

## Tabela

| Peça | Fio da peça | Vai em | Observação |
|---|---|---|---|
| Servo MG90S | laranja | S do GPIO 13 | o conector do servo já encaixa nas 3 vias |
| Servo MG90S | vermelho | V do GPIO 13 | 5 V |
| Servo MG90S | marrom | G do GPIO 13 | |
| Chave fim de curso | OUT | S do GPIO 27 | |
| Chave fim de curso | GND | G do GPIO 27 | |
| Chave fim de curso | VCC | **não ligar** | O V está em 5 V, e o ESP32 queima com 5 V no pino. O firmware usa o pull-up interno. |
| Semáforo | R | S do GPIO 26 | |
| Semáforo | Y | S do GPIO 33 | |
| Semáforo | G | S do GPIO 25 | |
| Semáforo | GND | G do GPIO 26 | |
| Capacitor 1000 µF | + (perna longa) | V do GPIO 12 | Segura o pico de corrente do servo. A faixa branca é o −. |
| Capacitor 1000 µF | − (lado da faixa) | G do GPIO 12 | |
| Power bank | USB-A | micro-USB do expansor | Cabo de celular USB-A para micro-USB, uns 30 cm. Use o que vem com o power bank. Se não vier, qualquer cabo de celular Android antigo. |
| Receptor Qi | micro-USB | entrada micro-USB do power bank | Folha embaixo do power bank. |

Os pinos são os mesmos do plano de software (`prototipo/3-software/plano-desenvolvimento.md`).

## Onde cada fio passa (maquete)

- **Semáforo:** fica em pé contra a parede da frente do corpo, preso por 2 presilhas; os LEDs aparecem pelos 3 furos da parede. Os 4 jumpers correm pela prateleira até o expansor.
- **Chave:** fica deitada no pedestal do corpo, presa por 2 presilhas, com a alavanca para o lado do gancho. Quando a garra fecha, o gancho desce e aperta a alavanca. Se não clicar, dobre um pouco a alavanca metálica para cima.
- **Cabo do servo:** o servo fica deitado no berço; o cabo sai pela ponta do corpo e corre pela prateleira até o GPIO 13, por fora do alcance do braço.
- **Capacitor:** fica deitado na prateleira, entre o expansor e a chave.
- **Alimentação:** cabo USB-A 90° (power bank) para micro-USB 90° (expansor), subindo pelo furo da prateleira na ponta dos plugues.

A geometria das versões anteriores (v3, com fios conferidos na maquete) está em `9-historico/`. Na v4, `4-ferramentas/verificar_v4.py` confere as peças, mas não modela os fios: passe-os longe do braço do servo e da lingueta.

## Primeiro teste

Grave `firmware/teste_bancada/teste_bancada.ino` (nesta pasta), abra o Monitor Serial a 115200 e siga a ordem:

1. Os LEDs piscam vermelho, amarelo e verde.
2. Ao apertar a chave, aparece "chave: apertada". Se aparecer ao contrário, troque `NIVEL_APERTADA`.
3. **Versão A (v4):** fechar a garra trava sozinho (65°, LED vermelho). Digitar `l` libera (115°, LED verde).
4. **Versão B:** prender o braço dos ímãs com o servo em 90° (repouso, ímãs longe). Digitar `l` gira para 0° e leva os ímãs para baixo da etiqueta. Se forem para o lado errado, trocar `ANG_SOLTA` para 180.

**Atenção (versão A) para o Pedro:** depois de liberar, o servo deve **ficar** em 115° até a garra abrir e fechar de novo. Se ele voltar para 65° sozinho, ele trava a garra outra vez. Isso difere do passo 4 do plano de software, que manda voltar a 0°.
