class Config:
    DEBUG = False
    TESTING = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///structure.sqlite"

class DevelopmentConfig(Config):
    DEBUG = True
