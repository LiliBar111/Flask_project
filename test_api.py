import pytest
from app import app, db
from models import Advertisement


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def test_create_advertisement(client):
    """Тест создания объявления"""
    response = client.post('/api/advertisements', json={
        'title': 'Test Title',
        'description': 'Test Description',
        'owner': 'Test Owner'
    })

    assert response.status_code == 201
    assert b'Advertisement created successfully' in response.data


def test_get_advertisements(client):
    """Тест получения всех объявлений"""
    response = client.get('/api/advertisements')
    assert response.status_code == 200
    data = response.get_json()
    assert 'advertisements' in data