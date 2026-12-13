import subprocess
import sys

LOADED_MODULES = """
import sys
import fai_core
allowed = {*sys.stdlib_module_names, "__main__", "sitecustomize", "usercustomize"}
for name in sorted(sys.modules):
    if name.partition(".")[0] not in allowed:
        print(name)
"""


def test_import_loads_only_core_and_the_standard_library() -> None:
    result = subprocess.run(
        [sys.executable, "-I", "-c", LOADED_MODULES],
        capture_output=True,
        check=True,
        text=True,
    )
    loaded = {name.partition(".")[0] for name in result.stdout.split()}
    assert loaded == {"fai_core"}
