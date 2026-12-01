# PT-500 Controle e energia

**Função:** receber a ordem de liberação do servidor, ler a chave, comandar o servo e o semáforo, e alimentar tudo.

| Subsistema | Peças | Pasta |
|---|---|---|
| PT-510 Controle e sensores | ESP32 e expansor (comprados), C7 suporte do expansor, chave fim de curso (comprada), C13 suporte da chave em 3 alturas, capacitor, jumpers | [`PT-510_controle_e_sensores/`](PT-510_controle_e_sensores/) |
| PT-520 Energia | power bank, receptor Qi e cabo USB (todos comprados) | não tem arquivo próprio; ligações em `PT-510_controle_e_sensores/LIGACOES.md` |

- Ligações pino a pino: [`PT-510_controle_e_sensores/LIGACOES.md`](../../../../1-produto/PT-500_controle_e_energia/LIGACOES.md).
- Firmware de bancada: [`PT-510_controle_e_sensores/firmware/teste_bancada/`](../../../../1-produto/PT-500_controle_e_energia/firmware/teste_bancada/).
- O servidor e as páginas ficam fora do produto, em [`3-software/`](../../../../3-software/).
