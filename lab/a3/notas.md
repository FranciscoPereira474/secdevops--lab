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
- `|| true`: o Semgrep com `--sarif` pode sair ≠ 0 (findings ou erro); `|| true` força 0, o job passa e o upload do SARIF corre. Implicação: SAST só informa; também esconde falhas reais do próprio Semgrep (ex.: erro de rede ao baixar regras), e o job fica verde sem SARIF. O `if: always()` no upload cobre o caso de o step falhar sem `|| true`.
- `ignore-unfixed`: só conta vulnerabilidades com versão corrigida. Evita bloquear por algo que não se pode corrigir com upgrade, mas esconde riscos reais sem fix (aqui o `marsdb`, CRITICAL): ficam invisíveis no output, não só fora do gate. Mitigação: outro scan só informativo sem `ignore-unfixed`, ou exceções documentadas (`.trivyignore`, Phase 2 opção B).

### Avisos do run
- `CodeQL Action v3 will be deprecated in December 2026` (annotation em `sast-scan`): o enunciado pede `v3`; nota para o relatório e possível passagem a `v4`.
- Node.js 20 deprecado em checkout v4, upload/download-artifact v4, buildx v3, build-push v5 e upload-sarif v3.39.7 (forçados a Node 24).

## Phase 2
