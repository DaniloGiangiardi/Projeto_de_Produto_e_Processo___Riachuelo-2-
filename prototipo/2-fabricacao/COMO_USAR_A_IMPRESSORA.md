# Como usar a impressora do laboratório (Creality Ender-3 Pro)

Pela etiqueta: Ender-3 Pro, área de impressão 220 × 220 × 250 mm, FDM. Todas as mesas da pasta `mesas/` já foram montadas para caber em 220 × 220.

## 1. No computador (Cura)

1. Instale o Ultimaker Cura (grátis).
2. Adicione a impressora: **Creality → Creality Ender-3 Pro**.
3. Abra o `.stl` da mesa. As peças já vêm arrumadas e viradas: não gire nem mova.
4. Configure:
   - material PLA;
   - aderência "saia" (skirt);
   - camada, paredes e preenchimento: siga `mesas/CONFIG_CURA.txt`.
5. **Suporte desligado** em todas as mesas da v4.
6. Clique em **Fatiar** e confira o tempo estimado.
7. Salve o `.gcode` no cartão microSD da impressora.
   - Nome curto e sem acento (ex.: `MESA4.gcode`): a tela antiga corta nomes longos.

## 2. Na impressora

A tela tem um botão só: girar move o cursor, apertar escolhe.

1. **Ligar:** chave vermelha atrás, do lado do cabo.
   - Não mexa na chave de voltagem da fonte (115/230 V). Se tiver dúvida, pergunte ao técnico do laboratório.
2. **Nivelar a mesa** (faça sempre antes da primeira mesa do dia):
   - **Prepare → Auto home**;
   - depois **Prepare → Disable steppers** (aí dá para empurrar o bico com a mão);
   - leve o bico a cada um dos 4 cantos e gire a roda embaixo da mesa até uma folha de papel A4 passar raspando entre o bico e a mesa;
   - dê 2 voltas nos 4 cantos, porque um mexe no outro.
3. **Pôr o filamento:**
   - **Prepare → Preheat PLA** (bico 200 °C, mesa 60 °C);
   - aperte a alavanca do extrusor (no alto, à esquerda) e empurre o filamento pelo tubo branco até sair plástico pelo bico.
4. **Imprimir:** coloque o cartão microSD na lateral da caixa da tela e escolha **Print from TF** (ou **Print from SD**) e depois o arquivo.
5. **Primeira camada:** fique olhando os 2 primeiros minutos.
   - Se a linha não grudar ou sair amassada demais, pare e nivele de novo.
6. **Tirar as peças:**
   - espere a mesa esfriar;
   - tire a chapa preta (é imantada) e dobre de leve: as peças soltam;
   - não use estilete na chapa.

## 3. Ordem sugerida

1. **MESA_4** (garra, linguetas e braços). Confira se o pino do braço entra no garfo da lingueta e se o braço encaixa no braço plástico do servo. Só siga se encaixar.
2. **MESA_1** (base). Confira se o power bank entra entre as nervuras.
3. **MESA_2** (corpo, a mais longa). Antes, meça o servo, a chave e o expansor e compare com `0-gestao/medidas-reais.md`.
4. **MESA_3** (tampa).

O guia de montagem está no [README desta pasta](README.md). O passo a passo da v3, por lotes, está no histórico.

Se algo descolar no meio ou sair "espaguete", desligue a impressão pela tela (**Stop print**), limpe a chapa com álcool isopropílico e nivele de novo.
