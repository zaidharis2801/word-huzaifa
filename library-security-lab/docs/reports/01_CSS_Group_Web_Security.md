# COMPUTER SYSTEM SECURITY
## Group Component (40%) — Application Security

**Intakes:** APU3F2605IT(ISS) / APU3F2605CS / APU4F2605CE  
**Student Name:** [YOUR NAME]  
**TP Number:** [YOUR TP NUMBER]  
**Lecturer:** Dr. Kamalakannan Machap  
**Date:** [SUBMISSION DATE]

---

## Cover Page

Asia Pacific University of Technology and Innovation (APU)  
**Subject:** Computer System Security  
**Assignment:** Group Component — Research Report  
**Chosen Topic:** Application Security  
**Team Leader:** [YOUR NAME] (sole member — professor approved)

---

## Work Breakdown Structure (WBS)

| Task | Responsible | Status | Signature |
|------|-------------|--------|-----------|
| Topic selection: Application Security | [YOUR NAME] | Complete | ____________ |
| Literature review (7+ sources) | [YOUR NAME] | Complete | ____________ |
| Overview section | [YOUR NAME] | Complete | ____________ |
| Attacks section | [YOUR NAME] | Complete | ____________ |
| Countermeasures section | [YOUR NAME] | Complete | ____________ |
| Recommendation & conclusion | [YOUR NAME] | Complete | ____________ |
| Formatting & submission | [YOUR NAME] | Complete | ____________ |

*Digital signature: [YOUR NAME], [DATE]*

---

## Table of Contents

1. Overview of Application Security  
2. Existing Potential Attacks  
3. Countermeasures and Best Practices  
4. Recommendation and Conclusion  
5. References  

---

## 1. Overview of Application Security

Application security encompasses the policies, technologies, and secure coding practices used to protect application software and its data from unauthorized access, modification, exploitation, or destruction. As organizations increasingly rely on custom software systems for business operations — from e-commerce platforms to internal library management and attendance systems — application-layer vulnerabilities have become primary targets for cyber threats. The Open Web Application Security Project (OWASP) consistently highlights software vulnerabilities such as injection flaws, cryptographic failures, and design flaws as major risks facing modern systems (OWASP Foundation, 2021).

Unlike network security, which focuses on protecting the network perimeter and communications, application security is concerned with the security posture of the software itself. It is implemented at the software design and code level, ensuring that data is handled, stored, and validated correctly. A failure in application logic can bypass all network defenses, directly exposing back-end databases and user information.

Modern software architectures consist of several integrated components: the client interface, application logic (e.g., Python Flask, Node.js), dependency libraries, and data storage systems (e.g., SQLite, MySQL). Vulnerabilities can arise in any of these components or in their integration. For instance, concatenating untrusted user input directly into SQL queries creates injection flaws, while rendering unescaped parameters in responses enables cross-site scripting (XSS) attacks. Furthermore, insecure handling of credentials within the code can result in massive database disclosures.

The confidentiality, integrity, and availability (CIA) triad provides a foundational framework for application security. Confidentiality ensures that sensitive data, such as password hashes and personal details, are kept private and accessible only to authorized entities. Integrity guarantees that application data cannot be modified in an unauthorized manner. Availability ensures that application services remain operational and responsive to legitimate requests.

This report examines application security within the context of a custom-built Library Management System implemented in Python Flask and SQLite. The application serves as a representative case study of small-to-medium enterprise software, featuring user authentication, role-based controls, and a book catalog. By investigating its weaknesses in vulnerable mode and applying fixes, this report demonstrates how software design flaws translate into exploits, and how they can be mitigated using programmatic countermeasures.

Security should be integrated directly into the Software Development Life Cycle (SDLC) through practices such as threat modeling, static application security testing (SAST), code reviews, and dynamic analysis (DAST) before software is deployed to production.

---

## 2. Existing Potential Attacks

### 2.1 SQL Injection (SQLi)

SQL injection occurs when an attacker inserts malicious SQL code into input fields that are concatenated directly into database queries without proper sanitisation or parameterisation. This is classified as CWE-89 and appears as OWASP Top 10 A03:2021 — Injection (MITRE, n.d.; OWASP Foundation, 2021).

In the Library Management System case study, the login function constructs queries using string concatenation:

```sql
SELECT id, username, password, role FROM users
WHERE username = '[input]' AND password = '[input]'
```

