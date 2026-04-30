# Python Advanced Learning Project

Project: **GitHub Repository Analyzer**

Muc tieu:
- Luyen OOP (abstraction, inheritance, composition, dependency injection)
- Luyen Design Patterns (Strategy, Factory, Observer, Repository)
- Lam quen API thuc te (HTTP client, headers, auth token, error handling)
- Viet code co cau truc, test duoc, mo rong duoc

## 1) Architecture

```
src/
  clients/        # API clients
  domain/         # Business models
  patterns/       # Design patterns
  repository/     # Data access layer
  services/       # Orchestration/use cases
  main.py         # CLI entrypoint
tests/
```

## 2) Design patterns used

- **Strategy**: thay doi cach tinh contributor score (`BalancedScoringStrategy`, `VelocityScoringStrategy`)
- **Factory**: tao exporter theo dinh dang (`ExporterFactory`)
- **Observer**: theo doi su kien runtime (`ConsoleLoggerObserver`)
- **Repository**: truu tuong luu/lay du lieu (`IssueRepository`, `SQLiteIssueRepository`)

## 3) Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Setup cho full dev toolchain:

```bash
pip install -r requirements-dev.txt
pre-commit install
```

## 4) Run

```bash
python src/main.py --owner psf --repo requests --limit 30 --strategy balanced --format json
```

Vi du markdown output:

```bash
python src/main.py --owner fastapi --repo fastapi --limit 20 --strategy velocity --format markdown
```

Co the them token de han che rate limit:

```bash
set GITHUB_TOKEN=your_token_here
```

Structured runtime log duoc ghi vao file: `logs/app.log` (JSON lines)

## 5) Production-like upgrades (da hoan thanh)

- Retry + exponential backoff cho API requests (`max_retries`, `backoff_seconds`)
- Full pagination theo `Link` header cua GitHub API
- Custom exceptions: `ApiError`, `RateLimitError`, `TemporaryApiError`
- File-based observer logging (`FileAuditObserver`)
- CI workflow GitHub Actions cho Python 3.10/3.11/3.12
- Unit tests cho pagination/retry/rate-limit behavior
## 6) Learning roadmap (4 weeks)

### Week 1: OOP fundamentals
- Doc va giai thich tung class trong `domain`, `clients`, `services`
- Them `ABC` moi cho exporter va implement `CsvExporter`
- Viet unit tests cho service layer

### Week 2: API mastery
- Doc va explain lai flow retry/backoff trong `GitHubIssueApiClient`
- Thu doi policy retry (attempts, jitter, sleep cap)
- Them telemetry metrics (count retries, latency)

### Week 3: Design patterns in practice
- Them strategy moi: `ImpactScoringStrategy`
- Observer moi: `FileAuditObserver` ghi event ra file log
- Factory moi: `HtmlExporter`

### Week 4: Production habits
- Add lint + format (ruff/black)
- Add integration tests cho API layer (mock response)
- Refactor thanh package co `pyproject.toml` va `console_scripts`

## 7) Suggested challenges

1. Loc issue theo label
2. Phan tich theo khoang thoi gian (7/30/90 days)
3. So sanh 2 repositories trong 1 report
4. Tao dashboard nho bang Streamlit/FastAPI

Neu ban hoan thanh cac challenge nay, ban se len tay rat nhanh ve Python, OOP va API thuc te.

## 8) CI workflow

File: `.github/workflows/ci.yml`

CI se:
- Chay khi push va pull request
- Test matrix tren Python `3.10`, `3.11`, `3.12`
- Cai dependencies qua `pip install -e ".[dev]"`
- Chay `ruff check .`
- Chay `black --check .`
- Chay `mypy src`
- Chay `pytest -q`

## 9) Local quality gates

```bash
ruff check .
black --check .
mypy src
python -m pytest
```

Hoac chay pre-commit:

```bash
pre-commit run --all-files
```

## 10) Docker

Build image:

```bash
docker build -t github-repo-analyzer:local .
```

Run:

```bash
docker run --rm github-repo-analyzer:local
```

Container hardening:
- Chay bang non-root user (`appuser`, uid 10001)
- Co `HEALTHCHECK` goi `python src/healthcheck.py`

## 11) Production Pack v3

Da bo sung:
- `Makefile` cho workflow team backend quen thuoc
- `justfile` (thuan tien tren Windows/PowerShell)
- `pytest-cov` + coverage gate (`--cov-fail-under=30`, co the tang dan khi test suite lon hon)
- Docker hardening: non-root user + healthcheck

Lenh nhanh:

```bash
make check
```

hoac:

```bash
just check
```

## 12) Production Pack v4

Da bo sung:
- Test suite mo rong cho `factory`, `observer/logging`, `sqlite repository`, `service`, `healthcheck`
- Coverage gate tang len `60%` voi `pytest-cov`
- GitHub Actions them `build` job:
  - Build Python package (`python -m build`)
  - Upload artifact `dist/`
  - Build Docker image de verify release readiness

Lenh local cho V4:

```bash
make build-package
make docker-build
python -m pytest
```

## 13) Release-ready

Da bo sung 2 workflow:
- `.github/workflows/release-please.yml` cho auto-semver + changelog
- `.github/workflows/release.yml` cho build/publish artifacts khi release da publish
- `.github/workflows/pr-title-lint.yml` de enforce Conventional Commit tren PR title

- `release-please` chay tren nhanh `main`, tu dong tao Release PR va de xuat bump version
- PR title duoc validate tu dong theo Conventional Commits (fail check neu sai format)
- Re-run quality gates (ruff, black, mypy, pytest)
- Build package artifacts (`.whl`, `.tar.gz`)
- Build & push Docker image len GHCR: `ghcr.io/<owner>/<repo>`
- Tao GitHub Release va attach files trong `dist/`

### Conventional Commits (de auto-semver)

- `feat:` -> bump **minor**
- `fix:` -> bump **patch**
- `feat!:` hoac co `BREAKING CHANGE:` -> bump **major**

Vi du:

```bash
git commit -m "feat: add impact scoring strategy"
git commit -m "fix: handle GitHub rate limit retry"
```

Lenh release thu cong (neu can):

```bash
git tag v0.1.0
git push origin v0.1.0
```
