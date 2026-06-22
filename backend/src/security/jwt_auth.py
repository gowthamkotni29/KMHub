import jwt
import hashlib
from datetime import timedelta,datetime
from jwt import InvalidTokenError,ExpiredSignatureError
from fastapi.encoders import jsonable_encoder


def hash_password(password: str) -> str:
    try:
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        return hashed_password
    except Exception as e:
        raise Exception(e)
    
def validate_password(plain_password: str, stored_hashed_password: str) -> bool:
    try:
        hashed_input_password = hashlib.sha256(
            plain_password.encode()
        ).hexdigest()

        return hashed_input_password == stored_hashed_password

    except Exception as e:
        raise Exception(e)\
        
def create_access_token(data : dict , algorithm = "HS256"):
    try:

        to_encode = jsonable_encoder(data)

        secret_key ="ThisIsASecretKey"*3

        expiry = datetime.now() + timedelta(minutes=10)

        to_encode["exp"] = expiry

        print(to_encode)

        access_token = jwt.encode(
            payload=to_encode,
            algorithm=algorithm,
            key=secret_key
            )
        
        return access_token
    
    except Exception as e:
        print(e)

def decode_access_token(access_token : str):

    try :

        secret_key = "ThisIsASecretKey" * 3

        decoded_claims = jwt.decode(
            jwt=access_token,
            key=secret_key,
            algorithms=["HS256"]
        )

        return decoded_claims
    
    except Exception as e:
        print(e)


def validate_token(token : str):
    try:
        decoded_claims = decode_access_token(access_token=token)

        return {
            "valid":True,
            "payload":decoded_claims
        }
    
    except InvalidTokenError as e:
        return {
            "valid": False,
            "message": "Invalid Token"
        }
    
    except ExpiredSignatureError:

        return {
            "valid": False,
            "message": "Token Expired"
        }

def get_current_user(token: str):

    payload = validate_token(token)

    if not payload["valid"]:
        return None

    return payload["payload"].get("subject")  



    

