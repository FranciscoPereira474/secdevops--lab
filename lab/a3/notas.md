# A3 Enforce and Integrate: notas para o relatório (PT-PT)

Enunciado: `lab/course/enunciados/a3-enunciado.md`. Entrega: 4 jan 2027, 23:59 (PDF + repo link + Threat Dragon JSON v2).

## Decisões (17 dez 2026)

1. **Trivy em `v0.36.0`, não `@0.28.0`.** A tag `0.28.0` do enunciado já não existe (`gh api repos/aquasecurity/trivy-action/git/ref/tags/0.28.0` → 404). Depois do ataque à cadeia de fornecimento do Trivy em março de 2026, a Aqua migrou todas as tags para o prefixo `v` (`v0.28.0`, …) e só deixou a `0.35.0` sem `v` (nota da release `v0.35.0`: "duplicate of 0.35.0 which was not compromised"). Mantivemos o SHA `ed142fd…` da `v0.36.0` (o mesmo do A2, já na allowlist). Ponto para o relatório (T3): um workflow que use `@0.28.0` deixa de arrancar quando a tag desaparece; um que usasse uma tag reescrita durante o ataque teria corrido código malicioso. O pinning por SHA protege dos dois casos.
2. **`github/codeql-action/upload-sarif` em `v3`** (como o enunciado), fixada no SHA `107d1bed955603d0450c957e04541fd3660ec063` (`v3.39.7`, 14 dez 2026). Já existe `v4`. A action é JavaScript (`using: node20` no SHA fixado; o `main` atual já usa `node24`), sem actions aninhadas.
3. **Allowlist:** pedido ao Francisco para acrescentar `github/codeql-action/upload-sarif@*` e já também `gitleaks/gitleaks-action@*` (Phase 2), para não voltar lá.
4. **SCA tal como o enunciado:** não excluímos `test/files`; o job continua a falhar pelos zips de teste (A2) e o `if: always()` garante que o relatório HTML sobe como artifact `sca-report` mesmo assim.
5. Restantes actions com os SHAs do A2 (checkout v4.4.0, upload-artifact v4.6.2, download-artifact v4.3.0).
6. O repo passou a público (17 dez), por isso o Code scanning (separador Security) está disponível sem GitHub Advanced Security.

## Phase 1

- `ci.yml` alterado (1.1 SAST com SARIF + upload para o Security tab; 1.2 upload do `sca-report`; 1.3 Trivy como gate `CRITICAL` + `ignore-unfixed` + `exit-code: '1'`), revisto por um segundo agente contra o enunciado (sem problemas; SHAs confirmados). Commit `2f800619b` (`feat: Implement security gates`).
- Run do push **`50136775876`**: `startup_failure` em 0 s, sem jobs. A annotation diz que `github/codeql-action/upload-sarif@107d1bed…` "is not allowed" e lista os padrões da allowlist: a action nova ainda não tinha sido aprovada. É a terceira vez (A2 Phase 1, A2 Phase 3, A3 Phase 1) que a allowlist trava uma action antes de qualquer job correr (T3). Evidência: `evidence/p1-1-first-run-startup-failure.txt`.
- Depois de acrescentada a action à allowlist, o workflow arrancado à mão (`workflow_dispatch`) ainda deu `startup_failure` (run `50138067023`): a lista não tinha sido guardada. Corrigido pelo Francisco a 18 dez.
- **Run de referência da Phase 1: `50267531493`** (`workflow_dispatch`, 18 dez, commit `8b1eaa738`, que tem o mesmo `ci.yml` de `2f800619b`). Resultado: **failure**. `build` ✓ 2m15s, `sast-scan` ✓ 1m7s, `sca-scan` ✗ 34s, `container-scan` ✗ 27s. Artifacts: `juice-shop-image` e `sca-report`. Evidência: `evidence/p1-2-gates-run.txt`, log completo `p1-3-gates-run-log.txt`.

