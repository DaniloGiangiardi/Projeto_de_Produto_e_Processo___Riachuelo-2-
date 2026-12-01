# Protótipo v3 (compacto): o que cortar, imprimir e montar

Esta é a versão a usar. Gerada por `tagandgo_v3.py`, que simula todas as peças que se mexem e confere que nada bate.
O mecanismo é o mesmo da v2 (mesmas peças impressas); muda a caixa.

## Caixa

- MDF 3 mm. Interna 224 × 86 × 68,5 mm. Montada só por encaixe e cunhas impressas (`caixa_encaixe.py`). Com a tampa e as pontas dos encaixes: 246 × 111 × 94 mm.
- **Embaixo:** receptor Qi no fundo, power bank deitado por cima.
  - USB do power bank virado para o vão vazio de 40 mm na ponta esquerda (ali fica o plugue do cabo).
  - Micro-USB virado para a parede da frente, onde sobra uma faixa de 14 mm para o rabicho do receptor Qi.
- **Prateleira:** chapa de MDF com abas que entram em rasgos das 4 paredes. O furo grande deixa o cabo USB subir.
- **Em cima da prateleira:** mecanismo (servo e trilho) no meio, ESP32 com expansor na ponta direita.
- **Em cima da tampa:** semáforo no trilho C10, preso com pinos C9; os fios descem pelo rasgo.
- **Chave fim de curso (módulo YL-99):** em pé no suporte separado C13, embaixo do gancho, com a alavanca para cima. O suporte sai em 3 alturas. Medir a chave antes de imprimir (o desenho usa 25 × 13,7 × 1,6 mm).
- **Versão B:** por fora é igual à A (garra, dobradiça, 3 chapas). No lugar dos dentes, a garra (B4) leva o pino de uma etiqueta de loja: a cabeça entra no bolso por cima e a tampinha B7 fecha. A etiqueta fica escondida embaixo da tampa, no berço B3, que sobe no rebaixo das 2 chapas de baixo e cola pela aba. A chapa de cima fica inteira, só com o rasgo do pino. O pino e a etiqueta ficam inclinados 9,6° de propósito: assim o pino entra reto na embreagem enquanto a garra gira. O servo fica em pé no fundo da caixa, na torre B1, no canto entre a parede da frente e o power bank (passa por um furo na prateleira).
- **Tampa:** 6 espigas das paredes longas atravessam as 3 chapas e prendem com cunhas C8. Sem parafusos.
- **Base Qi HyperX:** ela tem 2 áreas de carga e um ressalto no meio. A caixa fica **atravessada sobre uma das áreas**, com o ressalto para fora. O receptor Qi fica embaixo do centro do power bank e precisa cair em cima da bobina daquela área. Se a caixa ficar ao comprido sobre a base, apoia no ressalto e não carrega.
- Ligações pino a pino: `../1-produto/PT-500_controle_e_energia/LIGACOES.md`.
- **Montagem:** passo a passo em `../9-historico/v3_versao_A_MDF_e_PLA/2-fabricacao/montagem.md` e na maquete.

## Arquivos

| | Versão A (garra com dentes) | Versão B (etiqueta de loja + ímãs) |
|---|---|---|
| MDF | `../9-historico/carcacas_descartadas/MDF_cunhas/` (DXF e SVG) | parada: os arquivos da caixa nova ainda não foram gerados |
| PLA (`../1-produto/`, B em `../9-historico/versao_B/`) | A1 base do servo e trilho · A2a + A2b + A2c lingueta · A3 + A3b braço e pino · A4 garra · A5 dobradiça · A7 eixo da garra | B5 teste do encaixe da etiqueta (primeiro) · B4 garra com o bolso do pino · B7 tampinha · B3 berço da etiqueta · B1 torre do servo · B2 braço dos ímãs · B6 suporte da chave · A5 dobradiça · A7 eixo |
| Comuns | C1 calços · C2 batentes · C7 suporte do ESP32 · C8 cunhas · C9 pinos cônicos · C10 trilho do semáforo · C11 travas do eixo · C13 suporte da chave (3 alturas) · C14 pinos do semáforo | igual |

Configuração do Cura por lote: `../9-historico/v3_versao_A_MDF_e_PLA/2-fabricacao/montagem.md`.

## Funcionamento

- **A:**
  1. A garra fecha e os 4 dentes empurram o pano para dentro dos furos.
  2. A garra aperta o pino da chave e o ESP32 recebe o sinal.
  3. O servo vai a 40° e a biela empurra a lingueta para dentro do entalhe do gancho: travado.
  4. Depois do pagamento, o servo vai a 90° e a lingueta recua 4,6 mm. O cliente levanta a garra.
- **B:**
  1. O funcionário estica a roupa na tampa e fecha a garra. O pino atravessa a roupa e a tampa e trava na embreagem da etiqueta escondida. O gancho aperta a chave e o ESP32 acende o vermelho.
  2. Depois do pagamento, o servo gira 90° e leva 2 ímãs 15 × 5 para baixo da etiqueta (como o destacador do caixa). A embreagem abre.
  3. O cliente levanta a garra; o pino sai junto. Quando a chave solta, o servo volta e o LED fica amarelo.

## Medir antes de imprimir

1. **Servo:** altura do topo do braço plástico acima da base da orelha (o desenho reserva 19 mm; se for menos, usar calços).
2. **Chave fim de curso:** comprimento (placa + corpo), largura e espessura da placa, e para que lado fica a ponta da alavanca.
3. **Receptor Qi:** tamanho da folha e comprimento do rabicho.
4. **Versão B:** tamanho da etiqueta, distância do centro da embreagem até a ponta (o desenho usa 60 × 18 × 15 e 12 mm) e comprimento da haste do pino (o desenho usa 16 mm; com isso ele entra 8 mm na etiqueta). Imprimir o B5 primeiro e ver se a etiqueta encaixa.
5. **Cabo USB:** do power bank ao micro-USB do expansor (USB-A para micro-USB). Dá cerca de 25 cm, passando pelo furo da prateleira.

## Só o que foi comprado

| Comprado | Onde entra |
|---|---|
| ESP32 DevKit (2) | 1 no expansor; 1 de reserva |
| Expansor ESP32 | na prateleira; recebe todos os fios |
| SG90 (3) e MG90S (1) | 1 SG90 no berço; os outros de reserva (o MG90S encaixa no mesmo berço) |
| Chave fim de curso (3) | 1 no suporte da A1 (versão A); 2 de reserva |
| Semáforo LED (2) | 1 em cima da tampa; 1 de reserva |
| Jumpers fêmea-fêmea | semáforo (4), chave (2), capacitor (2) |
| Jumpers macho-fêmea | reserva (não precisa) |
| Capacitor 1000 µF (2) | 1 no V/G do GPIO 12; 1 de reserva |
| Power bank ELG | embaixo da prateleira |
| Receptor Qi | embaixo do power bank, sobre a bobina da base |
| Base Qi HyperX | embaixo da caixa |

Fora da compra: PLA e MDF do laboratório, 1 tubinho de super bonder em gel (2 juntas pequenas) e o cabo de celular para ligar o power bank no expansor.
A versão B precisa de compra extra: etiquetas de loja e ímãs 15 × 5 N50.
