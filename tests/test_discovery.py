import importlib
from importlib.metadata import EntryPoint
from pathlib import Path
import subprocess
import sys
import textwrap

import pytest

from fai_core import ENTRY_POINT_GROUP, CodeHost, discover


def _ep(name: str, value: str) -> EntryPoint:
    importlib.invalidate_caches()
    return EntryPoint(name=name, value=value, group=ENTRY_POINT_GROUP)


@pytest.fixture
def core_pkg(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    pkg = tmp_path / "fake_core_defs"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "fake_core_defs", raising=False)
    return "fake_core_defs"


def _add(pkg: str, filename: str, body: str) -> None:
    root = Path(__import__(pkg).__file__ or "").parent
    (root / filename).write_text(textwrap.dedent(body))


CORE_FILE = """
    from fai_core import CodeHost

    class Github(CodeHost):
        name = "github"
        label = "core"
        extra = "kept"
"""


def test_group_name() -> None:
    assert ENTRY_POINT_GROUP == "fai.definitions"


def test_importing_fai_core_does_not_discover() -> None:
    code = (
        "import sys, fai_core\n"
        "assert callable(fai_core.discover)\n"
        "assert 'fai_core.definitions' not in sys.modules\n"
    )
    subprocess.run([sys.executable, "-c", code], check=True)


def test_added_core_file_is_found_with_no_other_change(core_pkg: str) -> None:
    assert discover(core_package=core_pkg, entry_points=[]) == ()
    _add(core_pkg, "github.py", CORE_FILE)
    found = discover(core_package=core_pkg, entry_points=[])
    assert [c.name for c in found] == ["github"]
    assert issubclass(found[0], CodeHost)


def test_overlay_adds_new_definition(
    core_pkg: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _add(core_pkg, "github.py", CORE_FILE)
    (tmp_path / "overlay_a.py").write_text(
        "from fai_core import CodeHost\n"
        "class Private(CodeHost):\n    name = 'private'\n"
    )
    found = discover(
        core_package=core_pkg, entry_points=[_ep("private", "overlay_a:Private")]
    )
    assert sorted(c.name for c in found) == ["github", "private"]


def test_overlay_subclass_wins_and_inherits(core_pkg: str, tmp_path: Path) -> None:
    _add(core_pkg, "github.py", CORE_FILE)
    (tmp_path / "overlay_b.py").write_text(
        "from fake_core_defs.github import Github\n"
        "class MyGithub(Github):\n    name = 'github'\n    label = 'mine'\n"
    )
    found = discover(
        core_package=core_pkg, entry_points=[_ep("github", "overlay_b:MyGithub")]
    )
    assert len(found) == 1
    assert found[0].label == "mine"  # type: ignore[attr-defined]
    assert found[0].extra == "kept"  # type: ignore[attr-defined]


def test_overlay_same_name_must_subclass_core(core_pkg: str, tmp_path: Path) -> None:
    _add(core_pkg, "github.py", CORE_FILE)
    (tmp_path / "overlay_c.py").write_text(
        "from fai_core import CodeHost\nclass Other(CodeHost):\n    name = 'github'\n"
    )
    with pytest.raises(ValueError, match="github"):
        discover(core_package=core_pkg, entry_points=[_ep("g", "overlay_c:Other")])


def test_two_overlays_same_name_fail(core_pkg: str, tmp_path: Path) -> None:
    (tmp_path / "overlay_d.py").write_text(
        "from fai_core import CodeHost\n"
        "class A(CodeHost):\n    name = 'x'\n"
        "class B(CodeHost):\n    name = 'x'\n"
    )
    with pytest.raises(ValueError, match="x"):
        discover(
            core_package=core_pkg,
            entry_points=[_ep("a", "overlay_d:A"), _ep("b", "overlay_d:B")],
        )


def test_entry_point_must_be_a_named_definition(core_pkg: str, tmp_path: Path) -> None:
    (tmp_path / "overlay_e.py").write_text("class NotDef:\n    name = 'n'\n")
    with pytest.raises(TypeError, match="NotDef"):
        discover(core_package=core_pkg, entry_points=[_ep("n", "overlay_e:NotDef")])


def test_same_class_listed_twice_is_not_a_clash(core_pkg: str, tmp_path: Path) -> None:
    (tmp_path / "overlay_f.py").write_text(
        "from fai_core import CodeHost\nclass A(CodeHost):\n    name = 'x'\n"
    )
    found = discover(
        core_package=core_pkg,
        entry_points=[_ep("a", "overlay_f:A"), _ep("b", "overlay_f:A")],
    )
    assert [c.name for c in found] == ["x"]


def test_overlay_must_declare_its_own_name(core_pkg: str, tmp_path: Path) -> None:
    (tmp_path / "overlay_g.py").write_text(
        "from fai_core import CodeHost\n"
        "class A(CodeHost):\n    name = 'x'\n"
        "class B(A):\n    pass\n"
    )
    with pytest.raises(TypeError, match="B"):
        discover(core_package=core_pkg, entry_points=[_ep("b", "overlay_g:B")])


def test_default_discovery_reads_installed_entry_points(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, core_pkg: str
) -> None:
    (tmp_path / "overlay_h.py").write_text(
        "from fai_core import CodeHost\nclass H(CodeHost):\n    name = 'h'\n"
    )
    seen: list[str] = []

    def fake(*, group: str) -> list[EntryPoint]:
        seen.append(group)
        return [_ep("h", "overlay_h:H")]

    monkeypatch.setattr("fai_core.discovery.metadata.entry_points", fake)
    assert [c.name for c in discover(core_package=core_pkg)] == ["h"]
    assert seen == [ENTRY_POINT_GROUP]