### Q1 Container (Trivy)
- **9 CRITICAL com fix** (`Total: 9 (CRITICAL: 9)`), todos em pacotes Node.js; o step sai com `exit code 1` e o job falha: **o gate bloqueou**. Evidência: `evidence/p1-4-trivy-gate-output.txt`.
  - `crypto-js` 3.3.0: CVE-2023-46233 (PBKDF2 muito mais fraco que o especificado, fix 4.2.0) e CVE-2026-71851 (entropia insuficiente, fix 4.0.0).
  - `handlebars` 4.7.9: CVE-2026-106445 e CVE-2026-106446 (injeção de JavaScript, fix 4.7.10).
  - `jsonwebtoken` 0.1.0 e 0.4.0: CVE-2015-9235 (bypass da verificação do token, fix 4.2.2); conta 2 vezes, uma por versão instalada.
  - `lodash` 2.4.2: CVE-2019-10744 (prototype pollution em `defaultsDeep`, fix 4.17.12).
  - `proxy-addr` 2.0.7: CVE-2026-90711 (IP spoofing via IPv6 mapeado em IPv4, fix 2.0.8).
  - `tar` 6.2.1: CVE-2026-59873 (DoS por gzip bomb, fix 7.5.19).
- Comparação com o A2 (`CRITICAL,HIGH`, sem `ignore-unfixed`): eram 10 CRITICAL + 51 HIGH. Saíram os 51 HIGH (fora do `severity`) e o `marsdb` (GHSA-5mrr-rgp6-x4gr, sem fix: `ignore-unfixed` esconde-o). Também deixam de aparecer os 3 secrets (chaves RSA privadas), que o Trivy classifica como HIGH: o filtro `severity: CRITICAL` aplica-se também ao scanner de secrets.
- `needs: build` só ordena: `container-scan` falhar não impede nenhum job a seguir porque não há deploy. "Bloquear" aqui é o run ficar vermelho; num pipeline com deploy, o deploy teria `needs: container-scan`.

### Q2 SAST (Code scanning)
- Análise `Semgrep OSS` (id `2434280607`), **70 alertas abertos**: 21 `error`, 46 `warning`, 3 `note` (níveis SARIF do Semgrep; o GitHub não lhes dá `security_severity`). Evidência: `evidence/p1-7-code-scanning-alerts.txt` (via API: na UI o separador Security só aparece a quem tem acesso de escrita; screenshot a tirar com sessão iniciada).
- Tipos: injeção (SQL via Sequelize `express-sequelize-injection` 6, `run-shell-injection` em workflows do upstream 7, `remote-property-injection`, `code-string-concat`, `eval-detected`), secrets no código (`detected-jwt-token` 3, `hardcoded-hmac-key` 2, `hardcoded-jwt-secret`, `detected-generic-secret`, `detected-aws-access-key-id-value`), supply chain nos workflows (`github-actions-mutable-action-tag` 7, `gha-curl-pipe-shell`), path traversal / ficheiros (`express-res-sendfile` 4, `path-join-resolve-traversal`, `express-check-directory-listing` 5), open redirect, XSS em templates (`template-explicit-unescape`, `unknown-value-with-script-tag`), regex (`detect-non-literal-regexp` 3) e Terraform/AWS mal configurado (`aws-*` 12, `insecure-load-balancer-tls-version` 5).
- Os mesmos 70 findings do A2: só mudou o formato (SARIF) e o destino (separador Security, com histórico e estado por alerta).

### Q3 SCA (`sca-report`)
- Artifact `sca-report` (`dependency-check-report.html`, ~1 MB) subiu mesmo com o step do Dependency-Check a falhar, graças ao `if: always()`. Evidência: `evidence/p1-5-sca-report.html` e resumo `p1-6-sca-report-summary.txt`.
- **54 dependências analisadas, 41 vulneráveis, 125 vulnerabilidades**, 0 suprimidas. Por severidade máxima: 8 CRITICAL (`cross-spawn`, `crypto-js`, `handlebars`, `jsonwebtoken` 0.4.0, `lodash` 2.4.2, `marsdb`, `proxy-addr`, `vite`), 18 HIGH (ex.: `tar` 23 CVEs, `undici` 16, `sanitize-html` 10, `express-jwt`, `jws`, `multer`, `ws`), 11 MEDIUM, 3 MODERATE, 1 LOW.
- Impacto potencial (para desenvolver): autenticação contornada (`jsonwebtoken`/`express-jwt`/`jws`), execução de código (`handlebars`, `lodash` prototype pollution, `notevil`), XSS (`sanitize-html` 1.4.2), DoS (`tar`, `undici`, `brace-expansion`, `qs`), criptografia fraca (`crypto-js`, `elliptic`). Várias são vulneráveis de propósito (desafios do Juice Shop).
- A confirmar: só 54 dependências analisadas, um número baixo para o Juice Shop; ver no HTML que ficheiros (lockfiles) o Dependency-Check usou (pendente do A2 sobre os dois `package-lock.json`).

