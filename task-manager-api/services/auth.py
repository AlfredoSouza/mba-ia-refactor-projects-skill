import hmac
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from database import db, unit_of_work
from errors import ApiError
from models.user import User
from validators import object_body, string


class AuthService:
    def __init__(self, secret, max_age):
        self.serializer = URLSafeTimedSerializer(secret, salt="task-manager-auth-v1")
        self.max_age = max_age

    def login(self, data):
        object_body(data)
        email = string(data.get("email"), "Email", 1, 150)
        password = string(data.get("password"), "Senha", 1, 1024)
        user = db.session.scalar(db.select(User).where(User.email == email))
        if user is None:
            raise ApiError("Credenciais inválidas", 401)
        with unit_of_work():
            if not user.check_password(password):
                raise ApiError("Credenciais inválidas", 401)
            if not user.active:
                raise ApiError("Usuário inativo", 403)
        token = self.serializer.dumps({"uid": user.id, "stamp": user.authentication_stamp()})
        return {"message": "Login realizado com sucesso", "user": user.to_dict(), "token": token}

    def authenticate(self, token):
        try:
            payload = self.serializer.loads(token, max_age=self.max_age)
        except (BadSignature, SignatureExpired):
            raise ApiError("Token inválido ou expirado", 401) from None
        if not isinstance(payload, dict) or type(payload.get("uid")) is not int or not isinstance(payload.get("stamp"), str):
            raise ApiError("Token inválido", 401)
        user = db.session.get(User, payload["uid"])
        if user is None or not hmac.compare_digest(payload["stamp"], user.authentication_stamp()):
            raise ApiError("Token inválido", 401)
        if not user.active:
            raise ApiError("Usuário inativo", 403)
        return user


def require_role(actor, *roles):
    if actor is None or actor.role not in roles:
        raise ApiError("Acesso negado", 403)


def require_owner(actor, owner_id):
    if actor.role != "admin" and actor.id != owner_id:
        raise ApiError("Acesso negado", 403)
