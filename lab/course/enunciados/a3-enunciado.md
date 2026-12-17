# A3: Exercise 3 – Security Gates (transcrição)

> Fonte: `Tutorial 10 – DevSecOps Pipeline - Exercise 3 (2026 Edition).pdf` (LES2026). Em caso de dúvida, o PDF é a referência.
> Entrega (do plano da cadeira, não do enunciado): 4 jan 2027, 23:59 · PDF + repo link + Threat Dragon JSON v2. Peso 40 %.

## Objetivos

- Implementar e configurar security gates num pipeline CI/CD.
- Distinguir scans informativos de gates que bloqueiam.
- Definir políticas: que findings bloqueiam o build e quais só são reportados para investigação.
- Perceber como os gates ajudam a prevenir ameaças ao longo do ciclo de desenvolvimento.
- Traceability entre ameaças identificadas, controlos de segurança e evidência do pipeline.
- Avaliar a eficácia e as limitações dos controlos automáticos.

## Phase 1 – Capstone: Implementing Security Gates

Passar os scans passivos a gates definidos por política. Atualizar os três jobs de scan: SAST, SCA e container scanning.

### 1.1 SAST

O `sast-scan` corre o Semgrep e envia os resultados para o separador Security do GitHub:

```yaml
sast-scan:
  runs-on: ubuntu-latest
  permissions:
    contents: read
    security-events: write
    actions: read
  steps:
    - uses: actions/checkout@v4
    - name: Run Semgrep SAST scan
      run: |
        pip install semgrep
        semgrep scan --config auto --sarif \
          --output semgrep.sarif || true
    - name: Upload SARIF to Security tab
      if: always()
      uses: github/codeql-action/upload-sarif@v3
      with:
        sarif_file: semgrep.sarif
```

Nesta configuração inicial os findings do Semgrep são reportados mas não bloqueiam o pipeline de propósito.

### 1.2 SCA

```yaml
sca-scan:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v4
    - name: Run OWASP Dependency-Check
      uses: dependency-check/Dependency-Check_Action@main
      with:
        project: "juice-shop"
        path: "."
        format: "HTML"
        out: "reports"
        args: "--disableYarnAudit"
    - name: Upload SCA report
      if: always()
      uses: actions/upload-artifact@v4
      with:
        name: sca-report
        path: reports/dependency-check-report.html
        if-no-files-found: warn
```

O relatório é informativo, não é um gate configurado explicitamente.

### 1.3 Container security (Trivy)

No `container-scan`, substituir o step do Trivy por este gate:

```yaml
- name: Scan image with Trivy (security gate)
  uses: aquasecurity/trivy-action@0.28.0
  with:
    input: /tmp/juice-shop-image.tar
    format: table
    severity: CRITICAL
    ignore-unfixed: true
    exit-code: '1'
```

O pipeline falha quando o Trivy encontra vulnerabilidades CRITICAL com fix disponível. **Importante:** o `build` tem de continuar a gerar `/tmp/juice-shop-image.tar`.

### 1.4 Commit e execução

Commit: `feat: Implement security gates`. Push e correr o workflow.

**Report – Phase 1** (para cada scan, descrever o output e dar a nossa avaliação):

1. **Container security:** analisar o output do Trivy. Que vulnerabilidades foram encontradas? O gate bloqueou o pipeline? Explicar.
2. **SAST:** ver os alertas em GitHub → Security → Code scanning. Que tipos de problemas foram encontrados?
3. **SCA:** analisar o artifact `sca-report`. Que dependências têm vulnerabilidades conhecidas? Qual o impacto potencial?
4. Qual o resultado final do workflow? Que jobs passaram ou falharam, e porquê?
5. Porque é que o comando do Semgrep acaba em `|| true`? Que implicações tem?
6. O que muda `ignore-unfixed: true` no Trivy? Que limitações de segurança introduz?

## Phase 2 – Tune the Gates and Close the Loop

Reforçar os controlos e acrescentar secret scanning ao pipeline.

### 2.1 Secret scanning no CI (obrigatório)

O controlo local do Exercise 1 (hook) pode ser contornado com `--no-verify`. Acrescentar secret scanning do lado do servidor:

```yaml
secret-scan:
  runs-on: ubuntu-latest
  permissions:
    contents: read
  steps:
    - uses: actions/checkout@v4
      with:
        fetch-depth: 0
    - name: Run Gitleaks
      uses: gitleaks/gitleaks-action@v2
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

`fetch-depth: 0` traz o histórico completo para o Gitleaks ver commits anteriores. **Importante:** o Juice Shop tem secrets e credenciais falsos de propósito, por isso há findings. Distinguir dados de teste intencionais dos tipos de secret que seriam um risco real num projeto a sério.

### 2.2 Afinar mais um gate (escolher UMA opção)

**Opção A – SAST passa a gate que bloqueia.** Mudar o comando para:

```
semgrep scan --config auto --severity ERROR \
  --error --sarif --output semgrep.sarif
```

e tirar o `|| true`. O Semgrep sai com código ≠ 0 quando há findings de severidade ERROR. Correr de novo e comparar com a Phase 1. Discutir:
- Que findings fazem agora falhar o pipeline?
- O SARIF continua a ser enviado?
- Vantagens e desvantagens de bloquear o build com base em findings de SAST.

**Opção B – Exceção de segurança documentada.** Criar `.trivyignore` na raiz com um CVE do relatório anterior do Trivy e um comentário com: razão da exceção; pessoa/equipa que aceita o risco; data de revisão. Exemplo:

```
# Accepted exception
# Reason: No suitable upgrade currently available.
# Owner: Development Team
# Review date: 2027-01-15
CVE-YYYY-NNNNN
```

No step do Trivy acrescentar `args: "--ignorefile .trivyignore"`. Correr de novo e analisar o efeito: a vulnerabilidade documentada continua a ser reportada?

### 2.3 Política dos security gates

Tabela para os quatro controlos (ponto de partida; adaptar à nossa implementação e justificar):

| Controlo | O que bloqueia o build? | O que só informa? | Quem revê exceções? |
|---|---|---|---|
| SAST | Limiar de severidade definido | Findings de severidade inferior | Security team |
| SCA | Dependências vulneráveis definidas pela política | Outros findings de dependências | Security team / development team |
| Container scanning | Vulnerabilidades CRITICAL com fix disponível | Outras vulnerabilidades | Security team / DevOps team |
| Secret scanning | Exposição confirmada de secret | Falsos positivos documentados | Security team |

**Report – Phase 2:**

1. Evidência da execução do Gitleaks e dos findings.
2. Evidência da opção escolhida (A ou B).
3. Tabela de política atualizada.
4. Traceability matrix que liga as ameaças do Exercise 1 aos controlos implementados, com as colunas: ameaça (Exercise 1) · controlo implementado · evidência no pipeline (run / relatório) · cobertura (Covered / Partly covered / Not covered). Justificar em poucas palavras cada classificação de cobertura.

## Formato do relatório

Um PDF por assignment, responde a todas as perguntas **Report**. Conciso e com evidência; o número de páginas não conta.
