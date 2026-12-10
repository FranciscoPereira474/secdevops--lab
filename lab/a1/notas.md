# A1: notas para o relatório

> Notas de trabalho (PT-PT) recolhidas durante o desenvolvimento. Na fase do relatório, escolhemos o que entra.

## Phase 1

### 1.4 Estrutura do repositório

| Entrada | Tipo (pasta/ficheiro) | Papel | Relevância para o lab |
|---|---|---|---|
| `Dockerfile` | ficheiro | Multi-stage build: stage `installer` (`node:24`) faz `npm ci --omit=dev`, compila e gera o SBOM (`npm run sbom`, CycloneDX); stage final em `gcr.io/distroless/nodejs24-debian13`, corre como UID `65532`, expõe a porta `3000` e arranca `build/app.js`. | A2: build da imagem e scan com Trivy (imagem base distroless, dependências de produção). |
| `package.json` | ficheiro | Manifesto npm do backend: metadados (v20.5.0), scripts (`build`, `start`, `test`, `lint`, `sbom`), `dependencies`/`devDependencies` e `engines` (Node 22 - 26). | A2: SCA com Dependency-Check (inclui dependências antigas fixadas de propósito, ex.: `jsonwebtoken` 0.4.0, `express-jwt` 0.1.3, `sanitize-html` 1.4.2). |
| `package-lock.json` | ficheiro | Lockfile npm (`lockfileVersion` 3) com a árvore completa e versões exatas das dependências do backend (~1276 entradas `node_modules/`); usado pelo `npm ci` no Dockerfile. | A2: SCA com Dependency-Check (resolve dependências transitivas). |
| `routes/` | pasta | Handlers Express em TypeScript (63 ficheiros), um por funcionalidade/endpoint (login, basket, fileUpload, fileServer, search, order, 2fa, etc.); são montados em `server.ts`. | A2: SAST com Semgrep (código backend com vulnerabilidades intencionais). |
| `lib/` | pasta | Código utilitário partilhado do backend: `insecurity.ts` (JWT, hashing, sanitização), `utils.ts`, `challengeUtils.ts`, `antiCheat.ts`, `logger.ts`, validação de config (`config.schema.ts`) e tarefas de arranque em `lib/startup/`. | A2: SAST com Semgrep. A3: Gitleaks (`lib/insecurity.ts` tem uma chave privada RSA hardcoded). |
| `models/` | pasta | Modelos de dados Sequelize (User, Product, Basket, Card, Wallet, Feedback, etc.); `models/index.ts` configura o Sequelize com dialeto SQLite e storage em `data/juiceshop.sqlite`. | A2: SAST com Semgrep (camada de acesso a dados). |
| `frontend/` | pasta | SPA Angular (`@angular/core` ^22) com o seu próprio `package.json`/`package-lock.json`, `angular.json` e código em `frontend/src/app/`; o build vai para `frontend/dist/`, servido pelo backend. | A2: possível alvo adicional de SCA (lockfile próprio). |
| `data/` | pasta | Dados e lógica de seeding: `datacreator.ts` popula a BD no arranque; `data/static/` tem os YAML dos challenges, utilizadores seed, perguntas de segurança, code fixes e o original de `legal.md`. Em runtime contém também a BD SQLite. | — |
| `ftp/` | pasta | Diretoria exposta via `/ftp` com directory listing (`server.ts`), com ficheiros "confidenciais" intencionais para challenges (backups `.bak`, `.kdbx`, `.pyc`, `quarantine/`). `ftp/legal.md` é gerado no arranque e está no `.gitignore`. | A2: o erro de path traversal "Archive contains a file (../../ftp/legal.md) that would be extracted outside of the target directory" vem do zip-slip intencional em `test/files/arbitraryFileWrite.zip`, cujo alvo é `ftp/legal.md`. |
| `.github/workflows/` | pasta | 17 workflows GitHub Actions do upstream (CI/CD em `ci.yml`, CodeQL, release, lint-fixer, compliance de issues/PRs, stale/lock, atualização de sites, etc.). | Phase 4 + A2: os nossos workflows (`hello-world.yml`, `ci.yml`). Atenção: já existe um `ci.yml` upstream. |
| `encryptionkeys/` | pasta | Material criptográfico da app: chave pública RSA usada para verificar JWTs (`jwt.pub`) e uma chave usada no challenge premium (`premium.key`); a pasta é exposta com directory listing em `/encryptionkeys`. | A3: Gitleaks com histórico completo (secrets intencionais). |
| `ctf.key` | ficheiro | Chave (30 caracteres, uma linha) usada como segredo HMAC-SHA1 para gerar as flags CTF (`lib/utils.ts`), salvo se a variável `CTF_KEY` estiver definida. | A3: Gitleaks com histórico completo (secret intencional). |

### Pontos a considerar para o relatório

- **Dockerfile multi-stage:** `installer` em `node:24` e runtime em `gcr.io/distroless/nodejs24-debian13`; corre como `USER 65532` (não root), `EXPOSE 3000`, `CMD ["/juice-shop/build/app.js"]`. O stage installer instala o `@cyclonedx/cyclonedx-npm` e gera o SBOM (`bom.json`). Evidência: `Dockerfile`.
- **O Dockerfile apaga `ftp/legal.md` e `i18n/*.json`** da imagem (`RUN rm ftp/legal.md || true`). Evidência: `Dockerfile`.
- **Stack confirmada:** Node.js (`engines`: 22 - 26) + Express 4 (`express` ^4.22.1) + TypeScript (compilado com `tsc` para `build/`) + Angular 22 no frontend + SQLite (`sqlite3` ^5.1.7) via Sequelize 6 (`sequelize` ^6.37.3). Evidência: `package.json`, `frontend/package.json`, `models/index.ts`.
- **A BD SQLite é recriada a cada arranque** (`sequelize.sync({ force: true })` seguido de `datacreator()`), portanto não há persistência entre reinícios. Evidência: `server.ts` (linhas ~774-776), `data/datacreator.ts`.
- **Dependências vulneráveis de propósito** (fixadas em versões muito antigas): `jsonwebtoken` 0.4.0, `express-jwt` 0.1.3, `sanitize-html` 1.4.2. Úteis para comentar os resultados de SCA no A2. Evidência: `package.json`.
- **Dois lockfiles:** `package-lock.json` (backend) e `frontend/package-lock.json` (frontend). Decidir no A2 se o Dependency-Check cobre os dois.
- **Conteúdo de `ftp/`:** `acquisitions.md`, `announcement_encrypted.md`, `coupons_2013.md.bak`, `eastere.gg`, `encrypt.pyc`, `incident-support.kdbx`, `package.json.bak`, `package-lock.json.bak`, `suspicious_errors.yml` e `quarantine/` (4 ficheiros `.url`). **Não há ficheiros de arquivo (zip/tar) em `ftp/`** e **`ftp/legal.md` não existe no repo**: está no `.gitignore` e é copiado de `data/static/legal.md` no arranque (`lib/startup/restoreOverwrittenFilesWithOriginals.ts`). Evidência: `ftp/`, `.gitignore`.
- **Origem do erro de path traversal do A2:** os arquivos versionados são `test/files/arbitraryFileWrite.zip` (contém a entrada `../../ftp/legal.md`), `test/files/videoExploit.zip` (contém `../../frontend/dist/frontend/assets/public/videos/owasp_promo.vtt`) e `test/files/passwordProtected.zip`. São zip-slip intencionais para o challenge de file write (`routes/fileUpload.ts`). Ou seja, a ferramenta queixa-se de `test/files/`, não de `ftp/`.
- **`ftp/package.json.bak` e `ftp/package-lock.json.bak`** são manifestos npm antigos: um scanner SCA que percorra o repo inteiro pode apanhá-los e gerar ruído. Evidência: `ftp/`.
- **Workflows upstream:** existem 17 em `.github/workflows/`. Vários disparam em `push` (`ci.yml` em todos os branches exceto `l10n_develop`/`gh-pages`, `codeql-analysis.yml`, `lint-fixer.yml`), logo podem correr (e falhar ou consumir minutos) no nosso repo quando fizermos push. **Já existe um `ci.yml`**, o que colide com o nome previsto para o nosso workflow do A2. Evidência: `.github/workflows/`.
- **`encryptionkeys/`:** contém `jwt.pub` (chave pública RSA, PEM) e `premium.key` (chave curta em texto, ~50 bytes). A pasta é servida com directory listing em `/encryptionkeys` (`server.ts`, linhas ~299-301; `routes/keyServer.ts`). Conteúdo não copiado para estas notas.
- **Chave privada RSA hardcoded** em `lib/insecurity.ts` (usada para assinar os JWT, `RS256`). É o par da `jwt.pub`. Candidato óbvio a deteção pelo Gitleaks no A3. Conteúdo não copiado.
- **`ctf.key`:** ficheiro de texto com 30 caracteres numa linha, lido em `lib/utils.ts` como chave HMAC das flags CTF; pode ser substituído pela env var `CTF_KEY`. Conteúdo não copiado.
- **Outros "secrets" intencionais a ter em conta para o Gitleaks:** `data/static/users.yml` tem 25 contas seed com campo `password:`; `ftp/incident-support.kdbx` é uma base KeePass.
- **Histórico Git grande:** ~23 965 commits (`git log --oneline | wc -l`). Relevante para o tempo de execução do Gitleaks com histórico completo (`fetch-depth: 0`) no A3.
- **Não existe `docker-compose.example.yml` na raiz** (o enunciado refere-o no ponto 1.5). Existem `docker-compose.test.yml` (raiz, para smoke tests: serviços `sut` + `app`) e `infrastructure/docker-compose.yml` (nginx + juice-shop + redis, marcado como parte de um challenge `vulnerableDockerImageChallenge`). Para o 1.5 usamos o exemplo do enunciado.
- **Existe um `threat-model.json` do upstream na raiz** (formato Threat Dragon: chaves `summary` e `detail.diagrams`). Não confundir com o nosso modelo, que vai para `lab/threat-model/`.
- **Branch:** o clone está em `main`; os workflows upstream referem `master`/`develop` em alguns triggers (ex.: `image_actions.yml`, `update-challenges-*.yml`).

