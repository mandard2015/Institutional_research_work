import pytest

from app import Research, create_app, db


@pytest.fixture()
def app():
    test_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite://',
    })
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def test_add_and_search_research(client):
    response = client.post('/add', json={
        'title': 'AI in Healthcare',
        'domain': 'Machine Learning',
        'year': 2024,
        'author': 'Jane Doe',
        'publicationType': 'Journal',
    })
    assert response.status_code == 302

    search_response = client.get('/api/research?author=Jane')
    assert search_response.status_code == 200
    payload = search_response.get_json()
    assert len(payload) == 1
    assert payload[0]['title'] == 'AI in Healthcare'


def test_domain_distribution_endpoint(client):
    client.post('/add', json={
        'title': 'Data Mining',
        'domain': 'AI',
        'year': 2023,
        'author': 'John Smith',
        'publicationType': 'Conference',
    })
    client.post('/add', json={
        'title': 'Big Data Systems',
        'domain': 'AI',
        'year': 2024,
        'author': 'Mary Jones',
        'publicationType': 'Conference',
    })

    response = client.get('/api/domain-distribution')
    assert response.status_code == 200
    payload = response.get_json()
    assert any(item['domain'] == 'AI' and item['count'] == 2 for item in payload)