### Q4 Resultado final
- **failure.** `build` ✓; `sast-scan` ✓ (o `|| true` engole o exit code e o upload do SARIF corre); `container-scan` ✗ (gate do Trivy, como pretendido); `sca-scan` ✗ (não por política: o step do Dependency-Check continua a falhar pelos zips de teste com path traversal, como no A2; o relatório sobe na mesma).

### Q5 `|| true` e Q6 `ignore-unfixed` (pontos para desenvolver)
- `|| true`: sem `--error`, o `semgrep scan` sai com 0 mesmo com findings (A2), por isso os findings sozinhos nunca falham o step; o `|| true` força 0 em todos os outros casos (erros do próprio Semgrep) e anularia um `--error` (por isso a opção A tira-o). Implicação: SAST só informa; também esconde falhas reais do próprio Semgrep (ex.: erro de rede ao baixar regras), e o job fica verde sem SARIF. O `if: always()` no upload cobre o caso de o step falhar sem `|| true`.
- `ignore-unfixed`: só conta vulnerabilidades com versão corrigida. Evita bloquear por algo que não se pode corrigir com upgrade, mas esconde riscos reais sem fix (aqui o `marsdb`, CRITICAL): ficam invisíveis no output, não só fora do gate. Mitigação: outro scan só informativo sem `ignore-unfixed`, ou exceções documentadas (`.trivyignore`, Phase 2 opção B).

### Avisos do run
- `CodeQL Action v3 will be deprecated in December 2026` (annotation em `sast-scan`): o enunciado pede `v3`; nota para o relatório e possível passagem a `v4`.
- Node.js 20 deprecado em checkout v4, upload/download-artifact v4, buildx v3, build-push v5 e upload-sarif v3.39.7 (forçados a Node 24).

## Phase 2

### Decisões (18 dez 2026)

1. **Gitleaks `v2`** (como o enunciado), fixado no SHA `ff98106e4c7b2bc287b24eaf42907196329070c7` (`v2.3.9`; já existe `v3.0.0`). Action JavaScript (`node20`), sem actions aninhadas. O dono do repo é uma conta individual, por isso não precisa de `GITLEAKS_LICENSE` (só organizações). Instala por defeito o Gitleaks 8.24.3 (o hook local usa 8.28.0).
2. **O que o Gitleaks analisa depende do evento** (`src/gitleaks.js`): em `push` só os commits do push (`--log-opts=--no-merges --first-parent base^..head`, ou `-1` se só houver um); em `pull_request` só os commits do PR; em `workflow_dispatch`/`schedule` o histórico completo. Ou seja, o `fetch-depth: 0` só dá um scan do histórico inteiro no arranque manual (ou agendado): num push, mesmo com o histórico todo no runner, só os commits novos são vistos. Ponto para o relatório: o enunciado diz que o histórico completo é obtido "para o Gitleaks inspecionar commits anteriores", o que só é verdade fora do `push`.
3. **Opção B** (exceção documentada no Trivy) com `CVE-2015-9235` (`jsonwebtoken` 0.1.0 e 0.4.0, bypass da verificação do token). Razão: são versões vulneráveis de propósito para os desafios de JWT do Juice Shop; atualizar tirava conteúdo de treino. Owner: o grupo. Review date: 2027-01-15. Ficheiro `.trivyignore` na raiz.
4. **Duas correções ao enunciado na opção B:**
   - A `trivy-action` **não tem input `args`** (`action.yaml` da v0.36.0); o GitHub ignorava-o com um aviso "Unexpected input", como o `out` do Dependency-Check na tag 1.1.0 (A2). Usámos o input `trivyignores: .trivyignore`.
   - O `container-scan` **não fazia checkout**: o runner só tinha o tar da imagem, sem `.trivyignore`. Acrescentámos `actions/checkout` antes do download do artifact.
