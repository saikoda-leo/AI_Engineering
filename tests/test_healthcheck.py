from __future__ import annotations

from pathlib import Path

import pytest

import healthcheck


def test_healthcheck_raises_when_required_files_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(Path, "exists", lambda self: False)
    with pytest.raises(SystemExit):
        healthcheck.main()
