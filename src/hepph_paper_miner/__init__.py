"""Physics_preprint_miner: an MCP server for searching and reading arXiv papers.

The package keeps the first name of the repository, HEP-Ph_Paper_miner: the
pre-registrations and the run records name it.
"""

from importlib.metadata import version

# Single source of truth is pyproject.toml; this reads it from the installed package.
__version__ = version("hepph-paper-miner")
