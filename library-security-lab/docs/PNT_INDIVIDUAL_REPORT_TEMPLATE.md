# PNT Individual Component — Report Template (Reference)

> **Purpose:** Expand this into your final Word submission (~3,000 words).  
> **Source evidence:** [`docs/evidence/results`](evidence/results)  
> **Target:** `http://192.168.122.1:5000` — Library Security Lab  
> **Pen test type:** Web Application Penetration Testing

---

## Cover Page

| Field | Your entry |
|-------|------------|
| University | Asia Pacific University (APU) |
| Subject | Penetration Testing |
| Student name | [YOUR NAME] |
| TP number | [YOUR TP NUMBER] |
| Lecturer | Dr. Vinesha |
| Date submitted | [DATE] |

---

## Table of Contents

1. Introduction  
2. Part A — Vulnerability Assessment (Scanning)  
3. Part B — Exploitation (Penetration Testing)  
4. Impact Analysis  
5. Countermeasures  
6. Conclusion  
7. References  

*[Generate TOC in Word after writing]*

---

## 1. Introduction

### 1.1 Purpose

This report documents a web application penetration test conducted against the **Library Security Lab**, a custom Flask-based library management system developed for Computer System Security and Penetration Testing coursework.

### 1.2 Penetration Test Details

| Item | Value |
|------|-------|
| Pen tester | [YOUR NAME] |
| Date | 30 June 2026 |
| Start time | 11:21 (scanning) / 12:06 (exploitation) |
| Target URL | `http://192.168.122.1:5000` |
| Target host | Fedora host (libvirt NAT gateway) |
| Pen test type | Web Application Penetration Testing |
| Attacker machine | Kali Linux VM |
| Authorization | Authorized lab environment (coursework) |

### 1.3 Scope

**In scope:**
- `/` — Home page
- `/login` — Authentication
- `/register` — User registration
- `/dashboard` — User dashboard (authenticated)
- `/books` — Book listing and search (authenticated)
- `/books/add` — Add book (authenticated)

**Out of scope:**
- Denial of service attacks
- Physical access
- Attacks against other hosts on the network

### 1.4 Methodology

Testing followed OWASP Web Security Testing Guide phases:
1. Reconnaissance (Nmap)
2. Vulnerability scanning (Nikto, OWASP ZAP)
3. Manual verification
4. Exploitation (manual SQLi, sqlmap)
5. Impact analysis and countermeasures

---

## 2. Part A — Vulnerability Assessment (Scanning)

*Maps to rubric: Introduction (15%), Selected tools (15%), Scanning on target (25%), Video demo (25%), Significance of findings (20%)*

### 2.1 Tools Selected

| Tool | Version | Purpose | Justification |
|------|---------|---------|---------------|
| **Nmap** | 7.99 | Port and service discovery | Industry-standard network scanner; identifies open ports and HTTP service fingerprint |
| **Nikto** | 2.6.0 | Web server misconfiguration scan | Detects missing security headers and server information leakage |
| **OWASP ZAP** | 2.17.0 | Automated web app vulnerability scan | Open-source DAST tool; spider + active scan for OWASP Top 10 issues |

*[INSERT SCREENSHOT: Tool versions in Kali terminal]*

### 2.2 Nmap Results

**Command:**
```bash
nmap -sV -p 5000 192.168.122.1
nmap -A -p 5000 192.168.122.1
```

**Key findings (from evidence):**
```
PORT     STATE SERVICE VERSION
5000/tcp open  http    Werkzeug httpd 3.1.8 (Python 3.14.6)
|_http-server-header: Werkzeug/3.1.8 Python/3.14.6
|_http-title: Home — Library Security Lab
```

**Analysis:**
- Port 5000 is open and running a Python Flask/Werkzeug development server.
- Service fingerprint confirms the technology stack, aiding exploit selection (SQLite backend, Python SQL handling).
- Host is reachable from Kali via libvirt NAT (1 hop, ~0.11 ms latency).

*[INSERT SCREENSHOT: Nmap terminal output]*

### 2.3 Nikto Results

**Command:**
```bash
nikto -h http://192.168.122.1:5000
```

**Key findings (8 items reported):**

