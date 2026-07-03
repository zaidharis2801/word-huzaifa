# Assignment Mapping

How each deliverable maps to this repository.

## Computer System Security

### Group component (40%) – Web Security topic

Write ~2,500 words covering:
- Overview of web application security
- Attacks: SQL injection, XSS, insecure credential storage
- Countermeasures: parameterized queries, output encoding, bcrypt, HTTPS, CSP
- Use this app as a **case study example** throughout

### Individual component – Report (30%)

| Report section | Source in this project |
|----------------|------------------------|
| Introduction | Library Management System – purpose, users, tech stack |
| 2 security limitations | SQLi in `app/security.py`; plaintext passwords in vulnerable mode |
| Recommendations | Enable `SECURE_MODE`, add HTTPS, sessions, CSRF tokens |
| Protection (system & user) | Security models + security management discussion |
| Implementation | Document bcrypt and parameterized query changes |

### Individual component – Implementation (30%)

| Task | Action |
|------|--------|
| Propose security design | Document secure mode architecture |
| Implement fix | Already coded behind `SECURE_MODE=true` |
| Demo video | Show vulnerable vs secure behavior in OBS |
| Critical analysis | Compare usability, security level, algorithm choice |

## Penetration Testing

### Group component (40%) – Web Application PT

Write ~2,000 words:
- Target: this app at `http://<IP>:5000`
- Plan: scope, objectives, OWASP methodology
- Vuln method: OWASP ZAP automated scan
- Attack method: SQL injection via login (sqlmap)

### Individual component (60%)

| Part | Deliverable | Tools |
|------|-------------|-------|
| Scanning (30%) | Report section + Video 1 | Nmap, Nikto, ZAP |
| Exploitation (30%) | Report section + Video 2 | Manual SQLi, sqlmap |
| Countermeasures | Link to CSS secure mode fixes | — |

## Suggested order

1. Run app in vulnerable mode
2. Complete PNT scanning and exploitation (screenshots + videos)
3. Enable secure mode, reset DB, re-test
4. Write CSS individual report with before/after evidence
5. Write both group reports using accumulated research
6. Final formatting and Moodle submission
