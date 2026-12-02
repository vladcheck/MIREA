---
name: devops-5c-prs
description: Playbook for the «Инструменты девопс» course works in this repo. Use when doing a devops ПР / практическая работа / КР of semester 5C, capturing its evidence screenshots, connecting to the devops-vm over SSH, or building its GOST отчёт under 5C/devops.
---

# DevOps ПР/КР playbook

Course «Инструменты девопс», semester 5C. Repo root: `/Users/vlad.valekzhanin/github/vladcheck/MIREA`; paths below are repo-relative. Every work = read the assignment, do it in its environment, capture numbered screenshots, build a GOST report with the established pipeline.

## Numbering

Course numbering is 1:1 with the works, with three aliases: course ПР4 = КР1 (report «ИД КР №1»), course ПР8 = КР2 («ИД КР №2»), course ПР12 = КР3. Details: `5C/DANIILDDD-NAMING-CONVENTIONS.md` §3 DevOps.

## Per-work map

| Work | Topic | Assignment (`source/`) | Report (`docs/`) | Evidence / artifacts |
|---|---|---|---|---|
| ПР1 | Git + GitHub setup, first repo | `Практическая работа №1.pdf` | `ИД ПР №1.pdf` | `devops-course-2026/` (about_me.md, goals.md) |
| ПР2 | Branches, PR, code review, VS Code, SVN | `Практическая работа №2.pdf` | `ИД ПР №2.pdf` | hobby.md, PR #1, ide_notes.md, svn_comparison.md |
| ПР3 | Merge conflicts, rebase, interactive rebase, multi-remote, cherry-pick/reflog/revert | `Практическая работа №3.pdf` | `ИД ПР №3.pdf` | calculator.py, double-push mirror |
| КР1 (=ПР4) | GitVerse fork, origin/upstream/mirror, rebase, PR | `Практическая работа №4_Контрольная работа №1.pdf` (copy in `kr1/`) | `ИД КР №1.pdf` | gitverse.ru `valdemar_check/devops-kr-template` + `devops-kr-mirror` |
| ПР5 | SSH hardening, sudo, UFW, DNS on devops-vm | `Практическая работа №5.pdf` | `ИД ПР №5.docx`/`.pdf` | `5/`, `docs/figures/pr5/`, `devops-course-2026/scripts/audit.sh`, `devops-course-2026/docs/server-setup.md` |
| ПР6 | Nginx, self-signed HTTPS, rsync deploy | `Практическая работа №6.pdf` | `ИД ПР №6.docx`/`.pdf` | `6/`, `docs/figures/pr6/`, `devops-course-2026/site/`, `scripts/deploy.sh`, `scripts/deploy_atomic.sh` |
| ПР7 | Docker + Compose (Flask + Postgres), reverse proxy `/app/` | `Практическая работа №7.pdf` | `ИД ПР №7.docx`/`.pdf` | `7/`, `docs/figures/pr7/`, `devops-course-2026/app/` |
| КР2 (=ПР8) | Variant work: containerized app + Redis behind Nginx TLS (variant 4: `kv.devops.local:8004`) | `Практическая работа №8_Контрольная работа №2.pdf` | `ИД КР №2.docx`/`.pdf` | `docs/figures/kr2/` |
| ПР9 (next) | GitHub Actions + Pylint + MkDocs → GitHub Pages; new repo `devops-docs`, no VM | `Практическая работа №9.pdf` | — | — |
| ПР10 (next) | CI: pytest, Docker image → GHCR; new repo `devops-ci-app`, no VM | `Практическая работа №10.pdf` | — | — |
| ПР11 (next) | Ansible on devops-vm from snapshot `01-clean-install`; deploys the ПР10 GHCR image | `Практическая работа №11.pdf` | — | — |
| КР3 (=ПР12, next) | Auto-deploy: Actions → self-hosted runner → SSH → Ansible → VM | `Практическая работа №12_Контрольная работа №3.pdf` | — | — |

`kr3/` holds four assignment briefs only («Практическая работа №5.1» GitHub Pages site, «№5.2» SSH server, «№6.1» static Nginx + rsync, «№6.2» Ansible) from an older run (2025/2026); their topics coincide with works 9/5/6/11, so the `DEV_*` methodички in `source/` are the primary assignment texts.

## Working repos