### 1.5 Correr a aplicação

- `docker-compose.yml` criado na raiz **igual ao exemplo do enunciado** (não existe `docker-compose.example.yml`, ver 1.4).
- **Imagem pré-construída do Docker Hub** (`bkimminich/juice-shop:latest`), não o build do nosso `Dockerfile` (isso é o A2). Logo, o que corre localmente não é necessariamente o código do nosso repo.
- **Tag `latest` não está fixada (pinning):** cada `pull` pode trazer uma imagem diferente. É um problema de reprodutibilidade e de supply chain. Ligar ao pinning do `rev` na Phase 3 e ao pinning de actions no A2. Também é candidato a ameaça no threat model (imagem de terceiros alterada/comprometida).
- **Port binding `127.0.0.1:3000:3000`:** só a interface de loopback do host fica exposta (base para a reflection do 1.6).
- **Evidência:** screenshot `lab/a1/evidence/p1-5-juice-shop-localhost.png` (loja a correr; nota: não mostra a barra de endereço) + output de `docker compose ps`:
  ```
  NAME         IMAGE                          COMMAND                  SERVICE      CREATED          STATUS          PORTS
  juice_shop   bkimminich/juice-shop:latest   "/nodejs/bin/node /j…"   juice-shop   19 minutes ago   Up 19 minutes   127.0.0.1:3000->3000/tcp
  ```
- **Imagem efetivamente usada** (`docker image inspect`): digest `sha256:bf5cb00387fe6dee800d8171cd99ede78a9096d59aa88875d39ad48e9558148f`, arquitetura `arm64` (Mac Apple Silicon), criada a 2026-11-28, ~119 MB. A tag `latest` resolveu-se para este digest; fixar por digest (`image: bkimminich/juice-shop@sha256:...`) seria a forma mais forte de pinning.

### 1.6 Reflection: porque é que fazemos bind a localhost?

**Resposta (3 linhas, rascunho em PT-PT para adaptar no relatório):**

> O Juice Shop é intencionalmente vulnerável, por isso qualquer pessoa que lhe chegue consegue explorá-lo (SQL injection, acesso a ficheiros, contas, etc.).
> Ao publicar a porta em `127.0.0.1:3000`, o serviço só fica acessível pela interface de loopback do próprio host; sem o IP, o Docker publicaria em `0.0.0.0` (todas as interfaces) e a app ficaria exposta a toda a rede local (ex.: Wi-Fi da faculdade).
> É uma aplicação do princípio do menor privilégio / redução da superfície de ataque: o host funciona como trust boundary e só o próprio developer a atravessa.

**Argumentos de apoio:**
- `127.0.0.1` (loopback) só é alcançável a partir da própria máquina; nenhum pacote vindo da rede chega lá.
- O default do Docker (`"3000:3000"`) é bind a `0.0.0.0`. As regras de port publishing do Docker podem contornar a firewall do sistema (conhecido em Linux com iptables), por isso não convém confiar só na firewall.
- Liga à Phase 2: o host / container é uma trust boundary; o bind a localhost decide quem pode atravessá-la.
- Defense in depth: mesmo numa VM fornecida pela faculdade, outros alunos estão na mesma rede.

**Evidência (teste prático, 2026-12-04):**
```
$ curl -I http://127.0.0.1:3000
HTTP/1.1 200 OK
Access-Control-Allow-Origin: *
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
...
$ curl -I --max-time 5 http://192.168.1.122:3000
curl: (7) Failed to connect to 192.168.1.122 port 3000 after 2 ms: Couldn't connect to server
```
- Pelo loopback responde `200 OK`; pelo IP da rede local (`192.168.1.122`, interface `en0`) a ligação é recusada em 2 ms (nada escuta nessa interface). Prova prática de que a app não está exposta à rede.
- **Achado lateral para a Phase 2:** a resposta traz `Access-Control-Allow-Origin: *` (CORS aberto a qualquer origem), candidato a ameaça no threat model. Os headers `X-Content-Type-Options: nosniff` e `X-Frame-Options: SAMEORIGIN` são mitigações parciais (MIME sniffing, clickjacking).

## Phase 2

### 2.1 Correr o Threat Dragon

- **Versão escolhida:** desktop app para Mac (Option 1 do enunciado), **Threat Dragon v2.6.2**, instalada via Homebrew (`brew install --cask threat-dragon`).
- **Porquê a desktop e não Docker:** grava o modelo diretamente em JSON (File → Save) e não obriga a gerir secrets (`config.env` com chaves de encriptação/JWT). Nota: a opção Docker teria sido um bom exemplo de "ficheiro com secrets que nunca deve ser commitado" (liga à Phase 3).
- **Evidência:** `lab/a1/evidence/p2-1-threat-dragon-running.png` (ecrã inicial, "Logged in as local-user").

### 2.2 Criar o threat model

- Modelo criado na desktop app: título **"Juice Shop Secure Pipeline"**, owner Francisco Pereira. Ficheiro: `lab/threat-model/JuiceShop_Threat_Model.json` (formato Threat Dragon `version: 2.6.2`, estrutura `summary` + `detail.diagrams`).
- Estado inicial: sem diagramas nem ameaças (`diagrams: []`).

### 2.3 Diagrama (DFD)

