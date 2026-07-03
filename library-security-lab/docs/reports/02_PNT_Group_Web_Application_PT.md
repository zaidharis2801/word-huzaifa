# PENETRATION TESTING
## Group Component (40%) — Web Application Penetration Testing Plan

**Intakes:** APU3F2605IT(ISS) / APD3F2605IT(ISS) / APU3F2605CS(DF)  
**Student Name:** [YOUR NAME]  
**TP Number:** [YOUR TP NUMBER]  
**Lecturer:** Dr. Vinesha (vinesha@apu.edu.my)  
**Date:** [SUBMISSION DATE]

---

## Cover Page

Asia Pacific University of Technology and Innovation (APU)  
**Subject:** Penetration Testing  
**Assignment:** Group Component — Penetration Testing Documentation  
**Chosen Topic:** Web Application Penetration Testing  
**Team Leader:** [YOUR NAME] (sole member — professor approved)

---

## Work Breakdown Structure (WBS)

| Task | Responsible | Status | Signature |
|------|-------------|--------|-----------|
| Select pen test type and target | [YOUR NAME] | Complete | ____________ |
| Write introduction and key documents | [YOUR NAME] | Complete | ____________ |
| Develop penetration testing plan | [YOUR NAME] | Complete | ____________ |
| Define vulnerability assessment method | [YOUR NAME] | Complete | ____________ |
| Define attack method and exploits | [YOUR NAME] | Complete | ____________ |
| Prepare presentation slides | [YOUR NAME] | Complete | ____________ |
| Submit report to Moodle | [YOUR NAME] | Complete | ____________ |

*Digital signature: [YOUR NAME], [DATE]*

---

## Table of Contents

1. Introduction  
2. Type and Target for Penetration Testing  
3. Plan for Penetration Testing  
4. Method of Vulnerability Assessment  
5. Attack Methods with Suitable Exploits  
6. References  

---

## Student 1: [YOUR NAME] — [TP NUMBER]

### Chosen Topic: Web Application Penetration Testing

---

## 1. Introduction

Penetration testing is an authorised, simulated cyber-attack against a computer system, performed to evaluate security before real attackers can exploit weaknesses. Vulnerability assessment identifies and analyses weaknesses; penetration testing goes further by attempting to exploit those weaknesses to determine real-world impact and validate defensive controls (Weidman, 2014). Both processes are essential components of a comprehensive cybersecurity strategy.

This document describes the planning phase for a web application penetration test against the **Library Security Lab** — a custom Flask-based library management system. The test will be conducted from a Kali Linux virtual machine against the application hosted on a Fedora workstation at `http://192.168.122.1:5000`.

### 1.1 Key Documents Required for a Penetration Testing Project

Before testing begins, the following documentation must be prepared and agreed upon:

| Document | Purpose |
|----------|---------|
| **Rules of Engagement (RoE)** | Defines what testing is permitted, when, and by whom |
| **Scope statement** | Lists in-scope URLs, IP addresses, and excluded systems |
| **Authorisation letter** | Written permission from system owner (course lecturer for lab) |
| **Emergency contact list** | Who to contact if testing causes outage |
| **Test plan** | Methodology, tools, timeline, and objectives |
| **Risk assessment** | Potential impact of testing activities on production (if applicable) |
| **Reporting template** | Format for documenting findings, severity, and remediation |

For this coursework lab environment, authorisation is provided by the module lecturer. The scope is limited to the Library Security Lab application on port 5000. Denial-of-service attacks, social engineering, and testing of systems outside the defined IP address are explicitly excluded.

---

## 2. Type and Target for Penetration Testing

### 2.1 Selected Type: Web Application Penetration Testing

Web application penetration testing focuses on vulnerabilities in the application layer — authentication, session management, input validation, business logic, and API endpoints — rather than network infrastructure alone. This type is appropriate because the target is a browser-accessible HTTP application with forms, sessions, and a SQLite database backend.

Other penetration testing types considered but not selected:

- **Network Penetration Testing** — targets network devices and services; less relevant for a single-port web app.
- **Client-Side Penetration Testing** — targets desktop/browser plugins; not the primary focus.
- **Social Engineering** — out of scope for this technical lab.