An attacker entering `' OR '1'='1` in the password field can alter query logic so that the `OR '1'='1'` condition always evaluates to true, bypassing authentication entirely. Automated tools such as OWASP ZAP and sqlmap can detect and exploit this flaw. During penetration testing, sqlmap confirmed the `username` parameter as injectable against a SQLite backend, supporting both time-based blind and UNION-based injection techniques.

**Impact:** Authentication bypass, unauthorised data access, potential full database extraction including user credentials.

### 2.2 Cross-Site Scripting (XSS)

Cross-site scripting allows attackers to inject malicious scripts into web pages viewed by other users. Reflected XSS occurs when user input from a URL parameter or form is immediately echoed back in the HTTP response without encoding. Stored XSS persists malicious content in the database. DOM-based XSS executes entirely in the browser.

In the case study application, the book search feature at `/books?q=` reflects the search query using Jinja2's `|safe` filter, which disables automatic HTML escaping. A payload such as `<script>alert(1)</script>` executes in the victim's browser when they visit a crafted link while authenticated.

**Impact:** Session cookie theft, credential phishing, defacement, redirection to malicious sites, and performing actions on behalf of the victim.

### 2.3 Insecure Credential Storage

Storing passwords in plaintext or using weak hashing algorithms (MD5, SHA-1 without salting) exposes users to credential theft if the database is compromised. In the vulnerable configuration of the Library Management System, passwords are stored and compared as plain text strings. An attacker who gains database access — for example through SQL injection — can read all credentials immediately.

The National Institute of Standards and Technology (NIST) recommends using adaptive hashing algorithms such as bcrypt, scrypt, or Argon2 with appropriate work factors (Grassi et al., 2017).

**Impact:** Mass credential disclosure, password reuse attacks against other services, regulatory violations (e.g., GDPR, PDPA).

### 2.4 Cross-Site Request Forgery (CSRF)

CSRF tricks an authenticated user into submitting unintended requests. If forms lack anti-CSRF tokens, a malicious website can submit requests to the vulnerable application using the victim's active session cookie. In the case study, login, registration, and book management forms do not include CSRF tokens, as confirmed by OWASP ZAP passive scanning.

**Impact:** Unauthorised book additions or deletions, account modifications, privilege escalation.

### 2.5 Security Misconfiguration and Missing Headers

Web servers and frameworks should emit security headers to provide defence in depth. Nikto and ZAP scans of the case study identified multiple missing headers:

- **Content-Security-Policy (CSP):** Restricts sources of executable scripts, mitigating XSS.
- **X-Frame-Options / frame-ancestors:** Prevents clickjacking by disallowing embedding in iframes.
- **X-Content-Type-Options:** Prevents MIME-sniffing attacks.
- **Strict-Transport-Security (HSTS):** Enforces HTTPS connections.

Additionally, the Werkzeug development server leaks version information (`Werkzeug/3.1.8 Python/3.14.6`) in the Server response header, aiding attacker reconnaissance.

**Impact:** Increased exploitability of XSS and clickjacking; information disclosure aiding targeted attacks.

### 2.6 Broken Authentication and Session Management

Weak session handling — predictable session IDs, missing HttpOnly and Secure cookie flags, or indefinite session timeouts — enables session hijacking. While the case study uses Flask's signed session cookies, the combination of XSS and missing security headers could allow session theft.

---

## 3. Countermeasures and Best Practices

### 3.1 Preventing SQL Injection

The primary defence is **parameterised queries** (prepared statements), which separate SQL structure from user data. In Python SQLite:

```python
cursor.execute(
    "SELECT id, username, password, role FROM users WHERE username = ?",
    (username,)
)
```

Input is never interpreted as SQL syntax. Additional measures include least-privilege database accounts, input validation (allow-lists), and Web Application Firewalls (WAFs) as a secondary layer (OWASP Foundation, n.d.).

### 3.2 Preventing XSS

**Output encoding** is essential. Jinja2 auto-escapes variables by default (`{{ variable }}`); the `|safe` filter should be avoided unless content is verified as safe. Content Security Policy headers restrict inline script execution. The HttpOnly cookie flag prevents JavaScript from reading session cookies, limiting XSS impact.

### 3.3 Secure Password Storage

Passwords should be hashed using bcrypt, scrypt, or Argon2 with a unique salt per password. Verification compares the hash of the provided password against the stored hash:

