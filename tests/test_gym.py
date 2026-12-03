from pathlib import Path
import sys
from datetime import datetime, timedelta, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from flask.testing import FlaskClient
import pytest
from app import create_app, db
from app.models import Enrollment, WorkoutSession


@pytest.fixture
def client():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
    })
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def test_index_and_docs_are_available(client: FlaskClient):
    index = client.get('/')
    docs = client.get('/docs')

    assert index.status_code == 200
    assert index.get_json()["documentation"] == "/docs"
    assert docs.status_code == 200


def test_register(client: FlaskClient):
    res = client.post('/register', json={
        "username": "student1",
        "password": "1234567",
        "role": "student"
    })
    assert res.status_code == 201


def test_login_creates_student_session(client: FlaskClient):
    client.post('/register', json={
        "username": "student1",
        "password": "1234567",
        "role": "student"
    })

    res = client.post('/login', json={"username": "student1", "password": "1234567"})

    assert res.status_code == 200
    payload = res.get_json()
    assert payload["user_id"] == 1
    assert payload["session_id"] is not None


def test_trainer_can_enroll_registered_student_by_name(client: FlaskClient):
    client.post('/register', json={
        "username": "student1",
        "password": "1234567",
        "role": "student"
    })
    client.post('/register', json={
        "username": "trainer1",
        "password": "1234567",
        "role": "trainer"
    })

    enrollment = client.post(
        '/enroll',
        json={"student_name": "student1", "trainer_name": "trainer1"}
    )
    assert enrollment.status_code == 200

    with client.application.app_context():
        assert Enrollment.query.filter_by(student_id=1, trainer_id=2).first() is not None


def test_active_users_endpoint(client: FlaskClient):
    client.post('/register', json={
        "username": "student1",
        "password": "1234567",
        "role": "student"
    })
    client.post('/login', json={"username": "student1", "password": "1234567"})

    res = client.get('/currently-login')
    assert res.status_code == 200
    payload = res.get_json()
    assert len(payload["currently_login"]) > 0
    assert payload["currently_login"][0]["username"] == "student1"


def test_enroll_rejects_invalid_names(client: FlaskClient):
    invalid_res = client.post('/enroll', json={"student_name": "ghost", "trainer_name": "trainer1"})
    assert invalid_res.status_code == 400


def test_logout_calculates_and_returns_session_duration(client: FlaskClient):
    client.post('/register', json={
        "username": "student1",
        "password": "1234567",
        "role": "student"
    })
    login = client.post('/login', json={"username": "student1", "password": "1234567"})
    payload = login.get_json()
    session_id = payload["session_id"]

    with client.application.app_context():
        session = db.session.get(WorkoutSession, session_id)
        session.login_time = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=2)
        db.session.commit()

    res = client.post('/logout', json={"username": "student1", "password": "1234567"})

    assert res.status_code == 200
    assert res.get_json()["duration"] == pytest.approx(2.0, abs=0.01)
