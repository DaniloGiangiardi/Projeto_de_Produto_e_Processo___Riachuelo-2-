# Protótipo Tag&Go (PRO3474, Grupo 4)

Prova de conceito do Tag&Go, na **versão A**. A garra com dentes prende a roupa e uma lingueta movida por servo a trava. Depois do pagamento, o ESP32 recebe a ordem do servidor e o servo recua a lingueta. O protótipo simplifica o produto do relatório (seção 17) e tem estrutura de produto própria, com códigos **PT**. Ela está descrita em [`ESTRUTURA_DO_PRODUTO.md`](ESTRUTURA_DO_PRODUTO.md).

## Pastas

```
prototipo/
├── ESTRUTURA_DO_PRODUTO.md       árvore PT-000, lista estruturada, decisões e pendências
├── 0-gestao/                     pedido de materiais (v2), cotações e medidas reais das peças compradas
├── 1-produto/                    uma pasta por sistema e subsistema, com as peças avulsas (STL)
│   ├── PT-100_estrutura_e_fechamento/
│   ├── PT-200_retencao/
│   ├── PT-300_liberacao/
│   ├── PT-400_indicacao/
│   └── PT-500_controle_e_energia/  ← ligações e firmware em PT-510
├── 2-fabricacao/                 mesas da impressora, chapas do laser, Cura, montagem e verificação
├── 3-software/                   plano do software e servidor Flask (fora da fronteira do produto)
├── 4-ferramentas/                scripts que geram as peças e as maquetes 3D (abrir maquete_v3.html)
└── 9-historico/                  versões e arquivos que saíram de uso
```

A separação segue a da disciplina entre **produto** e **processo**. Em `1-produto/` está o que cada peça é. Em `2-fabricacao/` está como ela é feita: as peças arrumadas na mesa, a configuração do Cura e a ordem de montagem.

## O que está vigente (01/12/2026)

| Parte | Vigente | Onde |
|---|---|---|
| Mecanismo | Versão A, geração v3 | `1-produto/` (peças avulsas) e `2-fabricacao/mecanismo_PLA/` |
| Carcaça | Duas opções, monte uma: **P** (100% PLA) ou **M** (MDF + M3). Pelo commit de 01/12, o grupo está montando a M. | `2-fabricacao/carcaca_PLA/` e `2-fabricacao/carcaca_MDF_M3/` |
| Ligações e firmware | v3, firmware de bancada | `1-produto/PT-500_controle_e_energia/PT-510_controle_e_sensores/` |
| Software | Plano v0.1, ainda não implementado | `3-software/` |
| Compras | Pedido v2 | `0-gestao/` |

## Como regenerar

Os arquivos de peça e de mesa são gerados pelos scripts de `4-ferramentas/`. Para mudar uma medida, altere o script e rode de novo, em vez de editar o STL. Os scripts gravam nas pastas certas por meio de `4-ferramentas/caminhos.py`. Se uma pasta mudar de lugar, basta mudar esse arquivo.

```
cd prototipo/4-ferramentas
python tagandgo_v2.py              # base do mecanismo (grava stl_v2/, que é intermediário)
python tagandgo_v3.py              # peças avulsas → 1-produto/
python mesas_impressao.py          # lotes → 2-fabricacao/mecanismo_PLA/lotes/
python carcacas_lisas.py           # carcaça M → 2-fabricacao/carcaca_MDF_M3/
python gerar_carcaca_pla_e_zip.py  # carcaça P, renders e ZIP de M3
python verificar.py                # testes → 2-fabricacao/VERIFICACAO.md
```

Dependências: `manifold3d`, `trimesh`, `numpy`, `ezdxf`, `matplotlib`. As mesas `MESA_1` e `MESA_2` (`2-fabricacao/mecanismo_PLA/2_mesas/`) e o ZIP 100% PLA não têm script no repositório.

## Pendências

As pendências da estrutura do produto estão em [`ESTRUTURA_DO_PRODUTO.md`](ESTRUTURA_DO_PRODUTO.md#pendências-da-estrutura). Pelo diagnóstico, faltam ainda:

- `montagem.md` ainda descreve o fechamento da caixa de cunhas, e o `LEIA-ME-v3` ainda diz "sem parafusos".
- `3-software/server.py` ainda é só um esqueleto.
- `4-ferramentas/mesas_pla_3d.html` lista duas mesas que não existem no repositório (`TUDO_QUE_FALTA_UNICO.stl` e `MESA_2_SO_O_QUE_FALTA_MDF.stl`). Essas abas aparecem vazias.
- O repositório não registra resultado do teste de bancada ("Primeiro teste" em `LIGACOES.md`).
