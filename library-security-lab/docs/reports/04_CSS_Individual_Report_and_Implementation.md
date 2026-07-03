# COMPUTER SYSTEM SECURITY
## Individual Component (60%) — Report & Implementation

**Intakes:** APU3F2605IT(ISS) / APU3F2605CS / APU4F2605CE  
**Student Name:** [YOUR NAME]  
**TP Number:** [YOUR TP NUMBER]  
**Lecturer:** Dr. Kamalakannan Machap (dr.kamalakannan@apu.edu.my)  
**Date:** [SUBMISSION DATE]

---

> **Moodle submission:** Submit **Part A (Report)** and **Part B (Implementation)** on **two separate Moodle links**.

---

# PART A — INDIVIDUAL REPORT (30%)

## Cover Page

Asia Pacific University of Technology and Innovation (APU)  
**Subject:** Computer System Security  
**Assignment:** Individual Component — Report  
**System:** Library Security Lab — Library Management System

---

## Table of Contents — Part A

1. Introduction  
2. Security Issues Identification and Analysis  
3. Recommendations and System Reliability Improvements  
4. Protection (System and User)  
5. Conclusion  
6. References  

---

## 1. Introduction

### 1.1 Background

Protecting sensitive data from cyber threats is a top priority for organisations of every size. Attacks such as phishing, malware, and web application exploitation attempt to infiltrate networks and steal confidential information. Security management must address potential hazards and vulnerabilities proactively rather than reactively after a breach occurs.

This report analyses the **Library Security Lab** — a web-based Library Management System developed to demonstrate secure and insecure coding practices. The system allows registered users to log in, view a personal dashboard, search a catalogue of books, and add new book records. It is built with Python 3.14, Flask 3.1, SQLite, and Jinja2 templates, running on a Fedora Linux host.

### 1.2 System Purpose and Architecture

The Library Management System serves a fictional educational institution that needs to track library resources and associate books with registered users. Key functional requirements include:

- User registration and authentication
- Role-based access (admin and member roles)
- Book catalogue listing and search
- Adding new books to the catalogue

**Architecture:**

```
[Browser] --HTTP--> [Flask Application :5000]
                          |
                    [app/security.py]  <-- authentication logic
                          |
                    [SQLite database]
                    users | books tables
```

**Technology stack:**

| Layer | Technology |
|-------|------------|
| Front-end | HTML5, CSS3, Jinja2 templates |
| Application | Python Flask 3.1 |
| Database | SQLite 3 |
| Session | Flask signed cookies |
| Security toggle | SECURE_MODE environment variable |

The application supports two modes: **vulnerable mode** (`SECURE_MODE=false`) for penetration testing demonstrations, and **secure mode** (`SECURE_MODE=true`) with implemented countermeasures.

### 1.3 Sensitive Data

Data requiring protection includes:
- User credentials (usernames and passwords)
- Session identifiers
- Book records and ownership associations
- User roles (admin privileges)

---

## 2. Security Issues Identification and Analysis

Two critical security limitations were identified through design review and confirmed by penetration testing with OWASP ZAP, sqlmap, and manual exploitation.

### 2.1 Limitation 1: SQL Injection in Authentication

**Description:**  
The `authenticate_user()` function in `app/security.py` constructs SQL queries by concatenating user-supplied username and password values directly into the query string using Python f-strings:

```python
query = (
    "SELECT id, username, password, role FROM users "
    f"WHERE username = '{username}' AND password = '{password}'"
)
cursor = db.execute(query)
```

**Vulnerability class:** CWE-89 SQL Injection (OWASP A03:2021 Injection)

**Attack scenario:**  
An attacker submits the following on the login form:
- Username: `admin`
- Password: `' OR '1'='1`

The resulting SQL becomes:
```sql
SELECT id, username, password, role FROM users
WHERE username = 'admin' AND password = '' OR '1'='1'
```
Because `AND` binds tighter than `OR` in SQL, this evaluates as `(username='admin' AND password='') OR ('1'='1')`. The second clause is always true, so the query returns a valid user row. The attacker gains full dashboard access without knowing the real password.

