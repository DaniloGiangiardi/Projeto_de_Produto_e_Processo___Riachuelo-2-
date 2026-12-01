# Estrutura do produto do protótipo (PT-000)

O protótipo é uma simplificação do Tag&Go do relatório (seção 17, códigos TG). Ele cumpre as mesmas funções com outros princípios de solução. Uma lingueta movida por um servo faz o papel da embreagem de esferas com ímãs. Um ESP32 com expansor substitui a placa de controle dedicada. A energia vem de um power bank com receptor Qi, no lugar da célula com bobina. Por isso a estrutura abaixo é própria do protótipo e usa o prefixo **PT**, para não ser confundida com a do produto.

A decomposição segue os critérios usados em aula e na seção 17 do relatório (Rozenfeld et al., 2006, cap. 8):

- **Níveis.** O nível 0 é o protótipo montado. O nível 1 reúne os sistemas, definidos pela função que cumprem. O nível 2 reúne os subsistemas, que são conjuntos montados antes de entrar no protótipo. O nível 3 reúne os componentes.
- **Código.** O código PT-XYZ indica o sistema (X), o subsistema (Y) e o componente (Z). Ao lado vai o nome de arquivo que a equipe já usa (A4, C9...).
- **Quantidade.** É o que se gasta para montar uma unidade do item imediatamente superior. As reservas aparecem à parte.
- **Origem.** F para item fabricado sob desenho da equipe (impressão 3D ou laser). C para item comprado. Um conjunto recebe F quando tem ao menos um componente fabricado.
- **Parada.** A decomposição para no item comprado. O servo, por exemplo, entra como um item só, com o braço plástico e os parafusos que vêm com ele.

## Decisões de fronteira

- **A base do servo com o trilho (A1)** posiciona o servo e guia a lingueta, mas não se move. Foi para a estrutura (PT-130), como o suporte do mecanismo TG-113 no relatório.
- **Os elementos de fixação** que servem a vários sistemas (pinos C9 e C14, batentes, cunhas e parafusos) ficaram juntos em PT-130. Assim a lista de compra e de impressão sai num lugar só.
- **A carcaça tem duas opções vigentes, e só uma é montada.** A opção P (PT-110) é toda de PLA. A opção M (PT-120) usa MDF cortado a laser e parafusos M3.
- **O firmware** é característica do ESP32 (PT-511), assim como o código 2D é característica da tampa no relatório. Por isso fica na pasta de PT-510.
- **Fora da fronteira:** a base de carga Qi (HyperX ChargePlay), o servidor Flask com as páginas e o celular do cliente. Eles pertencem à solução, mas são produtos distintos. O software fica em `3-software/`.
- **Ligações elétricas:** os jumpers e o cabo USB entram como itens comprados, porque no protótipo não existe placa montada que os absorva.

## Árvore

```
PT-000  Protótipo Tag&Go, versão A (garra com dentes)
├── PT-100  Estrutura e fechamento ...... abrigar, posicionar, impedir o acesso ao mecanismo
│   ├── PT-110  Carcaça, opção P (100% PLA)
│   ├── PT-120  Carcaça, opção M (MDF 3 mm + parafusos M3)
│   └── PT-130  Suporte do mecanismo e fixação
├── PT-200  Retenção ...................... prender a peça de roupa
│   ├── PT-210  Garra
│   └── PT-220  Lingueta
├── PT-300  Liberação ..................... desfazer a retenção depois do pagamento
│   └── PT-310  Acionamento
├── PT-400  Indicação ..................... mostrar o estado: travado, liberado
│   └── PT-410  Semáforo
└── PT-500  Controle e energia ............ decidir, comunicar, sentir e alimentar
    ├── PT-510  Controle e sensores
    └── PT-520  Energia
```

## Lista estruturada

