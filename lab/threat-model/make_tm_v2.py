"""Build Threat Dragon JSON v2 (A3) from the A1 model: same DFD, ids and ratings;
mitigation = planned (A1) + implemented + evidence + gap + coverage; status from the A3 matrix."""
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
model = json.load(open(src, encoding="utf-8"))

# coverage -> Threat Dragon status (decision (a): Mitigated only when Covered)
STATUS = {"Covered": "Mitigated", "Partly covered": "Open", "Not covered": "Open"}

V2 = {
    "Secret committed to the repository": dict(
        impl="Gitleaks pre-commit hook on the developer machine (A1); secret-scan job in CI with gitleaks/gitleaks-action v2.3.9 and fetch-depth: 0 (A3); Trivy secret scanner inside container-scan (A2/A3).",
        evid="Run 50273763198 (workflow_dispatch): 21,466 commits scanned, 218 findings, mostly intentional test data, plus the fake AWS key of the A1 statement committed in f80e61e14 before the hook was installed. Run 50273716605 (push): 1 commit scanned, no leaks. lab/a3/evidence/p2-3-gitleaks-findings.txt.",
        gap="CI detection happens after the push, when the secret is already on the remote. On push events the action scans only the pushed commits; the full history only on manual or scheduled runs. Findings are not triaged (no .gitleaksignore) and do not block merges (main is not protected). Trivy's severity: CRITICAL filter hides its HIGH secret findings. GitHub secret scanning and push protection were not configured by the group (not verifiable without admin access).",
        cov="Partly covered"),
    "Unreviewed or malicious code pushed to main": dict(
        impl="CI Pipeline runs on push and pull_request with SAST, SCA, container scanning and secret scanning; the container and secret gates fail the run.",
        evid="Runs 50267531493 (Phase 1 gates) and 50273716605 (Phase 2).",
        gap="main is not protected: no required pull request review and no required status checks, so a failing pipeline does not stop a direct push or a merge.",
        cov="Partly covered"),
    "Poisoned pipeline execution / untrusted actions": dict(
        impl="Every action pinned to a full commit SHA; repository allow-list of actions with SHA pinning required; workflow-level permissions contents: read, with extra permissions only per job (security-events: write and actions: read for the SARIF upload).",
        evid="Runs 50136775876 and 50138067023 ended in startup_failure because github/codeql-action/upload-sarif was not yet allowed. The statement's aquasecurity/trivy-action@0.28.0 tag no longer exists after the March 2026 supply-chain attack on Trivy; SHA pinning kept the pipeline on a known, pinned commit (v0.36.0, the one already used in A2).",
        gap="main is not protected, so anyone with write access can change a workflow file (for example add a run step or request broader permissions) without review; pip install semgrep has no version pin; the Dependency-Check action runs the owasp/dependency-check-action:latest image; several actions still target the deprecated Node.js 20 and CodeQL Action v3 is scheduled for deprecation in December 2026.",
        cov="Partly covered"),
    "Unpinned or tampered container image": dict(
        impl="The image is built by our own pipeline from the Dockerfile and scanned by Trivy as a security gate (CRITICAL vulnerabilities with a fix fail the job).",
        evid="Run 50267531493: 9 CRITICAL, gate failed. Run 50273716605: 7 CRITICAL after the documented exception, gate failed.",
        gap="Base images node:24 and gcr.io/distroless/nodejs24-debian13 are referenced by tag, not digest; the image is neither signed nor published; the local docker-compose.yml still runs bkimminich/juice-shop:latest.",
        cov="Partly covered"),
    "Vulnerable third-party dependencies": dict(
        impl="OWASP Dependency-Check in CI with the HTML report kept as the sca-report artifact (informs); Trivy gate blocks CRITICAL vulnerabilities with a fix; documented exception for CVE-2015-9235 in .trivyignore (owner: lab group, review date 2027-01-15).",
        evid="sca-report of run 50267531493: 54 dependencies analysed, 41 vulnerable, 125 vulnerabilities. Trivy: 9 CRITICAL (run 50267531493), 7 after the exception (run 50273716605).",
        gap="SCA does not block; HIGH and unfixed vulnerabilities do not fail the gate (unfixed ones such as marsdb are hidden by ignore-unfixed); the sca-scan job fails on analyser errors with the test archives, not on policy; the vulnerable packages are kept on purpose for the Juice Shop challenges; npm audit and Dependabot were not added.",
        cov="Partly covered"),
    "SQL injection": dict(
        impl="Semgrep SAST (--config auto) with the SARIF uploaded to GitHub code scanning.",
        evid="Code scanning analysis 2434280607 (run 50267531493): 6 express-sequelize-injection alerts, e.g. in routes/login.ts and routes/search.ts.",
        gap="Informational only (|| true), so the injection does not fail the build; the vulnerable code stays on purpose; no dynamic testing (DAST).",
        cov="Partly covered"),
    "Cross-site scripting (XSS) steals the session token": dict(
        impl="Semgrep rules for template and script-injection patterns.",
        evid="Code scanning analysis 2434280607: template-explicit-unescape and unknown-value-with-script-tag alerts.",
        gap="Static patterns only and informational; no DAST; no Content-Security-Policy or HttpOnly session cookie added to the application.",
        cov="Partly covered"),
    "Account impersonation": dict(
        impl="No runtime control. Dependency-Check reports the vulnerable JWT libraries; Trivy reported CVE-2015-9235 until it was accepted as an exception.",
        evid="CVE-2015-9235 (jsonwebtoken 0.1.0 and 0.4.0, token verification bypass) accepted as a documented exception in .trivyignore (run 50273716605).",
        gap="Risk accepted for the training application; no MFA, rate limiting or JWT validation controls were added.",
        cov="Not covered"),
    "Unauthorized access to stored data": dict(
        impl="Indirect only: SAST detects the SQL injection paths (see SQL injection).",
        evid="Code scanning analysis 2434280607 (express-sequelize-injection alerts).",
        gap="No control for data at rest, password storage or database access was added.",
        cov="Not covered"),
    "Unsigned commits and insufficient audit trail": dict(
        impl="None.",
        evid="None: main is not protected and signed commits are not required.",
        gap="Commits are unsigned; the audit trail is only the Git history and the GitHub Actions run logs.",
        cov="Not covered"),
    "Denial of service through resource-exhausting requests": dict(
        impl="Indirect only: Trivy and Dependency-Check report denial-of-service CVEs in dependencies (e.g. tar CVE-2026-59873 in Trivy, undici in Dependency-Check).",
        evid="lab/a3/evidence/p1-4-trivy-gate-output.txt and p1-6-sca-report-summary.txt (run 50267531493).",
        gap="No rate limiting, upload limits or container resource limits were added.",
        cov="Not covered"),
}

