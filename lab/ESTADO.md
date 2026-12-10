# Estado do lab (passagem entre chats)

> Ler no início de cada chat novo, depois do `CLAUDE.md`. Atualizar no fim de cada assignment.
> Última atualização: 5 dez 2026, fim do A1 (falta só o relatório).

## Onde estamos

| Assignment | Estado | Onde |
|---|---|---|
| A1 Plan and Protect | Phases 1–4 feitas, com evidência. **Falta o relatório** (prompt em `lab/a1/prompt-relatorio.md`). Entrega 10 dez 2026: PDF + `lab/threat-model/JuiceShop_Threat_Model.json`. | `lab/a1/notas.md`, `lab/a1/evidence/` |
| A2 Build and Scan | Por começar. Entrega 17 dez 2026: PDF + repo link + `ci.yml`. | `lab/a2/` (criar) |
| A3 Enforce and Integrate | Por começar. Entrega 4 jan 2027: PDF + repo link + JSON v2. | `lab/a3/` (criar) |

Quando chegar o enunciado de um novo assignment: transcrevê-lo para `lab/course/enunciados/aN-enunciado.md` (como o do A1) antes de começar, para não voltar ao PDF.

## Ferramentas e ambiente (macOS)

- Docker Compose: `docker-compose.yml` na raiz, Juice Shop em `127.0.0.1:3000` (imagem `bkimminich/juice-shop:latest`, não fixada: é a ameaça T4).
- Threat Dragon 2.6.2 desktop (brew cask). **Fazer Reload antes de gravar na app** se o JSON tiver sido alterado fora dela: gravar um modelo desatualizado já apagou as ameaças uma vez.
- pre-commit 4.7.0 (brew) + hook Gitleaks v8.28.0 (`.pre-commit-config.yaml`), instalado em `.git/hooks/pre-commit`. Cada commit é analisado.
- GitHub CLI `gh` autenticado (conta do utilizador; scopes `repo`, `workflow`, `read:org`, `gist`). Usar para runs, logs e definições do repo.
- `tectonic` para LaTeX (não há `pdflatex`/`latexmk`).
- Python 3 do Homebrew: `pip install` global bloqueado (PEP 668); PyYAML não instalado (para validar YAML usar `ruby -ryaml`).

## GitHub (repo `FranciscoPereira474/secdevops--lab`, privado, branch `main`)

- **Actions ativas**, com restrições (Settings → Actions → General):
  - só actions permitidas: `actions/checkout@*, actions/upload-artifact@*, actions/download-artifact@*`. **No A2 é preciso acrescentar** as actions que o `ci.yml` usar (ex.: Docker build, Trivy, Semgrep, Dependency-Check), senão o job falha no step.
  - **pinning por SHA obrigatório** (`sha_pinning_required: true`): todas as actions com `@<sha40> # vX.Y.Z`.
  - token por defeito só de leitura; Actions não criam nem aprovam PRs.
- **Os 17 workflows do upstream estão `disabled_manually`** (ficheiros mantidos no repo; reativar com `gh workflow enable`). Só corre o nosso `.github/workflows/hello-world.yml`: desde 10 dez é o workflow do enunciado novo, com o branch trocado para `main` (`hello` → `report`; run de referência `48603880473`; o run antigo `47546995993` era do workflow com artifacts).
- Limitações de repo privado em conta gratuita: **sem branch protection/rulesets ativos** e **sem secret scanning/push protection**. Afeta T1, T2 e T10 e os gates do A3. Em repo público ficam disponíveis (o plano exige o repo visível para o docente até à entrega: decidir quando).

## Pendentes que passam para o A2/A3

- **`ci.yml`:** o upstream já tem um `.github/workflows/ci.yml` (desativado). O A2 pede o nosso `ci.yml`: decidir se substitui, renomeia ou move o do upstream.
- **Dois lockfiles** (`package-lock.json` e `frontend/package-lock.json`): decidir no A2 se o SCA cobre os dois.
- **Dependências vulneráveis de propósito:** `jsonwebtoken` 0.4.0, `express-jwt` 0.1.3, `sanitize-html` 1.4.2 (para comentar os resultados de SCA).
- **Path traversal do A2:** origem nos zips de teste `test/files/arbitraryFileWrite.zip` (`../../ftp/legal.md`) e `test/files/videoExploit.zip` (ver `lab/a1/notas.md`, 1.4).
- **Gitleaks no CI com histórico completo (A3, 5a):** ~23 965 commits (tempo de execução). Findings esperados: `ctf.key`, chave RSA privada em `lib/insecurity.ts`, e a **AWS key falsa do enunciado** que ficou no histórico através de `lab/course/enunciados/a1-enunciado.md` (commit `f80e61e14`): classificar como falso positivo.
- **Nunca escrever por extenso a key falsa** (nem outras keys de teste) em ficheiros versionados: o hook bloqueia o commit. Usar `AKIAQWERTY**********`.
- **Threat model v2 (A3):** partir de `lab/threat-model/JuiceShop_Threat_Model.json`. As ameaças estão todas `Open`; passam a `Mitigated` só com o controlo implementado e evidência (ex.: T1 tem já o hook, falta o job no CI).

## Ameaças do A1 (base da traceability matrix do A3)

| # | Ameaça | Componente | STRIDE | Risk (grupo) | Controlo previsto |
|---|---|---|---|---|---|
| T1 | Secret committed to the repository | GitHub Repository | I | 9 High | Hook Gitleaks (A1, feito) + Gitleaks no CI (A3) |
| T2 | Unreviewed or malicious code pushed to main | git push | T | 6 High | Branch protection / gates (A3; limitado em repo privado) |
| T3 | Poisoned pipeline execution / untrusted actions | Actions Runner | E | 3 Medium | Pinning por SHA + `permissions` mínimas + allowlist de actions (já aplicado no repo; continuar no A2) |
| T4 | Unpinned or tampered container image | Pull image | T | 4 Medium | Build no nosso pipeline + Trivy (A2), container gate (A3), digest |
| T5 | Vulnerable third-party dependencies | Juice Shop App | E | 4 Medium | SCA (A2) |
| T6 | SQL injection | Juice Shop App | T | 6 High | SAST/Semgrep (A2), SAST gate (A3) |
| T7 | XSS steals the session token | Web Browser | I | 2 Low | SAST (parcial) |
| T8 | Account impersonation | Customer / User | S | 3 Medium | Risco residual |
| T9 | Unauthorized access to stored data | Juice Shop Database | I | 6 High | Risco residual |
| T10 | Unsigned commits and insufficient audit trail | GitHub Repository | R | 2 Low (corrigido de 3 Medium a 8 dez) | Risco residual |
| T11 | Denial of service through resource-exhausting requests | Juice Shop App | D | 4 Medium | Risco residual (limites de CPU/memória no compose seriam o controlo) |

## Como o utilizador gosta de trabalhar (além do `CLAUDE.md`)

- O utilizador **corre ele próprio** os comandos de instalação, os `git commit` e os `git push`; eu dou o comando e a mensagem de commit (sem `Co-Authored-By`).
- Quando ele não percebe uma explicação, refazê-la mais simples, com um exemplo concreto (ex.: uma tabela dia a dia), em vez de repetir os termos técnicos.
- Evidências com nome `pN-M-descricao.ext` em `lab/aN/evidence/` (outputs de terminal guardados também em `.txt`). Para screenshots, preferir o terminal ao VS Code (o VS Code esconde o output dos hooks).
- Desenvolvimento a sério (workflows, configs, JSON do threat model): um agente implementa e outro revê; correções pequenas do revisor aplicam-se diretamente.
