# Library Security Lab

A deliberately vulnerable **Library Management System** built for APU **Computer System Security** and **Penetration Testing** assignments.

Code on **Fedora** (development host). Attack from **Kali** (VM). One app covers CSS individual implementation, CSS group web-security research, and PNT web application penetration testing.

## Assignment coverage

| Requirement | How this repo helps |
|-------------|---------------------|
| CSS Individual – build a system | Flask library app with login, register, dashboard, book CRUD |
| CSS Individual – 2 security limitations | SQL injection in login; plaintext passwords (vulnerable mode) |
| CSS Individual – implement security fix | Toggle `SECURE_MODE=true` for bcrypt + parameterized queries |
| CSS Group – Web Security research | Document attacks against this stack (SQLi, XSS, session issues) |
| PNT Group – Web App PT plan | Use this app as the documented target |
| PNT Individual – scanning | Nmap, Nikto, OWASP ZAP against the running app |
| PNT Individual – exploitation | SQLi bypass, sqlmap, reflected XSS in book search |

## Architecture

```
Fedora (host)                    Kali (VM)
┌─────────────────────┐          ┌─────────────────────┐
│  git clone / code   │          │  git clone          │
│  python run.py      │  ◄────── │  nmap, zap, sqlmap  │
│  :5000 (target)     │  attack  │  browser → host IP  │
└─────────────────────┘          └─────────────────────┘
```

## Quick start (Fedora)

```bash
git clone https://github.com/YOUR_USERNAME/library-security-lab.git
cd library-security-lab

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Keep SECURE_MODE=false for pentesting

python run.py
```

Open: http://localhost:5000

**Test accounts:** `admin` / `admin123`, `student` / `student123`

### Allow Kali to reach the app

```bash
# Find your Fedora IP on the network Kali uses
ip -4 addr show

# Open firewall for VM traffic (libvirt zone — required for Kali via virt-manager)
sudo firewall-cmd --zone=libvirt --add-port=5000/tcp --permanent
sudo firewall-cmd --reload

# Run app bound to all interfaces (default in .env)
python run.py
```

From Kali (default NAT): `http://192.168.122.1:5000`

From Kali browser: `http://<FEDORA_IP>:5000`

If using QEMU user networking, the host is often `10.0.2.2` from inside Kali.

## Quick start (Kali – testing only)

```bash
git clone https://github.com/YOUR_USERNAME/library-security-lab.git
cd library-security-lab

# You do NOT need to run the app on Kali unless you want a copy there.
# Just attack the Fedora host:

ping <FEDORA_IP>
nmap -sV <FEDORA_IP>
nikto -h http://<FEDORA_IP>:5000
```

See [docs/PENTEST_GUIDE.md](docs/PENTEST_GUIDE.md) for full scan and exploit steps.

## Vulnerable vs secure mode

Controlled by `SECURE_MODE` in `.env`:

| Mode | `SECURE_MODE` | Behavior |
|------|---------------|----------|
| Pentest target | `false` | SQLi login, plaintext passwords, reflected XSS in search |
| CSS implementation demo | `true` | bcrypt hashing, parameterized queries, escaped search output |

**Important:** After changing `SECURE_MODE`, reset the database so seed users use the correct password format:

```bash
python scripts/reset_db.py
```

## Intentional vulnerabilities (vulnerable mode)

1. **SQL injection (login)** – `authenticate_user()` builds SQL with string concatenation
2. **Plaintext passwords** – stored and compared without hashing
3. **Reflected XSS (book search)** – search query rendered with `|safe` in template
4. **SQL injection (search)** – book search also uses string concatenation

### Example exploits

**SQLi login bypass** (login form):
- Username: `admin`
- Password: `' OR '1'='1`

**Reflected XSS** (after login, books search):
```
<script>alert('XSS')</script>
```

**sqlmap** (from Kali):
```bash
sqlmap -u "http://<FEDORA_IP>:5000/login" \
  --data="username=admin&password=test" \
  --batch --level=2 --risk=2
```

## Project structure

```
library-security-lab/
├── app/
│   ├── routes/          # auth, books, main
│   ├── templates/       # HTML pages
│   ├── static/          # CSS
│   ├── database.py      # SQLite setup
│   └── security.py      # vulnerable/secure auth logic
├── docs/
│   ├── PENTEST_GUIDE.md
│   └── ASSIGNMENT_MAPPING.md
├── scripts/
│   └── reset_db.py
├── run.py
├── requirements.txt
└── .env.example
```

## Workflow

1. **Develop on Fedora** – edit code, commit, push to GitHub
2. **Pull on Kali** – `git pull` to stay in sync (optional)
3. **Run app on Fedora only** – Kali attacks over the network
4. **Pentest in vulnerable mode** – screenshots + OBS videos
5. **Enable secure mode** – implement fixes, reset DB, re-test
6. **Write reports** – reference this app as your system under test

## Disclaimer

This application contains **intentional security vulnerabilities** for educational use only. Do not deploy publicly on the internet.
