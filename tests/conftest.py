import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    from app.main import app
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)
