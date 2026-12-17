import os
import uuid
import shutil
from pathlib import Path
from fastapi import UploadFile

# Define storage directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent
STORAGE_DIR = BASE_DIR / "app" / "storage"
TEMP_DIR = STORAGE_DIR / "temp"

# Ensure directories exist
os.makedirs(TEMP_DIR, exist_ok=True)

class LocalStorage:
    @staticmethod
    async def save_upload_file(upload_file: UploadFile) -> str:
        """
        Saves an uploaded file to the temporary directory.
        Returns the absolute path to the saved file.
        """
        file_ext = os.path.splitext(upload_file.filename)[1] if upload_file.filename else ".jpg"
        unique_filename = f"{uuid.uuid4().hex}{file_ext}"
        file_path = TEMP_DIR / unique_filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
            
        return str(file_path)

    @staticmethod
    def get_temp_path(prefix: str = "out_", ext: str = ".png") -> str:
        """
        Returns a path for a temporary output file.
        """
        unique_filename = f"{prefix}{uuid.uuid4().hex}{ext}"
        return str(TEMP_DIR / unique_filename)

    @staticmethod
    def delete_file(file_path: str) -> None:
        """
        Deletes a file if it exists.
        """
        if os.path.exists(file_path):
            os.remove(file_path)
