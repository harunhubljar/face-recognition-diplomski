"""
Konfiguracija za Face Recognition aplikaciju
"""
import os

class Config:
    # Secret key za Flask sesije
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'diplomski-face-recognition-2024'

    # Upload folder konfiguracija
    UPLOAD_FOLDER = 'uploads'
    KNOWN_FACES_FOLDER = 'known_faces'
    RESULTS_FOLDER = 'static/results'

    # Maksimalna veličina fajla (16MB)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    # Dozvoljene ekstenzije
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}

    # Face recognition parametri
    TOLERANCE = 0.65  # Niže = strožije (0.65 = minimum 35% confidence)
    MODEL = 'hog'    # 'hog' ili 'cnn' (cnn je tačniji ali sporiji)

    # Video processing
    FRAME_SKIP = 5   # Procesira svaki N-ti frame (za brže procesiranje)

    # Image enhancement parametri
    SHARPNESS = 1.0   # 1.0 = originalna oštrina
    BRIGHTNESS = 1.0  # 1.0 = originalna svjetlina
    CONTRAST = 1.0    # 1.0 = originalni kontrast

    # App settings
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 5000