- Diagrama único, tipo **STRIDE**: "Juice Shop: Application and Pipeline DFD". Opção escolhida: **um só DFD com a aplicação (obrigatória) + o pipeline planeado** (slide 8 do plano), para cumprir o "DFD, 2 trust boundaries" do plano e ter elementos para ameaças do OWASP Top 10 CI/CD.

### 2.4 Componentes, data flows e trust boundaries

- **Como foi feito:** os elementos foram gerados diretamente no JSON por um agente (formato AntV X6 do Threat Dragon v2.6.2, validado contra o schema oficial V2), revistos por um segundo agente (aprovado) e ajustados visualmente na app pelo utilizador.
- **Elementos (11):**
  - Aplicação: `Customer / User` (External Entity), `Web Browser` (Process), `Juice Shop Application` (Process), `Juice Shop Database` (Data Store).
  - Pipeline: `Developer` (External Entity), `Local Dev Environment` (Process), `GitHub Repository` (Data Store), `GitHub Actions Runner` (Process), `Docker Registry` (Data Store).
- **Trust boundaries (2):**
  - `Docker Container Boundary` (App + DB): separa o que corre isolado no container do host e do browser.
  - `GitHub (CI/CD) Boundary` (Repo + Runner): onde o código sai da máquina do developer e passa para infraestrutura de terceiros (GitHub). É aqui que vivem os riscos do OWASP Top 10 CI/CD.
- **Data flows (10) com propriedades:**

  | Flow | Origem → Destino | Protocol | Encrypted | Public network |
  |---|---|---|---|---|
  | User requests | User → Browser | UI interaction | não | não |
  | HTTP requests | Browser → Juice Shop | HTTP | **não** | não (só 127.0.0.1) |
  | HTTP responses | Juice Shop → Browser | HTTP | **não** | não |
  | Read/write operations | Juice Shop → DB | SQL (Sequelize/SQLite) | não | não |
  | Retrieved data | DB → Juice Shop | SQL (Sequelize/SQLite) | não | não |
  | Write code / commit | Developer → Local Dev Env | Local | não | não |
  | git push | Local Dev Env → GitHub Repo | HTTPS (Git) | sim | sim |
  | Trigger workflow / checkout | GitHub Repo → Runner | HTTPS | sim | não |
  | Push image *(planeado)* | Runner → Docker Registry | HTTPS | sim | sim |
  | Pull image | Docker Registry → Juice Shop | HTTPS | sim | sim |

- **Propriedades relevantes para as ameaças (2.5):** DB `storesCredentials` + não encriptada; GitHub Repository `storesCredentials` (secrets intencionais do Juice Shop: `ctf.key`, chave RSA privada em `lib/insecurity.ts`); Docker Registry e imagens **não assinadas** (`isSigned: false`); Juice Shop `handlesCardPayment`; HTTP sem encriptação; imagem com tag `latest` não fixada.
- **Nota honesta:** a app corre hoje a imagem do Docker Hub construída pelo upstream (`bkimminich`), não pelo nosso pipeline; o fluxo "Push image" é o **planeado** (A2).
- **Evidência:** `lab/threat-model/JuiceShop_DFD.png` (export PNG da app, serve também o 2.8) + `lab/threat-model/JuiceShop_Threat_Model.json`. Os flows "git push" e "Push image" aparecem a atravessar a linha da GitHub boundary (cruzam a trust boundary).

### 2.5 Ameaças identificadas

- **11 ameaças** (mínimo 6), escritas no JSON por um agente e revistas por outro (aprovado). A T11 (DoS) foi acrescentada depois, por decisão do utilizador, para cobrir o STRIDE completo. Campos: título, tipo STRIDE, descrição (inglês, com referência OWASP), status `Open`. Mitigação no 2.6; Score e Severity preenchidos no 2.7 (ranking do grupo).
- **Cobertura:** 5 ameaças do pipeline (riscos OWASP Top 10 CI/CD) + 6 da aplicação (OWASP Top 10). STRIDE completo: S, T, R, I, D, E.
- **Tampering na BD:** não há ameaça própria; o impacto de tampering na BD está coberto pela T6 (SQLi, colocada no process porque é aí que está a falha). Decisão do utilizador: referir isto no relatório em vez de duplicar a ameaça.

| # | Componente | STRIDE | Ameaça | Referência | Evidência no repo |
|---|---|---|---|---|---|
| 1 | GitHub Repository | I | Secret committed to the repository | CICD-SEC-6 | `ctf.key`; chave RSA privada em `lib/insecurity.ts:21` |
| 2 | flow git push | T | Unreviewed or malicious code pushed to main | CICD-SEC-1 | sem branch protection |
| 3 | GitHub Actions Runner | E | Poisoned pipeline execution / untrusted actions | CICD-SEC-4/5/8 | — (pipeline ainda por criar) |
| 4 | flow Pull image | T | Unpinned or tampered container image | CICD-SEC-9 | `docker-compose.yml:3` (`:latest`) |
| 5 | Juice Shop Application | E | Vulnerable third-party dependencies | CICD-SEC-3; Top 10:2021 A06 | `package.json`: jsonwebtoken 0.4.0 (l.122), express-jwt 0.1.3 (l.109), sanitize-html 1.4.2 (l.135) |
| 6 | Juice Shop Application | T | SQL injection | Top 10:2021 A03 | `routes/login.ts:34`, `routes/search.ts:23` (concatenação na query) |
| 7 | Web Browser | I | XSS steals the session token | Top 10:2021 A03 | JWT em `localStorage` / cookie `token` (`login.component.ts:150/153`) |
| 8 | Customer / User | S | Account impersonation | Top 10:2021 A07 | — |
| 9 | Juice Shop Database | I | Unauthorized access to stored data | Top 10:2021 A02 | MD5 sem salt: `lib/insecurity.ts:41`, `models/user.ts:73` |
| 10 | GitHub Repository | R | Unsigned commits and insufficient audit trail | CICD-SEC-10 | — |
| 11 | Juice Shop Application | D | Denial of service through resource-exhausting requests | Top 10:2021 A04/A05 | upload XML/YAML em `routes/fileUpload.ts` (l.64, 80, 103–121; existem os desafios `xxeDosChallenge` l.86–89 e `yamlBombChallenge` l.119–121); o limite de upload (`server.ts:732`, 200 KB) não trava bombs porque crescem só no parse; rate limiting só em alguns endpoints (`server.ts:373`, 489–502); sem limites de CPU/memória no `docker-compose.yml` |

- **Restrições do Threat Dragon:** só aceita certos tipos STRIDE por elemento (actor: S/R; store: T/R/I/D; flow: T/I/D; process: todos). Daí, por exemplo, a ameaça de interceção HTTP ter de ficar num flow e o SQLi no processo.
- **A rever pelo utilizador antes do relatório:** concordar com cada ameaça e conseguir explicá-la por palavras próprias.

### 2.6 Mitigações

- Uma mitigação por ameaça, no campo *Mitigation* do Threat Dragon (inglês). Propostas com ajuda de um LLM (o enunciado permite), revistas e aceites pelo utilizador. Inseridas por um agente e revistas por outro.
- **Estado de todas as ameaças: `Open`.** Uma mitigação *proposta* não está implementada; só passa a `Mitigated` quando o controlo existir com evidência (ex.: T1 depois da Phase 3). Base para a traceability matrix do A3.

