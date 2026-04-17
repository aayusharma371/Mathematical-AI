import pytest
from unittest.mock import patch
import auth

@pytest.fixture
def clear_users():
    auth.users.clear()

class TestAuthWhiteBox:
    def test_validate_email_invalid_format(self, clear_users):
        valid, msg = auth.validate_email('invalid')
        assert not valid
        assert 'Invalid email format' in msg

    def test_validate_email_valid_unique(self, clear_users):
        valid, msg = auth.validate_email('unique@test.com')
        assert valid

    def test_validate_email_duplicate(self, clear_users):
        auth.users['dup@test.com'] = {}
        valid, msg = auth.validate_email('dup@test.com')
        assert not valid
        assert 'Email already registered' in msg

    # Fix: Use len>=8 for cond tests
    def test_validate_password_too_short(self):
        valid, msg = auth.validate_password('short1!a')  # len8 but wait no, short6
        valid, msg = auth.validate_password('sh1!')  # <8
        assert not valid
        assert 'Password too short' in msg

    def test_validate_password_no_alpha(self):
        valid, msg = auth.validate_password('1234567!')  # len8, digit+special, no alpha
        assert not valid
        assert 'Must have alpha, digit, special char' in msg

    def test_validate_password_no_digit(self):
        valid, msg = auth.validate_password('abcdefg!')  # len8, alpha+special, no digit
        assert not valid
        assert 'Must have alpha, digit, special char' in msg

    def test_validate_password_no_special(self):
        valid, msg = auth.validate_password('abcdefg1')  # len8, alpha+digit, no special
        assert not valid
        assert 'Must have alpha, digit, special char' in msg

    def test_validate_password_valid_boundary(self):
        valid, msg = auth.validate_password('a1!bcdef')  # len8 + all
        assert valid

    def test_validate_password_loop_coverage(self):
        auth.validate_password('A1!b2c3d4e')  # multiple hits

    def test_validate_mobile_short(self):
        valid, msg = auth.validate_mobile('123')
        assert not valid
        assert 'Mobile must be 10 digits' in msg

    def test_validate_mobile_letters(self):
        valid, msg = auth.validate_mobile('123456789a')
        assert not valid
        assert 'Mobile must be digits only' in msg

    def test_validate_mobile_valid(self):
        valid, _ = auth.validate_mobile('9876543210')
        assert valid

    def test_hash_password(self):
        hash1 = auth.hash_password('test')
        hash2 = auth.hash_password('test')
        assert hash1 == hash2
        assert len(hash1) == 64

    # register paths
    def test_register_email_fail_path(self, clear_users):
        success, msg = auth.register_user('invalid', 'Valid1!ab', '1234567890')
        assert not success

    def test_register_password_fail_path(self, clear_users):
        success, msg = auth.register_user('testp@test.com', 'short', '1234567890')
        assert not success

    def test_register_mobile_fail_path(self, clear_users):
        success, msg = auth.register_user('testm@test.com', 'Valid1!ab', 'short')
        assert not success

    def test_register_full_success_path(self, clear_users):
        success, msg = auth.register_user('full@test.com', 'Valid12!ab', '1234567890')
        assert success
        assert 'full@test.com' in auth.users

    # auth paths
    def test_auth_not_exist(self, clear_users):
        success, msg = auth.authenticate_user('noexist@test.com', 'pass')
        assert not success

    def test_auth_wrong_password(self, clear_users):
        auth.register_user('wrongpwd@test.com', 'Valid12!ab', '1234567890')
        success, msg = auth.authenticate_user('wrongpwd@test.com', 'wrongpwd')
        assert not success

    def test_auth_success(self, clear_users):
        auth.register_user('goodauth@test.com', 'Valid12!ab', '1234567890')
        success, msg = auth.authenticate_user('goodauth@test.com', 'Valid12!ab')
        assert success

    # recovery
    def test_recovery_not_exist(self, clear_users):
        success, msg = auth.request_password_recovery('no@test.com')
        assert not success

    def test_recovery_success(self, clear_users):
        auth.register_user('recov@test.com', 'Valid12!ab', '1234567890')  # Valid pwd len12
        success, msg = auth.request_password_recovery('recov@test.com')
        assert success
        assert 'Code sent' in msg

