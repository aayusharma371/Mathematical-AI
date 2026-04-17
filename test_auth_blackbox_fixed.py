import pytest
import json
from app import app

@pytest.fixture
def client():
    app.testing = True
    with app.test_client() as client:
        yield client

class TestAuthBlackBox:
    def test_register_missing_fields(self, client):
        """Black Box: Missing fields -> 400."""
        rv = client.post('/register', json={})
        assert rv.status_code == 400
        data = json.loads(rv.data)
        assert data['message'] == 'All fields required'

    def test_register_invalid_email(self, client):
        """Black Box: Invalid email format."""  
        rv = client.post('/register', json={'email': 'invalid', 'password': 'Test12!', 'mobile': '1234567890'})
        assert rv.status_code == 200
        data = json.loads(rv.data)
        assert not data['success']
        assert 'Invalid email format' in data['message']

    def test_register_short_password(self, client):
        """Black Box: Pwd boundary <8.""" 
        rv = client.post('/register', json={'email': 'test@example.com', 'password': 'short', 'mobile': '1234567890'})
        data = json.loads(rv.data)
        assert not data['success']
        assert 'Password too short' in data['message']

    def test_register_weak_password(self, client):
        """Black Box: No special/digit/alpha.""" 
        rv = client.post('/register', json={'email': 'test2@example.com', 'password': 'aaaaaaaa', 'mobile': '1234567890'})
        data = json.loads(rv.data)
        assert not data['success']
        assert 'Must have alpha, digit, special char' in data['message']

    def test_register_invalid_mobile(self, client):
        """Black Box: Mobile boundary.""" 
        rv = client.post('/register', json={'email': 'test3@example.com', 'password': 'Test12!ab', 'mobile': '12345678'})
        data = json.loads(rv.data)
        assert not data['success']
        assert 'Mobile must be 10 digits' in data['message']

    def test_register_valid(self, client):
        """Black Box: Valid reg.""" 
        rv = client.post('/register', json={'email': 'user@example.com', 'password': 'Secure12!ab', 'mobile': '9876543210'})
        data = json.loads(rv.data)
        assert data['success']
        assert 'User registered successfully' in data['message']

    def test_register_duplicate_email(self, client):
        """Black Box: Dup after valid.""" 
        client.post('/register', json={'email': 'dup@example.com', 'password': 'Secure12!ab', 'mobile': '9876543210'})
        rv = client.post('/register', json={'email': 'dup@example.com', 'password': 'Other12!cd', 'mobile': '1111111111'})
        data = json.loads(rv.data)
        assert not data['success']
        assert 'Email already registered' in data['message']

    def test_login_missing_fields(self, client):
        """Black Box: Login missing.""" 
        rv = client.post('/login', json={})
        assert rv.status_code == 400

    def test_login_invalid_email(self, client):
        """Black Box: Nonexist email.""" 
        rv = client.post('/login', json={'email': 'noexist@example.com', 'password': 'pass'})
        data = json.loads(rv.data)
        assert not data['success']
        assert 'Email not found' in data['message']

    def test_login_wrong_password(self, client):
        """Black Box: Wrong pwd.""" 
        client.post('/register', json={'email': 'wrong@example.com', 'password': 'Correct12!', 'mobile': '1234567890'})
        rv = client.post('/login', json={'email': 'wrong@example.com', 'password': 'Wrong'})
        data = json.loads(rv.data)
        assert not data['success']
        assert 'Invalid password' in data['message']

    def test_login_valid(self, client):
        """Black Box: Valid login.""" 
        client.post('/register', json={'email': 'validlogin@example.com', 'password': 'Valid12!ab', 'mobile': '1234567890'})
        rv = client.post('/login', json={'email': 'validlogin@example.com', 'password': 'Valid12!ab'})
        data = json.loads(rv.data)
        assert data['success']
        assert 'Login successful' in data['message']

    def test_recover_missing_email(self, client):
        """Black Box: Recover missing.""" 
        rv = client.post('/recover', json={})
        assert rv.status_code == 400

    def test_recover_nonexistent(self, client):
        """Black Box: Nonexist recover.""" 
        rv = client.post('/recover', json={'email': 'ghost@example.com'})
        data = json.loads(rv.data)
        assert not data['success']
        assert 'Email not found' in data['message']

    def test_recover_valid(self, client):
        """Black Box: Valid recover.""" 
        # Use strong pwd for reg
        client.post('/register', json={'email': 'recover@example.com', 'password': 'Test12!Ab', 'mobile': '1234567890'})
        rv = client.post('/recover', json={'email': 'recover@example.com'})
        data = json.loads(rv.data)
        assert data['success']
        assert 'Code sent' in data['message']

