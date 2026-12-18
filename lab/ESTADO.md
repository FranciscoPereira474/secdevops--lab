# Estado do lab (passagem entre chats)

> Ler no início de cada chat novo, depois do `CLAUDE.md`. Atualizar no fim de cada assignment.
> Última atualização: 18 dez 2026, A3 quase pronto (parte técnica feita, rascunho do relatório commitado; falta o grupo fechar o relatório, os screenshots e a entrega).

## Onde estamos

| Assignment | Estado | Onde |
|---|---|---|
| A1 Plan and Protect | **Entregue** (10 dez 2026, commit `6ac655cef`): PDF + JSON do Threat Dragon. | `lab/a1/entrega/`, `lab/a1/notas.md`, `lab/a1/evidence/` |
| A2 Build and Scan | **Feito**: Requirements + Phases 1–3 com evidência; relatório `lab/a2/report/main.pdf` (commit `540be11c0`). Falta: o grupo reescrever por palavras próprias "Why it is dangerous", o parágrafo sobre `@main` e a Conclusion; **entregar** até 17 dez 2026 (PDF + repo link + `ci.yml`). | `lab/a2/notas.md`, `lab/a2/evidence/`, `lab/a2/report/` |
| A3 Enforce and Integrate | **Quase pronto** (parte técnica feita; relatório ainda é rascunho): Phase 1 (run `50267531493`) e Phase 2 (runs `50273716605` push, `50273763198` manual) com evidência; política e matriz; Threat Dragon JSON v2 (`lab/threat-model/JuiceShop_Threat_Model_v2.json`, gerado por `make_tm_v2.py`); rascunho do relatório `lab/a3/report/main.pdf` (12 páginas, revisto por outro agente, linguagem simplificada; commit `8ef6e5f74`). Falta: ver a checklist [Falta para o A3](#falta-para-o-a3). | `lab/a3/notas.md`, `lab/a3/evidence/`, `lab/a3/report/` |

Quando chegar o enunciado de um novo assignment: transcrevê-lo para `lab/course/enunciados/aN-enunciado.md` (como o do A1 e do A2) antes de começar, para não voltar ao PDF.

## Runs de referência do A2

| Fase | Run | Commit | Resultado |
|---|---|---|---|
| Rename do CI do upstream | `49173557369` | `95ec5aafd` | `startup_failure` (actions fora da allowlist) |
| Phase 1 | `49174765132` (dispatch) | `bfc088406` | `build` ✓ |
| Phase 2 | `49175776868` | `6069bcad4` | `build` ✓, `sast-scan` ✓ (70 findings), `sca-scan` ✗ (path traversal) |
| Phase 3 | `49176390677` attempt 5 | `d10448b3d` | `build`, `sast-scan`, `container-scan` ✓; `sca-scan` ✗; Trivy 10 CRITICAL + 51 HIGH (Node.js), 0 no SO, 3 secrets |

## Ferramentas e ambiente

O trabalho é feito em duas máquinas:

- **macOS (A1):** Docker Compose (`docker-compose.yml`, Juice Shop em `127.0.0.1:3000`, imagem `bkimminich/juice-shop:latest` não fixada: ameaça T4); Threat Dragon 2.6.2 desktop (**Reload antes de gravar** se o JSON foi alterado fora da app: já apagou as ameaças uma vez); pre-commit 4.7.0 (brew); `tectonic` para LaTeX; Python do Homebrew sem `pip install` global (PEP 668; validar YAML com `ruby -ryaml`).
- **Windows (A2, conta GitHub `LucasRibeiroCaetano`, colaborador com push mas **sem admin**):** Git Bash + PowerShell; `pre-commit` via `pip` (hook instalado no clone); MiKTeX com `latexmk`/`pdflatex` (compilar em `lab/a2/report` com `latexmk -pdf main.tex`, limpar com `latexmk -c`); Python 3.13 com PyYAML e Pillow; Brave como browser por defeito (com sessão GitHub). Clone precisa de `core.longpaths=true`.
- Em ambas: hook Gitleaks v8.28.0 (`.pre-commit-config.yaml`); `gh` autenticado.

## GitHub (repo `FranciscoPereira474/secdevops--lab`, privado, branch `main`)

- **Actions ativas**, com restrições (Settings → Actions → General; **só o Francisco, dono do repo, pode mudar**):
  - **allowlist** atual: `actions/cache/restore@*, actions/cache/save@*, actions/cache@*, actions/checkout@*, actions/download-artifact@*, actions/upload-artifact@*, aquasecurity/setup-trivy@*, aquasecurity/trivy-action@*, dependency-check/Dependency-Check_Action@*, docker/build-push-action@*, docker/setup-buildx-action@*, github/codeql-action/upload-sarif@*, gitleaks/gitleaks-action@*` (as duas últimas acrescentadas a 18 dez para o A3). Cuidados (todos já aconteceram): separar com **vírgulas**, cada entrada acaba em **`@*`** (os asteriscos perdem-se ao copiar de texto formatado), e `owner/repo@*` **não** cobre sub-caminhos (`actions/cache/restore` é outra entrada). Actions compostas puxam outras: ler o `action.yml` antes (ex.: `trivy-action` → `setup-trivy` → `cache/restore`, `cache/save`, `checkout`). **No A3** acrescentar o que os gates usarem (ex.: `github/codeql-action/upload-sarif` para SARIF, a action do Gitleaks).
  - **pinning por SHA obrigatório**: todas as actions com `@<sha40> # vX.Y.Z`. Quando um run falha em 0–3 s com `startup_failure` ou no "Set up job", a causa costuma ser esta; a mensagem exata só aparece na UI do GitHub (annotation), não no `gh`.
  - token por defeito só de leitura; Actions não criam nem aprovam PRs.
- Workflows ativos: só **`CI Pipeline`** (`.github/workflows/ci.yml`, ID `439849817`: o GitHub reaproveitou o ID do antigo workflow do upstream porque o caminho é o mesmo). Cada push para `main` corre-o (~4 min) e o run termina em *failure* por causa do `sca-scan`; é esperado. Desativados (`disabled_manually`, ficheiros mantidos): os 17 do upstream, incluindo o antigo `ci.yml` agora `juice-shop-ci.yml` (novo ID `452755776`), e o `Hello World` do A1.
- O repo passou a **público** (visível para o docente). `main` continua **sem proteção** (`protected: false`): os gates do A3 só põem o run a vermelho, não impedem push/merge. Em repo público a branch protection com required status checks já está disponível (decisão do Francisco).

## Estado do `ci.yml` (fim do A2)

Jobs: `build` (Buildx, exporta `/tmp/juice-shop-image.tar`, artifact `juice-shop-image` ~116 MB) → `container-scan` (`needs: build`, Trivy v0.36.0 da action / Trivy 0.70.0, `CRITICAL,HIGH`, `exit-code: '0'`); em paralelo `sast-scan` (`pip install semgrep`, `semgrep scan --config auto`, sem `--error`) e `sca-scan` (Dependency-Check fixado no SHA de `main` `1e54355a8`, não na tag `1.1.0`, que está desatualizada e ignora `out`/`args`). Versões das actions = as do enunciado (checkout v4.4.0, buildx v3.12.0, build-push v5.4.0, upload v4.6.2, download v4.3.0); dão aviso de Node 20 deprecado.

## Falta para o A3

Entrega: **4 jan 2027, 23:59**: PDF + repo link + Threat Dragon JSON v2.

- [ ] Reescrever por palavras próprias os 11 parágrafos `% DRAFT` de `lab/a3/report/main.tex` (grupo).
- [ ] Confirmar os 3 pontos `% CONFIRM`: política e classificações da matriz (grupo). Se a matriz mudar, voltar a correr `lab/threat-model/make_tm_v2.py`.
- [ ] Screenshot `lab/a3/evidence/p1-8-code-scanning.png`: Security → Code scanning no GitHub (alguém com sessão iniciada).
- [ ] Screenshot `lab/a3/evidence/p3-1-threat-dragon-v2.png`: v2 aberto no Threat Dragon (Francisco; fazer Reload antes de gravar).
- [ ] Confirmar com a docente se o PDF é individual (o plano diz "one PDF each"; a capa tem os três nomes).
- [ ] Recompilar o relatório (`latexmk -pdf main.tex` em `lab/a3/report/`, depois `latexmk -c`); os screenshots entram sozinhos.
- [ ] Montar `lab/a3/entrega/` (PDF + JSON v2 + link do repo), como no A2.
- [ ] Entregar.

## Estado do `ci.yml` (fim do A3)

Jobs: `build` → `container-scan` (checkout + Trivy v0.36.0 com `severity: CRITICAL`, `ignore-unfixed: true`, `exit-code: '1'`, `trivyignores: .trivyignore`; falha com 7 CRITICAL, esperado); `secret-scan` (Gitleaks v2.3.9, `fetch-depth: 0`; em push só vê os commits novos, histórico completo só em `workflow_dispatch`/`schedule`: 218 findings); `sast-scan` (Semgrep → SARIF → `upload-sarif` v3.39.7, `|| true`, 70 alertas em Code scanning); `sca-scan` (Dependency-Check, artifact `sca-report`; falha nos zips de teste, não por CVEs). Exceção documentada: `.trivyignore` com CVE-2015-9235 (jsonwebtoken), reason/owner/review date 2027-01-15.

## Regras que continuam a valer

- **Nunca escrever por extenso keys de teste** em ficheiros versionados: o hook bloqueia o commit. Usar `AKIAQWERTY**********`.
- Threat Dragon: **Reload antes de gravar** se o JSON foi alterado fora da app.

## Ameaças do A1 (base da traceability matrix do A3)

| # | Ameaça | Componente | STRIDE | Risk (grupo) | Controlo (estado no fim do A2) |
|---|---|---|---|---|---|
| T1 | Secret committed to the repository | GitHub Repository | I | 9 High | Hook Gitleaks (A1). Trivy encontra a chave RSA dentro da imagem (A2, só reporta). Falta Gitleaks no CI (A3) |
| T2 | Unreviewed or malicious code pushed to main | git push | T | 6 High | CI corre em `pull_request` (A2). Branch protection/gates no A3 (limitado em repo privado) |
| T3 | Poisoned pipeline execution / untrusted actions | Actions Runner | E | 3 Medium | Pinning por SHA + allowlist + `permissions: contents: read` (aplicado; bloqueou actions não aprovadas várias vezes no A2) |
| T4 | Unpinned or tampered container image | Pull image | T | 4 Medium | Imagem construída no nosso pipeline + Trivy (A2, report-only); container gate (A3) |
| T5 | Vulnerable third-party dependencies | Juice Shop App | E | 4 Medium | Dependency-Check (A2, falha por erro de análise) + Trivy (61 findings Node.js) |
| T6 | SQL injection | Juice Shop App | T | 6 High | Semgrep encontra SQLi em `routes/login.ts` e `routes/search.ts` (A2, informa); SAST gate (A3) |
| T7 | XSS steals the session token | Web Browser | I | 2 Low | SAST (parcial) |
| T8 | Account impersonation | Customer / User | S | 3 Medium | Risco residual |
| T9 | Unauthorized access to stored data | Juice Shop Database | I | 6 High | Risco residual |
| T10 | Unsigned commits and insufficient audit trail | GitHub Repository | R | 2 Low | Risco residual |
| T11 | Denial of service through resource-exhausting requests | Juice Shop App | D | 4 Medium | Risco residual |

## Como o utilizador gosta de trabalhar (além do `CLAUDE.md`)

- No A1 o utilizador corria ele próprio os commits e pushes. **No A2 (Lucas, Windows) pediu-me para fazer os commits e pushes** (sem `Co-Authored-By`); perguntar no início de cada chat qual prefere.
- Alterações às definições do repo (allowlist, visibilidade) são pedidas ao Francisco: dar-lhe o texto exato a colar, numa só linha.
- Quando ele não percebe uma explicação, refazê-la mais simples, com um exemplo concreto, em vez de repetir os termos técnicos.
- Evidências com nome `pN-M-descricao.ext` em `lab/aN/evidence/` (outputs de terminal em `.txt`). Screenshots do GitHub: abrir o run no Brave e capturar a janela com PowerShell (`CopyFromScreen`), recortando só a página.
- Desenvolvimento a sério (workflows, configs, JSON do threat model, relatórios): um agente implementa e outro revê; correções pequenas do revisor aplicam-se diretamente.