- `devops-course-2026/` — the shared course repo (github.com/vladcheck/devops-course-2026): git-work artifacts of ПР1–3; server-side artifacts of ПР5–7 and ПР11 (`scripts/audit.sh`, `docs/server-setup.md` sections 1–9, `site/`, `app/`, `ansible/`). Its `origin` carries a second push-URL to the mirror `devops-course-mirror-2026`, so one push updates both.
- Fresh GitHub repos per assignment: `devops-docs` (ПР9), `devops-ci-app` (ПР10, КР3).
- Git convention since ПР2: feature branch → Conventional Commits → PR → merge → delete branch. Server works land their scripts/docs via merged PRs (PR #3, #4 precedent; КР2 merged PR #11 in the MIREA repo).

## Steps: doing the next work

1. **Read the assignment.** Open the work's PDF in `source/` (map above); «В отчёт» lists enumerate the report deliverables. Done when you can list every deliverable and name its environment.
2. **Set up the environment branch.** Git-only works (ПР1–4, ПР9, ПР10) run entirely on the host in their GitHub repo; server works (ПР5–7, ПР11, КР3) run on the VM — verify `ssh devops echo ok`, then restore the snapshot the assignment names (ПР11 starts from `01-clean-install`). Done when the reachability check passes.
3. **Execute the задание steps.** Keep every artifact in the working repo through the branch/PR convention; sibling reports (`docs/ИД ПР №5.pdf`, `№6.pdf`, `№7.pdf`) show the command-level pattern for each environment. Done when every задание item is complete and every «В отчёт» item has its evidence captured.
4. **Capture evidence.** Numbered screenshots per Screenshot mechanics; the assignment's «В отчёт» list defines the shot list. Done when `docs/figures/<work-id>/` holds `1.png`..`N.png` matching the planned figure order.
5. **Build the GOST report.** Per Report build below. Done when `docs/ИД ПР №N.docx` and `.pdf` exist, the validator passes, and the static TOC page numbers match the rendered PDF.
6. **Commit and push.** Builder script + outputs + figures land in the repo (`.gost-meta.json` committed by precedent). Done when pushed and the report covers each «В отчёт» item.

## SSH

Two connections, both already configured on the host:

- **GitHub**: user `git`, key `~/.ssh/id_ed25519` (set up in ПР1).
- **devops-vm** (VirtualBox VM, Ubuntu Server): alias `ssh devops` from `~/.ssh/config` → HostName `127.0.0.1`, Port `2222`, User `devops`, IdentityFile `~/.ssh/devops_vm`, `IdentitiesOnly yes`. The NAT port-forward maps host 2222 → guest 2222 (sshd moved off 22 in ПР5); the Host-only address `192.168.56.101` (= `devops.local` in the host `hosts` file) is the direct path for browser checks. Auth is key-only (`PasswordAuthentication no`, root login off, `MaxAuthTries 3`). rsync and Ansible reuse the same `devops` alias. VM restore points: snapshots `01-clean-install`, `02-keys-configured`, `03-ssh-hardened`, `04-nginx-https`, `05-docker-compose`.

Credentials live on the host in `~/.ssh` and stay there; nothing secret enters any repo. ПР9/ПР10 use no SSH at all (GitHub-hosted runners); КР3's self-hosted runner runs on the control node and reads the same `~/.ssh/devops_vm` key plus `known_hosts`, which is why its workflow needs no GitHub Secrets.

## Screenshot mechanics

Numbered evidence: one file per report figure, `1.png`..`N.png` in the work's evidence directory, numbered in the order the report narrative cites them. Canonical build location: `docs/figures/<work-id>/` (ids so far: `pr5`, `pr6`, `pr7`, `kr2`); the builder references them as `pr5/1.png` etc. Server works kept raw capture copies in `5/`, `6/`, `7/`.

The exact capture command is not recoverable from the evidence (dimensions vary per shot — window/region captures). Convention: capture window/region screenshots into the work dir with macOS `screencapture -x N.png` (add `-R<x,y,w,h>` or window-click mode as needed), then copy into `docs/figures/<work-id>/`. For ПР9/ПР10 the shots are GitHub web UI and Actions log windows. ПР1–3 and КР1 embedded images directly in the report document without keeping numbered files.

## Report build

The report is generated by a per-work builder in `5C/devops/.gost-report/` (`build_pr5.py`, `build_pr6.py`, `build_pr7.py`, `build_kr2.py`), not written by hand:

1. Copy evidence into `docs/figures/<work-id>/` so every `r.figure(...)` call resolves.
2. Model the new builder on the nearest sibling (`build_kr2.py` for variant/КР-style works, `build_pr5.py` for server works): `gost_report` API with `MIREA_PROFILE`, `TitleConfig` (work_type «Практическое занятие» or «Контрольная работа», work_number, topic from the assignment), `toc_static`, listings with `r.ref.on_listing`, figures with `r.ref.on_figure`; teacher fields come from `.gost-report.env` (picked up automatically — never hardcode them). Follow the pipeline conventions of the managed skill **frameworks-py-gost-report** (same builders, same library rules).
3. Run from `5C/devops`: `python3 ~/github/agentic/daniilddd-skills/gost-report/scripts/ensure_env.py .gost-report/build_<work>.py`. It writes `docs/ИД ПР №N.docx` (or `ИД КР №N`) plus `.gost-meta.json`; a FAIL-level GOST violation aborts the save — fix the script, not the docx.
4. Export the PDF: `soffice --headless --convert-to pdf --outdir docs "docs/ИД ПР №N.docx"`.
5. Verify every `r.toc_static([...])` page number against the rendered PDF (extract text with pypdf); adjust and rebuild, usually 1–2 iterations.
