from flask import Blueprint, render_template
from app.models.models import Products, Warehouses, Customers, Orders, OrdersDetail
import datetime
from .extensions import db
from sqlalchemy import cast, Float, Numeric, Integer

main = Blueprint('main', __name__)

@main.route('/')
def index():
        
    Q_first = ( 
            db.session.query( 
                Orders.orderNumber,
                Orders.customerNumber,
                Orders.status,
                Orders.orderDate,
                Customers.customerName,
            )
            .join(Customers)
            .filter(Orders.orderDate >= datetime.date(2003,7,1),
                    Orders.orderDate <= datetime.date(2003,9,1))
            .order_by(Orders.customerNumber.desc())
    )
    
    Q_temp = ( 
            db.session.query( 
                Orders.orderNumber,
                Orders.customerNumber,
                Orders.status,
                Orders.orderDate,
                Customers.customerName,
            )
            .join(Customers)
            .filter(Orders.orderDate >= datetime.date(2003,7,1),
                    Orders.orderDate <= datetime.date(2003,9,1))
            .order_by(Orders.customerNumber.desc())
            .subquery()
    )
# price * 0.15
    Q_temp2= (
            db.session.query(
                Products.productLine,
                db.func.count(Products.productLine).label('count')
            )
            .group_by(Products.productLine)
            .order_by(db.func.count(Products.productLine).desc())
            .limit(1)
            .subquery()
    )


    Q_Second = (
            db.session.query(
                Warehouses.warehouseCode,
                Warehouses.warehouseName,
                db.func.sum(Products.buyPrice* 0.15).label('total_price')
                
            )
            .join(Products)
            .group_by(Warehouses.warehouseCode, Warehouses.warehouseName)  # группируем по складам
    )


    Q_Third = (
            db.session.query(
            Products.productLine,
            db.func.max(cast(Products.buyPrice, Float)).label('max_price'),
            db.func.min(cast(Products.buyPrice, Float)).label('min_price')
        )
        .group_by(Products.productLine)
      #  .order_by(db.func.max(Products.buyPrice).desc())
    )


    Q_Firth = (
                db.session.query(
                    Orders.orderNumber,
                    Orders.orderDate,
                    db.func.sum(cast(OrdersDetail.priceEach, Float) * cast(OrdersDetail.quantityOrdered, Integer) ).label('SumOrder')
                )
                .join(OrdersDetail, Orders.orderNumber == OrdersDetail.orderNumber)
                .filter(Orders.orderDate >= datetime.date(2003,2,11),
                    Orders.orderDate <= datetime.date(2003,2,24))
                .group_by(Orders.orderNumber, Orders.orderDate)
                .having(db.func.count(OrdersDetail.productCode) >= 3)
    )
#вывести самую популярную линейку продуктов которую чаще всего покупали
    Q_Fifth = (
                db.session.query(
                    Q_temp.c.customerName,
					Q_temp.c.orderDate
                )
                .filter(Q_temp.c.orderDate >= datetime.date(2003,8,1),
                    Q_temp.c.orderDate <= datetime.date(2003,8,10))
    )


    Q_Fifth2 = (

            db.session.query(
                Products.productCode,
                Products.productLine,
                db.func.max(cast(Products.buyPrice, Float)).label('max_price'),
            )
            .filter(Products.productLine == Q_temp2.c.productLine)
            .group_by(Products.productLine, Products.productCode)
            .order_by(Products.buyPrice)

    )

    return render_template(
            'index.html',
            Q_first_head=Q_first.statement.columns.keys(),
            Q_first_body=Q_first.all(),
            Q_Second_head= Q_Second.statement.columns.keys(),
            Q_Second_body= Q_Second.all(),
            Q_Third_head= Q_Third.statement.columns.keys(),
            Q_Third_body= Q_Third.all(),
            Q_Firth_head= Q_Firth.statement.columns.keys(),
            Q_Firth_body= Q_Firth.all(),
            Q_Fifth2_head = Q_Fifth2.statement.columns.keys(),
            Q_Fifth2_body = Q_Fifth2.all(),
        #    Q_temp2_head= ['pupu', 'kaka'],
        #    Q_temp2_body= Q_temp2.all(),
            )