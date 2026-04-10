from datetime import datetime, timedelta
from jose import JWTError, jwt
from ldap3 import Server, Connection, ALL
from app.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, AD_SERVER, AD_DOMAIN, LOCAL_ADMIN_USERNAME, LOCAL_ADMIN_PASSWORD

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def authenticate_user(username: str, password: str):
    # Secure Local Admin Override (Bypasses AD)
    if username == LOCAL_ADMIN_USERNAME and password == LOCAL_ADMIN_PASSWORD:
        return {"username": username, "role": "admin"}
        
    try:
        # Standard LDAP bind for Active Directory
        domain_user = f"{AD_DOMAIN}\\{username}"
        server = Server(AD_SERVER, get_info=ALL)
        conn = Connection(server, user=domain_user, password=password, auto_bind=True)
        # If auto_bind succeeds, the user is authenticated securely.
        conn.unbind()
        return {"username": username, "role": "developer"}
    except Exception as e:
        return False
