## Quick orientation for AI coding agents

Repository status: empty (no source files or AI guidance files detected at time of inspection).

These instructions are written to be immediately useful once project files are added. Follow the steps below in order to discover the project's structure, conventions, and critical workflows before making changes.

### 1) First actions (run these to build knowledge)
- Recursively list important manifest and CI files to identify language and workflows:

```powershell
Get-ChildItem -Recurse -Force -File -Include package.json,requirements.txt,pyproject.toml,Pipfile,poetry.lock,build.gradle,settings.gradle,go.mod,Makefile,Dockerfile,README.md | Select-Object FullName
Get-ChildItem -Recurse -Force -File -Include .github\workflows\*.yml | Select-Object FullName
```

- Search for common source/test directories:

```powershell
Get-ChildItem -Recurse -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -in @('src','app','services','api','tests','test','pkg','cmd','scripts') } | Select-Object FullName
```

### 2) How to infer the "big picture"
- If `package.json` exists: expect a Node/JS service or frontend. Look for `scripts.start`, `scripts.build`, and `dependencies` vs `devDependencies` to learn runtime vs build-time deps.
- If `pyproject.toml`/`requirements.txt`/`Pipfile` exists: it's Python. Check for `src/`, `app/`, and entrypoints (e.g., `main.py`, `app.py`) and for `uvicorn`/`gunicorn` in deps to identify web services.
- If `Dockerfile` + `.github/workflows/*.yml`: CI builds + container-based deployment. Inspect workflow files to find build/test commands and secrets usage.
- If multiple service folders (e.g., `services/*` or `packages/*`), treat each as an independent service with its own manifest and tests.

Examples (what to open first when files appear):
- `package.json` — determine start/build/test commands and monorepo workspaces.
- `.github/workflows/*` — determine CI matrix and artifact steps.
- `README.md` — project-level quickstart and environment notes.

### 3) Project-specific patterns to look for (and preserve)
- Monorepo patterns: presence of `workspaces` in `package.json`, `lerna.json`, or `pnpm-workspace.yaml` means changes should be limited to a single package unless cross-package edits are required.
- Service boundaries: folders named `api`, `worker`, `ingest`, or `web` usually map to separate deployables — keep interface changes backwards compatible.
- Config via env files: look for `.env`, `config/*.yaml`, or `settings.py` that indicate runtime configuration; do not hardcode secrets — use env var patterns found in the repo.

### 4) Build / test / debug discovery
- CI workflows frequently contain the canonical test and lint commands. If present, copy their commands instead of guessing.
- Typical commands to run locally depending on discovered manifests:

Node (if `package.json` exists):
```powershell
npm ci; npm test
# or for yarn: yarn install; yarn test
```

Python (if `requirements.txt` or `pyproject.toml` exists):
```powershell
python -m venv .venv; .\.venv\Scripts\Activate; pip install -r requirements.txt; pytest
```

If tests or linters fail, mirror the CI workflow steps (install exact versions, set env vars) before changing code.

### 5) Integration points & external dependencies
- Look for files that mention external services: `*.tf`, `docker-compose.yml`, `k8s/*.yaml`, or `.github/workflows/*` that reference cloud providers, artifact registries, or secrets. Those indicate deployment contracts and required environment variables.
- When you find API client usage (HTTP calls, SDK imports), open the module to see request patterns and error handling conventions before refactoring.

### 6) Making changes (rules specific to this repo)
- If the repo becomes a monorepo, modify only one package at a time and run that package's tests locally.
- Preserve public API files and exported module shapes — check `exports` / `__all__` / `index.js` / `package.json` main fields.
- Keep changes small and test-driven: add a minimal unit test in the same package/folder as the change.

### 7) What to document back to humans
- When you open a PR, include:
  - The minimal reproduction steps you used (commands and env vars).
  - What files you inspected to infer behavior (list them explicitly).
  - Any CI workflow edits required to run tests locally.

### Notes and limitations
- This repository was empty when these instructions were generated. The guidance above is discovery-driven: first run the listed searches, then adapt the checklist to the files found.
- Do not implement behavior that cannot be validated locally (e.g., cloud deployments) without asking for credentials or a reproducible CI log.

If anything here is unclear or you want additional, project-specific sections (examples, templates, or a curated checklist), tell me which parts of the project you expect to add and I'll update this file.
