"""GEI backend core package.

Submodules are imported directly (e.g. ``from app.core.config import settings``)
rather than eagerly here, to avoid a circular import: ``deps`` imports ``db``,
and ``db`` imports ``core.config``.
"""