5. Resultado esperado: o CVE ignorado tira 2 das 9 entradas CRITICAL (uma por versão do `jsonwebtoken`); ficam 7 e o gate continua a falhar. A exceção não "passa" o gate: só retira um risco aceite e documentado.

### Runs da Phase 2 (commit `f98797004`, `feat: Add secret scanning job and a documented Trivy exception`, revisto por um segundo agente: sem problemas)

- **`50273716605`** (push): `secret-scan` ✓ (1 commit analisado, `--log-opts=-1`, "no leaks found"), `container-scan` ✗ (7 CRITICAL), `sca-scan` ✗, `build` ✓, `sast-scan` ✓. Evidência: `evidence/p2-1-push-run.txt`.
- **`50273763198`** (`workflow_dispatch`, mesmo commit): `secret-scan` ✗ (**21 466 commits, 218 leaks**), restantes iguais. Evidência: `evidence/p2-2-gitleaks-full-history-run.txt`, lista e classificação dos findings `p2-3-gitleaks-findings.txt`. O Gitleaks guarda também um SARIF como artifact (`gitleaks-results.sarif`).
- Os dois runs juntos mostram a diferença do ponto 2 das decisões: o mesmo job, no mesmo commit, passa num push e falha num arranque manual.

### 2.1 Gitleaks: findings (Report Phase 2, ponto 1)

- 218 findings, Gitleaks 8.24.3 com as regras por defeito e `--redact` (o log não mostra os valores). Por regra: `generic-api-key` 158, `jwt` 53, `private-key` 6, `aws-access-token` 1.
- Por localização: **189 em testes** (`test/`, `cypress/`, `*.spec.ts`), 11 em dados de seed (`data/static/users.yml`, `data/datacreator.js`), 9 em código do servidor (`routes/login.*`, `server.js`, `lib/insecurity.js`), 4 no frontend, 3 em Terraform e 2 noutros ficheiros (`.travis.yml` e a transcrição do enunciado do A1).
- **Dados de teste intencionais (a maioria):** JWTs forjados e tokens de sessão nos testes de API/e2e (ex.: `test/e2e/forgedJwtSpec.js`, `test/api/2fa.test.ts`), segredos TOTP e passwords dos utilizadores de seed (`data/static/users.yml`), a chave RSA privada de `lib/insecurity.js` (usada para assinar os JWT dos desafios), a credencial de passkey de `test/files/passkeyVictimCredential.json`, chaves em `terraform/networking.tf` (desafio de infraestrutura). Num projeto a sério estes eram o mesmo tipo de risco: chave privada de assinatura de tokens = qualquer pessoa forja sessões (T8); chave AWS/Terraform = acesso à cloud.
- **Finding nosso:** `aws-access-token` em `lab/course/enunciados/a1-enunciado.md` (commit `f80e61e14`, 3 dez): é a chave AWS falsa do enunciado do A1 (`AKIAQWERTY…`), copiada para a transcrição **antes** de o hook local ser instalado (A1 Phase 3). Bom exemplo de T1: o hook só protege a partir do momento em que é instalado, e só na máquina onde está; o scan no servidor apanhou-o.
- A ver/decidir: o `generic-api-key` em `.travis.yml` (upstream) provavelmente é um valor cifrado `secure:` do Travis (falso positivo). Como tratar os findings: `.gitleaksignore` com as fingerprints dos falsos positivos/dados de teste documentados (não criado; o enunciado não o pede).

### 2.2 Opção B: efeito da exceção (Report Phase 2, ponto 2)

