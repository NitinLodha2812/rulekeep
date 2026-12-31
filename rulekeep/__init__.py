from importlib.metadata import PackageNotFoundError, version

from .data import load_skills, load_tasks

try:
    __version__ = version("rulekeep")
except PackageNotFoundError:
    __version__ = "unknown"
