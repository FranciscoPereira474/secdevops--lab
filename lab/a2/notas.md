# A2 Build and Scan: notas para o relatório (PT-PT)

## Decisões (13 dez 2026)

1. Push trigger em `main` (não `master`): o nosso branch por defeito é `main`; com `master` nenhum push arrancaria o pipeline (só `pull_request`/`workflow_dispatch`).
2. Versões das actions do enunciado, fixadas por SHA com comentário `# vX.Y.Z` (o repo exige `sha_pinning_required`):
   - `actions/checkout` v4.4.0 `11d5960a326750d5838078e36cf38b85af677262`
   - `docker/setup-buildx-action` v3.12.0 `8d2750c68a42422c14e847fe6c8ac0403b4cbd6f`
   - `docker/build-push-action` v5.4.0 `ca052bb54ab0790a636c9b5f226502c73d547a25`
   - `actions/upload-artifact` v4.6.2 `ea165f8d65b6e75b540449e92b4886f43607fa02`
   - `actions/download-artifact` v4.3.0 `d3f86a106a0bac45b974a628896c90dbdf5c8093`
3. `dependency-check/Dependency-Check_Action`: primeiro fixada em 1.1.0 `75ba02d6183445fe0761d26e836bde58b1560600`; depois (ver Phase 2) no SHA do `main` atual `1e54355a8b4c8abaa8cc7d0b70aa655a3bb15a6c` (commit de 2025-12-10), em vez de `@main` (resposta à pergunta do pinning: `@main` é um branch que muda; um SHA é imutável; ligação a T3).
4. `aquasecurity/trivy-action` v0.36.0 `ed142fd0673e97e23eac54620cfb913e5ce36c25`.
5. `hello-world.yml` (A1) desativado com `gh workflow disable` (ficheiro mantido).
6. Renomear o `ci.yml` do upstream cria um workflow novo e ativo (`juice-shop-ci.yml`) que corre no push do rename: desativar logo a seguir. Se esse run falhar (actions não permitidas), serve de evidência da allowlist (T3).
7. Hook Gitleaks reinstalado no novo ambiente (Windows) com `pre-commit install`.

Bloqueio: as actions `docker/setup-buildx-action`, `docker/build-push-action`, `dependency-check/Dependency-Check_Action` e `aquasecurity/trivy-action` têm de ser acrescentadas à allowlist do repo (Settings → Actions → General) pelo dono do repo.

## Requirements

- `git mv .github/workflows/ci.yml .github/workflows/juice-shop-ci.yml` (histórico mantido). Commit `95ec5aafd`.
- Como previsto, o GitHub tratou o ficheiro renomeado como um workflow novo (id `452755776`, ativo) e correu-o no push: run `49173557369` com `startup_failure` em 0 s. O workflow nem arranca porque usa actions não fixadas por SHA e fora da allowlist do repo, ou seja, os controlos de T3 travaram-no antes de qualquer job. Workflow desativado logo a seguir (`disabled_manually`). Evidência: `evidence/p0-1-rename-upstream-ci.txt`.
- Hook Gitleaks reinstalado (pre-commit, Windows) e a passar no commit do rename.

## Phase 1

- Commit `bfc088406` (`feat: Add initial CI workflow`). O run do push (`49174064794`) e o primeiro relançado (`49174203787`, `49174478658`) deram `startup_failure`: as actions `docker/*` não estavam na allowlist (primeiro em falta, depois escritas sem vírgulas, o que as juntou num só padrão). A annotation do GitHub diz quais actions foram recusadas e que também têm de estar fixadas por SHA: evidência de que a allowlist + pinning (T3) bloqueiam actions não aprovadas antes de qualquer job arrancar. Evidência: `evidence/p1-1-first-run-startup-failure.txt`.
- Run completo: **`49174765132`** (workflow_dispatch, depois de corrigida a allowlist), job `build` com sucesso em 3m11s. Evidência: `evidence/p1-2-build-run.txt` + log completo `p1-2-build-run-log.txt`.
- Annotation (aviso): checkout v4, setup-buildx v3 e build-push v5 são actions Node.js 20, forçadas a correr em Node 24. Argumento para atualizar versões (as mais recentes: checkout v7, buildx v4, build-push v7); mantivemos as do enunciado.
- Para o relatório: `on` (push em `main`, `pull_request` = corre também em PRs antes do merge, `workflow_dispatch` = arranque manual, usado para relançar); `permissions: contents: read` = o `GITHUB_TOKEN` só lê o código (menor privilégio, T3); `jobs.build` num runner `ubuntu-latest` novo; steps checkout → buildx → build sem push (`push: false`), imagem `juice-shop-image:latest` só existe no runner.
- `master` vs `main`: o filtro `branches` tem de ter o nome do branch para onde se faz push. O nosso é `main`; com `master` nenhum push arrancaria o pipeline (só PRs e arranque manual).

