from flask import Flask
from .config import DevelopmentConfig
from .extensions import db
from app.models.models import Products, Warehouses, Customers, Orders, OrdersDetail
#from .query import query
# Импортируем маршруты
from app.views import main
from app.routes.title import api_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)

    db.init_app(app)

    

#    with app.app_context():
#        db.create_all()

    app.app_context().push()
#    if TypeBuilding.query.count()==0:
#        create()
#      country_upload()
 #       city_upload()
  #      building_upload()
   # query()
    # Регистрация Blueprint-ов
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(main)

    return app