- `.trivyignore` lido pelo action: o log mostra `Found ignorefile '.trivyignore':` e o conteúdo. Resultado: **`Total: 7 (CRITICAL: 7)`** (antes 9). As duas linhas do `jsonwebtoken` (0.1.0 e 0.4.0, CVE-2015-9235) desapareceram. Evidência: `evidence/p2-4-trivy-exception-output.txt` (run `50273716605`).
- **A vulnerabilidade documentada já não é reportada de todo**: não aparece como "suprimida", simplesmente some do output. Quem só lê o relatório do Trivy não sabe que existe; a única prova fica no `.trivyignore` versionado (razão, owner, data de revisão) e no histórico do Git. A data de revisão é só um comentário: o Trivy aceita `CVE-… exp:2027-01-15`, que faz a exceção expirar sozinha.
- O gate continua a falhar (7 CRITICAL com fix): a exceção tira só o risco aceite, não "desliga" o gate.
- Ligação a T8 (account impersonation): a exceção é precisamente um bypass de verificação de JWT. Aceitar o risco aqui faz sentido num ambiente de treino, mas a matriz tem de o mostrar.

### 2.3 Política dos gates (rascunho, Report Phase 2, ponto 3)

| Controlo | O que bloqueia o build? | O que só informa? | Quem revê exceções? |
|---|---|---|---|
| SAST (Semgrep) | Nada (`|| true`; a opção A não foi escolhida) | Todos os findings (70) no Security → Code scanning | Grupo (papel de security): dismiss do alerta com razão no Code scanning |
| SCA (Dependency-Check) | Nada por política (o job falha por erro do analisador nos zips de teste, não por CVEs) | Todas as dependências vulneráveis no artifact `sca-report` | Grupo / development team (suppression file do Dependency-Check, não usado) |
| Container (Trivy) | CRITICAL com fix disponível | Nada no output: HIGH e vulnerabilidades sem fix ficam invisíveis (limitação) | Grupo: `.trivyignore` com razão, owner e data de revisão |
| Secret scanning (Gitleaks) | Qualquer finding nos commits analisados (push: só os novos; manual: histórico todo) | SARIF do Gitleaks como artifact | Grupo / security team: `.gitleaksignore` por fingerprint (não usado) |

- Justificação a desenvolver: CRITICAL com fix bloqueia porque há ação possível (upgrade); SAST e SCA só informam enquanto houver tantos findings intencionais.
- **Limite geral:** "bloquear" aqui é o run ficar vermelho. Não há deploy nem branch protection (`main` não protegido), por isso nada impede um merge ou push com o pipeline a falhar. Com o repo público, branch protection/rulesets ficam disponíveis no plano gratuito (definição que só o Francisco pode mudar; o enunciado não o pede).

### Traceability matrix (rascunho, Report Phase 2, ponto 4; classificações a confirmar pelo grupo)

| Ameaça (A1) | Controlo implementado | Evidência no pipeline | Cobertura |
|---|---|---|---|
| T1 Secret committed to the repository | Hook Gitleaks local (A1) + `secret-scan` no CI + scanner de secrets do Trivy | Run `50273763198` (218 findings, incl. a AWS key falsa do enunciado do A1, commitada antes de o hook ser instalado) | Partly covered: deteta, mas depois do push (o secret já está no remoto); num push só vê os commits novos |
| T2 Unreviewed or malicious code pushed to main | CI em `push` e `pull_request` com os 4 gates | Runs `50267531493`, `50273716605` | Partly covered: os gates correm, mas sem branch protection nada impede o push/merge |
| T3 Poisoned pipeline execution / untrusted actions | Pinning por SHA + allowlist + `permissions` mínimas por job | Runs `50136775876`, `50138067023` (`startup_failure`: action fora da allowlist); tag `0.28.0` do Trivy apagada depois do ataque de 2026 | Partly covered: actions controladas, mas `pip install semgrep` sem versão e a imagem `owasp/dependency-check-action:latest` não estão fixadas; e, sem branch protection, qualquer colaborador pode alterar um workflow sem review |
| T4 Unpinned or tampered container image | Imagem construída no pipeline + Trivy gate | Run `50267531493` (9 CRITICAL, gate falhou) | Partly covered: bases `node:24` e `distroless/nodejs24-debian13` por tag, não por digest; o `docker-compose.yml` local ainda usa `:latest` |
| T5 Vulnerable third-party dependencies | Dependency-Check (informa) + Trivy gate (bloqueia CRITICAL com fix) | `sca-report` do run `50267531493` (41 deps, 125 CVEs); Trivy 9 → 7 | Partly covered: tudo é detetado, mas só CRITICAL com fix bloqueia; HIGH e sem fix só informam ou ficam ocultos |
| T6 SQL injection | Semgrep → Code scanning | 6 alertas `express-sequelize-injection` (análise `2434280607`) | Partly covered: deteta mas não bloqueia (`|| true`) |
| T7 XSS steals the session token | Semgrep (regras de templates) | `template-explicit-unescape`, `unknown-value-with-script-tag` | Partly covered: SAST só vê padrões estáticos; sem DAST |
| T8 Account impersonation | Nenhum controlo de runtime; Trivy/SCA veem as libs de JWT | CVE-2015-9235 aceite no `.trivyignore` | Not covered: risco aceite e documentado |
| T9 Unauthorized access to stored data | Indireto (SAST deteta SQLi) | Alertas de T6 | Not covered |
| T10 Unsigned commits and insufficient audit trail | Nenhum | — | Not covered |
| T11 Denial of service | Indireto (CVEs de DoS em `tar`, `undici` no Trivy/SCA) | `p1-4`, `p1-6` | Not covered (sem controlo de runtime) |