## Phase 2

- Commit `3c976e48f`, run **`49175248961`** (push): `build` ✓ 2m29s, `sast-scan` ✓ 48s, `sca-scan` ✗ 33s. Evidência: `evidence/p2-1-sast-sca-run.txt`, log completo `p2-1-sast-sca-run-log.txt`, log filtrado do SCA `p2-2-sca-failed-log-filtered.txt`.
- Semgrep: 406 regras, 1247 ficheiros, **70 findings (70 "blocking")**, mas o job passa: `semgrep scan` sem `--error` sai com 0 mesmo com findings (só informa; o gate é o A3).
- Dependency-Check: o erro do enunciado aparece, mais dois: `../../ftp/legal.md` (`test/files/arbitraryFileWrite.zip`), `../../frontend/dist/.../owasp_promo.vtt` (`test/files/videoExploit.zip`) e `encrypted ZIP entry not supported` (`test/files/passwordProtected.zip`). O Archive Analyzer recusa extrair entradas que sairiam da pasta de destino (proteção contra Zip Slip) e regista o erro; como houve erros na análise, o `dependency-check.sh` sai com código ≠ 0 (`set -e` no entrypoint) e o step falha.
- Porque é que os outros jobs terminam: não há `needs` entre eles, cada job corre no seu runner e a falha de um não cancela os outros (o `fail-fast` só se aplica a matrizes).
- Origem (evidência local `p2-3-path-traversal-source.txt`): zips de teste propositados do Juice Shop, usados em `test/api/file-upload.test.ts` ("POST zip file with directory traversal payload") para o desafio de escrita arbitrária. A rota `routes/fileUpload.ts` (`extractZipBuffer`) junta `entry.path` a `uploads/complaints/` sem normalizar e só verifica se o caminho absoluto contém a raiz da app; `../../ftp/legal.md` resolve para `ftp/legal.md` e escreve por cima do ficheiro legal (Zip Slip / path traversal, CWE-22; OWASP Path Traversal).
- **Descoberta sobre o pinning:** a tag `1.1.0` está 14 commits atrás de `main` e não aceita o input `out` (annotation "Unexpected input(s) 'out'"); o `--disableYarnAudit` também não chegou ao comando (`docker run ... "--noupdate" ""`). Ou seja, fixar numa tag antiga mudou o comportamento face ao `@main` do enunciado. Mesmo fixada por SHA, a action faz `FROM owasp/dependency-check-action:latest`: a imagem Docker por baixo não está fixada (T3/T4).

## Phase 3
- Re-pin em `main` (`1e54355a8`), entrou no commit `6069bcad4` (por engano junto com as notas; já estava no remoto, não reescrevi o histórico). Run **`49175776868`** (push): `build` ✓ 3m3s, `sast-scan` ✓ 51s (70 findings, 406 regras, 1251 ficheiros), `sca-scan` ✗ 32s. Agora sem aviso sobre `out` e com `--disableYarnAudit` passado (`... "--noupdate" "--disableYarnAudit"`). Os três erros de arquivo repetem-se: o step continua a falhar por causa deles. **Este é o run de referência da Phase 2.** Evidência: `evidence/p2-4-sca-pinned-main-run.txt`.
- Hook Gitleaks bloqueou o commit da evidência: o log do Semgrep copia trechos do código do Juice Shop com uma AWS key de exemplo e um `totpSecret`. Valores mascarados no ficheiro de evidência (`AKIA****************`, `<redacted>`). Bom exemplo para o A3: o próprio log de um scanner pode espalhar secrets.

