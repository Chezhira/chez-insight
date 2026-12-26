"""Compatibility launcher for the original demo command."""
if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main(["-v", "tests"]))