**Penetration test evidence:**
- OWASP ZAP flagged SQL Injection (High) on `POST /login`
- sqlmap confirmed `username` parameter injectable (SQLite, UNION + time-based blind)
- Manual bypass demonstrated redirect to `/dashboard`

**Business impact:** Complete authentication bypass; potential extraction of entire database including user table; violation of confidentiality and integrity.

### 2.2 Limitation 2: Plaintext Password Storage

**Description:**  
In vulnerable mode, the `hash_password()` function returns passwords unchanged:

```python
def hash_password(password: str) -> str:
    if current_app.config["SECURE_MODE"]:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    return password  # stored as plaintext
```

Passwords are stored and compared as plain text strings in the SQLite `users` table. Verification in vulnerable mode uses direct string equality: `stored == provided`.

**Vulnerability class:** CWE-256 Unprotected Storage of Credentials (OWASP A07:2021 Identification and Authentication Failures)

**Attack scenario:**  
If an attacker gains database access — through SQL injection, server compromise, or backup theft — they can read all credentials immediately:

```sql
SELECT username, password FROM users;
-- admin | admin123
-- student | student123
```

Users who reuse passwords on other services face account compromise across multiple platforms.

**Penetration test evidence:**  
Direct SQLite query on Fedora host confirmed plaintext storage. Combined with SQL injection, sqlmap could automate database extraction.

**Business impact:** Mass credential disclosure; regulatory non-compliance (PDPA, GDPR); reputational damage; enabling credential stuffing attacks.

### 2.3 Additional Issues Identified (Supporting Context)

Penetration testing also revealed reflected XSS on `/books?q=` (Jinja2 `|safe` filter), missing HTTP security headers, and absence of CSRF tokens. While the two limitations above are the primary focus, these additional issues demonstrate the need for defence in depth.

---

## 3. Recommendations and System Reliability Improvements

### 3.1 Recommendation 1: Implement Parameterised Queries

Replace string concatenation with parameterised (prepared) statements that separate SQL structure from data:

```python
cursor = db.execute(
    "SELECT id, username, password, role FROM users WHERE username = ?",
    (username,)
)
row = cursor.fetchone()
if row and verify_password(row["password"], password):
    return dict(row)
```

User input is passed as a parameter and never interpreted as SQL syntax. This eliminates SQL injection for the login query. The same approach should be applied to book search queries.

**Reliability improvement:** Prevents malformed input from crashing the SQL parser (previously, a lone `'` character could cause HTTP 500 errors). Application returns consistent login failure responses.

### 3.2 Recommendation 2: Implement bcrypt Password Hashing

Store passwords using bcrypt with a unique salt per password:

```python
# Registration
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

# Verification
bcrypt.checkpw(provided.encode(), stored.encode())
```

bcrypt is adaptive — its work factor can be increased as hardware improves, maintaining resistance to brute-force attacks. NIST SP 800-63B recommends memorised secret verifiers use approved hashing algorithms with salting (Grassi et al., 2017).

**Reliability improvement:** Even with database access, attackers cannot recover original passwords. Legitimate users are unaffected — login still succeeds with correct credentials.

### 3.3 Additional Recommendations

| Issue | Recommendation |
|-------|---------------|
| Reflected XSS | Use `{{ query\|e }}` for output encoding; add CSP header |
| Missing headers | Implement CSP, X-Frame-Options, X-Content-Type-Options |
| No CSRF | Add Flask-WTF CSRF tokens to all forms |
| HTTP only | Deploy HTTPS with valid TLS certificate |
| Dev server | Use Gunicorn + Nginx in production |
| Rate limiting | Limit login attempts to prevent brute force |

---

## 4. Protection (System and User)

### 4.1 Security Models as a Blueprint

Security models provide abstract frameworks that define how security policies are applied. They act as blueprints guiding the design of protection mechanisms.

