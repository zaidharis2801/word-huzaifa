# APU CSS & PNT Assignment Workspace

This repository consolidates the source code, vulnerability labs, and final reports for two academic modules:
1. **Computer System Security (CSS)**
2. **Penetration Testing (PNT)**

At the core of this project is a deliberately vulnerable **Library Management System** built with Flask, which serves as both the implementation target for secure systems development (CSS) and the penetration testing target (PNT).

---

## 📂 Repository Structure

The workspace is organized as follows:

```
huzaifa_assignment/
├── library-security-lab/        # Web application codebase
│   ├── app/                      # Application routes, models, and forms
│   │   ├── templates/            # HTML views (with deliberate XSS vulnerabilities)
│   │   └── security.py           # SQL queries and password verification logic
│   ├── docs/                     # Guides, templates, and mappings
│   ├── scripts/                  # DB seed and reset scripts
│   ├── requirements.txt          # Python dependencies
│   ├── run.py                    # App entrypoint
│   └── .env.example              # Env configuration template
├── output_docx/                 # Compiled assignment reports (.docx)
│   ├── CSS_Individual_Part_A_Report.docx
│   ├── CSS_Individual_Part_B_Implementation.docx
│   ├── CSS_Group_Application_Security.docx
│   ├── PNT_Individual_Report.docx
│   ├── PNT_Group_Web_App_PT_Plan.docx
│   └── Detailed_Gap_Analysis.docx
├── *.docx                       # Raw assignment briefing briefs
└── README.md                    # This master overview file
```

---

## 🎯 Assignment Coverage Map

| Assignment Component | Focus Area | Key Files / Subdirectories |
| :--- | :--- | :--- |
| **CSS Group Component** | Web Security Research & Case Study | [output_docx/CSS_Group_Application_Security.docx](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/output_docx/CSS_Group_Application_Security.docx) |
| **CSS Individual Part A** | Security Limitations & System Architecture | [output_docx/CSS_Individual_Part_A_Report.docx](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/output_docx/CSS_Individual_Part_A_Report.docx) |
| **CSS Individual Part B** | Secure Coding Implementation | [library-security-lab/app/security.py](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/library-security-lab/app/security.py) & [output_docx/CSS_Individual_Part_B_Implementation.docx](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/output_docx/CSS_Individual_Part_B_Implementation.docx) |
| **PNT Group Component** | Penetration Testing Plan & Methodology | [output_docx/PNT_Group_Web_App_PT_Plan.docx](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/output_docx/PNT_Group_Web_App_PT_Plan.docx) |
| **PNT Individual Component** | Active Scanning, Exploitation & Fixes | [library-security-lab/docs/PENTEST_GUIDE.md](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/library-security-lab/docs/PENTEST_GUIDE.md) & [output_docx/PNT_Individual_Report.docx](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/output_docx/PNT_Individual_Report.docx) |

---

## 🚀 Web Application Setup (Quick Start)

The vulnerable web application is located in the [library-security-lab/](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/library-security-lab/) folder. Follow these steps to host and run it on a development machine (e.g. Fedora host or local environment):

### 1. Set Up Python Virtual Environment
Navigate to the application folder, create a virtual environment, and activate it:
```bash
cd library-security-lab
python3 -m venv .venv

# On Linux/macOS:
source .venv/bin/activate

# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure the Environment
Copy the environment template to create your local configurations:
```bash
cp .env.example .env
```
Open `.env` and review the available parameters:
- `FLASK_APP=run.py`
- `FLASK_ENV=development`
- `DATABASE_URL=sqlite:///library.db`
- `SECURE_MODE=false` (Toggle to `true` to enable parameterized queries and bcrypt hashing)

### 4. Initialize/Reset the Database
Seed the database with test users (`admin`, `student` etc.):
```bash
python scripts/reset_db.py
```

### 5. Run the Server
```bash
python run.py
```
The app will bind to `0.0.0.0:5000` by default. You can access it locally at: `http://localhost:5000`

---

## 🔒 Vulnerable vs. Secure Mode

The application can toggle its security posture using the `SECURE_MODE` flag in `.env`.

### 🛡️ Vulnerable Mode (`SECURE_MODE=false`)
Designed to demonstrate flaws for the Penetration Testing (PNT) and CSS limitations tasks:
*   **SQL Injection in Login**: Direct raw SQL string formatting is used to check user credentials.
*   **Plaintext Passwords**: Password verification uses simple string comparison; passwords are saved raw in the database.
*   **Reflected XSS**: User input in the search field is returned directly to the browser without sanitation or escaping.

### 🔐 Secure Mode (`SECURE_MODE=true`)
Demonstrates robust countermeasures for the CSS implementation task:
*   **Parameterized Queries**: Protects against SQL injection by using ORM bindings/parameterized query structures.
*   **Bcrypt Hashing**: Stores and verifies passwords securely using salted `bcrypt` hashes.
*   **Output Encoding/Escaping**: Sanitizes all search queries before rendering them in views to mitigate Cross-Site Scripting (XSS).

> 💡 **Note**: After changing the `SECURE_MODE` in `.env`, you **must** re-run `python scripts/reset_db.py` to reset and properly seed the database users with correct password formats.

---

## 🧪 Pentesting the Target

For detailed steps on vulnerability scanning and exploitation, refer to the [PENTEST_GUIDE.md](file:///c:/Users/pc/Downloads/random/huzaifa_assignment/library-security-lab/docs/PENTEST_GUIDE.md).

### Quick Scanning Commands (from Kali Linux)
Ensure your Kali VM can reach the host IP, then perform scans:
```bash
# Network Scanning
nmap -A -p 5000 <HOST_IP>

# Web Vulnerability Scan
nikto -h http://<HOST_IP>:5000

# Automated SQL Injection Verification
sqlmap -u "http://<HOST_IP>:5000/login" --data="username=admin&password=admin123&submit=Login" --dbs
```
