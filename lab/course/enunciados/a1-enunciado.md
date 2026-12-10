# A1: Exercise 1 · Plan and Protect

> Fonte: `lab/course/enunciados/Tutorial 10 – DevSecOps Pipeline -  Exercise 1 (2026 Edition).pdf` (LES2026).
> Versão atualizada pelo docente a 10 dez 2026: muda a Phase 2 (ponto 5, referência OWASP) e a Phase 4 (passa a ter instruções completas).
> Transcrição organizada. Comandos, configs e requisitos literais estão como no original (em inglês). Em caso de dúvida, o PDF é a referência.
> **Prazo:** quinta, 10 dez 2026 · 23:59 · peso 25 %. **Entrega:** PDF (relatório em inglês) + JSON do Threat Dragon.

## Introdução

No Exercise 1 fazem-se as primeiras atividades de segurança do ciclo de vida do software: **modelar as ameaças** a um pipeline baseado em containers e **proteger a workstation do developer**. No Exercise 2 automatiza-se o security scanning.

## Objectives and learning outcomes

- Perceber a filosofia DevOps, o secure pipeline e o princípio de shift left.
- Construir um threat model com trust boundaries e classificar (rate) as ameaças.
- Identificar e mitigar riscos num pipeline CI/CD focado em containers.
- Instalar um controlo client-side de secret scanning e discutir os seus limites.
- Criar um primeiro workflow de GitHub Actions.

## Requirements

Git, Docker (com Compose), um editor (ex.: VS Code), OWASP Juice Shop, OWASP Threat Dragon, conta GitHub.

---

## Phase 1: Environment, repository and baseline application

1. **Instalar** Git, Docker e um editor de código.
2. **Clonar o Juice Shop:**
   ```bash
   git clone https://github.com/juice-shop/juice-shop.git
   ```
3. **Create your own repository.** No GitHub, criar um repositório novo e vazio (ex.: `secdevops-lab`). Na pasta clonada, trocar o remote e fazer push:
   ```bash
   git remote set-url origin https://github.com/YOUR_USERNAME/secdevops-lab.git
   git push -u origin main
   ```
   Usar `main` ou `master`, conforme o branch do clone (`git branch --show-current`).
4. **Analyze the structure.** Preencher uma tabela com **pelo menos oito** pastas/ficheiros top-level e o seu papel (ex.: `Dockerfile`, `package.json`, `data/`, `frontend/`, `routes/`). Discutir com um colega.
5. **Run the application.** Criar `docker-compose.yml` a partir de `docker-compose.example.yml` (ou do exemplo abaixo):
   ```yaml
   services:
     juice-shop:
       image: bkimminich/juice-shop:latest
       container_name: juice_shop
       ports:
         - "127.0.0.1:3000:3000"
       restart: unless-stopped
   ```
   ```bash
   docker compose -f docker-compose.yml up -d
   ```
   Abrir http://localhost:3000. Fazer bind a `127.0.0.1` mantém esta aplicação intencionalmente vulnerável fora da rede.
6. **Reflection (3 lines):** porque é que fazemos bind a localhost?

---

## Phase 2: Practical threat modeling with OWASP Threat Dragon

**Objetivo:** aplicar conceitos de threat modeling e produzir um artefacto concreto que identifica e ordena os riscos do pipeline planeado.

1. **Run Threat Dragon** (versão web, desktop app ou Docker). Para Docker: criar `config.env` numa pasta `threat-dragon`, gerar **cada** secret com `openssl rand -hex 16` e **nunca fazer commit deste ficheiro**:
   ```
   ENCRYPTION_KEYS='[{"isPrimary": true, "id": 0, "value": "<generated 32 hex chars>"}]'
   ENCRYPTION_JWT_SIGNING_KEY=<generated>
   ENCRYPTION_JWT_REFRESH_SIGNING_KEY=<generated>
   NODE_ENV=development
   SERVER_API_PROTOCOL=http
   ```
   Substituir o valor de cada key com (correr uma vez por key):
   ```bash
   openssl rand -hex <16/32>
   ```
   ```bash
   docker run --name threat-dragon -d -it --rm -p 8080:3000 \
     -v "$(pwd)/config.env:/app/.env" owasp/threat-dragon:stable
   ```
