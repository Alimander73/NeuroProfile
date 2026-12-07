"""NeuroProfile: EEG-based cognitive workload analysis.

Research and education software. It is not a diagnostic device, and nothing it produces is a
measurement of a mental state.
"""

from importlib.metadata import PackageNotFoundError, version

try:
    # The version is declared once, in pyproject.toml, and read from the installed metadata so
    # that it cannot drift from it.
    __version__ = version("neuroprofile")
except PackageNotFoundError:  # pragma: no cover - only when running from an uninstalled tree
    __version__ = "0.0.0+unknown"

__all__ = ["__version__"]