| Nível | Código | Item | Qtd. | Origem | Arquivo / observação |
|---|---|---|---|---|---|
| 0 | PT-000 | **Protótipo Tag&Go, versão A** | 1 | F | montado |
| 1 | PT-100 | **Estrutura e fechamento** | 1 | F | |
| 2 | PT-110 | Carcaça, opção P (100% PLA) | 1 | F | alternativa a PT-120 |
| 3 | PT-111 | Caixa, metade esquerda, com colunas M3 integradas | 1 | F | `2-fabricacao/carcaca_PLA/MESA_3` |
| 3 | PT-112 | Caixa, metade direita, com colunas M3 integradas | 1 | F | `MESA_4` |
| 3 | PT-113 | Prateleira, em 2 partes | 2 | F | `MESA_4` |
| 3 | PT-114 | Tampa, em 2 metades | 2 | F | `MESA_5` |
| 3 | PT-115 | Parafuso M3 × 16 mm (tampa) | 4 | C | |
| 2 | PT-120 | Carcaça, opção M (MDF + M3) | 1 | F | alternativa a PT-110 |
| 3 | PT-121 | Parede (2 longas, 2 curtas) | 4 | F | laser, `3_paredes` |
| 3 | PT-122 | Fundo | 1 | F | laser, `2_prateleira_e_fundo` |
| 3 | PT-123 | Prateleira | 1 | F | laser, `2_prateleira_e_fundo` |
| 3 | PT-124 | Chapa da tampa | 3 | F | laser, `1_tampas_3_chapas` |
| 3 | PT-125 | Coluna de canto e bloquinho frontal (PLA) | 5 | F | `PLA_extra/mesa_M3_colunas` |
| 3 | PT-126 | Parafuso M3 × 10 mm (paredes) | 17 | C | |
| 3 | PT-127 | Parafuso M3 × 16 mm (tampa) | 4 | C | |
| 2 | PT-130 | Suporte do mecanismo e fixação | 1 | F | |
| 3 | PT-131 | Base do servo e trilho da lingueta | 1 | F | `A1_base_servo_e_trilho` |
| 3 | PT-132 | Batente do power bank | 5 | F | `C2_batentes_x5` |
| 3 | PT-133 | Pino cônico | 8 (+3) | F | `C9_pinos_x11`: 4 na base do servo, 2 no suporte da chave, 2 no trilho do semáforo |
| 3 | PT-134 | Pino de aba larga | 4 (+2) | F | `C14_pinos_aba_x6`: 3 no expansor, 1 no semáforo |
| 3 | PT-135 | Cunha da dobradiça | 2 | F | `C8_cunhas_x20` (as outras 18 eram da caixa de cunhas) |
| 1 | PT-200 | **Retenção** | 1 | F | |
| 2 | PT-210 | Garra | 1 | F | |
| 3 | PT-211 | Garra com dentes e gancho | 1 | F | `A4_garra_dentes` |
| 3 | PT-212 | Dobradiça com pés | 1 | F | `A5_dobradica` |
| 3 | PT-213 | Eixo da garra | 1 | F | `A7_eixo_garra` |
| 3 | PT-214 | Trava em U do eixo | 2 | F | `C11_travas_eixo_x2` |
| 2 | PT-220 | Lingueta (colada) | 1 | F | |
| 3 | PT-221 | Corpo | 1 | F | `A2a_lingueta_corpo` |
| 3 | PT-222 | Garfo | 1 | F | `A2b_lingueta_garfo` |
| 3 | PT-223 | Haste | 1 | F | `A2c_lingueta_haste` |
| 1 | PT-300 | **Liberação** | 1 | F | |
| 2 | PT-310 | Acionamento | 1 | F | |
| 3 | PT-311 | Microsservo MG90S | 1 | C | braço plástico cortado a 13 mm do eixo; fixado com 2 miniparafusos |
| 3 | PT-312 | Braço-biela | 1 | F | `A3_braco_biela` |
| 3 | PT-313 | Pino do braço (colado) | 1 | F | `A3b_pino_braco` |
| 3 | PT-314 | Calço do servo | 0 a 12 | F | `C1_calcos_servo`, só se o servo for mais baixo |
| 1 | PT-400 | **Indicação** | 1 | F | |
| 2 | PT-410 | Semáforo | 1 | F | |
| 3 | PT-411 | Módulo semáforo LED 8 mm | 1 | C | |
| 3 | PT-412 | Trilho do semáforo | 1 | F | `C10_suporte_semaforo` |
| 1 | PT-500 | **Controle e energia** | 1 | F | |
| 2 | PT-510 | Controle e sensores | 1 | F | |
| 3 | PT-511 | ESP32 DevKit V1, 30 pinos, com o firmware | 1 | C | `firmware/teste_bancada` |
| 3 | PT-512 | Expansor do ESP32 | 1 | C | |
| 3 | PT-513 | Suporte do expansor | 1 | F | `C7_suporte_expansor` |
| 3 | PT-514 | Módulo chave fim de curso | 1 | C | detecta a garra fechada |
| 3 | PT-515 | Suporte da chave (uma das 3 alturas) | 1 | F | `C13a`, `C13b` ou `C13c`; imprimir as 3 e escolher na montagem |
| 3 | PT-516 | Capacitor eletrolítico 1000 µF 16 V | 1 | C | |
| 3 | PT-517 | Jumper fêmea-fêmea 20 cm | 6 | C | 2 da chave e 4 do semáforo |
| 2 | PT-520 | Energia | 1 | C | |
| 3 | PT-521 | Power bank 10.000 mAh | 1 | C | |
| 3 | PT-522 | Receptor Qi | 1 | C | |
| 3 | PT-523 | Cabo USB-A para micro-USB, ~30 cm | 1 | C | |

