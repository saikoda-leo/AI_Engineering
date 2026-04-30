from __future__ import annotations

from pathlib import Path


def main() -> None:
    # Basic readiness checks for container health probe.
    required = [Path("/app/src/main.py"), Path("/app/src/clients/github_client.py")]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"Missing required files: {', '.join(missing)}")


if __name__ == "__main__":
    main()
