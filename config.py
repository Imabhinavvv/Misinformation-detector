import os


class Config:

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "postgresql://user:password@db:5432/misinformationdb")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MODEL_NAME = os.environ.get("MODEL_NAME", "distilbert-base-uncased-finetuned-sst-2-english")