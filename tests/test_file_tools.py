"""First real test in the project (tests/README.md said to start here).

Covers the one thing Phase 1's "break it on purpose" step checked manually
in the terminal - now it's checked automatically instead of by eyeballing
output every time.
"""

from codeguard.tools.file_tools import read_file


def test_read_file_returns_contents_for_existing_file(tmp_path):
    sample = tmp_path / "sample.py"
    sample.write_text("print('hello')\n")

    result = read_file.invoke({"path": str(sample)})

    assert result == "print('hello')\n"


def test_read_file_reports_error_for_missing_file(tmp_path):
    missing = tmp_path / "does_not_exist.py"

    result = read_file.invoke({"path": str(missing)})

    assert result.startswith("ERROR:")
    assert "no such file" in result.lower()


def test_read_file_reports_error_for_a_directory(tmp_path):
    result = read_file.invoke({"path": str(tmp_path)})

    assert result.startswith("ERROR:")
