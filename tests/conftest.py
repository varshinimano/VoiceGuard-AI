import os
import tempfile
import pytest
from voiceguard.app import create_app

@pytest.fixture()
def app():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    application = create_app(path)
    application.config.update(TESTING=True)
    yield application
    try: os.remove(path)
    except FileNotFoundError: pass

@pytest.fixture()
def client(app):
    return app.test_client()