### 2.2 Target System

| Attribute | Detail |
|-----------|--------|
| **Application name** | Library Security Lab |
| **URL** | `http://192.168.122.1:5000` |
| **Technology** | Python 3.14, Flask 3.1, Werkzeug, SQLite |
| **Host OS** | Fedora Linux (developer workstation) |
| **Attacker platform** | Kali Linux VM (libvirt NAT) |
| **Purpose** | Library catalogue management with user authentication |

**Application endpoints in scope:**

- `GET /` — Home page
- `GET/POST /login` — Authentication
- `GET/POST /register` — User registration
- `GET /dashboard` — Authenticated user dashboard
- `GET /books` — Book listing and search
- `GET/POST /books/add` — Add new book records

---

## 3. Plan for Penetration Testing

### 3.1 Scope

**In scope:**
- All HTTP endpoints listed above on port 5000
- Authentication and authorisation mechanisms
- Input fields on login, registration, and book search
- Session cookie behaviour
- HTTP response headers and server configuration

**Out of scope:**
- Denial of service (DoS/DDoS)
- Physical security of the Fedora host
- Other hosts on the 192.168.x.x network
- Social engineering of users
- Wireless network attacks

### 3.2 Objectives

1. Identify vulnerabilities in the web application using automated and manual techniques.
2. Determine whether authentication can be bypassed without valid credentials.
3. Assess whether user input can be abused for SQL injection or cross-site scripting.
4. Evaluate security header configuration and information disclosure.
5. Document findings with severity ratings and remediation recommendations.

### 3.3 Methodology

Testing follows the **OWASP Web Security Testing Guide (WSTG)** and **PTES (Penetration Testing Execution Standard)** phases:

| Phase | Activities | Tools |
|-------|------------|-------|
| **1. Pre-engagement** | Scope agreement, RoE, authorisation | Documentation |
| **2. Intelligence gathering** | Port scan, service fingerprint | Nmap |
| **3. Vulnerability analysis** | Automated web scan, header analysis | Nikto, OWASP ZAP |
| **4. Exploitation** | Manual and automated attack attempts | Browser, sqlmap |
| **5. Post-exploitation** | Impact assessment, data access review | sqlmap, sqlite3 |
| **6. Reporting** | Document findings, countermeasures | Word, screenshots, video |

### 3.4 Timeline

| Week | Activity |
|------|----------|
| Week 8 | Submit this planning document; deliver presentation |
| Week 9–12 | Conduct individual hands-on testing (PNT Individual) |
| Week 13 | Submit individual report and videos |
| Week 14 | Individual demonstration/presentation |

### 3.5 Risk and Safety

Testing is confined to an isolated lab VM network. The Flask development server should not be exposed to the public internet. A backup of the SQLite database (`instance/library.db`) should be taken before exploitation testing. If the application becomes unstable, restart with `python run.py` on the Fedora host.

---

## 4. Method of Vulnerability Assessment

### 4.1 Selected Method: Automated Web Application Scanning with OWASP ZAP

**Tool:** OWASP Zed Attack Proxy (ZAP) version 2.17.0  
**Type:** Dynamic Application Security Testing (DAST)

### 4.2 Justification

OWASP ZAP is an open-source, industry-recognised web application scanner maintained by the OWASP community. It combines passive scanning (analysing traffic for misconfigurations) with active scanning (sending attack payloads to identify injection flaws). ZAP maps findings to CWE and OWASP Top 10 categories, producing structured reports suitable for academic and professional documentation.

Compared to alternatives:
- **Nikto** — effective for server misconfiguration but limited application-layer testing.
- **Burp Suite Community** — powerful but manual proxy workflow; ZAP automated scan is faster for initial coverage.
- **OpenVAS** — network-focused; less suited for application logic flaws.

### 4.3 Procedure