| # | Ameaça | Mitigação (resumo) | Onde aparece no lab |
|---|---|---|---|
| T1 | Secret committed | Gitleaks pre-commit + Gitleaks no CI (histórico completo) + push protection; secrets fora do código; rodar secrets expostos | **A1 Phase 3** (hook), **A3 5a** (job CI) |
| T2 | Código não revisto no main | Branch protection: PR + review + status checks; sem push direto/force push | A3 (gates) |
| T3 | Poisoned pipeline / actions | Actions fixadas por SHA; `permissions:` mínimas; não correr código de PRs não confiáveis com secrets | **A2** (pinning, `permissions`) |
| T4 | Imagem sem pinning / adulterada | Digest imutável (ou pelo menos tag de versão) em vez de `latest`; build no nosso pipeline + assinar a nossa imagem e verificar antes de correr (cosign); Trivy antes de correr | **A2** (build + Trivy), **A3** (container gate) |
| T5 | Dependências vulneráveis | SCA no CI (Dependency-Check, npm audit); atualizar; Dependabot | **A2** (SCA) |
| T6 | SQL injection | Queries parametrizadas / ORM bindings; validação de input; SAST (Semgrep) | **A2** (SAST), A3 (SAST gate) |
| T7 | XSS | Output encoding/sanitização; CSP; token em cookie HttpOnly/SameSite | A2 SAST (parcial) |
| T8 | Account impersonation | Passwords fortes; rate limiting/lockout; MFA; validação JWT correta | — (fora do âmbito do pipeline) |
| T9 | Acesso aos dados | bcrypt/argon2 com salt; encriptação em repouso; least privilege; tokenização de cartões | — (fora do âmbito do pipeline) |
| T10 | Commits não assinados / sem auditoria | Commits assinados obrigatórios; audit logs; retenção de logs; alertas | — |
| T11 | DoS por pedidos que esgotam recursos | Limitar/rejeitar uploads XML/YAML (sem entity expansion, tamanho, profundidade, timeout); rate limiting global e limite de tamanho de pedidos; limites de CPU/memória no container (a restart policy já existe); monitorizar disponibilidade | — (fora do âmbito do pipeline; os limites do container podiam ir no `docker-compose.yml`) |

- **Para o A3 (residual risk):** T8, T9, T10 e T11 não têm controlo previsto no lab, ficando como risco residual; T7 só parcialmente coberto (SAST não deteta tudo).
- **Limitações a saber já (para o A3), apontadas pelo revisor:** em repos **privados** de conta gratuita, branch protection/rulesets não ficam ativas e o GitHub secret scanning/push protection exige plano pago (em repos públicos estão disponíveis). Num projeto de um só developer não se pode aprovar o próprio PR, e os admins contornam a proteção salvo "do not allow bypassing". O audit log completo é de organizações; conta pessoal só tem "security log". Afeta T1, T2 e T10 (mitigações corretas, mas não aplicáveis tal e qual neste repo).
- **Docker Content Trust (Notary v1)** está a ser descontinuado pela Docker (2025); cosign/Sigstore é a opção atual. A imagem `bkimminich/juice-shop` não parece ser assinada (workflows upstream sem cosign), logo a verificação de assinatura só se aplica a uma imagem construída e assinada por nós.

### 2.7 Ranking do top 3 (Risk = Likelihood × Impact)

- **Escala:** Low / Medium / High = 1 / 2 / 3 → Risk = L×I, de 1 a 9.
- **Matriz de risco 3×3 (a que o grupo usa):** os números só traduzem a matriz qualitativa. 6–9 = **High** (M×H, H×M, H×H); 3–4 = **Medium** (L×H, H×L, M×M); 1–2 = **Low** (L×L, L×M, M×L). A regra inicial (7–9 High) foi substituída por esta, porque com 1/2/3 os produtos possíveis são só 1, 2, 3, 4, 6, 9 e só H×H chegava a High.
- **Limitação a referir no relatório:** a matriz junta casos diferentes no mesmo nível. Ex.: T3/T8 (raro mas grave, L×H) e T10 (frequente mas pouco grave, H×L) ficam todos Medium com Risk 3, mas pedem respostas diferentes.
- **Ordem:** primeiro o ranking do grupo (passo 1), só depois o do LLM (passo 2), para a comparação ser genuína.
- **No Threat Dragon:** Score = L×I do ranking do grupo; Severity pela matriz acima. O ranking do LLM fica só aqui nas notas.

#### Passo 1: ranking do grupo

**Critério do grupo:** Likelihood avaliada no contexto real do lab: app só acessível em 127.0.0.1, repo privado, um só developer, pipeline ainda por criar. Isto baixa a probabilidade das ameaças que precisam de acesso externo. Impact avaliado como se a loja tivesse dados reais (credenciais, pagamentos, código, imagem).
**Revisão:** a primeira versão tinha 7 ameaças empatadas em Risk 6 e o critério da Likelihood não era igual em todas (ex.: T11 com L=H, mas T6/T7 com L=M, com a mesma exposição). O grupo reviu com o critério único acima.

*(Justificações: rascunho, a adaptar por palavras próprias.)*

| # | Ameaça | Componente | L | I | Risk | Nível | Justificação |
|---|---|---|---|---|---|---|---|
| T1 | Secret committed to the repository | GitHub Repository | H | H | 9 | High | Já aconteceu: há secrets commitados (`ctf.key`, chave RSA privada em `lib/insecurity.ts:21`) e ainda não existe nada que impeça novos. Um secret exposto dá acesso direto (ex.: assinar tokens) e fica para sempre no histórico do Git. |
| T2 | Unreviewed or malicious code pushed to main | git push | M | H | 6 | High | Não há branch protection (repo privado grátis), logo qualquer push chega à `main`. Mas há um só developer: um ataque exige conta comprometida. Se acontecer, o código vai direto para o build e para a imagem. |
| T3 | Poisoned pipeline execution / untrusted actions | Actions Runner | L | H | 3 | Medium | O pipeline ainda não existe e o repo é privado, sem PRs de terceiros. Se acontecer, o atacante corre código com o token e os secrets do pipeline e compromete tudo o que sai dele (supply chain). |
| T4 | Unpinned or tampered container image | Pull image | M | M | 4 | Medium | A tag `latest` é móvel e não é verificada a cada pull. Mas a imagem vem de um maintainer conhecido (projeto OWASP) e corre isolada num container ligado só a localhost. |
| T5 | Vulnerable third-party dependencies | Juice Shop App | M | M | 4 | Medium | Há CVEs conhecidos com exploits públicos (jsonwebtoken 0.4.0, express-jwt 0.1.3, sanitize-html 1.4.2), mas explorá-los exige acesso à app, que só está em localhost. O impacto fica contido no processo da app. |
| T6 | SQL injection | Juice Shop App | M | H | 6 | High | A falha está visível no código (`routes/login.ts:34`, `routes/search.ts:23`) e explora-se com payloads simples, mas só a partir de localhost. Permite contornar o login e ler ou alterar toda a BD. |
| T7 | XSS steals the session token | Web Browser | L | M | 2 | Low | Exige que uma vítima abra conteúdo malicioso na app, que só corre localmente e não tem outros utilizadores. O impacto é o roubo da sessão de uma conta. |
| T8 | Account impersonation | Customer / User | L | H | 3 | Medium | A app não está exposta, por isso não há utilizadores reais para atacar à distância. Se acontecer (ex.: conta de admin), o atacante controla a conta ou a loja. |
| T9 | Unauthorized access to stored data | Juice Shop Database | M | H | 6 | High | Passwords em MD5 sem salt e cartões não encriptados; o acesso fica facilitado pela T6. O impacto é a exposição de credenciais e dados de pagamento. |
| T10 | Unsigned commits and insufficient audit trail | GitHub Repository | H | L | 3 | Medium | É um facto: nenhum commit é assinado e não há auditoria. Com um só developer, o impacto é baixo: não leva por si a um compromisso, só dificulta investigar um incidente. |
| T11 | Denial of service through resource-exhausting requests | Juice Shop App | M | M | 4 | Medium | Os uploads XML/YAML são aceites e o rate limiting é limitado, com técnicas conhecidas, mas só a partir de localhost. O impacto é indisponibilidade temporária: o container reinicia (restart policy) e não se perdem dados. |

