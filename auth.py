import re
import hashlib
import secrets
import string

# Global in-memory user store (for demo/testing)
users = {}

def validate_email(email):
    """White Box: Regex pattern matching, true/false branches."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        if email in users:  # Duplicate check branch
            return False, "Email already registered"
        return True, "Valid"
    return False, "Invalid email format"

def validate_password(password):
    """White Box: Length check, char loop, conditions (alphanum + special)."""
    if len(password) < 8:
        return False, "Password too short (min 8)"
    has_alpha = False
    has_digit = False
    has_special = False
    special_chars = set("!@#$%^&*")
    for char in password:  # Loop testing
        if char.isalpha():
            has_alpha = True
        elif char.isdigit():
            has_digit = True
        elif char in special_chars:
            has_special = True
    if not (has_alpha and has_digit and has_special):
        return False, "Must have alpha, digit, special char"
    return True, "Valid password"

def validate_mobile(mobile):
    """White Box: Len==10, all digits check (loop)."""
    if len(mobile) != 10:
        return False, "Mobile must be 10 digits"
    if not mobile.isdigit():
        return False, "Mobile must be digits only"
    return True, "Valid mobile"

def hash_password(password):
    """Security layer: SHA256 hash."""
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(email, password, mobile):
    """Registration: All validations (path coverage)."""
    is_valid_email, email_msg = validate_email(email)
    if not is_valid_email:
        return False, email_msg
    is_valid_pass, pass_msg = validate_password(password)
    if not is_valid_pass:
        return False, pass_msg
    is_valid_mobile, mobile_msg = validate_mobile(mobile)
    if not is_valid_mobile:
        return False, mobile_msg
    hashed_pass = hash_password(password)
    users[email] = {'password': hashed_pass, 'mobile': mobile}
    return True, "User registered successfully"

def authenticate_user(email, password):
    """Login: Lookup + hash compare paths."""
    if email not in users:
        return False, "Email not found"
    hashed_input = hash_password(password)
    if users[email]['password'] == hashed_input:
        return True, "Login successful"
    return False, "Invalid password"

def generate_recovery_code():
    """Password recovery: Random code gen."""
    return ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(6))

def request_password_recovery(email):
    """Recovery: Exists? Gen code path."""
    if email not in users:
        return False, "Email not found"
    code = generate_recovery_code()
    # In real: send email/SMS
    print(f"Recovery code for {email}: {code}")  # Demo
    return True, f"Code sent: {code}"

