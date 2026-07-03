# Publish to GitHub (one-time setup)

Your local repo is ready at:

```
/home/hur/projects/personal/security assignment/library-security-lab
```

GitHub CLI auth is currently expired. Run these commands in your terminal:

## 1. Re-authenticate GitHub CLI

```bash
gh auth login -h github.com
```

Choose: GitHub.com → HTTPS → Login with browser.

## 2. Create public repo and push

```bash
cd "/home/hur/projects/personal/security assignment/library-security-lab"

gh repo create library-security-lab \
  --public \
  --source=. \
  --remote=origin \
  --push \
  --description "Deliberately vulnerable library web app for APU security coursework"
```

Your public URL will be:

```
https://github.com/muhammadhur2/library-security-lab
```

## 3. Clone on Kali

```bash
git clone https://github.com/muhammadhur2/library-security-lab.git
cd library-security-lab
```

You only need the repo on Kali for reference. **Run the app on Fedora**, attack from Kali.

## 4. Day-to-day workflow

**Fedora (develop):**
```bash
cd library-security-lab
source .venv/bin/activate
# edit code...
git add -A && git commit -m "your message" && git push
python run.py
```

**Kali (test):**
```bash
cd library-security-lab
git pull   # optional, to sync docs/scripts
# attack http://<FEDORA_IP>:5000
```
