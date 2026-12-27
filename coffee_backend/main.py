from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from schemas import CoffeeItemCreate, TokenOut, UserCreate, UserOut
from security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

app = FastAPI(title="Coffee Shop API")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# مخزن مؤقت للتجربة السريعة
users_db: dict[str, dict] = {}
menu_db: dict[int, dict] = {
    1: {"id": 1, "name": "Espresso", "price": 12.0}
}
user_id_counter = 1
menu_id_counter = 2


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    email = decode_access_token(token)
    if not email or email not in users_db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return users_db[email]


@app.post("/auth/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def signup(payload: UserCreate):
    global user_id_counter
    if payload.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = {
        "id": user_id_counter,
        "email": payload.email,
        "password_hash": hash_password(payload.password),
    }
    users_db[payload.email] = user
    user_id_counter += 1
    return {"id": user["id"], "email": user["email"]}


@app.post("/auth/login", response_model=TokenOut)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    token = create_access_token(subject=user["email"])
    return {"access_token": token, "token_type": "bearer"}


@app.get("/menu")
def list_menu():
    return list(menu_db.values())


@app.post("/menu", status_code=status.HTTP_201_CREATED)
def create_menu_item(item: CoffeeItemCreate, _current_user: dict = Depends(get_current_user)):
    global menu_id_counter
    new_item = {"id": menu_id_counter, "name": item.name, "price": item.price}
    menu_db[menu_id_counter] = new_item
    menu_id_counter += 1
    return new_item


@app.delete("/menu/{item_id}")
def delete_menu_item(item_id: int, _current_user: dict = Depends(get_current_user)):
    if item_id not in menu_db:
        raise HTTPException(status_code=404, detail="Item not found")
    deleted = menu_db.pop(item_id)
    return {"deleted": deleted}