2. **Create a new Threat Model.** Projeto novo com um nome descritivo, ex.: **"Juice Shop Secure Pipeline"**.
3. **Draw a Data Flow Diagram (DFD).** Um DFD mostra:
   - a. Quem interage com a aplicação.
   - b. Que sistemas e componentes processam dados.
   - c. Onde os dados são guardados.
   - d. Como a informação circula entre componentes.

   Elementos do Threat Dragon:

   | Elemento | Forma | Significado |
   |---|---|---|
   | External Entity | quadrado | Qualquer entidade fora do controlo do sistema/aplicação |
   | Process | círculo | Executáveis, bibliotecas, serviços, endpoints |
   | Data Store | duas linhas paralelas | Bases de dados, ficheiros, filas, quaisquer dados processados |
   | Data Flow | seta | Qualquer comunicação, tráfego ou chamada entre entidades ou processos |
   | Trust Boundary | linha tracejada | Onde o nível de confiança muda; ajuda a focar nas áreas mais críticas |

4. **Criar um diagrama simples que modela o workflow planeado.** O enunciado sugere partir de uma arquitetura "STRIDE Threat Modelling": User (Public Network) → Web Application Server → Application Logic → Payment Gateway API / User Database, dentro de uma Trust Boundary.

   **Componentes mínimos obrigatórios:**

   | # | Type | Name |
   |---|---|---|
   | 1 | External Entity | Customer / User |
   | 2 | Process | Web Browser |
   | 3 | Process | Juice Shop Application |
   | 4 | Data Store | Juice Shop Database |
   | 5 | Trust Boundary | Docker Container Boundary |

   **Data flows mínimos obrigatórios:**
   1. User → Browser: User requests.
   2. Browser → Juice Shop: HTTP requests.
   3. Juice Shop → Browser: HTTP responses.
   4. Juice Shop → Database: Read/write operations.
   5. Database → Juice Shop: Retrieved data.

   > Nota: o plano da cadeira pede **2 trust boundaries** (aqui só aparece 1 obrigatória).