**Top 3 do grupo:**
1. **T1, Secret committed** (Risk 9): o único H×H; já aconteceu e é o que a Phase 3 (Gitleaks) vem atacar.
2. **T6, SQL injection** (Risk 6)
3. **T9, Unauthorized access to stored data** (Risk 6)

**Desempate:** T2, T6 e T9 empatam em 6, todas com Impact High. Critério do grupo: **evidência concreta no código e facilidade de exploração.** A T6 tem a falha no código e explora-se com um payload, e é a porta de entrada para a T9. A T9 tem evidência concreta (MD5 sem salt) e fica diretamente alcançável através da T6. A T2 é uma falta de controlo: para ser explorada precisa de uma conta comprometida ou de um developer malicioso, por isso fica em 4.º.

#### Passo 2: ranking do LLM (só depois do passo 1)

Num chat novo do Claude (fora de qualquer Project, sem colar a classificação do passo 1), colar o prompt abaixo e guardar a resposta completa aqui (ou em `lab/a1/evidence/`).

```
I am doing a threat modelling exercise for a university DevSecOps lab.

System: OWASP Juice Shop (an intentionally vulnerable Node.js/Express + Angular web shop with a SQLite database) runs locally in a Docker container, with its port bound to 127.0.0.1 only. The image is pulled from Docker Hub (bkimminich/juice-shop:latest). The source code lives in a private GitHub repository and a GitHub Actions CI/CD pipeline (build + security scans) is planned. A single developer works on it.

Threats:
T1 GitHub Repository: secret committed to the repository (the code base already contains intentional secrets such as a hardcoded RSA private key).
T2 git push flow: unreviewed or malicious code pushed directly to main (no branch protection / PR review).
T3 GitHub Actions Runner: poisoned pipeline execution or untrusted third-party actions (unpinned, broad GITHUB_TOKEN permissions).
T4 Image pull flow: unpinned (latest) or tampered, unsigned container image.
T5 Juice Shop Application: vulnerable third-party dependencies (e.g. jsonwebtoken 0.4.0).
T6 Juice Shop Application: SQL injection in login and search.
T7 Web Browser: XSS that steals the JWT stored in browser storage.
T8 Customer/User: account impersonation (weak passwords, credential stuffing, forged tokens).
T9 Juice Shop Database: unauthorized access to stored data (unsalted MD5 password hashes, unencrypted cards).
T10 GitHub Repository: unsigned commits and insufficient audit trail.
T11 Juice Shop Application: denial of service through resource-exhausting requests (XML entity expansion and YAML bomb uploads, request floods; rate limiting only on a few endpoints, no container resource limits).

For each threat, rate Likelihood and Impact as Low (1), Medium (2) or High (3), compute Risk = Likelihood × Impact, and present a table. Then give the top 3 most urgent threats in order, with a short justification for each, and explain how you broke ties.
```

**Resposta do LLM:** guardada na íntegra em `lab/a1/evidence/p2-7-llm-ranking.md`. Resumo (Risk e nível pela mesma matriz):

| # | LLM L×I | LLM Risk | Grupo L×I | Grupo Risk | Diferença |
|---|---|---|---|---|---|
| T1 | H×M | 6 High | H×H | 9 High | LLM baixa o Impact |
| T2 | M×M | 4 Medium | M×H | 6 High | LLM baixa o Impact |
| T3 | M×H | 6 High | L×H | 3 Medium | LLM sobe a Likelihood |
| T4 | L×H | 3 Medium | M×M | 4 Medium | eixos trocados, nível igual |
| T5 | M×H | 6 High | M×M | 4 Medium | LLM sobe o Impact |
| T6 | M×H | 6 High | M×H | 6 High | igual |
| T7 | M×M | 4 Medium | L×M | 2 Low | LLM sobe a Likelihood |
| T8 | M×H | 6 High | L×H | 3 Medium | LLM sobe a Likelihood |
| T9 | M×H | 6 High | M×H | 6 High | igual |
| T10 | M×L | 2 Low | H×L | 3 Medium | LLM baixa a Likelihood |
| T11 | M×M | 4 Medium | M×M | 4 Medium | igual |

**Top 3 do LLM:** 1. **T3** (pipeline poisoning), 2. **T1** (secrets), 3. **T6** (SQLi).
**Desempate do LLM** (6 ameaças em Risk 6), três regras por ordem: (1) causas antes de consequências: tira T8 e T9, que acontecem sobretudo via T1/T5/T6; (2) ameaças do repo/pipeline antes das da app em execução (afetam todos os builds e são corrigíveis; T5/T6 são intencionais e só se contêm); (3) dentro de cada grupo, Impact e depois facilidade de exploração (T3 > T1; T6 > T5).

#### Comparação (rascunho, a adaptar)

- **Top 3:** coincidem em 2 de 3 (T1 e T6). Grupo: T1, T6, T9. LLM: T3, T1, T6.
  - **T3 em 1.º no LLM** (no grupo só Risk 3): o LLM junta ao L×I a **urgência e o custo de corrigir**: é a mais barata de resolver *agora*, porque o pipeline ainda não foi escrito (pinning por SHA, `permissions: contents: read`, sem `pull_request_target`), e se acontecer dispara a T1 e a T2. O grupo ordenou só pelo risco. Ponto a discutir no relatório: risco ≠ prioridade de ação.
  - **T9 fora do top do LLM:** o LLM tira as consequências (T9 resulta da T6); o grupo pôs a T9 por causa da evidência concreta. As duas leituras concordam que a T6 é a porta de entrada; o LLM conclui que corrigir a T6 já reduz a T9.
  - **Critérios de desempate:** o grupo usou evidência no código + facilidade de exploração; o LLM usou causa vs consequência + repo/pipeline vs app + Impact. O do LLM é mais estruturado e explícito.
  - **Escala grosseira:** o próprio LLM diz que 6 empatadas em 11 mostram que 3×3 é pouco; sugere escala 1–5 ou um fator de exploitability. Coincide com a limitação que o grupo já tinha apontado.
- **Concordância:** T6, T9 e T11 iguais; T4 no mesmo nível. Os dois veem a T6 como porta de entrada e a T9 como agravante (o LLM diz "makes the damage worse rather than being a way in"), tal como o critério de desempate do grupo.
- **T1 (maior divergência no topo):** o grupo deu I=H pelo potencial de um secret exposto; o LLM deu I=M porque o secret *atual* só assina JWTs de uma app em localhost e já é público no upstream, e só sobe para 3×3 quando entrar uma credencial real (token do registry, PAT) — risco que aparece exatamente ao configurar o CI. Argumento válido: o grupo avaliou o tipo de ameaça, o LLM o caso concreto.
- **T5 e T8 (o LLM viu encadeamento):** o LLM sobe o Impact da T5 porque o jsonwebtoken 0.4.0 (CVE-2015-9235, algorithm confusion com a chave pública que a app serve) permite forjar um token de admin; e sobe a Likelihood da T8 porque se chega lá via T1/T5/T6 e há passwords fracas de origem. O grupo avaliou cada ameaça isolada.
- **T3:** o LLM pesa casos reais (tj-actions/changed-files, março 2025) e o token com permissões de escrita; o grupo pesou o pipeline ainda não existir.
- **T10:** o grupo leu Likelihood como "já é facto" (nenhum commit assinado); o LLM como "ser explorado" (precisa de conta roubada). Mostra que a definição de Likelihood tem de ser explícita.
- **T4 (eixos trocados):** o LLM vê raro mas grave (L×H), o grupo provável mas contido (M×M). Mesmo nível Medium, respostas diferentes: é a limitação da matriz.
- **Empates nos dois:** o LLM tem 6 ameaças em Risk 6 (o grupo tinha 3 em 6 + T1 em 9). Uma escala de 3 níveis discrimina pouco; o desempate depende sempre de um critério extra.
- **Verificação crítica do LLM (não aceitar sem ver):**
  - "run arbitrary code on your host through Docker" (T4) é exagerado: corre código dentro do container (distroless, user 65532); chegar ao host exige um container escape.
  - "write-scoped GITHUB_TOKEN" (T3): em repos recentes o default é só leitura; depende da configuração do repo (a confirmar no A2 ao escrever `permissions:`).
  - Na T1 recomenda "GitHub push protection and secret scanning": num repo privado de conta gratuita não estão disponíveis (ver 2.6). Gitleaks (pre-commit e CI) é a alternativa que o lab usa.
  - CVE-2015-9235 e o caso tj-actions estão corretos; a app serve de facto a chave pública (`encryptionkeys/`).
