import pytest

from app import Research, create_app, db

EDITOR_TOKEN = 'test-editor-token-0123456789abcdef'
EDITOR_HEADERS = {'Authorization': f'Bearer {EDITOR_TOKEN}'}


@pytest.fixture()
def app():
    test_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite://',
        'EDITOR_API_TOKEN': EDITOR_TOKEN,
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
    response = client.post(
        '/add',
        headers=EDITOR_HEADERS,
        json={
            'title': 'AI in Healthcare',
            'domain': 'Machine Learning',
            'year': 2024,
            'author': 'Jane Doe',
            'publicationType': 'Journal',
        },
    )
    assert response.status_code == 302

    search_response = client.get('/api/research?author=Jane')
    assert search_response.status_code == 200
    payload = search_response.get_json()
    assert len(payload) == 1
    assert payload[0]['title'] == 'AI in Healthcare'


def test_domain_distribution_endpoint(client):
    client.post(
        '/add',
        headers=EDITOR_HEADERS,
        json={
            'title': 'Data Mining',
            'domain': 'AI',
            'year': 2023,
            'author': 'John Smith',
            'publicationType': 'Conference',
        },
    )
    client.post(
        '/add',
        headers=EDITOR_HEADERS,
        json={
            'title': 'Big Data Systems',
            'domain': 'AI',
            'year': 2024,
            'author': 'Mary Jones',
            'publicationType': 'Conference',
        },
    )

    response = client.get('/api/domain-distribution')
    assert response.status_code == 200
    payload = response.get_json()
    assert any(item['domain'] == 'AI' and item['count'] == 2 for item in payload)


@pytest.mark.parametrize(
    ('headers', 'expected_status'),
    [
        ({}, 401),
        ({'Authorization': 'Bearer wrong-editor-token-0123456789abcdef'}, 401),
    ],
)
def test_add_rejects_missing_or_invalid_editor_token(client, headers, expected_status):
    response = client.post('/add', headers=headers, json={
        'title': 'Unauthorized',
        'domain': 'AI',
        'year': 2024,
        'author': 'Unknown',
        'publicationType': 'Journal',
    })

    assert response.status_code == expected_status
    assert Research.query.count() == 0


@pytest.mark.parametrize('configured_token', [None, 'short'])
def test_mutation_returns_service_unavailable_without_strong_configured_token(configured_token):
    app_without_token = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite://',
        'EDITOR_API_TOKEN': configured_token,
    })
    with app_without_token.test_client() as test_client:
        response = test_client.post('/delete', headers=EDITOR_HEADERS, json={'id': 1})

    assert response.status_code == 503


def test_cors_rejects_unconfigured_origins(client):
    response = client.options('/add', headers={
        'Origin': 'https://untrusted.example',
        'Access-Control-Request-Method': 'POST',
        'Access-Control-Request-Headers': 'authorization,content-type',
    })

    assert response.status_code == 200
    assert 'Access-Control-Allow-Origin' not in response.headers


def test_edit_and_delete_require_editor_token(client):
    create_response = client.post('/add', headers=EDITOR_HEADERS, json={
        'title': 'Original title',
        'domain': 'AI',
        'year': 2024,
        'author': 'Jane Doe',
        'publicationType': 'Journal',
    })
    assert create_response.status_code == 302
    research_id = Research.query.first().id

    denied_edit = client.post('/edit', json={'id': research_id, 'title': 'Changed'})
    denied_delete = client.post('/delete', json={'id': research_id})
    assert denied_edit.status_code == 401
    assert denied_delete.status_code == 401
    assert Research.query.count() == 1
    assert Research.query.first().title == 'Original title'

    authorized_edit = client.post(
        '/edit',
        headers=EDITOR_HEADERS,
        json={'id': research_id, 'title': 'Changed'},
    )
    assert authorized_edit.status_code == 302
    assert Research.query.first().title == 'Changed'

    authorized_delete = client.post(
        '/delete',
        headers=EDITOR_HEADERS,
        json={'id': research_id},
    )
    assert authorized_delete.status_code == 302
    assert Research.query.count() == 0