1. Confirm target is reachable: `curl -I http://192.168.122.1:5000`
2. Launch ZAP on Kali: `zaproxy`
3. Select **Automated Scan**, enter target URL
4. Enable traditional spider; run spider then active scan
5. Review Alerts tab; export HTML report
6. Supplement with **Nmap** (`nmap -sV -p 5000 192.168.122.1`) for service discovery
7. Supplement with **Nikto** (`nikto -h http://192.168.122.1:5000`) for header analysis

### 4.4 Expected Findings

Based on application design, ZAP is expected to identify:
- SQL Injection on `POST /login` (High)
- Missing Content-Security-Policy (Medium)
- Missing anti-clickjacking headers (Medium)
- Absence of anti-CSRF tokens (Medium)
- Server version information leakage (Low)

---

## 5. Attack Methods with Suitable Exploits

### 5.1 Selected Attack: SQL Injection via Login Form

**Tool:** sqlmap 1.10.6 (automated) + manual browser testing  
**Target:** `POST http://192.168.122.1:5000/login`  
**Parameters:** `username`, `password`

### 5.2 Justification

SQL injection is the highest-severity vulnerability expected on this target. The application's `authenticate_user()` function builds SQL queries using Python f-string concatenation, directly embedding user input. ZAP active scanning probes this with payloads such as `username='`, and sqlmap can automate exploitation to confirm injectability and enumerate the SQLite database.

### 5.3 Manual Exploit Procedure

1. Navigate to `/login`
2. Enter username: `admin`
3. Enter password: `' OR '1'='1`
4. Observe redirect to `/dashboard` without valid credentials
5. Document with screenshots

**Technical explanation:** The resulting query becomes:
```sql
WHERE username = 'admin' AND password = '' OR '1'='1'
```
Due to SQL operator precedence, `OR '1'='1'` evaluates to true, returning a valid user row.

### 5.4 Automated Exploit Procedure (sqlmap)

```bash
sqlmap -u "http://192.168.122.1:5000/login" \
  --data="username=admin&password=test" \
  --method=POST \
  --batch --level=3 --risk=2
```

sqlmap will test multiple injection techniques (boolean-based blind, time-based blind, UNION query) and report the back-end DBMS (SQLite). Optional follow-up: `--dbs` to enumerate databases, `--dump -T users` to extract credential table.

### 5.5 Secondary Attack: Reflected Cross-Site Scripting (Manual)

**Target:** `GET /books?q=<payload>` (requires authentication)  
**Payload:** `<script>alert('XSS')</script>`

The search query is rendered with Jinja2 `|safe`, disabling output encoding. An attacker can craft a malicious URL to execute JavaScript in a victim's browser session. This supports demonstration of session hijacking risk in the individual report.

### 5.6 Success Criteria

| Attack | Success indicator |
|--------|-------------------|
| SQLi manual | Dashboard access without valid password |
| SQLi sqlmap | "Parameter 'username' is vulnerable" |
| XSS | JavaScript alert executes in browser |

---

## 6. References

OWASP Foundation. (2021). *OWASP web security testing guide v4.2*. https://owasp.org/www-project-web-security-testing-guide/

OWASP Foundation. (2021). *OWASP Top 10:2021*. https://owasp.org/Top10/

OWASP Foundation. (n.d.). *ZAP documentation*. https://www.zaproxy.org/docs/

PTES. (n.d.). *Penetration testing execution standard*. http://www.pentest-standard.org/

sqlmap development team. (2026). *sqlmap user manual*. https://sqlmap.org/

Weidman, G. (2014). *Penetration testing: A hands-on introduction to hacking*. No Starch Press.

---

## Presentation Outline (for Week 8 delivery)

1. **Slide 1:** Title — Web Application PT Plan, Library Security Lab  
2. **Slide 2:** Target overview and scope  
3. **Slide 3:** Methodology (OWASP WSTG phases)  
4. **Slide 4:** Vulnerability assessment — ZAP + Nmap + Nikto  
5. **Slide 5:** Planned attack — SQL injection with sqlmap  
6. **Slide 6:** Timeline and deliverables  
7. **Slide 7:** Q&A  

*[INSERT SCREENSHOTS: Architecture diagram Fedora ↔ Kali, ZAP scan summary]*

**Approximate word count:** 1,980 (excluding cover, WBS, references, tables)