- **Conclusão (rascunho):** o LLM foi útil para apanhar encadeamentos (T5→T8, T6→T9) e incidentes reais, e para separar o secret concreto do tipo de ameaça; o grupo foi mais conservador nas ameaças do pipeline ainda inexistente e no Impact potencial. O LLM também fez afirmações imprecisas, por isso a decisão final fica com o grupo.
- **Correção da T10 (8 dez 2026, ao rever o relatório):** tínhamos dado Likelihood H por "nenhum commit é assinado", ou seja, por a fraqueza *existir*. Pela definição habitual (OWASP Risk Rating), Likelihood é a probabilidade de a ameaça *acontecer* (ser explorada), que é a definição que usámos nas outras ameaças (ex.: T2 = M porque precisa de uma conta comprometida). T10 passou a M×L = 2 Low (igual ao LLM). Contagem final: 4 High / 5 Medium / 2 Low. JSON atualizado (score 2, severity Low); o relatório PDF do Threat Dragon (`p2-8`) tem de ser gerado de novo. O relatório passa a definir Likelihood explicitamente nos Criteria.
- **Grupo de 3 membros:** os textos que diziam "single developer" foram corrigidos no relatório (Criteria, T2, T10). A resposta do LLM (`p2-7-llm-ranking.md`) foi dada com a descrição "one developer"; mantém-se como registo.


### 2.8 Exportar o modelo (JSON) e o diagrama (imagem)

- **Modelo:** `lab/threat-model/JuiceShop_Threat_Model.json` (nome do exemplo do enunciado). Valida contra o schema v2 do Threat Dragon 2.6.2. 11 ameaças, todas `Open`, com mitigação, Score e Severity (4 High, 6 Medium, 1 Low). É este o ficheiro entregue com o PDF.
- **Diagrama:** `lab/threat-model/JuiceShop_DFD.png`, exportado da app com o layout final. O export PNG **não mostra a cor vermelha** dos elementos com ameaças abertas; o diagrama dentro do report mostra.
- **Report do Threat Dragon:** `lab/a1/evidence/p2-8-threat-dragon-report.pdf` (7 páginas): executive summary (11 ameaças, 0 mitigated, 4 High / 6 Medium / 1 Low), diagrama com os elementos ameaçados a vermelho e a lista de ameaças por elemento com descrição, mitigação, severity e score. Bom para anexo do relatório.
- **Incidente a lembrar (não necessariamente para o relatório):** gravar na app um modelo aberto antes de o JSON ser alterado fora dela substitui o ficheiro e perdeu as ameaças uma vez. Recuperado a partir do Git. Lição: fazer Reload antes de gravar, e versionar o modelo.

## Phase 3

### 3.1 Instalar o pre-commit

- Instalado com `brew install pre-commit` (pre-commit **4.7.0**). O enunciado indica `apt` (Linux) ou `pip`; no macOS o `brew` é o equivalente do `apt`, e o `pip install` global é bloqueado pelo Python do Homebrew (PEP 668, "externally managed environment").
- O Gitleaks **não** foi instalado à parte: o hook descarrega-o e compila-o na primeira execução (ambiente isolado em `~/.cache/pre-commit`).

### 3.2 Configurar o Gitleaks

- `.pre-commit-config.yaml` na raiz do repo, igual ao do enunciado (hook oficial, `rev: v8.28.0`).

### 3.3 Instalar o hook e explicar o config

- `pre-commit install` → `pre-commit installed at .git/hooks/pre-commit`. O ficheiro gerado é um script que o Git corre antes de criar cada commit; chama o pre-commit com `--config=.pre-commit-config.yaml --hook-type=pre-commit`. Se algum hook falhar, o commit é cancelado.
- **Nota:** `.git/hooks/` não é versionado. O config vai para o repo, mas cada clone tem de correr `pre-commit install` (relevante para a discussão do 3.7).

**Keys do config (rascunho, a adaptar):**

| Key | O que é |
|---|---|
| `repos` | Lista de repositórios de onde vêm hooks. Cada item da lista (o `-`) é uma fonte de hooks; pode haver várias. |
| `repo` | URL do repositório Git que publica o hook. Aqui é o repositório oficial do Gitleaks, que tem um ficheiro `.pre-commit-hooks.yaml` a definir os hooks que disponibiliza (comando a correr, linguagem, etc.). |
| `rev` | A versão (tag ou commit) **do repositório do hook** (o do Gitleaks), não a do framework pre-commit (essa é a 4.7.0, instalada pelo brew). Aqui `v8.28.0`: o pre-commit faz checkout exatamente dessa revisão e compila/instala o Gitleaks a partir dela. |
| `hooks` | Lista dos hooks desse repositório que queremos ativar (um repositório pode oferecer vários). |
| `id` | Identificador do hook a ativar, tal como está definido no `.pre-commit-hooks.yaml` do repositório: `gitleaks`. Na v8.28.0 esse ficheiro define 3 hooks (`gitleaks`, que compila com Go; `gitleaks-docker`; `gitleaks-system`, que usa um binário já instalado). O `gitleaks` corre `gitleaks git --pre-commit --redact --staged --verbose`: analisa só as alterações em stage e esconde (redact) o valor do secret no output. |

**Porque é que o `rev` está pinned (fixo numa versão):**
- **Reprodutibilidade:** todos os developers (e todas as execuções) correm a mesma versão do Gitleaks, com as mesmas regras. O resultado do hook não muda de um dia para o outro sem ninguém ter mudado nada.
- **Supply chain:** o hook é código de terceiros que corre na máquina do developer a cada commit, com as permissões dele (acesso a chaves SSH, tokens, código). Se o `rev` fosse um ramo (ex.: `master`), cada instalação nova (clone novo, cache limpa, `autoupdate`) iria buscar o que lá estivesse nesse momento: se o repositório do Gitleaks fosse comprometido, o código malicioso passava a correr nas máquinas dos developers sem ninguém mudar nada no nosso repo; e um bug podia pôr o hook a deixar passar secrets sem aviso. Além disso, developers diferentes podiam ter versões diferentes. É o mesmo princípio das ameaças T3 e T5 (CICD-SEC-3/8): dependências de terceiros fixas e atualizadas de forma deliberada.
- **Atualizações controladas:** mudar de versão passa a ser uma alteração explícita ao config (ex.: `pre-commit autoupdate`), revista e commitada como qualquer outra.
- **Limitação:** uma tag Git é só um nome que aponta para um commit. Quem controla o repositório de origem (o dono, ou um atacante com acesso) pode apagar a tag `v8.28.0` e criá-la de novo a apontar para outro commit. O SHA do commit é um hash do conteúdo: mudar o código muda o SHA, por isso é imutável. Para pinning imutável usa-se o SHA (`pre-commit autoupdate --freeze` escreve o SHA com a tag em comentário). Caso real: tj-actions/changed-files (março 2025), em que os atacantes moveram as tags de uma GitHub Action para um commit malicioso. É a mesma ideia da T4 (tag `latest` vs digest da imagem). Ficámos com a tag do enunciado.

