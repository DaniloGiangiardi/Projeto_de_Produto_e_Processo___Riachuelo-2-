# Como usar a impressora do laboratório (Creality Ender-3 Pro)

Pela etiqueta: Ender-3 Pro, área de impressão 220 × 220 × 250 mm, FDM. Todas as mesas da pasta `PLA/` já foram montadas para caber em 220 × 220, com 5 mm de margem.

## 1. No computador (Cura)

1. Instale o Ultimaker Cura (grátis).
2. Adicione a impressora: **Creality → Creality Ender-3 Pro**.
3. Abra o `.stl` do lote. As peças já vêm arrumadas e viradas: não gire nem mova.
4. Configure:
   - material PLA;
   - camada 0,2 mm e aderência "saia" (skirt);
   - paredes e preenchimento: siga a tabela de cada lote no [guia de montagem](montagem.md).
5. Use o suporte só no lote 3 ("em todo lugar").
6. Clique em **Fatiar** e confira o tempo estimado.
7. Salve o `.gcode` no cartão microSD da impressora.
   - Nome curto e sem acento (ex.: `LOTE1.gcode`): a tela antiga corta nomes longos.

## 2. Na impressora

A tela tem um botão só: girar move o cursor, apertar escolhe.

1. **Ligar:** chave vermelha atrás, do lado do cabo.
   - Não mexa na chave de voltagem da fonte (115/230 V). Se tiver dúvida, pergunte ao técnico do laboratório.
2. **Nivelar a mesa** (faça sempre antes do lote 1):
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

1. **Lote 1** (teste), junto com o teste do laser. Só siga se tudo encaixar.
2. **Lotes 2, 4 e 5.**
3. **Lote 3** (o mais longo, com suporte). Meça o servo antes.
4. **Lote 6** (suporte da chave). Meça a chave antes.
5. **Lote 7** (reposição).

Se algo descolar no meio ou sair "espaguete", desligue a impressão pela tela (**Stop print**), limpe a chapa com álcool isopropílico e nivele de novo.