seen = set()
for cell in model["detail"]["diagrams"][0]["cells"]:
    for t in cell.get("data", {}).get("threats") or []:
        v = V2[t["title"]]
        seen.add(t["title"])
        planned = t["mitigation"]
        t["mitigation"] = (
            f"Planned (A1): {planned}\n\n"
            f"Implemented (A1-A3): {v['impl']}\n\n"
            f"Evidence: {v['evid']}\n\n"
            f"Gap / residual risk: {v['gap']}\n\n"
            f"Coverage (A3 traceability matrix): {v['cov']}."
        )
        t["status"] = STATUS[v["cov"]]
    # keep the diagram's open-threat flag consistent
    data = cell.get("data", {})
    if data.get("threats"):
        data["hasOpenThreats"] = any(x["status"] == "Open" for x in data["threats"])

assert seen == set(V2), set(V2) ^ seen

model["summary"]["description"] = (
    "Threat model for OWASP Juice Shop running in a Docker container and its DevSecOps pipeline. "
    "v2 (Assignment 3): each threat keeps its A1 rating; the mitigation lists the controls planned in A1, "
    "the controls implemented in the pipeline, the evidence (workflow run IDs, code scanning analysis, evidence files) and the remaining gap. "
    "Status follows the A3 traceability matrix: Mitigated only when Covered."
)

with open(dst, "w", encoding="utf-8", newline="\n") as f:
    json.dump(model, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("ok", dst)
