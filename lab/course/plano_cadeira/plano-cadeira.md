# Plano da cadeira: DevSecOps Pipeline Lab

> Fonte: `lab/course/plano_cadeira/Tutorial 10 - DevSecOps Pipeline - Plan_2026.pdf` (slides, LES2025, 2026 edition, Naghmeh Ivaki).
> Este ficheiro resume o PDF para não ser preciso voltar a ele. Em caso de dúvida, o PDF é a referência.

## Visão geral

- **Target:** OWASP Juice Shop (aplicação web intencionalmente vulnerável).
- **Pipeline:** GitHub Actions.
- **Três módulos, um único pipeline.** Cada módulo constrói sobre o anterior, e cada um tem um Assignment (A1, A2, A3).
- **Ideia central:** prever o risco → colocar um controlo → provar que funciona → perguntar o que continua sem cobertura.
  Em resumo: **Model → Control → Evidence → Gap**.

| Módulo | Nome | Conteúdo | Assignment |
|---|---|---|---|
| 1 | Plan and Protect | Threat model com rating, pre-commit hook de secret scanning, primeiro workflow | A1 |
| 2 | Build and Scan | Workflow de CI com SAST, SCA e container scanning | A2 |
| 3 | Enforce and Integrate | Security gates, tuning, gate policy e traceability | A3 |

### Pipeline, semana a semana

```
Model threats (M1) → Pre-commit hook (M1) → CI build (M2) → SAST · SCA · image scan (M2) → Gates + tuning (M3)
```

### Como os módulos se ligam

| Módulo | Artefacto | O que fazes |
|---|---|---|
| 1 | Threat list | Identificas e classificas (rate) as ameaças |
| 2 | Repository + CI | Automatizas scans num pipeline real |
| 3 | Matrix + gates | Provas que ameaças ficam cobertas |

**Implicação para o repositório:** as ameaças do A1 são a base da traceability matrix do A3. O workflow do A1 cresce até ao `ci.yml` do A2 e depois recebe os gates do A3. O JSON do Threat Dragon do A1 evolui para "JSON v2" no A3.

## Learning objectives

| Understand | Do | Apply on your own |
|---|---|---|
| DevOps e shift left | Desenhar e classificar ameaças | Mapear ameaças para controlos |
| Threat modeling e STRIDE | Escrever workflows multi-job | Investigar erros do pipeline |
| Porque é que os gates importam | Ler o output dos scanners | Escrever uma gate policy |

---

## Módulo 1: Plan and Protect (→ A1)

### Conceitos (theory)

- **Shift left:** corrigir problemas onde é mais barato, ou seja, na máquina do developer, antes do commit.
- **Threat modeling:** o que pode correr mal? Nomear com **STRIDE**, classificar com **likelihood** e **impact**.
- **DFD e trust boundaries:** interactor (external entity), process, data store, data flow, e os pontos onde a confiança muda.
- **OWASP Top 10:** usado como checklist.

### O que se faz (practice)

1. **Set up repo:** clonar o Juice Shop, fazer push para um repo próprio, correr com Docker Compose.
2. **Rate threats:** DFD, **2 trust boundaries**, **6+ threats**, **top 3**.
3. **Test the hook:** o Gitleaks tem de bloquear um secret falso.
4. **First workflow:** hello-world com **dois jobs** e `needs`.

Ferramentas: Git · Docker · VS Code · Threat Dragon · pre-commit · GitHub (as VMs são fornecidas).

### Worked example (uma ameaça)

Fluxo: `Developer → Local dev environment → GitHub repository → Actions runner → Docker registry`

> **T1 · Secret committed to the repository**
> Component: GitHub repository · STRIDE: Information disclosure
> Risk: Likelihood High · Impact High
> Mitigation: pre-commit secret scanning (developer machine)

### Entrega do A1

- Um **PDF** (relatório).
- DFD com trust boundaries; **6+ rated threats**; **top 3**; **JSON** (export do Threat Dragon).
- Hook test com um secret falso + resposta sobre **bypass**.
- Workflow a correr + **três actions explicadas**.
- **Prazo: quinta, 10 dez · 23:59 · peso 25 %**

---

## Módulo 2: Build and Scan (→ A2)

### Conceitos

- **Workflow anatomy:** `on`, `permissions`, `jobs`, `steps`. Cada job corre num runner novo.
- **`uses`, `run` e pinning:** `uses` chama uma action (`owner/repo@version`). Fixar (pin) versões, porque `@main` pode mudar.
- **`needs` e artifacts:** os jobs correm em paralelo, exceto quando `needs` impõe ordem. Os artifacts passam ficheiros entre jobs.
- **Três tipos de scan:** **SAST** analisa o código, **SCA** analisa as dependências, **container scan** analisa a imagem.

### Pipeline a construir

