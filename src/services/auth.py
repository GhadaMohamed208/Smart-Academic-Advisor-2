"""Sign-in. Students use open demo access; the administrator needs the configured password."""
import hmac, os, re, time
from ..database.db import Database

EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
MAX_FAILS, LOCK_SECONDS = 5, 15 * 60

class AuthError(Exception):
    pass

def display_name(email):
    local = email.split("@")[0]
    if local.isdigit():
        return f"Student {local}"
    return " ".join(w.capitalize() for w in re.split(r"[._\-+]+", local) if w) or "Student"

def ensure_profile(email, path=None):
    """Create a basic profile the first time an email is seen; never overwrite one."""
    db = Database(path)
    if not db.get(email):
        db.save({"student_id": email, "name": display_name(email), "program": "AI", "semester": 1,
                 "completed": [], "failed": [], "gpa": None, "preferences": ""})
    return db.get(email)

def demo_login(email, password, path=None):
    """Any well-formed email and any non-empty password. The password is neither stored nor checked."""
    email = (email or "").strip().lower()
    if not EMAIL.fullmatch(email):
        raise AuthError("Please enter an email address, for example name@example.com")
    if not password:
        raise AuthError("Please type any password.")
    ensure_profile(email, path)
    return email

_admin_failures = {"count": 0, "until": 0.0}

def admin_login(username, password, clock=time.time):
    if _admin_failures["until"] > clock():
        raise AuthError("Too many attempts. Please try again in 15 minutes.")
    user = os.environ.get("ADVISOR_ADMIN_USER", "admin")
    expected = os.environ.get("ADVISOR_ADMIN_PASSWORD", "")
    good = hmac.compare_digest(username.encode(), user.encode()) & hmac.compare_digest(password.encode(), expected.encode())
    if not expected or not good:
        _admin_failures["count"] += 1
        if _admin_failures["count"] >= MAX_FAILS:
            _admin_failures.update(count=0, until=clock() + LOCK_SECONDS)
        raise AuthError("Incorrect administrator name or password.")
    _admin_failures.update(count=0, until=0.0)
    return user
