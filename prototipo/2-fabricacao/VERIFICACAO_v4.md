# Verificação da v4

Gerado por `prototipo/4-ferramentas/verificar_v4.py`.

## 0. Dimensões

Caixa fechada: 174.5 x 76.0 x 57.9 mm; com a garra: 68.4 mm de altura (768 cm³).
Peças impressas: 6. Volume de PLA: 193 cm³.

## 1. Peças (na orientação de impressão)

OK    | V4-1_base: malha fechada, uma peça só
OK    | V4-1_base: 174.5 x 76.0 x 17.5 mm cabe na mesa 220 x 220
OK    | V4-1_base: 4 trechos voltados para baixo (83 mm²), 4 pontes de 2,6 a 12 mm, 0 acima de 12 mm
      vão   6.2 mm, área   21.1 mm², z 15.5 a 15.5, x 3-10, y 3-10
      vão   6.2 mm, área   21.1 mm², z 15.5 a 15.5, x 3-10, y 66-73
      vão   5.9 mm, área   20.4 mm², z 15.5 a 15.5, x 167-173, y 2-9
      vão   5.9 mm, área   20.4 mm², z 15.5 a 15.5, x 167-173, y 67-74
OK    | V4-2_corpo: malha fechada, uma peça só
OK    | V4-2_corpo: 178.5 x 76.0 x 51.9 mm cabe na mesa 220 x 220
OK    | V4-2_corpo: 27 trechos voltados para baixo (229 mm²), 4 pontes de 2,6 a 12 mm, 0 acima de 12 mm
      vão   2.7 mm, área    5.7 mm², z 7.9 a 7.9, x 5-8, y 5-8
      vão   2.7 mm, área    5.7 mm², z 7.9 a 7.9, x 168-171, y 4-7
      vão   2.7 mm, área    5.7 mm², z 7.9 a 7.9, x 5-8, y 68-71
      vão   2.7 mm, área    5.7 mm², z 7.9 a 7.9, x 168-171, y 69-72
OK    | V4-3_tampa: malha fechada, uma peça só
OK    | V4-3_tampa: 174.5 x 76.0 x 18.4 mm cabe na mesa 220 x 220
OK    | V4-3_tampa: 10 trechos voltados para baixo (90 mm²), 0 pontes de 2,6 a 12 mm, 0 acima de 12 mm
OK    | V4-4_garra: malha fechada, uma peça só
OK    | V4-4_garra: 82.5 x 28.4 x 30.3 mm cabe na mesa 220 x 220
OK    | V4-4_garra: 2 trechos voltados para baixo (96 mm²), 0 pontes de 2,6 a 12 mm, 0 acima de 12 mm
OK    | V4-5_lingueta: malha fechada, uma peça só
OK    | V4-5_lingueta: 27.0 x 6.2 x 6.2 mm cabe na mesa 220 x 220
OK    | V4-5_lingueta: 0 trechos voltados para baixo (0 mm²), 0 pontes de 2,6 a 12 mm, 0 acima de 12 mm
OK    | V4-6_braco: malha fechada, uma peça só
OK    | V4-6_braco: 10.0 x 13.5 x 13.4 mm cabe na mesa 220 x 220
OK    | V4-6_braco: 1 trechos voltados para baixo (65 mm²), 1 pontes de 2,6 a 12 mm, 0 acima de 12 mm
      vão   7.4 mm, área   65.1 mm², z 1.6 a 1.6, x 1-9, y 1-14

## 2. Montagem travada: nenhuma peça entra em outra

INFO  | V4-2_corpo x servo: 3.65 mm³ (nervuras de pressão nas ranhuras das orelhas (0,1 mm por lado))
INFO  | V4-2_corpo x parafuso do eixo M3x40: 10.71 mm³ (rosca do parafuso no furo-piloto de 2,7 mm)
OK    | 15 itens, 105 pares conferidos

## 3. Mecanismo

OK    | servo de -25° a +25° (braço plástico alto e baixo): braço e lingueta não batem em nada (pior 0.000 mm³)
OK    | folga lingueta-trilho/tampa: 0.20 mm; lingueta-pino: 0.20 mm; braço-tampa: 0.99 mm; braço-chave: 0.60 mm
OK    | curso da lingueta 4.65 mm (entra 2,0 no entalhe e recua 2.65 além da face do gancho)
OK    | garra abre de 0 a 60° com a lingueta recuada sem bater (pior 0.000 mm³)
OK    | folga garra fechada x tampa: 0.60 mm; garra x orelhas do corpo: 0.30 mm
OK    | travada: a garra encosta na lingueta a 1.75° (gancho sobe 2.20 mm e para)
INFO  | fundo do gancho -1.40 mm em relação ao topo do corpo da chave; a alavanca (não modelada) deve passar desse ponto. Ajuste fino: dobrar a alavanca metálica

**Tudo certo.**