Consumível, fora da lista: super bonder em gel para as 2 juntas da lingueta e do braço. Na opção P, uma gota na junta das metades da caixa.

## Correspondência com o produto do relatório

| Sistema do protótipo | Sistema do produto (seção 17) | O que mudou de princípio |
|---|---|---|
| PT-100 Estrutura e fechamento | TG-100 | carcaça impressa ou de MDF, no lugar da injetada |
| PT-200 Retenção | TG-200 | garra com dentes e lingueta, no lugar de pino com embreagem de esferas |
| PT-300 Liberação | TG-300 | servo com biela recua a lingueta, no lugar do microatuador que leva os ímãs à embreagem |
| PT-400 Indicação | TG-400 | módulo semáforo pronto, no lugar de 3 LEDs na placa |
| PT-500 Controle e energia | TG-500 | ESP32 com expansor e power bank com receptor Qi, no lugar da placa dedicada, da célula e da bobina |

## Pendências da estrutura

- **Servo:** o grupo adotou o MG90S (commit `c62b00c`, de 01/12), e a maquete já desenha esse modelo. Ainda aparece "SG90" no texto de `LIGACOES.md`, em `ligacoes.py` e nos rótulos da maquete. A pinagem dos dois é a mesma, então falta só corrigir os nomes.
- **Cunhas da dobradiça:** as duas carcaças vigentes pedem 2 cunhas (PT-135). A `MESA_2` não as traz, mas a mesa `ESSENCIAL_SO_O_BASICO` traz. Quem imprimir pela `MESA_2` precisa tirá-las do Lote 5.
- **Colunas M3 na `MESA_2`:** a mesa traz as 5 colunas, que só servem à opção M. Na opção P elas já estão fundidas na caixa e sobram.
- **Semáforo:** `LIGACOES.md` diz que ele é preso por "2 pinos impressos (C6)". A montagem e a maquete usam o trilho C10 e um pino C14.
- **Carcaça P sem teste de colisão:** o gerador só confere se a malha fecha e cabe na mesa. A ausência de colisão com o power bank está anotada no commit, mas nenhum teste a repete.
- **Quantidades a conferir na bancada:** jumpers, parafusos M3 e calços do servo.