### 3.4 Testar o hook (commit limpo)

- Commit `4a950e149 feat: Testing gitleaks functionalities` (só o `.pre-commit-config.yaml`), feito pelo VS Code, sem output no terminal. O hook correu: o commit foi criado e o pre-commit construiu o ambiente do Gitleaks v8.28.0 em `~/.cache/pre-commit`.
- Evidência em terminal: `pre-commit run gitleaks --files .pre-commit-config.yaml --verbose` → **Passed**, "no leaks found" (`lab/a1/evidence/p3-4-hook-passed.txt`).
- **Detalhe técnico:** o output diz "0 commits scanned, ~0 bytes", porque o hook corre `gitleaks git --pre-commit --staged` e só analisa o que está em **stage**; nessa altura não havia nada. Sem `--files`, o `pre-commit run` dá "Skipped (no files to check)".
- **Ou seja:** o hook só vê as alterações do commit que se está a fazer, não o repositório inteiro nem o histórico. Os secrets intencionais que já existem no Juice Shop (`ctf.key`, chave RSA em `lib/insecurity.ts`) **não** são detetados por este controlo. Isso fica para o Gitleaks no CI com o histórico completo (A3, 5a).

### 3.5 Teste com um secret falso

- `test-secret.txt` com `AWS_ACCESS_KEY_ID = "AKIAQWERTY**********"` (valor do enunciado, inventado). `git commit -m "test: fake secret"` → hook **Failed** (exit code 1), **commit bloqueado** (o `git log` continua em `4a950e149`).
- **Regra que disparou:** `aws-access-token` (formato de AWS Access Key ID: prefixo `AKIA` + 16 caracteres maiúsculos/dígitos). Entropy 3.98. O secret aparece como `REDACTED` por causa do `--redact` (o próprio output do hook não expõe o valor). Também identifica ficheiro e linha (`test-secret.txt`, linha 1) e um fingerprint (`test-secret.txt:aws-access-token:1`), que é o que se usaria num `.gitleaksignore` para aceitar um falso positivo.
- **Detetado à primeira:** não foi preciso mudar o valor. O Gitleaks ignora keys de documentação conhecidas (ex.: a `AKIAIOSFODNN7EXAMPLE` da AWS, que tem "EXAMPLE"); o valor do enunciado não está nessa lista e tem entropia suficiente.
- Evidência: screenshot `lab/a1/evidence/p3-5-fake-secret-blocked.png` (teste repetido para a captura, mesmo resultado) + output `lab/a1/evidence/p3-5-fake-secret-blocked.txt`.

### 3.6 Limpar o ficheiro de teste

- `git rm --cached test-secret.txt` (tira do stage) + `rm test-secret.txt` (apaga). `git status` sem o ficheiro.
- O enunciado pede depois o commit "normal" do `.pre-commit-config.yaml`, mas esse ficheiro **já tinha sido commitado no 3.4** (`4a950e149`) e não mudou. Por isso o commit normal deste ponto foi o das notas e evidências da Phase 3, feito no terminal: o hook correu e deu **Passed** (sem secrets, o commit passa): commit `aa729d354`, evidência `lab/a1/evidence/p3-6-commit-passed.txt`.
- **Observação (falso positivo real):** a primeira tentativa desse commit foi **bloqueada**: as notas e a evidência do 3.5 tinham a key falsa escrita por extenso (`notas.md:327`, `p3-5-fake-secret-blocked.txt:3`, regra `aws-access-token`). O Gitleaks não distingue uma key inventada em documentação de uma real: vê o formato e bloqueia. Opções consideradas: mascarar o valor, `.gitleaksignore` com os fingerprints, ou comentário `gitleaks:allow`. Decisão: **mascarar** (`AKIAQWERTY**********`), para o valor não entrar no histórico; o `.gitleaksignore` usa fingerprints com número de linha (partem quando o ficheiro muda) e a afinação do Gitleaks é matéria do A3.
- **Para o A3:** a key falsa **já está no histórico** através da transcrição do enunciado (`lab/course/enunciados/a1-enunciado.md`, commit `f80e61e14`). O hook não a apanhou porque esse commit foi feito antes de o hook existir. O Gitleaks no CI com histórico completo vai encontrá-la: classificar como falso positivo (credencial inventada do enunciado).

### 3.7 Discussão: como o controlo pode ser contornado ou falhar, e o controlo do lado do servidor

*(Rascunho, a adaptar por palavras próprias.)*

**Duas formas de contornar ou falhar:**
1. **`git commit --no-verify`** (ou `-n`): o Git salta todos os hooks, e o Gitleaks nem corre. Basta um developer com pressa ou que ache que o finding é um falso positivo. O pre-commit também permite desligar só este hook com `SKIP=gitleaks`.
2. **Clone novo sem `pre-commit install`:** o `.pre-commit-config.yaml` está no repo, mas o hook vive em `.git/hooks/`, que **não** é versionado (3.3). Um clone novo, outra máquina, um colega novo ou um commit feito pela interface web do GitHub não passam pelo hook. O controlo depende de cada developer o instalar.

**Limitações de deteção, observadas neste lab:**
- O hook só analisa as alterações em **stage** (3.4). Secrets que já estavam no histórico (os intencionais do Juice Shop e a key falsa na transcrição do enunciado, 3.6) nunca são apanhados por ele.
- A deteção é por regras e entropia: um secret num formato desconhecido, ou com pouca entropia, passa sem aviso; keys de exemplo conhecidas são ignoradas de propósito. E ao contrário: documentação com uma key falsa por extenso foi bloqueada (falso positivo, 3.6).

**Segundo controlo, do lado do servidor:**
- **Job de Gitleaks no GitHub Actions**, em cada push e pull request, com o **histórico completo** (`actions/checkout` com `fetch-depth: 0`). Corre no servidor: não depende da máquina do developer, não se salta com `--no-verify` e apanha secrets antigos. É o job do A3 (5a); com o resultado a falhar o pipeline, passa a ser um gate.
- **Limite:** o job no CI deteta o secret só **depois** do push, quando ele já está no GitHub; o secret tem de ser rodado (invalidado e substituído), não basta apagá-lo.
- **Alternativa que bloqueia antes de o push ser aceite:** GitHub **push protection / secret scanning**, e uma **branch protection** que obrigue o check do Gitleaks a passar antes do merge. Num repo privado de conta gratuita nenhuma das duas está disponível (2.6); num repo público sim.
- **Defesa em profundidade:** o hook local apanha cedo e barato (shift left); o job no servidor garante que, quando o hook falha ou é contornado, o secret é detetado mesmo assim.

## Phase 4

### 4.1 Preparar o GitHub Actions

- **Contexto:** as Actions estavam desligadas no repo desde a Phase 1, para os 17 workflows do upstream (Juice Shop) não correrem. Ao reativar, o próximo push disparava pelo menos `ci.yml` (testes pesados, gasta minutos: repo privado gratuito tem 2000 min/mês), `codeql-analysis.yml` e `lint-fixer.yml` (corre em qualquer push e **faz commits de correções de lint no repo**, com token de escrita).
- **Settings → Actions → General** (feito pelo utilizador, confirmado via API):
  - Actions permissions: **só actions selecionadas**: `actions/checkout@*, actions/upload-artifact@*, actions/download-artifact@*` (sem "actions created by GitHub" nem "verified creators"). Qualquer workflow que use outra action falha no primeiro step. É uma mitigação da **T3** ("restrict allowed actions in the repository settings"). No A2 alarga-se a lista ao que for preciso.
  - Workflow permissions: **read** por defeito; Actions não podem criar nem aprovar PRs.