## Phase 3

- Commit `d10448b3d` (`feat: Add container scanning job`), revisto por um segundo agente contra o enunciado (sem problemas; SHAs confirmados).
- Run `49176390677` (push): `build` ✓ 2m29s (artifact `juice-shop-image` criado), `sast-scan` ✓, `sca-scan` ✗ (path traversal, como na Phase 2), `container-scan` ✗ em 3 s no "Set up job": a `trivy-action` é uma action composta que chama por dentro `aquasecurity/setup-trivy@3fb12ec… # v0.2.6` e `actions/cache@27d5ce7… # v5.0.5` (`action.yaml`, linhas 129 e 142), e estas não estão na allowlist. Ponto para o relatório/A3: a allowlist e o pinning aplicam-se também às dependências transitivas das actions; aprovar uma action é aprovar tudo o que ela usa (T3). Evidência: `evidence/p3-1-container-scan-actions-not-allowed.txt`.
- Tentativas 2–4 do mesmo run (rerun só dos jobs falhados) continuaram a falhar no "Set up job" por erros na allowlist: entradas sem `*` (`actions/cache@`, `aquasecurity/setup-trivy@`, os asteriscos perderam-se ao copiar), depois `actions/cache/restore` em falta (a `setup-trivy` usa `actions/cache/restore` e `actions/cache/save`; `actions/cache@*` não cobre sub-caminhos), depois `restore`/`save` sem vírgula entre elas. Cadeia: `trivy-action` → `setup-trivy` → `cache/restore`, `cache/save`, `checkout`. Evidência: `evidence/p3-2-nested-actions-not-allowed.txt`.
- **Run de referência da Phase 3: `49176390677`, attempt 5** (push do commit `d10448b3d`): `build` ✓ 2m29s, `container-scan` ✓, `sast-scan` ✓, `sca-scan` ✗ (path traversal). Resultado final do workflow: **failure**, só por causa do `sca-scan`. Evidência: `evidence/p3-4-container-scan-run.txt`, output completo do Trivy `p3-3-trivy-output.txt`.
- Como a imagem passa de `build` para `container-scan`: o `build-push-action` exporta a imagem para `/tmp/juice-shop-image.tar` (`outputs: type=docker,dest=...`); `upload-artifact` guarda o tar como artifact `juice-shop-image` (121 576 734 bytes, ~116 MB, retenção 90 dias); `container-scan` tem `needs: build`, corre num runner novo e vazio, `download-artifact` traz o tar para `/tmp` e o Trivy lê-o com `input:`. Os runners não partilham disco: sem artifact, o segundo job não teria a imagem.
- Trivy v0.70.0 (instalado pela `trivy-action` v0.36.0; aviso: há 0.77.0). SO base **Debian 13.8: 0 vulnerabilidades** (imagem distroless, só 14 pacotes). Pacotes Node.js: **61 findings, 51 HIGH e 10 CRITICAL**. Mais 3 secrets HIGH (chave RSA privada em `lib/insecurity.ts`, no build `build/lib/insecurity.js` e em `infrastructure/terraform/networking.tf`). Os 10 CRITICAL: `crypto-js` (2), `handlebars` (2), `jsonwebtoken` 0.1.0 e 0.4.0 (CVE-2015-9235, 2 entradas), `lodash` (sanitize-html, CVE-2019-10744), `marsdb` (GHSA-5mrr-rgp6-x4gr), `proxy-addr`, `tar` (sqlite3). O pacote com mais findings é `tar` dentro de `sqlite3` (22).
- `exit-code: '0'`: o Trivy sai sempre com 0, mesmo com findings, por isso o job fica verde: só reporta, não bloqueia. Com `exit-code: '1'` estes 10 CRITICAL fariam o job falhar (gate do A3). Ligação a T4/T5: o scan vê dependências que estão na imagem final (as vulneráveis de propósito: `jsonwebtoken`, `express-jwt`, `sanitize-html`/`lodash`) e também secrets copiados para a imagem pelo `COPY` do Dockerfile.
