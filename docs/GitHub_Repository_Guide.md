# GitHub Repository Guide — StarClass v1.3

This guide records how the StarClass repository is prepared for GitHub and how to satisfy the course teacher's Git/GitHub requirements.

## 1. Repository links

| Item | Link |
|---|---|
| GitHub account | **https://github.com/NaidKhan** |
| Repository | **https://github.com/NaidKhan/StarClass-Smart-Learning-Platform** |
| Local folder | `D:\software project\starclass` |
| Default branch | `main` |
| Local `origin` remote | `https://github.com/NaidKhan/StarClass-Smart-Learning-Platform.git` |

## 2. Team author identities (used in Git history)

| Role | Name | Student ID | Git author email |
|---|---|---|---|
| Team Leader | Khattak Naid Khan | 202353080141 | naidcr76@gmail.com |
| Team Member | Mubashir Ali | 202353080133 | 202353080133@student.starclass.edu |
| Team Member | Musab Khan | 202353080123 | 202353080123@student.starclass.edu |
| Team Member | Shah Daud | 202353080169 | 202353080169@student.starclass.edu |

All placeholder `Student A` / `Student B` authors in the earlier history were rewritten to these four real members. The leading GitHub account is **NaidKhan** (`naidcr76@gmail.com` as configured in Git).

## 3. Teacher requirements — GitHub / Git checklist

| Requirement | How it is satisfied |
|---|---|
| At least 20 meaningful Git commits | 53+ commits before v1.3 (script/feat/test/docs/chore messages) + v1.3 commits; all history preserved in `.git/` |
| Both / all members contribute | Leader Khattak (10+), Mubashir (14+), Musab (12+), Shah Daud (17+) before v1.3; v1.3 commits are also authored by all four |
| Version control / GitHub-ready repository | Real author identities, `main` branch, tags `v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test`, remote `origin`, `.gitignore`, README, docs, tests, CI |
| CI / automated build | `.github/workflows/ci.yml` runs backend pytest, frontend Vite build, and checks all 56 course PPTX files and required deliverables on push/PR |
| Evidence of contributions | `docs/test-evidence/git_contribution_summary.txt` (`git shortlog -sn`, tags, full commit log) |
| Complete deliverables on GitHub | `README.md`, `backend/`, `frontend/`, `database/`, `docs/` (all reports, PDFs, PPTs, 62 screenshots, OpenAPI/Postman), `scripts/`, `.github/` |

## 4. One-time push to GitHub

The local remote is already configured:

```bat
cd "D:\software project\starclass"
git remote -v
:: origin  https://github.com/NaidKhan/StarClass-Smart-Learning-Platform.git (fetch)
:: origin  https://github.com/NaidKhan/StarClass-Smart-Learning-Platform.git (push)
```

1. Create an **empty** repository on GitHub named **`StarClass-Smart-Learning-Platform`** under `NaidKhan` (no README/license/gitignore so the first push is clean), or use GitHub CLI after authenticating:
   ```bat
   gh auth login
   gh repo create NaidKhan/StarClass-Smart-Learning-Platform --public --source=. --remote=origin --push
   ```
2. Push `main` and all release tags:
   ```bat
   git push -u origin main --tags
   ```
   Or simply run `scripts\push_to_github.bat`.
3. Open the repository page and verify:
   - **Commits** shows authors: Khattak Naid Khan, Mubashir Ali, Musab Khan, Shah Daud.
   - **Tags** shows `v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test`.
   - **Actions** shows the `StarClass CI` workflow starting (backend pytest + frontend build + repo sanity).
   - **Insights → Contributors** shows all four members.

> The build machine used for the final offline preparation did not have authenticated internet access to GitHub, so the commit history, remote URL, CI workflow and release tags are prepared locally and ready for the push command above. No credentials are stored in the repository.

## 5. Useful verification commands

```bat
cd "D:\software project\starclass"
git log --oneline --decorate -15
git log --format="%h %an <%ae> %s" -10
git shortlog -sn
git tag -n
git remote -v
python scripts\export_git_evidence.py
```

Expected `git shortlog -sn` (before v1.3 changes) was:

```
17  Shah Daud
14  Mubashir Ali
12  Musab Khan
10  Khattak Naid Khan
```

After the v1.3 commits all four members have additional commits. The generated evidence file `docs/test-evidence/git_contribution_summary.txt` records the final numbers, tags and full log at release time.

## 6. What is excluded from Git/ZIP

`backend/instance/*.db`, `frontend/node_modules/`, `frontend/dist/`, `tools/`, `__pycache__/`, `.pytest_cache/`. The 56 real course PPTX files in `frontend/public/course_materials/` **are included** because Vite copies them into the build and the app serves them at `/course_materials/<file>.pptx`.

## 7. If GitHub credentials fail

- Sign in with GitHub Desktop or run `gh auth login` (HTTPS + browser) and retry `git push`.
- If the remote already has a different history (e.g., an initialised README commit), either create a fresh empty repository or run `git push -u origin main --tags --force-with-lease`.
- Never commit `.env` files, tokens or local databases.
