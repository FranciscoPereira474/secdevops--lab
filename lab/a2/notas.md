# A2 Build and Scan: notas para o relatório (PT-PT)

## Decisões (13 dez 2026)

1. Push trigger em `main` (não `master`): o nosso branch por defeito é `main`; com `master` nenhum push arrancaria o pipeline (só `pull_request`/`workflow_dispatch`).
2. Versões das actions do enunciado, fixadas por SHA com comentário `# vX.Y.Z` (o repo exige `sha_pinning_required`):
   - `actions/checkout` v4.4.0 `11d5960a326750d5838078e36cf38b85af677262`
   - `docker/setup-buildx-action` v3.12.0 `8d2750c68a42422c14e847fe6c8ac0403b4cbd6f`
   - `docker/build-push-action` v5.4.0 `ca052bb54ab0790a636c9b5f226502c73d547a25`
   - `actions/upload-artifact` v4.6.2 `ea165f8d65b6e75b540449e92b4886f43607fa02`
   - `actions/download-artifact` v4.3.0 `d3f86a106a0bac45b974a628896c90dbdf5c8093`
3. `dependency-check/Dependency-Check_Action` fixada em 1.1.0 `75ba02d6183445fe0761d26e836bde58b1560600` em vez de `@main` (resposta à pergunta do pinning: `@main` é um branch que muda; um SHA é imutável; ligação a T3).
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

## Phase 3
