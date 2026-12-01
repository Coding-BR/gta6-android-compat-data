# Organização das submissões

```text
submissions/
  <login-github-em-minusculas>/
    <YYYY-MM>/
      <id-da-coleta>/
        report.json
```

Exemplo: `submissions/coding-br/2026-12/20261201T153000Z-a1b2c3d4/report.json`. O identificador combina data/hora UTC e sufixo aleatório; não use serial do aparelho.

- O login vem da conta GitHub que abre o pull request. O validador exige que o login no JSON e o primeiro diretório coincidam com o autor esperado, sem diferenciar maiúsculas/minúsculas; o mantenedor fornece esse login ao validar o PR.
- Um diretório representa uma execução em uma máquina. Uma nova execução ganha outro ID.
- `YYYY-MM` deve corresponder ao mês de `collected_at_utc`.
- Só `report.json` pode ser adicionado sob `submissions/`; binários, dumps e logs devem ficar fora deste repositório.
- Revisões no schema usam `schema_version` novo e preservam relatórios históricos.
- A pasta de submissões inicia vazia; o modelo não é uma medição.
