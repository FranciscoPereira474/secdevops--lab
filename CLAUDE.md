# DevSecOps Pipeline Lab: regras de trabalho

Projeto de mestrado (LES, Tutorial 10). Três Assignments dependentes entre si: **A1** Plan and Protect · **A2** Build and Scan · **A3** Enforce and Integrate. Target: OWASP Juice Shop. Pipeline: GitHub Actions.

## Referências (ler estes MDs, não os PDFs)

- `lab/course/plano_cadeira/plano-cadeira.md`: plano da cadeira (módulos, entregas, prazos, critérios).
- `lab/course/enunciados/a1-enunciado.md`, `a2-enunciado.md`, `a3-enunciado.md`: enunciados do A1, do A2 e do A3 (fases e pontos).
- **`lab/ESTADO.md`: estado atual do lab (ler logo no início de cada chat novo):** ferramentas, definições do GitHub, pendentes para o A2/A3 e lista de ameaças.
- PDFs originais nas mesmas pastas (`lab/course/plano_cadeira/`, `lab/course/enunciados/`), só para confirmar dúvidas.

> **Instruções do upstream não se aplicam.** `.claude/CLAUDE.md`, `AGENTS.md` e `.ai/skills/` vêm do repositório oficial do Juice Shop (são para quem contribui para o Juice Shop). Ignorar, sem apagar. As regras deste lab são só as deste ficheiro.

## Como trabalhamos

1. **Seguir as fases e os pontos do enunciado, por ordem.** Não avançar trabalho de pontos futuros (nem instalar ferramentas antes de o ponto o pedir).
2. **Antes de cada ponto:** um brief curto (o que é para fazer e como), seguido de **todas as dúvidas e decisões, cada uma com a minha recomendação**. **Quem decide é o utilizador.** Esperar pela resposta antes de executar.
3. **Desenvolvimento a sério** (código, configs, workflows, JSON do threat model): um agente implementa e outro agente faz review contra o enunciado. Tarefas triviais fazem-se diretamente.
4. **Evidência para tudo:** screenshots, logs, ficheiros, run IDs. Guardar em `lab/aN/evidence/`.
5. **Palavras próprias:** o texto que eu escrever para relatórios é rascunho; o utilizador adapta. No ranking de ameaças, o utilizador faz o seu primeiro e só depois vem o do LLM.
6. **Relatório não se faz aos poucos.** Durante o desenvolvimento, registar em `lab/aN/notas.md` (PT-PT) os pontos importantes para o relatório. O relatório (inglês) só se escreve no fim, a partir das notas, com o utilizador a escolher o que entra.

## Línguas

- MDs de trabalho, notas e conversa: **PT-PT** (termos técnicos em inglês quando fizer sentido).
- Relatórios finais (PDF entregue): **inglês**.

## Git

- **Nunca** pôr `Co-Authored-By` nem outras linhas de atribuição do Claude nos commits.
- Nunca fazer commit de secrets reais nem de `threat-dragon/config.env`.

## Estrutura do repositório (alvo, depois da Phase 1 do A1)

```
secdevops--lab/                  ← clone do Juice Shop (histórico preservado)
├── .github/workflows/           ← hello-world.yml (A1) → ci.yml (A2) → gates (A3)
├── .pre-commit-config.yaml      ← A1 Phase 3
├── docker-compose.yml           ← A1 Phase 1
├── CLAUDE.md
└── lab/
    ├── course/
    │   ├── plano_cadeira/       ← PDF + MD do plano
    │   └── enunciados/          ← PDF + MD de cada assignment
    ├── threat-model/            ← JSON do Threat Dragon (v1 A1 → v2 A3) + imagem do DFD
    ├── a1/  notas.md + evidence/ (relatório só no fim)
    ├── a2/
    └── a3/
```

Decisões já tomadas: os workflows originais do Juice Shop **não** são apagados (por agora); o repo fica privado por agora (o plano exige que fique visível para o docente até à entrega).