| # | Finding | Risk |
|---|---------|------|
| 1 | Missing `Content-Security-Policy` header | Medium |
| 2 | Missing `X-Content-Type-Options` header | Low |
| 3 | Missing `Strict-Transport-Security` (HSTS) | Low |
| 4 | Missing `Referrer-Policy` header | Low |
| 5 | Missing `Permissions-Policy` header | Low |
| 6 | Missing `X-Frame-Options` / clickjacking protection | Medium |
| 7 | Server header leaks version: `Werkzeug/3.1.8 Python/3.14.6` | Low |
| 8 | Allowed HTTP methods: GET, HEAD, OPTIONS | Informational |

**Analysis:**
The application does not implement defense-in-depth HTTP security headers. This increases exposure to XSS, clickjacking, and MIME-sniffing attacks. No HTTPS is configured (expected for local lab).

*[INSERT SCREENSHOT: Nikto output]*

### 2.4 OWASP ZAP Results

**Scan date:** 30 June 2026, 11:36:01  
**Report:** `2026-06-30-ZAP-Report-.html`

**Alert summary (7 alert types):**

| Alert | Risk | Count |
|-------|------|-------|
| SQL Injection | **High** | 2 |
| Absence of Anti-CSRF Tokens | Medium | 4 |
| CSP Header Not Set | Medium | 5 |
| Missing Anti-clickjacking Header | Medium | 5 |
| Server Leaks Version Information | Low | 5 |
| X-Content-Type-Options Missing | Low | 5 |
| Authentication Request Identified | Informational | 1 |

**Critical finding — SQL Injection on login:**

| Field | Detail |
|-------|--------|
| URL | `POST http://192.168.122.1:5000/login` |
| Parameter | `username` |
| Attack payload | `username='` (body: `username=%27&password=ZAP`) |
| CWE | CWE-89 (SQL Injection) |
| OWASP | OWASP 2021 A03 — Injection |

ZAP confirmed that user input in the login form is concatenated into SQL without sanitization.

*[INSERT SCREENSHOT: ZAP Alerts tab — SQL Injection highlighted]*  
*[INSERT SCREENSHOT: ZAP request/response for POST /login]*

### 2.5 Manual Verification (Authenticated)

| Test | Result |
|------|--------|
| SQLi probe (`username='`) | HTTP 200, login failed (no server crash) |
| SQLi bypass (`admin` / `' OR '1'='1`) | **Bypass successful** → `/dashboard` |
| Normal login (`admin` / `admin123`) | Successful |
| Reflected XSS on `/books?q=<script>alert('XSS')</script>` | **Payload reflected unescaped** |

*[INSERT SCREENSHOT: Dashboard after SQLi bypass]*  
*[INSERT SCREENSHOT: XSS alert on books search page]*

### 2.6 Significance of Vulnerabilities Found

| Finding | Confidentiality | Integrity | Availability |
|---------|----------------|-----------|--------------|
| SQL Injection (login) | **High** — DB read possible | **High** — auth bypass | Low |
| Reflected XSS | **High** — session/cookie theft | Medium — defacement | Low |
| Missing security headers | Medium | Medium | Low |
| No CSRF tokens | Medium | **High** — unauthorized actions | Low |
| Plaintext passwords (DB) | **High** — credential exposure | — | — |

*[INSERT SCREENSHOT: sqlite3 query on Fedora showing plaintext passwords]*

### 2.7 Video 1 Reference

**Video file:** `[YOUR_VIDEO_1_FILENAME.mp4]`  
**Content:** Nmap → Nikto → ZAP automated scan walkthrough

---

## 3. Part B — Exploitation (Penetration Testing)

### 3.1 Attack Tools Selected

| Tool | Purpose |
|------|---------|
| Kali Linux browser | Manual SQL injection and XSS demonstration |
| **sqlmap** 1.10.6 | Automated SQL injection exploitation |

### 3.2 Manual SQL Injection — Authentication Bypass

**Steps:**
1. Navigate to `http://192.168.122.1:5000/login`
2. Username: `admin`, Password: `' OR '1'='1`
3. Redirected to `/dashboard` without valid password.

