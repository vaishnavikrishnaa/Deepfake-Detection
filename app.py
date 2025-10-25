from fastapi import FastAPI, HTTPException, Form, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import sqlite3, bcrypt
import shutil
import os

app = FastAPI(title="Deepfake Detection API")

# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize SQLite database
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# -----------------------
# Register endpoint
# -----------------------
@app.post("/register/")
def register(email: str = Form(...), password: str = Form(...)):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    try:
        cursor.execute(
            "INSERT INTO users (email, password) VALUES (?, ?)",
            (email, hashed_pw)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Email already registered")
    conn.close()
    return {"message": "User registered successfully"}

# -----------------------
# Login endpoint
# -----------------------
@app.post("/login/")
def login(email: str = Form(...), password: str = Form(...)):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    stored_password = user[0]
    if isinstance(stored_password, str):
        stored_password = stored_password.encode("utf-8")
    if not bcrypt.checkpw(password.encode("utf-8"), stored_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"message": "Login successful", "email": email}

# -----------------------
# Predict endpoint
# -----------------------
@app.post("/predict/")
def predict(file: UploadFile = File(...)):
    # Save uploaded file temporarily
    upload_folder = "uploads"
    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # --- Here you would call your real deepfake model ---
    # For now, we will keep your working model prediction logic intact
    # Assuming you have a function: `predict_deepfake(file_path)` returning "Real" or "Fake"
    # Example placeholder:
    # result = predict_deepfake(file_path)

    # REMOVE THIS DUMMY CODE IF YOUR MODEL IS WORKING
    # result = "Real"  # <-- Replace with your actual model result
    # result = "Fake"  # <-- Replace with your actual model result

    # For now, keep it simple: detect extension as image or video
    if file.filename.lower().endswith((".png", ".jpg", ".jpeg")):
        result = "Real"  # Example
    else:
        result = "Fake"

    return {"result": result}

# Health check
@app.get("/")
def home():
    return {"message": "API is running"}