```
git push to main ─┬─► build (Docker image) ──artifact──► container-scan (Trivy · report mode)
                  ├─► sast-scan (Semgrep)
                  └─► sca-scan (Dependency-Check)
```

Os jobs sem `needs` correm em paralelo; `needs` cria a ordem.

### Investigar o erro (path traversal)

O Dependency-Check reporta:
> "Archive contains a file (../../ftp/legal.md) that would be extracted outside of the target directory"

Perguntas:
1. Porque é que acontece?
2. Onde está a origem? Mostrar evidência.
3. Porque é que é perigoso?
4. Porque é que o build job termina na mesma?

Hint: OWASP Path Traversal.

### Entrega do A2

- Um **PDF** que responde a todas as perguntas do relatório.
- Cada job explicado + **dois `uses`** explicados.
- Investigação do path traversal com evidência.
- **Repo link**, `ci.yml` e **run IDs**.
- **Prazo: quinta, 17 dez · 23:59 · peso 35 %**

---

## Módulo 3: Enforce and Integrate (→ A3)

### Conceitos

- **Security gate:** uma policy em código, por exemplo "fail the build at severity CRITICAL".
- **Block or inform?** Nem todos os findings devem parar o build. A escolha tem de ser deliberada.
- **SARIF:** formato standard que mostra os alertas do Semgrep no separador Security do GitHub.
- **Exceptions e traceability:** uma exception precisa de reason, owner e date. Cada ameaça tem de ser rastreada até um controlo.

### Três gates a inspecionar

| Gate | Comportamento | Tipo |
|---|---|---|
| Container gate | Trivy com `severity CRITICAL` e `exit-code 1` faz falhar o run | **BLOCKS** |
| SAST gate | Resultados do Semgrep vão para o separador Security como SARIF (`\|\| true`) | **INFORMS** |
| SCA gate | Relatório HTML do Dependency-Check guardado como artifact `sca-report` | **INFORMS** |

> **Um container-scan a falhar é o resultado esperado.** Explicá-lo, não escondê-lo.

### Phase 5: Tune the gates

- **5a · Secret scan in CI:** job do Gitleaks com o **histórico completo**. Classificar os findings.
- **5b · Tune one gate:** pôr o Semgrep a bloquear `ERROR`, **ou** criar um `.trivyignore` com reason e date.
- **5c · Gate policy:** uma tabela com o que bloqueia, o que só informa, e quem aprova exceptions.

> O hook pode ser contornado com `--no-verify`. O job de CI não pode.

### Traceability matrix (exemplo do slide)

| Threat | Control | Status |
|---|---|---|
| Secret committed | Gitleaks hook + CI job | Covered |
| Vulnerable base image | Trivy gate in CI | Covered |
| Malicious code in a PR | Semgrep scan (non-blocking) | Partly covered |

É só um exemplo. A matriz final tem de partir das **nossas** ameaças do A1 e incluir **residual risk**.

### Entrega do A3 (final)

- Um **PDF** com os três gates analisados.
- Phase 5: job do Gitleaks + um gate afinado (tuned).
- Tabela da gate policy + traceability matrix.
- **Repo link** + **Threat Dragon JSON v2**.
- **Prazo: segunda, 4 jan 2027 · 23:59 · peso 40 % · FINAL**

---

## Resumo das entregas

| # | Tarefa | Entrega | Prazo | Peso |
|---|---|---|---|---|
| A1 | Rated threat model, hook test, workflow | PDF + JSON | 10 dez 2026 | 25 % |
| A2 | CI com SAST, SCA, container scan | PDF + repo link + `ci.yml` | 17 dez 2026 | 35 % |
| A3 | Gates, tuning, policy, traceability | PDF + repo link + JSON v2 | 4 jan 2027 | 40 % |

- Trabalho **individual** · um PDF por assignment · **evidência para cada afirmação, com run IDs**.
- Todos os prazos às 23:59. Os prazos que não são o de 4 jan são propostas a confirmar com o docente.

## Critérios de avaliação

| Critério | Significado |
|---|---|
| **Evidence** | Screenshots, logs ou ficheiros com run IDs |
| **Understanding** | Palavras próprias, conceitos corretos |
| **Analysis** | Porque aconteceu, não só o que aconteceu |
| **Clarity** | Conciso, ordenado, responde à pergunta |

## Checklist final

**Todos os assignments**
- [ ] Um PDF, com o nome correto
- [ ] Evidência para cada afirmação
- [ ] Explicado por palavras próprias
- [ ] Repositório próprio visível (para o docente)
- [ ] Submetido antes das 23:59

**Por assignment**
- [ ] A1: DFD, 6+ rated threats, JSON, hook test, workflow
- [ ] A2: todas as perguntas, repo link, `ci.yml`
- [ ] A3: gates, Phase 5, policy, matrix, JSON v2
