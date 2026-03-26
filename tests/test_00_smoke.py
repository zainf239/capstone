"""Smoke tests to verify basic system functionality.

These tests run first and verify that the basic environment is set up correctly.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


def test_import_config():
    """Test that config module can be imported."""
    import config
    assert config.API_TITLE is not None


def test_import_llamaindex_models():
    """Test that llamaindex_models module can be imported."""
    import llamaindex_models
    assert llamaindex_models.MODEL_REGISTRY is not None


def test_import_fastapi_app():
    """Test that FastAPI app can be imported."""
    from api.main import app
    assert app is not None


def test_config_paths_exist():
    """Test that configured directories exist."""
    import config
    assert config.DATA_DIR.exists()
    assert config.VECTOR_STORE_DIR.exists()


def test_model_registry_has_required_models():
    """Test that required models are in the registry."""
    import llamaindex_models

    # Check chat models
    assert "gpt-4o" in llamaindex_models.MODEL_REGISTRY["chat"]

    # Check embedding models
    assert "text-embedding-3-large" in llamaindex_models.MODEL_REGISTRY["embeddings"]
