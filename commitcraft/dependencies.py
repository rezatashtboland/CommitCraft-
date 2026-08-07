"""Dependency bootstrapper for first-run convenience."""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass

from .subprocess_utils import run_capture


@dataclass(frozen=True)
class Dependency:
    """Describe a Python package required at runtime.

    Attributes:
        package: Distribution name accepted by pip.
        import_name: Module name checked through Python's import system.
        version: Minimum supported package version.
    """

    package: str
    import_name: str
    version: str

    @property
    def install_spec(self) -> str:
        """Return pip install spec pinned for reproducible installs."""

        return f"{self.package}>={self.version}"


CORE_DEPENDENCIES = (
    Dependency("requests", "requests", "2.31.0"),
    Dependency("rich", "rich", "13.7.0"),
)

PERSIAN_DEPENDENCIES = (
    Dependency("python-bidi", "bidi", "0.4.2"),
    Dependency("arabic-reshaper", "arabic_reshaper", "3.0.0"),
)


class DependencyInstaller:
    """Detect missing runtime packages and install them with pip."""

    def missing(self, dependencies: tuple[Dependency, ...] = CORE_DEPENDENCIES) -> list[Dependency]:
        """Return dependencies that cannot be imported."""

        return [
            dependency
            for dependency in dependencies
            if importlib.util.find_spec(dependency.import_name) is None
        ]

    def install(self, dependencies: list[Dependency]) -> tuple[bool, str]:
        """Install missing dependencies with pip."""

        if not dependencies:
            return True, ""

        command = [
            sys.executable,
            "-m",
            "pip",
            "install",
            *[dependency.install_spec for dependency in dependencies],
        ]
        result = run_capture(command)
        output = "\n".join(part for part in (result.stdout, result.stderr) if part)
        return result.returncode == 0, output