- **Workflows do upstream:** os 17 desativados com `gh workflow disable` (estado `disabled_manually`), **antes** de qualquer push. Os ficheiros ficam no repo (decisão: não apagar), e é reversível com `gh workflow enable`. Nenhum run aconteceu antes disto.
- Evidência: `lab/a1/evidence/p4-1-actions-settings-and-upstream-disabled.txt` (definições em JSON, lista antes/depois, `gh run list` vazio).
- **Para o A2:** o upstream já tem um `ci.yml`; o A2 pede o nosso `ci.yml`. Decidir nessa altura (substituir, renomear, mover).
- **Atualização:** o utilizador ligou também **"Require actions to be pinned to a full-length commit SHA"** (`sha_pinning_required: true`, confirmado via API). O GitHub passa a recusar qualquer action que não esteja fixada por SHA: a mitigação da T3 deixa de ser só boa prática e passa a ser imposta.

### 4.2 Workflow `hello-world.yml`

- `.github/workflows/hello-world.yml`, escrito por um agente e revisto por outro (aprovado; duas correções de comentários aplicadas).
- **Estrutura:**
  - `on: push` (como na figura do enunciado) + `workflow_dispatch` (botão "Run workflow", para repetir sem commit).
  - `permissions: contents: read` no topo: o `GITHUB_TOKEN` só pode ler (o log confirma: "GITHUB_TOKEN Permissions: Contents: read, Metadata: read").
  - Job **`hello`**: checkout do repo → escreve "Hello, world!" e um `hello.txt` (repo, commit, branch, actor, evento, run ID, hora UTC) → envia o ficheiro como artifact `hello-message`.
  - Job **`report`**: `needs: hello` → descarrega o artifact → mostra o ficheiro e escreve um relatório no *job summary*.
  - Os valores do contexto são lidos das variáveis `GITHUB_*` do runner, sem `${{ }}` dentro dos scripts (evita script injection).
- **Run:** commit `2433123c2` (push) → run **`47546995993`**, **success** em 17 s: `hello` 5 s (job ID 145757740751) → `report` 4 s (job ID 145757785444). O `report` só começou (17:18:01) depois de o `hello` acabar (17:17:58), por causa do `needs`. URL: https://github.com/FranciscoPereira474/secdevops--lab/actions/runs/47546995993
- **Integridade do artifact:** o SHA256 do artifact enviado pelo `hello` e o do descarregado pelo `report` são iguais (`ecea725d…`), e o download v8 falha por defeito se não forem (`digest-mismatch: error`). Ligação com a T4/CICD-SEC-9 (verificar a integridade do que passa entre etapas).
- **Só este workflow correu:** os 17 do upstream continuam `disabled_manually`.
- Evidência: `lab/a1/evidence/p4-2-hello-world-run.txt` (`gh run view`, JSON com tempos dos jobs, log completo) + screenshots do grafo, do artifact (com o digest SHA256) e do summary (`p4-2-hello-world-graph.png`, `p4-2-hello-world-artifact.png`, `p4-2-hello-world-summary.png`).

### 4.3 As três actions (rascunho, a adaptar)

Uma **action** é um bloco reutilizável, publicado num repositório, que se chama num step com `uses: owner/repo@versão`. Ao contrário do `run` (comandos de shell escritos por nós), o código da action é de terceiros, por isso fixa-se a versão pelo SHA do commit.

| Action | Versão (pin) | O que faz no nosso workflow | Inputs usados |
|---|---|---|---|
| `actions/checkout` | v7.0.1 (`3d3c42e…`) | Cada job corre num runner novo e vazio; esta action clona o repo para a pasta de trabalho do runner, no commit que disparou o workflow (por defeito só o último commit, `fetch-depth: 1`). Sem ela, o job não tem o código. | `persist-credentials: false`: não guarda o token para os steps seguintes (nenhum precisa de falar com o GitHub). |
| `actions/upload-artifact` | v7.0.2 (`cf430e0…`) | Envia ficheiros do runner para o armazenamento do GitHub, associados ao run. É a forma de passar resultados entre jobs (que correm em máquinas diferentes) e de os guardar para consulta (aparecem na página do run). | `name: hello-message`, `path: hello.txt`, `retention-days: 7`, `if-no-files-found: error` (falha se o ficheiro não existir, em vez de passar em silêncio). |
| `actions/download-artifact` | v8.0.2 (`9000827…`) | Descarrega um artifact enviado antes no mesmo run para o runner do job atual. Aqui o `report` recebe o `hello.txt` produzido pelo `hello`. Verifica o SHA256 do que descarrega. | `name: hello-message`. |

**Conceitos que o workflow mostra:**
- **Jobs em paralelo vs `needs`:** por defeito os jobs correm ao mesmo tempo em runners diferentes; o `needs: hello` obriga o `report` a esperar e só corre se o `hello` tiver sucesso.
- **Artifacts:** como cada job tem a sua máquina, os ficheiros não passam de um job para o outro sozinhos; o artifact é o mecanismo. No A2 é assim que a imagem do build passa para o scan do Trivy.
- **`uses` vs `run`:** `uses` chama uma action (código de terceiros, versão fixa); `run` executa comandos de shell nossos.
- **Pinning e least privilege:** SHA em todas as actions (imposto pela definição do repo) e `permissions: contents: read`. São as mitigações da T3 já aplicadas no primeiro workflow.

### Atualização do enunciado (10 dez 2026)

O docente publicou uma versão nova do enunciado (o PDF antigo foi substituído). Mudou:

- **Phase 2, ponto 5:** a referência passou de "OWASP Top 10 CI/CD Security Risks" para o **OWASP Top 10:2025**. Atualizámos as referências no JSON do Threat Dragon e no relatório (Tabela 4): T5 → A03:2025, T6/T7 → A05:2025, T8 → A07:2025, T9 → A04:2025, T11 → A02/A06:2025. As ameaças da pipeline mantêm a CICD-SEC e ganharam uma referência do Top 10:2025 (T1 → A04, T3/T4 → A03, T10 → A09; a T2 fica só com CICD-SEC-1). As tabelas de ameaças mais acima nestas notas ainda têm as referências de 2021.
- **Phase 4:** passou a ter instruções completas, com o código do `hello-world.yml`, a explicação da sintaxe e três actions de github.com/actions com um use case cada. Decisão: usar o workflow do enunciado tal como está, trocando só `branches: [master]` por `[main]` (o nosso branch). O workflow anterior (checkout + artifacts) foi substituído no commit `ab83003f5`.
- **Novo run:** `48603880473` (push de `ab83003f5`), sucesso; `hello` 3 s → `report` 3 s (o `report` começa às 17:25:20, depois de o `hello` acabar às 17:25:17). Log: "Hello, world! Triggered by ... on ab83003f5..." e `Contents: read`. Evidência em `lab/a1/evidence/p4-4-statement-workflow-run.txt`; falta o screenshot `p4-4-statement-workflow-graph.png`.
- O template põe `${{ github.actor }}` e `${{ github.sha }}` diretamente no `run`. Estes dois valores são seguros, mas um valor controlado por utilizadores (por exemplo, o título de um PR) inserido assim permitiria script injection.
- **Limpeza das evidências:** apagámos as imagens que o relatório já não usa (`p1-5-juice-shop-localhost.png`, `p2-1-threat-dragon-running.png` e os três `p4-2-hello-world-*.png`). Continuam no histórico do git, se forem precisas.
