import hashlib
import hmac
import re
from werkzeug.security import generate_password_hash, check_password_hash
from database import db
from domain import utc_now


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default="user")
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        from serializers import user_dict
        return user_dict(self)

    def set_password(self, password):
        self.password = generate_password_hash(password, method="scrypt")

    def check_password(self, candidate):
        if not isinstance(candidate, str):
            return False
        if re.fullmatch(r"[a-f0-9]{32}", self.password or ""):
            # Legacy verification only: upgrade after successful login.
            valid = hmac.compare_digest(self.password, hashlib.md5(candidate.encode(), usedforsecurity=False).hexdigest())
            if valid:
                self.set_password(candidate)
            return valid
        return check_password_hash(self.password, candidate)

    def authentication_stamp(self):
        return hashlib.sha256(self.password.encode()).hexdigest()

    def is_admin(self):
        return self.role == "admin"
