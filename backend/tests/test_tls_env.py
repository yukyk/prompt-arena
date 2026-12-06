"""Regression: SSLKEYLOGFILE (set machine-wide by AVG) crashed Python's ssl on Windows and
would log TLS keys. Importing `arena` must clear it before any HTTP client is built."""

import importlib
import os
import ssl

import arena


def test_importing_arena_clears_sslkeylogfile(monkeypatch) -> None:
    monkeypatch.setenv("SSLKEYLOGFILE", "somewhere/keys.log")
    importlib.reload(arena)
    assert "SSLKEYLOGFILE" not in os.environ


def test_default_ssl_context_can_be_built() -> None:
    ssl.create_default_context()  # crashed the interpreter before the fix when the variable was set
