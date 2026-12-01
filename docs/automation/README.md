# Ativação da validação no GitHub

`validate-report.yml.example` contém o workflow pronto para validar os relatórios alterados e comparar o login do caminho com o autor do PR. Para ativá-lo, copie-o para `.github/workflows/validate-report.yml`.

O token GitHub usado para publicar este repositório não possui o escopo `workflow`, então o arquivo fica como exemplo e não executa no CI por enquanto. O validador Python continua disponível para uso local e revisão dos PRs.
