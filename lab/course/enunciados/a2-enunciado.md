# A2: Exercise 2 – Build, Scan and Enforce (transcrição)

> Fonte: `Tutorial 10 – DevSecOps Pipeline - Exercise 2 (2026 Edition).pdf` (LES2026). Em caso de dúvida, o PDF é a referência.
> Entrega: 17 dez 2026, 23:59 · PDF + repo link + `ci.yml` + run IDs.

## Objetivos

- Workflow multi-job que constrói uma imagem Docker, corre jobs em paralelo e ordena-os com `needs`.
- Integrar SAST (Semgrep), SCA (OWASP Dependency-Check), container scanning (Trivy) e secret scanning (Gitleaks) como jobs.
  (Os gates ficam para o exercício seguinte, A3.)

## Requirements

- Repo do A1 (cópia própria, com o workflow da Phase 4). Para começar limpo, pode-se tirar o workflow antigo de `.github/workflows/` (mantendo o repo e o histórico).
- O Juice Shop já tem `.github/workflows/ci.yml` (`CI/CD Pipeline`), o mesmo nome do ficheiro da Phase 1. Antes de começar:
  ```
  git mv .github/workflows/ci.yml .github/workflows/juice-shop-ci.yml
  git status
  git commit -m "chore: Rename Juice Shop's original CI workflow"
  git push
  ```
  Depois desativá-lo no separador Actions (CI/CD Pipeline → Disable workflow): jobs como `e2e-test` precisam de secrets que a cópia não tem.

## Phase 1 – The CI foundation: building the container

Criar `.github/workflows/ci.yml`:

```yaml
name: CI Pipeline
on:
  push:
    branches: ["master"]
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3
      - name: Build the Docker image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: false
          tags: juice-shop-image:latest
```

O branch por defeito do Juice Shop é `master`; com `main` os pushes nunca arrancariam o pipeline. Se a cópia usa outro branch por defeito, pôr esse nome.

Commit: `feat: Add initial CI workflow` (`git add .github/workflows/ci.yml`, commit, push) e seguir o run no Actions.

**Report:** evidência de um run completo (URL ou ID) e explicação simples de cada secção do `ci.yml`, incluindo `permissions` e o trigger `pull_request`. Porque é que o push trigger diz `master`, e o que aconteceria com `main`?

## Phase 2 – Integrating SAST and SCA scanning

Dois jobs em paralelo com `build` (Semgrep via CLI; `returntocorp/semgrep-action` está arquivado):

```yaml
  sast-scan:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4
      - name: Run Semgrep SAST scan
        run: |
          pip install semgrep
          semgrep scan --config auto
  sca-scan:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4
      - name: Run OWASP Dependency-Check
        uses: dependency-check/Dependency-Check_Action@main
        with:
          project: "juice-shop"
          path: "."
          format: "HTML"
          out: "reports"
          args: "--disableYarnAudit"
```

Commit: `feat: Add SAST and SCA scanning jobs`, push, ler o run.

**Report:**
- Descrever cada job. Como sabe o GitHub Actions onde encontrar o que um `uses` refere? Explicar dois `uses`. Porque é `dependency-check/Dependency-Check_Action@main` pior do que uma versão fixada?
- Investigar o erro *"Archive contains a file (../../ftp/legal.md) that would be extracted outside of the target directory"*: porque ocorre, qual a origem (com evidência), porque é perigoso (OWASP Path Traversal), e porque é que os outros jobs terminam na mesma?

## Phase 3 – Container image security scanning

`build` passa a exportar a imagem como artifact; novo job `container-scan` com `needs: build`, **só reporta**:

```yaml
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - name: Build and export image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: false
          tags: juice-shop-image:latest
          outputs: type=docker,dest=/tmp/juice-shop-image.tar
      - name: Upload artifact
        uses: actions/upload-artifact@v4
        with:
          name: juice-shop-image
          path: /tmp/juice-shop-image.tar
  container-scan:
    runs-on: ubuntu-latest
    needs: build
    steps:
      - name: Download artifact
        uses: actions/download-artifact@v4
        with:
          name: juice-shop-image
          path: /tmp
      - name: Scan image with Trivy (report only)
        uses: aquasecurity/trivy-action@<tag>
        with:
          input: /tmp/juice-shop-image.tar
          format: table
          severity: CRITICAL,HIGH
          exit-code: '0'
```

`<tag>` = release atual de `aquasecurity/trivy-action` (ver releases; o README mostra p.ex. `v0.36.0`). Manter `sast-scan` e `sca-scan`. Commit: `feat: Add container scanning job`.

**Report:** descrever cada job; como chega a imagem de `build` a `container-scan`? Qual o output final do workflow? Justificar com evidência dos logs, incluindo quantos findings CRITICAL e HIGH o Trivy lista e o que significa `exit-code: '0'`.

## Formato do relatório

Um PDF por assignment, responde a todas as perguntas **Report**. Conciso e com evidência; o número de páginas não conta.
