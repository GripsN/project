import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from main import app, Base, get_db

@pytest.fixture
def api():
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    def override():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db] = override
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()

def test_booking_flow(api):
    client = api.post('/clients', json={'name': 'Alex'})
    training = api.post('/trainings', json={'title': 'Yoga'})
    assert client.status_code == training.status_code == 201
    data = {'client_id': client.json()['id'], 'training_id': training.json()['id']}
    booking = api.post('/bookings', json=data)
    assert booking.status_code == 201
    assert api.post('/bookings', json=data).status_code == 409
    assert len(api.get('/bookings').json()) == 1
    assert api.delete('/bookings/' + str(booking.json()['id'])).status_code == 204
    assert api.get('/bookings').json() == []

def test_missing_client(api):
    assert api.post('/bookings', json={'client_id': 1, 'training_id': 1}).status_code == 404

def test_validation(api):
    assert api.post('/clients', json={'name': ''}).status_code == 422