**Bell-LaPadula Model (Confidentiality):**  
Focuses on preventing unauthorised disclosure. Rules: "no read up" (subjects cannot read higher classification) and "no write down." Applied to the library system: members should not read admin-only configuration; book ownership records should be accessible only to authorised users. Parameterised queries and session-based access control enforce confidentiality by ensuring users only access data their role permits.

**Biba Model (Integrity):**  
Focuses on data integrity — preventing unauthorised modification. "No write up" prevents lower-integrity subjects from corrupting higher-integrity data. In the library system, CSRF protection and input validation prevent attackers from injecting malicious book records or modifying catalogue data without authorisation.

**CIA Triad applied:**

| Principle | Mechanism in Library System |
|-----------|----------------------------|
| Confidentiality | bcrypt hashing, session auth, parameterised queries |
| Integrity | Input validation, CSRF tokens (recommended), access control |
| Availability | Error handling (try/except on SQL), rate limiting (recommended) |

### 4.2 Role of Security Management

Security management is the ongoing organisational process of identifying assets, assessing risks, implementing controls, monitoring effectiveness, and responding to incidents. For the Library Management System:

1. **Asset identification:** User database, book catalogue, application server.
2. **Risk assessment:** Penetration testing identified SQLi and plaintext storage as critical risks.
3. **Control implementation:** SECURE_MODE deploys technical countermeasures.
4. **Monitoring:** Log authentication failures; alert on repeated SQL errors.
5. **Incident response:** Plan for credential reset if database compromise suspected.
6. **User awareness:** Educate users on strong passwords and phishing risks.

Security management ensures protection is not limited to code fixes but includes policies, procedures, and human factors. The development team must maintain secure mode as the default for any deployment beyond the lab environment.

---

## 5. Conclusion — Part A

The Library Management System, while functionally adequate, contained two severe security limitations: SQL injection in authentication and plaintext password storage. Both were confirmed through penetration testing. Recommendations — parameterised queries and bcrypt hashing — directly address root causes. Security models (Bell-LaPadula, Biba, CIA) provide theoretical frameworks justifying the chosen controls. Security management ensures sustained protection beyond initial implementation. Part B documents the practical implementation and critical evaluation of these countermeasures.

---

## 6. References — Part A

Grassi, P. A., Garcia, M. E., & Fenton, J. L. (2017). *NIST SP 800-63B: Digital identity guidelines*. NIST. https://doi.org/10.6028/NIST.SP.800-63b

MITRE. (n.d.). *CWE-89: SQL injection*. https://cwe.mitre.org/data/definitions/89.html

MITRE. (n.d.). *CWE-256: Unprotected storage of credentials*. https://cwe.mitre.org/data/definitions/256.html

OWASP Foundation. (2021). *OWASP Top 10:2021*. https://owasp.org/Top10/

Stallings, W., & Brown, L. (2018). *Computer security: Principles and practice* (4th ed.). Pearson.

---

---

# PART B — INDIVIDUAL IMPLEMENTATION (30%)

## Cover Page

Asia Pacific University of Technology and Innovation (APU)  
**Subject:** Computer System Security  
**Assignment:** Individual Component — Implementation  
**System:** Library Security Lab — Secure Mode

---

## Table of Contents — Part B

1. Proposed Security Design  
2. Function and Importance of Security Features  
3. Algorithm and Method Discussion  
4. Implementation and Critical Analysis  
5. Conclusion  
6. References  
7. Video Demonstration  

---

## 1. Proposed Security Design

### 1.1 Design Overview

Security enhancements are implemented behind a `SECURE_MODE` configuration flag in `.env`. When enabled, the application applies:

1. **Parameterised SQL queries** for authentication and book search
2. **bcrypt password hashing** for storage and verification
3. **Jinja2 auto-escaping** for search output (`{{ query|e }}` instead of `|safe`)

**Architecture (secure mode):**

