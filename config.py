import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Load environment variables from .env
load_dotenv(os.path.join(BASE_DIR, ".env"))

RESUME_FOLDER = r"E:\CareerConnect_Uploads"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is missing from the .env file")

    DATABASE_PATH = os.path.join(
        BASE_DIR,
        "instance",
        "careerconnect.db"
    )

    UPLOAD_FOLDER = RESUME_FOLDER
    RESUME_UPLOAD_FOLDER = RESUME_FOLDER

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    ALLOWED_EXTENSIONS = {"pdf"}