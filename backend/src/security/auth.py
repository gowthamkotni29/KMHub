from fastapi import Depends,APIRouter,HTTPException
from src.models import User
from src.schemas import UserCreate,LoginRequest
from src.utils.database import get_db
from .jwt_auth import hash_password,validate_password,create_access_token,decode_access_token
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

router = APIRouter(
    prefix="/auth",
    tags=["For Login and SignUp Purpose"]
)


@router.post("/signup")
def sign_up_user(user :UserCreate,db: Session = Depends(get_db)):
    try:
        password = user.password

        hashed_password = hash_password(password=password)

        user_details = User(
            email = user.email,
            username = user.full_name,
            hashed_password = hashed_password,
            is_active = True,
            created_at = datetime.now()
        )

        db.add(user_details)

        db.commit()

        db.refresh(user_details)

        return JSONResponse(status_code=200,content={
            "message": "User Created Successfully",
            "user_id": user_details.id
        })
    except Exception as e:
        return JSONResponse(status_code=500,content=str(e))
    
@router.get("/me")
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        decoded_data = decode_access_token(access_token=token)
        print(decoded_data)

        if not decoded_data:
            print("\nToken decoding failed")

            raise HTTPException(
                status_code=401,
                detail="Invalid or expired token"
            )

        email = decoded_data.get("email")

        print("\nExtracted Email:")
        print(email)

        if not email:
            print("\nEmail missing in token")

            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        user_details = (
            db.query(User)
            .filter(User.email == email)
            .first()
        )

        print("\nFetched User:")
        print(user_details)

        if not user_details:
            print("\nUser not found in DB")

            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        response_data = {
            "id": user_details.id,
            "full_name": user_details.username,
            "email": user_details.email
        }

        return response_data

    except Exception as e:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )
    
@router.post("/login")
def authenticate_user(request : LoginRequest,db: Session = Depends(get_db)):

    user_details = (
        db.query(User)
        .filter(User.email == request.email)
        .first()
    )
    if user_details:

        user_details_dict = {
            "full_name": user_details.username,
            "email": user_details.email
        }


    if not user_details :
        return JSONResponse(status_code=404,content="User not Found for given details")
    
    if validate_password(plain_password=request.password,stored_hashed_password=user_details.hashed_password):

        access_token = create_access_token(data=user_details_dict)

        return JSONResponse(status_code=200,content={"access_token":access_token,"token_type":"Bearer"})
    
    else :
        return JSONResponse(status_code=401,content="Invalid Password")
    
@router.get("/users")
def get_all_users(db: Session = Depends(get_db)):
    try:
        users = db.query(User).all()
        response = []
        for user in users:
            role = "User"
            if user.username == "Gowtham Kotni":
                role = "Admin"
            response.append({
                "id": user.id,
                "full_name": user.username,
                "email": user.email,
                "role": role
            })

        return response

    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch users"
        )

    

    
