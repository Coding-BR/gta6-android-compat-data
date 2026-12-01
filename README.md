# Dados de compatibilidade Android

Repositório público para relatórios pequenos e estruturados de hardware, drivers, API gráfica, desempenho e falhas em ensaios de compatibilidade. Tudo que for mesclado ficará visível publicamente, inclusive o login do autor. Não contém o jogo, binários, assets ou dumps.

## Como contribuir

1. Leia [escopo e privacidade](docs/escopo-e-privacidade.md).
2. Use o [guia de preenchimento](docs/guia-de-coleta.md) para identificar CPU, GPU, driver e API.
3. Copie [o modelo](templates/report.json) e preencha CPU, GPU, versão do driver e API usados.
4. Coloque um relatório por execução em `submissions/<login-github>/<YYYY-MM>/<id-da-coleta>/report.json`. Use o login do GitHub em minúsculas.
5. Abra um pull request a partir da sua conta. O validador local verifica estrutura, schema, login e autoria informada; o mantenedor confere que o autor do PR é dono da pasta.

Exemplo de caminho: `submissions/coding-br/2026-12/20261201T153000Z-a1b2c3d4/report.json`. Ainda não há execuções comunitárias registradas; não trate o exemplo como medição.

## Dados que ajudam

CPU, GPU, driver, memória, API gráfica, revisão do harness, estágio alcançado, frame times, uso de recursos, estado térmico e erros resumidos permitem comparar máquinas e localizar regressões. Para comparar PC e Android, use o mesmo `scenario_id` quando isso fizer sentido e envie relatórios separados por aparelho.

Esses dados melhoram o diagnóstico e a priorização; não revelam por si só chamadas internas do jogo nem reconstroem a ABI. O estado atual do projeto não possui trace de chamadas reais do jogo: há inventário PE/cobertura estática e resultados de fixtures sintéticas.

## Estrutura

- `schema/`: contrato versionado do JSON.
- `templates/`: modelo para nova coleta.
- `submissions/<login>/<YYYY-MM>/<id>/`: uma execução por arquivo.
- `tools/`: validador local para relatórios.
- `docs/automation/`: modelo opcional de workflow para ativar quando o repositório tiver permissão de workflow.

## Validação local

```powershell
py -3 tools/validate_reports.py --owner SEU-LOGIN --files caminho/para/report.json
```

Somente `report.json` é aceito dentro de `submissions/`. O mantenedor rejeita pull requests com outros arquivos ali, dados pessoais ou identificadores do aparelho.
