# 2.7 — LLM risk ranking (Claude, fresh chat, prompt in lab/a1/notas.md §2.7)

Response pasted verbatim (table part).

| ID | Threat | L | I | Risk | Rationale |
|---|---|---|---|---|---|
| T1 | Secret committed to repo | 3 | 2 | 6 | The key is already in the repo and stays in git history permanently. Impact is capped for now: the key only affects JWT signing in a localhost app, and it's already public in the upstream repo. It rises to 3×3 as soon as a real credential (registry token, PAT) gets committed, which is exactly the risk during CI setup. |
| T2 | Unreviewed push to main | 2 | 2 | 4 | With one developer there's nobody to review, so the realistic threat is a stolen account or token. Impact is limited because the container you run comes from Docker Hub, not from main. Main does feed the pipeline, though. |
| T3 | Pipeline poisoning / unpinned actions | 2 | 3 | 6 | Rated 2 only because the pipeline isn't live yet. Action tags can be moved to point at new code (tj-actions/changed-files, March 2025). A write-scoped GITHUB_TOKEN plus no branch protection means a malicious action can read the secrets and push to main. |
| T4 | Unpinned / tampered image | 1 | 3 | 3 | Tampering needs the upstream maintainer's account to be compromised. Version drift from latest is likely but mostly a reproducibility problem. If the image were tampered with, it would run arbitrary code on your host through Docker. |
| T5 | Vulnerable dependencies | 2 | 3 | 6 | Known CVEs with public exploits, e.g. jsonwebtoken 0.4.0 (CVE-2015-9235): an algorithm-confusion attack using the public key the app serves lets you forge an admin token. Rated 2 because of the localhost binding. |
| T6 | SQL injection (login, search) | 2 | 3 | 6 | One unauthenticated request, no tools needed. It gives an admin login bypass and, through UNION queries in search, a full database dump. |
| T7 | XSS → JWT theft | 2 | 2 | 4 | Needs you, the only user, to open a crafted localhost link. That's plausible, because the browser runs on the same host. Each attack takes over one session, limited by the token's lifetime. |
| T8 | Account impersonation | 2 | 3 | 6 | A takeover can include admin (weak seeded passwords). Mostly reached through T1, T5 and T6. |
| T9 | Unauthorized DB access | 2 | 3 | 6 | Unsalted MD5 is cracked instantly, and card data is in plaintext. Reached through T6 or host access, so it makes the damage worse rather than being a way in. |
| T10 | Unsigned commits / weak audit | 2 | 1 | 2 | It's a detection problem. With one developer, who-did-what is barely a question, and pushing still needs a stolen account. |
| T11 | DoS (XML/YAML bombs, floods) | 2 | 2 | 4 | The upload endpoints exist and rate limiting is sparse. With no container memory or CPU limits, an attack can starve your machine, not just the container. |

## Top 3 most urgent (verbatim)

1. T3 (pipeline). It has the highest impact in the top group, and when it happens it also triggers T1 and T2: a malicious action reads every secret on the runner and can push to an unprotected main. It's also the cheapest to fix right now, because the pipeline hasn't been written yet. Pin actions to commit SHAs, set permissions: contents: read by default, and don't trigger on pull_request_target. Retrofitting this later costs more.

2. T1 (secrets). It's the only top-tier threat that has already happened, and git history keeps it forever. The real urgency is about the future. Setting up CI is when real credentials get created, and that's when this goes from 6 to 9. Turn on GitHub push protection and secret scanning, and add gitleaks to the pipeline before creating any CI secrets.

3. T6 (SQL injection). It's the easiest way into the app: no login, no crafted token, a single request. It leads straight to T8 (admin access) and T9 (database dump with crackable hashes). Since it can't be removed, the fix is containment: keep the localhost binding and never put the app on a shared or exposed network. Your DAST scan should detect it, which also proves the scanner works.

## How I broke ties (verbatim)

Six threats scored 6 (T1, T3, T5, T6, T8, T9), so I applied three rules in order:

Causes before consequences. T8 and T9 mostly happen through T1, T5 and T6 (forged tokens, SQLi dumps), so fixing those causes reduces T8 and T9 anyway. That removes T8 and T9.
Repo and pipeline threats before threats inside the running app. T1 and T3 affect every build and every future deployment, and they're real, fixable defects. T5 and T6 are deliberate features of one localhost instance and can only be contained. So T3 and T1 rank above T5 and T6.
Within each group, decide by impact, then by how easy it is to exploit. T3 (I=3) beats T1 (I=2). T6 beats T5 because SQLi needs no token crafting and gives both admin access and the data in one go.

One weakness worth admitting in the report: six threats tied out of eleven shows that a 3×3 scale is too coarse here. If the lab allows it, a 1–5 scale or a separate exploitability factor would let the scores themselves rank these threats instead of tie-break rul

*(The pasted response ends here, cut off mid-word.)*