```
[Login Request]
      |
      v
[authenticate_user()]
      |
      +-- Parameterised SELECT by username (?)
      |
      +-- bcrypt.checkpw(provided, stored)
      |
      v
[Session created] or [Login denied]
```

### 1.2 Design Rationale

| Decision | Rationale |
|----------|-----------|
| bcrypt over SHA-256 | Adaptive work factor resists brute force; built-in salting |
| Parameterised queries over escaping | Structural fix; input never becomes SQL syntax |
| Environment flag over separate branch | Same codebase demonstrates before/after for assessment |
| SQLite retained | Sufficient for lab; parameterisation works identically on MySQL/PostgreSQL |

---

## 2. Function and Importance of Security Features

### 2.1 Parameterised Queries

**Function:** Separates SQL command structure from user-supplied data. The database driver sends parameters separately, ensuring input is always treated as literal values.

**Importance:**
- Eliminates SQL injection at the query construction level
- Works regardless of input content (quotes, semicolons, SQL keywords are harmless)
- Industry best practice endorsed by OWASP, CWE, and all major database vendors
- Minimal performance overhead

### 2.2 bcrypt Password Hashing

**Function:** Transforms passwords into fixed-length hash strings using the Blowfish cipher with a configurable cost factor (default 12 rounds = 2^12 iterations). Each hash includes a random 22-character salt.

**Importance:**
- Passwords never stored in recoverable form
- Rainbow table attacks defeated by unique salts
- Work factor can be increased over time as hardware improves
- Widely audited and recommended by NIST, OWASP, and security practitioners

### 2.3 Output Encoding (XSS mitigation)

**Function:** Jinja2's `|e` filter converts `<`, `>`, `&`, `"`, `'` to HTML entities, preventing browser interpretation as active content.

**Importance:** Prevents reflected XSS in book search results without disabling dynamic content display.

---

## 3. Algorithm and Method Discussion

### 3.1 bcrypt Algorithm

bcrypt is derived from the Blowfish block cipher. The hashing process:

1. Generate random 16-byte salt
2. Apply Eksblowfish key schedule with password and salt
3. Iterate 2^cost times (cost factor, default 12)
4. Output: `$2b$12$[22-char salt][31-char hash]`

**Verification:** Extract salt from stored hash, re-compute hash with provided password, compare constant-time.

```python
# Hashing (registration)
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

