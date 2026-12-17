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
- Próximo passo: depois de o Francisco acrescentar a action à allowlist, arrancar o workflow à mão (`workflow_dispatch`); um run com `startup_failure` não tem jobs para relançar.

## Phase 2