## Threat Dragon JSON v2 (18 dez 2026)

- Ficheiro novo `lab/threat-model/JuiceShop_Threat_Model_v2.json`; o v1 (`JuiceShop_Threat_Model.json`, entregue no A1) fica igual. Gerado por `lab/threat-model/make_tm_v2.py` a partir do v1 (reprodutível: `python lab/threat-model/make_tm_v2.py <v1> <v2>`).
- Decisões: estado segue a matriz (`Mitigated` só se *Covered*), por isso as 11 ameaças continuam `Open`; ratings do A1 mantidos (risco inerente); sem ameaças novas e DFD igual.
- Muda só a descrição do modelo e o campo `mitigation` de cada ameaça: `Planned (A1)` (texto original, intacto) + `Implemented (A1-A3)` + `Evidence` (run IDs, análise do Code scanning, ficheiros de evidência) + `Gap / residual risk` + `Coverage`.
- Revisto por um segundo agente (estrutura igual ao v1 fora desses campos; todos os números e run IDs confirmados nas evidências). Correções aplicadas: a deteção no CI é que é depois do push (o hook é antes); secret scanning/push protection do GitHub "não configurados pelo grupo" (não dá para confirmar sem admin); CodeQL v3 "scheduled for deprecation"; `undici` vem do Dependency-Check, não do Trivy; T8 já não é reportado pelo Trivy depois da exceção.
- Falta: abrir o v2 no Threat Dragon (Francisco, Mac) para confirmar que carrega e tirar screenshot para o relatório. **Não gravar na app sem Reload** (já apagou as ameaças uma vez).

## Revisão do relatório (20 dez 2026, Francisco)

- Classificações da matriz mantidas (T1–T7 Partly, T8–T11 Not covered). Discutido: T3 não passa a Covered porque a ameaça inclui workflows alterados sem review (`main` sem proteção) e ferramentas descarregadas durante o run fora do pinning (`pip install semgrep`, imagem `:latest` do Dependency-Check, binário do Gitleaks sem checksum). Acrescentada à justificação da T3 só a parte dos workflows sem review.
- T2 fica Partly: não ativamos branch protection (o enunciado não pede; obrigaria a PR + aprovação em todos os commits até à entrega; o `container-scan` e o `sca-scan` falham sempre e não poderiam ser required checks).
- O vermelho do `sca-scan` não é um gate: o Dependency-Check sai com erro porque recusa extrair os zips maliciosos de `test/files/` (Zip Slip) e o zip com password; não há limiar de CVSS configurado.
- Relatório é de grupo (capa com os três nomes). Marcas `% DRAFT`/`% CONFIRM` retiradas; o Francisco relê fase a fase e indica mudanças.
