from fastapi import FastAPI, Depends, HTTPException, status, File, UploadFile, Form
import zipfile
import io
import os
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional
from app.auth import authenticate_user, create_access_token
from app.agents import run_vapt_scan
import uuid

app = FastAPI(title="NVIDIA DGX Spark VAPT Agent API", version="1.0")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

class Token(BaseModel):
    access_token: str
    token_type: str

class VAPTRequest(BaseModel):
    context: str # e.g., "React frontend component"
    code_snippet: str

class VAPTResponse(BaseModel):
    scan_id: str
    report: str

def get_current_user(token: str = Depends(oauth2_scheme)):
    # Note: In production, verify the JWT properly using python-jose
    if not token:
        raise HTTPException(status_code=401, detail="Invalid auth credentials")
    return {"token": token}

@app.post("/login", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect Active Directory username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/vapt/scan", response_model=VAPTResponse)
async def perform_vapt_scan(
    context: str = Form(...),
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Submit a zipped repository. Unzips in memory and returns VAPT report.
    """
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Only .zip files are allowed")

    scan_id = str(uuid.uuid4())
    
    try:
        # Read the uploaded zip file into memory
        contents = await file.read()
        zip_file = zipfile.ZipFile(io.BytesIO(contents))
        
        compiled_code = ""
        # Iterate through files in zip, ignoring standard junk
        ignore_dirs = ['node_modules/', '.git/', 'venv/', '__pycache__/']
        
        for name in zip_file.namelist():
            # Skip directories or ignored paths
            if name.endswith('/') or any(name.startswith(d) or f"/{d}" in name for d in ignore_dirs):
                continue
            # Optionally filter by typical source extensions
            if not name.endswith(('.py', '.js', '.ts', '.html', '.css', '.java', '.go', '.cpp', '.c', '.h', '.rs')):
                continue
                
            with zip_file.open(name) as f:
                try:
                    file_text = f.read().decode('utf-8')
                    compiled_code += f"\n\n--- FILE: {name} ---\n{file_text}"
                except UnicodeDecodeError:
                    continue # Skip binary files that don't decode to UTF-8
                    
        if not compiled_code:
            raise HTTPException(status_code=400, detail="No readable source code found in zip")

        # Kick off the multi-agent workflow
        report = run_vapt_scan(compiled_code, context)
        return {"scan_id": scan_id, "report": report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent workflow failed: {str(e)}")

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Mount the static frontend interface
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def serve_frontend():
    return FileResponse("frontend/index.html")
