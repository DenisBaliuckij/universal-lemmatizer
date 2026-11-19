"""Web interface for the universal lemmatizer (FastAPI UI + JSON API)."""
from .app import create_app

__all__ = ["create_app"]
