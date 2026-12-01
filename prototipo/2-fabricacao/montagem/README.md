# Montagem de conjunto da v4 (para o Fusion)

| Arquivo | O que é |
|---|---|
| `TagAndGo_v4_montagem.step` | montagem completa: as 6 peças impressas, os comprados com detalhe realista, os jumpers com housing Dupont e os parafusos, cada um como componente com nome e cor |
| `INTERFERENCIAS_v4.md` | conferência automática dos comprados e da fiação contra as peças impressas |

## Como abrir no Fusion

1. **Arquivo → Abrir → Abrir do meu computador** e escolha o `.step`. Também dá para arrastar o arquivo para o painel de dados.
2. O Fusion cria um projeto com a árvore:
   - `1 Pecas impressas`: V4-1 a V4-6;
   - `2 Comprados`: ESP32 + expansor, servo, chave, semáforo, power bank, Qi, cabo USB e capacitor;
   - `3 Fiacao`: um componente por ligação, com o fio e o housing;
   - `4 Fixadores`: os parafusos.
3. Para avaliar:
   - **Inspecionar → Interferência** com tudo selecionado. Os únicos encostos esperados são as nervuras do berço nas orelhas do servo, a rosca dos parafusos nos furos-piloto, a alavanca da chave no gancho e os plugues dentro dos conectores.
   - **Inspecionar → Análise de seção**, com plano em y = 25,5, para ver o gancho, a lingueta e o trilho.
   - Esconder a tampa e a garra para ver o interior.

A montagem está na posição **travada**: servo a 65°, lingueta dentro do entalhe e garra fechada.

## O que é real e o que é estimado

As peças impressas são exatamente as dos STLs de `1-produto/`. No STEP, as superfícies curvas aparecem facetadas, porque o modelo vem de um script de malha. Medidas, seções e interferências funcionam normalmente. Para mudar uma cota, altere `4-ferramentas/tagandgo_v4.py` e rode de novo.

Os comprados seguem `0-gestao/medidas-reais.md`. Estes pontos são estimativas e precisam ser conferidos com as peças na mão:

- **Expansor:** a posição do P4, do USB-C e do micro-USB e a ordem dos pinos na fileira. O modelo supõe a fileira EN…VIN do lado da frente, com GPIO 33, 25, 26, 27, 12 e 13. Confira na serigrafia.
- **Servo:** a saída do cabo e a altura do braço plástico. O modelo usa o caso mais alto (16,7 mm acima da orelha).
- **Chave:** a alavanca, modelada como uma lâmina apertada pelo gancho.
- **Semáforo:** o passo dos LEDs (12,5 mm).
- **Power bank:** a posição das portas USB-A, USB-C e USB-A na face curta.
- **Receptor Qi:** a ligação no power bank (ver abaixo).

## O que a montagem realista mostrou

- **Carga do power bank.** O receptor Qi termina num micro-USB. Na v3 ele ligava na entrada micro-USB da lateral do power bank, mas na v4 não há espaço lateral para o plugue. O modelo usa um **adaptador micro-USB fêmea → USB-C macho 90°** na entrada USB-C da face curta, com o rabicho passando pela canaleta do fundo da base. **Conferir se o USB-C do power bank aceita carga (entrada).** Se não aceitar, a base precisa de ~10 mm a mais de largura para o plugue lateral.
- **Chave.** Com a microchave modelada com altura real, ela ficava rente ao trilho da lingueta. O pedestal desceu 1 mm, e a alavanca ainda alcança o gancho.
- **Semáforo.** A barra de pinos encostava na guia do corpo. A guia baixou para 5 mm.
- **Fiação.** Os jumpers sobem dos pinos, correm a ~24 mm acima da prateleira (por cima do ESP32) e ficam fora do alcance do braço do servo e da lingueta em todo o curso. O cabo do servo passa por trás, acima do corpo dele.
