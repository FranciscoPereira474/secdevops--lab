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
