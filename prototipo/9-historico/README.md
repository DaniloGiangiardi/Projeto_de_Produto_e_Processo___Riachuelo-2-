# Histórico do protótipo

Aqui fica o que saiu de uso. Nada foi apagado, e o git guarda a versão anterior de cada arquivo. Não use estes arquivos para fabricar.

| Pasta | O que é | Por que saiu |
|---|---|---|
| `v3_versao_A_MDF_e_PLA/` | Versão A, geração v3 (até 01/12/2026): peças avulsas na estrutura PT antiga, as carcaças de MDF + M3 e 100% PLA em 2 metades, mesas, lotes, ZIPs, montagem e verificação | Substituída pela v4: 6 peças impressas sem suporte no lugar de 49, caixa com ~55% menos volume. Os scripts da v3 em `4-ferramentas/` ainda gravam aqui. |
| `v0_outubro/` | Primeira rodada (out/2026): README antigo, gêmeo digital `simulacao-3d.html`, `animacao.html`, `dados.js`, orçamento, pedido v1, guias e notas | Descrevia as variantes antigas (embreagem e ímãs, lingueta com mola, garra com rasgos). O pedido v2 está em `0-gestao/`. |
| `v0_outubro/cotacoes-v1/` | Primeiras cotações | Substituídas pelas de `0-gestao/cotacoes/` |
| `pesquisa_MVP_bateria/` | Pesquisa e relatório do MVP da etiqueta a bateria | Base da v0, que foi superada |
| `geracoes_anteriores_mecanismo/` | Gerações de 27 e 28/11: peças `stl/`, versão com cabo em laço (`stl_cabo/`), lingueta (`stl_lingueta/`), caixa de MDF (`stl_mdf/`), garra com dentes 1ª versão (`stl_dentes/`), SVGs de caixa (`mdf/`), os scripts que as geravam e as maquetes v2 | A v3 (`4-ferramentas/tagandgo_v3.py`) substituiu todas. O `LEIA-ME-v3` diz "esta é a versão a usar". |
| `versao_B/stl/` | Versão B: garra com o pino de uma etiqueta de loja e ímãs | Parada: a caixa dela nunca foi gerada, e a etiqueta vinha do exterior. `tagandgo_v3.py` ainda grava estes arquivos quando roda. |
| `carcacas_descartadas/MDF_cunhas/` | Caixa de MDF montada só com espigas e cunhas | Substituída pelas carcaças P e M. `mesas_impressao.py` ainda grava aqui, e `verificar.py` ainda testa estes DXF. |
| `carcacas_descartadas/A_lisa_cola/` e `A_lisa_encaixe/` | Carcaças lisas com cola PVA e por encaixe com pinos rentes | O grupo ficou com a carcaça M3 e a 100% PLA. `carcacas_lisas.py` ainda gera estas pastas. |
| `carcacas_descartadas/PLA_PRONTO_copias_dos_lotes/` | Cópias idênticas dos lotes de `v3_versao_A_MDF_e_PLA/2-fabricacao/mecanismo_PLA/lotes/` e das colunas M3 | Eram duplicatas: mesmo conteúdo, byte a byte. |