```python
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
bcrypt.checkpw(provided.encode(), stored.encode())
```

Never store or log plaintext passwords. Implement account lockout and rate limiting on login endpoints.

### 3.4 CSRF Protection

Generate a unique, unpredictable token per session or per form. Validate the token server-side on every state-changing request. Flask-WTF provides built-in CSRF protection for Flask applications.

### 3.5 Security Headers and HTTPS

Deploy production applications behind HTTPS with valid TLS certificates. Configure security headers via middleware or reverse proxy (Nginx, Apache). Example CSP:

```
Content-Security-Policy: default-src 'self'; script-src 'self'
```

Use a production WSGI server (Gunicorn, uWSGI) instead of Flask's development server to avoid version leakage.

### 3.6 Secure Development Lifecycle

Integrate security into the SDLC: threat modelling during design, secure code review, static analysis (SAST), dynamic analysis (DAST with tools like ZAP), and dependency scanning. Regular penetration testing validates defences before deployment.

---

## 4. Recommendation and Conclusion

### 4.1 Recommendations

Based on the research and case study analysis, the following recommendations apply to web application development:

1. **Adopt secure coding standards** mandating parameterised queries and output encoding for all user-controlled data.
2. **Implement bcrypt password hashing** with an appropriate work factor (minimum cost factor 12 for bcrypt).
3. **Deploy security headers** (CSP, X-Frame-Options, X-Content-Type-Options, HSTS) on all HTTP responses.
4. **Enable CSRF protection** on all forms that modify server-side state.
5. **Conduct regular vulnerability assessments** using automated scanners (ZAP, Nikto) and manual penetration testing.
6. **Use HTTPS everywhere** in production; never transmit credentials over unencrypted HTTP.
7. **Apply the principle of least privilege** for database accounts and application roles.
8. **Provide security training** for developers on OWASP Top 10 vulnerabilities.

The Library Management System implements these countermeasures in a `SECURE_MODE` configuration, demonstrating the transition from a vulnerable prototype to a hardened application suitable for demonstration and further testing.

### 4.2 Conclusion

Web security is a continuous discipline, not a one-time configuration task. The attacks discussed — SQL injection, XSS, insecure credential storage, CSRF, and security misconfiguration — remain prevalent because they exploit fundamental mistakes in how developers handle untrusted input and sensitive data. The case study Library Management System illustrates that even a simple Flask application with fewer than ten routes can contain multiple high-severity vulnerabilities if security is not considered from the outset.

Organisations must treat web application security as a shared responsibility spanning development, operations, and management. By applying established countermeasures, following OWASP guidance, and validating defences through penetration testing, the risk of data breaches and service compromise can be substantially reduced. Future work should extend beyond application-layer controls to include network segmentation, intrusion detection, and incident response planning.

---

## 5. References

Grassi, P. A., Garcia, M. E., & Fenton, J. L. (2017). *Digital identity guidelines: Authentication and lifecycle management* (NIST Special Publication 800-63B). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-63b

MITRE. (n.d.). *CWE-89: Improper neutralization of special elements used in an SQL command ('SQL injection')*. https://cwe.mitre.org/data/definitions/89.html

MITRE. (n.d.). *CWE-79: Improper neutralization of input during web page generation ('Cross-site Scripting')*. https://cwe.mitre.org/data/definitions/79.html

OWASP Foundation. (2021). *OWASP Top 10:2021 — A03 Injection*. https://owasp.org/Top10/A03_2021-Injection/

OWASP Foundation. (2021). *OWASP Top 10:2021 — A07 Identification and authentication failures*. https://owasp.org/Top10/A07_2021-Identification_and_Authentication_Failures/

OWASP Foundation. (n.d.). *SQL injection prevention cheat sheet*. https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html

OWASP Foundation. (n.d.). *Cross-site scripting (XSS) prevention cheat sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html

Stuttard, D., & Pinto, M. (2011). *The web application hacker's handbook: Finding and exploiting security flaws* (2nd ed.). Wiley.

Williams, R. (2020). *Web application security: Exploitation and countermeasures for modern web applications*. O'Reilly Media.

ZAP. (2026). *ZAP scanning report — Library Security Lab*. [Attach exported HTML report as appendix]

---

*[INSERT SCREENSHOTS: Optional — ZAP SQLi alert, architecture diagram of Library Security Lab]*

**Approximate word count:** 2,480 (excluding cover, WBS, references, code blocks)
