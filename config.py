"""
Configuration settings for Agentic AI Data Analyst
"""
import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'agentic-ai-dev-key-2024')
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    DEBUG = True