5. **Identify and Document Threats.** Com base no diagrama e guiado pelo **OWASP Top 10 Security Risks** (https://top10.owasp.org/2025/, ou seja o **Top 10:2025**; na versão anterior era o OWASP Top 10 CI/CD Security Risks), identificar e adicionar **pelo menos seis ameaças** ao modelo. Para cada uma: o componente afetado e uma descrição. Exemplos para o Juice Shop:

   | Component | Possible threat |
   |---|---|
   | User | Account impersonation |
   | Browser | Cross-site scripting (XSS) |
   | HTTP communication | Interception or tampering |
   | Juice Shop | SQL injection |
   | Database | Unauthorized data access |

   Pode usar-se STRIDE: **S** Spoofing · **T** Tampering · **R** Repudiation · **I** Information Disclosure · **D** Denial of Service · **E** Elevation of Privilege.

6. **Propose Mitigations.** Para cada ameaça, propor uma mitigação. Pode usar-se um LLM público para ajudar.
7. **Rank the three threats you consider most urgent** e justificar a ordem com **Risk = Likelihood × Impact**. Pedir a um LLM o ranking (com base em likelihood e impact) e **comparar o nosso ranking com o do LLM**.
8. **Export the model (JSON) and the diagram (image).**
   - *Option 1, Threat Dragon Desktop (Mac):* abrir o modelo → File → Save / Save As → escolher a pasta → nome, ex.: `JuiceShop_Threat_Model.json` → Save.
   - *Option 2, Threat Dragon Web:* os modelos ficam num repositório configurado ou em local storage, conforme a configuração. Ex.: `secdevops-lab/ThreatDragonModels/Juice Shop Secure Pipeline`.

---

## Phase 3: Pre-commit secret scanning (shift left)

**Objetivo:** implementar um controlo preventivo client-side no ponto mais cedo possível, a máquina do developer.

1. **Instalar o framework:** `sudo apt install pre-commit` (ou `pip install pre-commit`).
2. **Configure Gitleaks.** O Gitleaks (https://github.com/gitleaks/gitleaks) é uma ferramenta open-source que procura secrets e dados sensíveis hardcoded em repositórios Git. Na raiz do repositório criar `.pre-commit-config.yaml` com o **hook oficial** (atenção aos traços da lista e à indentação):
   ```yaml
   repos:
     - repo: https://github.com/gitleaks/gitleaks
       rev: v8.28.0
       hooks:
         - id: gitleaks
   ```
3. **Install the hook:** `pre-commit install`. **Explicar cada key** (`repos`, `repo`, `rev`, `hooks`, `id`) e **porque é que o `rev` é pinned**.
4. **Test the Secret Scanning Hook.** Fazer stage do ficheiro e tentar o commit:
   ```bash
   git add .pre-commit-config.yaml
   git commit -m "feat: Testing gitleaks functionalities"
   ```
5. **Test with a fake secret.** Criar `test-secret.txt` com uma credencial inventada num formato típico (**nunca uma real**, ex.: `AWS_ACCESS_KEY_ID = "AKIAQWERTYUIOPASDFGH"`) e depois:
   ```bash
   git add test-secret.txt
   git commit -m "test: fake secret"
   ```
   **Observar e tirar screenshot do commit bloqueado; anotar que regra disparou.** O Gitleaks pode ignorar keys de documentação conhecidas: se nada for detetado, mudar o valor falso e **registar esse comportamento**.
6. *(no PDF aparece também como "5.")* **Remover o ficheiro** (`git rm --cached test-secret.txt` e apagá-lo) e depois fazer commit do `.pre-commit-config.yaml` normalmente.
7. *(no PDF "6.")* **Discussion question:** indicar **duas formas** de este controlo ser contornado ou falhar (ex.: `git commit --no-verify`, ou um clone novo onde nunca se correu `pre-commit install`) e **que segundo controlo se adicionaria do lado do servidor**.

---

## Phase 4: Basic concepts and CI/CD pipeline (Hello, world!)

Objetivo: criar uma GitHub Action simples que corre automaticamente e imprime "Hello, world!" a cada push para o repositório.

1. **Criar a pasta do workflow:** `.github/` e, dentro dela, `workflows/`.
2. **Criar o ficheiro do workflow** `.github/workflows/hello-world.yml` (extensão `.yml` ou `.yaml`) e colar este código:

   ```yaml
   name: Hello World
   on:
     push:
       branches: [master]
     workflow_dispatch:
   permissions:
     contents: read
   jobs:
     hello:
       runs-on: ubuntu-latest
       steps:
         - name: Say hello
           run: echo "Hello, world! Triggered by ${{ github.actor }} on ${{ github.sha }}"
     report:
       needs: hello
       runs-on: ubuntu-latest
       steps:
         - name: Second job
           run: echo "This job ran after hello"
   ```

   c. Perceber a **sintaxe geral** do ficheiro e **que tipo de atividades** se podem fazer com ele.
   d. Escolher **três actions** de https://github.com/actions, **explicá-las** e dar **um use case** para cada uma.
3. **Commit e push:**
   ```
   git add .github/workflows/hello-world.yml
   git commit -m "Add my first GitHub Action"
   git push origin main
   ```
4. **Evidência:** no GitHub, mostrar que a action funciona, como na Figure 3.

**Figure 3 (GitHub Actions outcome):** run de `hello-world.yml`, `on: push`, status **Success**, com dois jobs em sequência: **`hello`** (5s) → **`report`** (3s).

> Nota: o template corre só em `branches: [master]`; o nosso branch é `main`, por isso trocámos para `main`.

---

## Checklist de entrega do A1

- [ ] **Phase 1:** repo próprio com o Juice Shop; tabela com 8+ pastas/ficheiros top-level; app a correr em `127.0.0.1:3000` (evidência); reflection de 3 linhas.
- [ ] **Phase 2:** DFD com trust boundaries (2, segundo o plano); 6+ threats com componente, descrição, STRIDE e mitigação; top 3 com Risk = Likelihood × Impact; comparação com o ranking do LLM; **JSON** + imagem do diagrama.
- [ ] **Phase 3:** `.pre-commit-config.yaml`; explicação das keys e do pinning do `rev`; screenshot do commit bloqueado + regra que disparou; ficheiro de teste removido; resposta sobre bypass + controlo server-side.
- [ ] **Phase 4:** `hello-world.yml` do enunciado (branch `main`); sintaxe explicada; três actions de github.com/actions explicadas, cada uma com um use case; run com sucesso (run ID + screenshot).
- [ ] Um PDF em inglês, por palavras próprias, com evidência para cada afirmação.
