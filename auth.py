# auth.py
import jwt
import requests
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db, User

AUTH0_DOMAIN = "dev-cdgzfsoxo7l8e31j.us.auth0.com"
API_AUDIENCE = "https://seu-audience-aqui"  # ⚠️ troque pelo seu audience
ALGORITHMS = ["RS256"]

security = HTTPBearer()


def get_jwks():
    url = f"https://{AUTH0_DOMAIN}/.well-known/jwks.json"
    return requests.get(url).json()


def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    token = credentials.credentials
    jwks = get_jwks()

    try:
        unverified_header = jwt.get_unverified_header(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Token malformado")

    rsa_key = {}
    for key in jwks["keys"]:
        if key["kid"] == unverified_header.get("kid"):
            rsa_key = {
                "kty": key["kty"],
                "kid": key["kid"],
                "use": key["use"],
                "n": key["n"],
                "e": key["e"],
            }
            break

    if not rsa_key:
        raise HTTPException(status_code=401, detail="Chave pública não encontrada")

    try:
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=ALGORITHMS,
            audience=API_AUDIENCE,
            issuer=f"https://{AUTH0_DOMAIN}/"
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expirado")
    except jwt.JWTClaimsError:
        raise HTTPException(status_code=401, detail="Claims inválidos")
    except Exception:
        raise HTTPException(status_code=401, detail="Token inválido")


def get_current_user(
    payload: dict = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Busca ou cria o usuário no banco com base no token Auth0."""
    auth0_id = payload.get("sub")
    email = payload.get("email", "")
    name = payload.get("name", "")

    user = db.query(User).filter(User.auth0_id == auth0_id).first()

    if not user:
        user = User(auth0_id=auth0_id, email=email, name=name)
        db.add(user)
        db.commit()
        db.refresh(user)

    return user


def require_admin(user: User = Depends(get_current_user)):
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Acesso restrito a admins")
    return user
