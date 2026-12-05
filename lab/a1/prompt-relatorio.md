# Prompt: relatório do A1 em LaTeX

> Uso: num chat novo do Claude Code aberto neste repositório, escrever
> **"Lê `lab/a1/prompt-relatorio.md` e segue-o."**

---

Vais escrever o relatório do **Assignment 1 ("Exercise 1 – Plan and Protect")** do Tutorial 10 "DevSecOps Pipeline" (cadeira LES2026, docente Naghmeh Ivaki), em **LaTeX**, e compilá-lo para PDF. O trabalho técnico está todo feito e documentado; a tua tarefa é transformar as notas e as evidências num relatório claro, em **inglês**, escrito de uma vez.

## 1. Lê primeiro (por esta ordem)

1. `CLAUDE.md` (regras do lab; ignora `.claude/CLAUDE.md`, `AGENTS.md` e `.ai/skills/`, que são do upstream).
2. `lab/course/enunciados/a1-enunciado.md`: o enunciado (Phases 1–4 e checklist de entrega). É a estrutura do relatório.
3. `lab/course/plano_cadeira/plano-cadeira.md`: sobretudo "Critérios de avaliação" e "Checklist final".
4. `lab/a1/notas.md`: **a fonte principal**. Notas em PT-PT, ponto a ponto, com decisões, evidências e rascunhos de texto.
5. Todas as evidências em `lab/a1/evidence/` (abre as imagens e o PDF; lê os `.txt`/`.md`).
6. `lab/threat-model/JuiceShop_Threat_Model.json` (modelo final do Threat Dragon: 11 ameaças, mitigações, score, severity) e `lab/threat-model/JuiceShop_DFD.png`.
7. Os artefactos do repo: `docker-compose.yml`, `.pre-commit-config.yaml`, `.github/workflows/hello-world.yml`.

Se uma afirmação das notas depender do código (ex.: números de linha em `routes/login.ts`, `lib/insecurity.ts`), confirma no ficheiro antes de a usar.

## 2. O que produzir

- `lab/a1/report/main.tex` (um só ficheiro, ou `main.tex` + `sections/*.tex` se ficar mais legível).
- Compilar com **tectonic** (está instalado: `tectonic lab/a1/report/main.tex`); `pdflatex`/`latexmk` **não** estão instalados e não deves instalar nada.
- Imagens: referencia-as diretamente nas pastas onde estão (`\graphicspath{{../evidence/}{../../threat-model/}}`), sem as copiar.
- PDF final: `lab/a1/report/main.pdf`. No fim pergunta ao utilizador o nome final do PDF de entrega (o plano exige "um PDF com o nome correto", mas não diz qual).

## 3. Regras de conteúdo

- **Inglês**, académico mas simples, conciso. **Primeira pessoa do plural ("we")**.
- **Capa:** título do exercício, cadeira (LES2026 – Tutorial 10, DevSecOps Pipeline), docente, data de entrega (10 December 2026) e **placeholders** para os nomes e números dos membros do grupo (`\textbf{[Name – Student no.]}`), que o utilizador preenche.
- **Estrutura:** seguir as Phases e os pontos do enunciado, pela ordem (Phase 1: 1.1–1.6; Phase 2: 2.1–2.8; Phase 3: 3.1–3.7; Phase 4), para o docente encontrar cada resposta. Uma introdução curta (objetivo, alvo, como o relatório está organizado) e uma conclusão curta (o que ficou protegido, o que fica em aberto para o A2/A3).
- **Critérios de avaliação** (do plano): *Evidence* (screenshots, logs, ficheiros, **run IDs** e hashes de commit), *Understanding* (conceitos corretos, explicados), *Analysis* (porque aconteceu, não só o que aconteceu), *Clarity*. Cada afirmação técnica tem evidência: figura, listing, tabela, run ID ou commit.
- **As notas são rascunho:** reescreve em inglês claro, não traduzas à letra. Mantém as decisões e o raciocínio (porquê), que é o que dá nota em *Analysis*.
- **Tabelas que devem existir:** 1.4 (pastas/ficheiros top-level, papel e relevância); 2.4 (data flows com propriedades e trust boundaries); 2.5 (as 11 ameaças: componente, STRIDE, descrição curta, referência OWASP); 2.6 (mitigação por ameaça e onde aparece no lab); 2.7 (ranking do grupo L/I/Risk/Level com justificação, ranking do LLM, e comparação dos dois top 3); 3.3 (keys do `.pre-commit-config.yaml`).
- **Figuras que devem existir:** app em localhost (1.5), DFD (2.4/2.8; se quiseres a versão com os elementos ameaçados a vermelho, está na página 3 de `p2-8-threat-dragon-report.pdf`), commit bloqueado pelo Gitleaks com a regra (3.5), grafo `hello → report` e job summary do run (Phase 4). As restantes, se acrescentarem algo.
- **Listings:** `docker-compose.yml`, `.pre-commit-config.yaml`, `hello-world.yml` (no corpo ou em apêndice), e excertos curtos dos outputs (hook Passed/Failed, `gh run view`).
- **Apêndice:** índice das evidências (ficheiro → o que prova) e indicação de que o JSON do Threat Dragon é entregue em separado (`JuiceShop_Threat_Model.json`).
- **Uso de LLM:** referir **apenas** que usámos o modelo **Claude Opus 5.5** nos dois pontos em que o enunciado manda usar um LLM: propor mitigações (2.6) e o ranking do LLM para comparação (2.7). Não acrescentar mais nada sobre IA (nem secção própria, nem "chat novo/independente").
- **Fora do relatório:** o incidente de o Threat Dragon ter apagado as ameaças ao gravar (as notas dizem "não necessariamente para o relatório"); qualquer referência a agentes, revisores ou a este processo de trabalho.
- **Nunca escrever por extenso a AWS key falsa** do teste do 3.5 no `.tex`: o hook do Gitleaks bloqueia o commit (já aconteceu, ver 3.6 nas notas). Usar a versão mascarada `AKIAQWERTY**********`. O screenshot pode mostrá-la (é uma imagem).
- **Extensão:** procurar ~12–15 páginas de corpo (sem capa e apêndices). Preferir tabelas a parágrafos longos.

## 4. Verificação antes de entregar

1. Compilar sem erros; ver o PDF (abre-o e lê-o) e corrigir tabelas a sair da margem, figuras ilegíveis, referências partidas.
2. Rever contra a **checklist de entrega do A1** (fim de `a1-enunciado.md`) e marcar ponto a ponto onde cada item está no relatório.
3. Confirmar que todos os números batem com as notas e as evidências: run ID `47546995993`, commits, scores (T1=9 … T7=2), 4 High / 6 Medium / 1 Low, etc.
4. Não fazer commit. No fim, dar ao utilizador:
   - o caminho do PDF;
   - a lista de **escolhas de julgamento** que fizeste (o que cortaste ou resumiste das notas, ex.: a linha "Revisão" do ranking do grupo), para ele decidir;
   - as partes que ele deve reescrever por palavras próprias (no mínimo a reflection do 1.6 e as justificações do ranking do 2.7);
   - a mensagem de commit sugerida (sem `Co-Authored-By` nem linhas de atribuição).