**Explanation:** Vulnerable query concatenates input:
```sql
SELECT ... WHERE username = 'admin' AND password = '' OR '1'='1'
```
The `OR '1'='1'` clause evaluates to true, bypassing authentication.

*[INSERT SCREENSHOT: Login form with payload and dashboard]*

### 3.3 Manual Reflected XSS

1. Log in as `admin` / `admin123`
2. Visit: `http://192.168.122.1:5000/books?q=<script>alert('XSS')</script>`
3. Script executes; payload visible unescaped in HTML.

*[INSERT SCREENSHOT: XSS alert or page source]*

### 3.4 sqlmap Exploitation

**Command:**
```bash
sqlmap -u "http://192.168.122.1:5000/login" \
  --data="username=admin&password=test" \
  --method=POST --batch --level=3 --risk=2
```

**Results (from evidence):**
```
POST parameter 'username' appears to be injectable
target URL appears to be UNION injectable with 4 columns
POST parameter 'username' is vulnerable
the back-end DBMS is SQLite
Total HTTP requests: 1158
```

**Injection types confirmed:** time-based blind, UNION query (4 columns)

*[INSERT SCREENSHOT: sqlmap "username is vulnerable" output]*

### 3.5 Video 2 Reference

**Video file:** `[YOUR_VIDEO_2_FILENAME.mp4]`  
**Content:** Manual SQLi bypass → XSS → sqlmap run

---

## 4. Impact Analysis

| Vulnerability | Likelihood | Impact | Overall Risk |
|---------------|------------|--------|--------------|
| SQL Injection (login) | High | Critical | **Critical** |
| Reflected XSS | Medium | High | **High** |
| Plaintext password storage | High (if DB accessed) | High | **High** |
| Missing security headers | High | Medium | **Medium** |
| No CSRF protection | Medium | Medium | **Medium** |

If production: unauthorized access, credential breach, session hijacking, reputation damage.

---

## 5. Countermeasures

| Vulnerability | Fix | In this project |
|---------------|-----|-----------------|
| SQL Injection | Parameterized queries | `SECURE_MODE=true` in `app/security.py` |
| Plaintext passwords | bcrypt hashing | `SECURE_MODE=true` + `scripts/reset_db.py` |
| Reflected XSS | Output encoding (`{{ var\|e }}`) | Secure mode template |
| Missing CSP / X-Frame-Options | Security headers | CSS implementation phase |
| No CSRF | Flask-WTF tokens | Recommended in CSS report |
| Server version leak | Gunicorn + hide headers | Production deployment |
| No HTTPS | TLS certificate | Production deployment |

---

## 6. Conclusion

Penetration testing identified **one critical** SQL injection flaw and several configuration weaknesses. Automated tools (Nmap, Nikto, ZAP) and manual testing confirmed authentication bypass, XSS, and sqlmap-exploitable SQLite injection. Countermeasures are implemented in secure mode for the CSS individual component.

---

## 7. References (APA — expand as needed)

OWASP Foundation. (2021). *OWASP Top 10:2021 — A03 Injection*. https://owasp.org/Top10/A03_2021-Injection/

OWASP Foundation. (n.d.). *SQL injection prevention cheat sheet*. https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html

MITRE. (n.d.). *CWE-89*. https://cwe.mitre.org/data/definitions/89.html

sqlmap development team. (2026). *sqlmap user manual*. https://sqlmap.org/

---

## Appendix — Screenshot Checklist

- [ ] Nmap output
- [ ] Nikto output
- [ ] ZAP SQL Injection alert
- [ ] SQLi bypass dashboard
- [ ] XSS on `/books?q=...`
- [ ] sqlmap vulnerable confirmation
- [ ] Plaintext passwords (sqlite3 on Fedora)
- [ ] Video 1 and Video 2 uploaded

## Word Count Guide (expand to ~3,000 words in Word)

| Section | Target |
|---------|--------|
| Introduction | ~400 |
| Part A — Scanning | ~900 |
| Part B — Exploitation | ~900 |
| Impact + Countermeasures | ~500 |
| Conclusion + References | ~300 |

Copy into Word: Times New Roman 12pt, 1.5 spacing, 1" margins, APA references.