# Verification (login)
bcrypt.checkpw(provided.encode(), stored.encode())
```

**Why bcrypt over alternatives:**

| Algorithm | Weakness |
|-----------|----------|
| MD5/SHA-1 | Too fast; vulnerable to brute force and collision attacks |
| SHA-256 (unsalted) | Fast; rainbow tables effective |
| PBKDF2 | Acceptable but bcrypt designed specifically for passwords |
| Argon2 | Stronger but bcrypt more widely supported; sufficient for this project |

### 3.2 Parameterised Query Method

SQLite's `?` placeholder syntax:

```python
cursor.execute(
    "SELECT id, username, password, role FROM users WHERE username = ?",
    (username,)
)
```

The SQLite C API binds parameters as typed values (TEXT, INTEGER, etc.), never as executable SQL fragments. Even if username contains `' OR '1'='1`, it is matched literally against stored usernames — no user has that exact username, so login fails.

---

## 4. Implementation and Critical Analysis

### 4.1 Implementation Steps

1. Set `SECURE_MODE=true` in `.env`
2. Run `python scripts/reset_db.py` to recreate database with bcrypt-hashed seed users
3. Start application: `python run.py`
4. Verify dashboard shows "SECURE MODE" banner

### 4.2 Code Changes Summary

**File: `app/security.py`**

| Function | Vulnerable behaviour | Secure behaviour |
|----------|---------------------|------------------|
| `hash_password()` | Returns plaintext | `bcrypt.hashpw()` with `gensalt()` |
| `verify_password()` | String equality | `bcrypt.checkpw()` |
| `authenticate_user()` | f-string SQL | `?` parameterised query |
| `search_books()` | f-string SQL + `\|safe` | `?` parameters + `\|e` in template |

### 4.3 Testing Results

| Test | Vulnerable mode | Secure mode |
|------|----------------|-------------|
| Login admin/admin123 | Pass | Pass |
| SQLi `' OR '1'='1` | **Bypass** | **Blocked** |
| sqlmap injection | **Vulnerable** | **Not injectable** |
| XSS `<script>alert(1)</script>` | **Executes** | **Escaped text** |
| sqlite3 password column | `admin123` plaintext | `$2b$12$...` hash |

*[INSERT SCREENSHOT: Vulnerable vs secure login test]*  
*[INSERT SCREENSHOT: sqlmap failing in secure mode]*  
*[INSERT SCREENSHOT: SECURE MODE dashboard banner]*

### 4.4 Critical Analysis

**Security level:** Secure mode raises authentication security from critical failure to industry-acceptable baseline. SQL injection and plaintext storage — the two highest-risk issues — are resolved. Remaining gaps (no HTTPS, no CSRF, no rate limiting) should be addressed before production.

**Usability:** No negative impact on legitimate users. Login flow unchanged. bcrypt adds ~200ms per hash on modern hardware — imperceptible to users. Parameterised queries have negligible performance difference.

**Maintainability:** Single codebase with mode flag is easy to demonstrate but production should remove vulnerable code path entirely. Developers must ensure new queries follow parameterisation pattern.

**Limitations of implementation:**
- SECURE_MODE is an environment variable — misconfiguration could re-enable vulnerabilities
- Flask development server not suitable for production
- Session cookies lack HttpOnly/Secure flags in current configuration
- No account lockout after failed attempts

### 4.5 Before and After Summary

The implementation successfully demonstrates the security improvement cycle: identify vulnerabilities through testing, design countermeasures based on established algorithms, implement in code, and verify through re-testing. This aligns with the Plan-Do-Check-Act (PDCA) cycle in security management.

---

## 5. Conclusion — Part B

The secure mode implementation addresses the two primary security limitations identified in Part A. Parameterised queries eliminate SQL injection by construction. bcrypt ensures credentials remain protected even if the database is compromised. Critical analysis confirms improved security posture with acceptable usability trade-offs. Future work should add HTTPS, CSRF protection, security headers, and production-grade deployment configuration.

---

## 6. References — Part B

Grassi, P. A., et al. (2017). *NIST SP 800-63B*. https://doi.org/10.6028/NIST.SP.800-63b

OWASP Foundation. (n.d.). *Password storage cheat sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html

OWASP Foundation. (n.d.). *SQL injection prevention cheat sheet*. https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html

Provos, N., & Mazières, D. (1999). *A future-adaptable password scheme*. USENIX Annual Technical Conference.

---

## 7. Video Demonstration

**File:** [YOUR_CSS_DEMO_VIDEO.mp4]  
**Duration:** [X] minutes

**Demonstration script:**
1. Show vulnerable mode — SQLi bypass with `' OR '1'='1` succeeds
2. Show sqlite3 — plaintext passwords visible
3. Stop server; set `SECURE_MODE=true`; run `python scripts/reset_db.py`
4. Restart server — show SECURE MODE banner
5. Retry SQLi — login fails
6. Show sqlite3 — bcrypt hashes stored
7. Briefly explain bcrypt and parameterised queries

---

**Approximate word counts:**
- Part A (Report): ~2,350 words
- Part B (Implementation): ~1,550 words
- **Combined:** ~4,100 words (expand analysis sections in Word to reach 4,500 if needed)

**Submission checklist:**
- [ ] Split Part A and Part B into separate Word files for two Moodle links
- [ ] Insert screenshots and architecture diagrams
- [ ] Attach implementation video
- [ ] Replace [YOUR NAME] and [TP NUMBER]
- [ ] Times New Roman 12pt, 1.5 spacing, 1" margins, APA references
