from app.extensions import db 
from sqlalchemy import Numeric, TypeDecorator



class Customers(db.Model, ):
    __tablename__ = 'customers'
    customerNumber = db.Column(db.Integer, primary_key=True)
    customerName = db.Column(db.String(100))

    orders = db.relationship("Orders", cascade='all, delete', back_populates='customer')


class Warehouses(db.Model): 
    __tablename__ = 'warehouses'
    warehouseCode = db.Column(db.String(50), primary_key=True)
    warehouseName = db.Column(db.String(100))
    warehousePctCap = db.Column(db.Integer)
    
    products = db.relationship("Products", back_populates='warehouses')



class Products(db.Model):
    __tablename__ = 'products'
    productCode = db.Column(db.String(50), primary_key=True)
    productName = db.Column(db.String(100))
    productLine = db.Column(db.String(50))
    productScale = db.Column(db.String(10))
    productVendor = db.Column(db.String(100))
    productDescription = db.Column(db.Text)
    quantityInStock = db.Column(db.Integer)
    warehouseCode = db.Column(db.String(50), db.ForeignKey('warehouses.warehouseCode'))
    buyPrice = db.Column(db.String(50))
    MSRP = db.Column(db.String(50))
    
    orderdetails = db.relationship("OrdersDetail", cascade='all, delete', back_populates='products')
    warehouses = db.relationship("Warehouses", back_populates='products')
    

class Orders(db.Model):
    __tablename__ = 'orders'
    orderNumber = db.Column(db.Integer, primary_key=True)
    orderDate = db.Column(db.Date)
    requiredDate = db.Column(db.Date)
    shippedDate = db.Column(db.Date)
    status = db.Column(db.String(200))
    comments = db.Column(db.Text)
    customerNumber = db.Column(db.Integer, db.ForeignKey('customers.customerNumber'))

    customer = db.relationship("Customers", back_populates="orders")
    orderDet = db.relationship("OrdersDetail", cascade='all, delete', back_populates='order')





class OrdersDetail(db.Model):
    __tablename__ = 'orderdetails'
    orderNumber = db.Column(db.Integer, db.ForeignKey('orders.orderNumber'), primary_key=True)
    productCode = db.Column(db.String(50), db.ForeignKey('products.productCode'), primary_key=True)
    quantityOrdered = db.Column(db.Integer)
    priceEach = db.Column(db.Numeric(10, 2))
    orderLineNumber = db.Column(db.Integer)

    order = db.relationship("Orders", back_populates='orderDet')
    products = db.relationship("Products", back_populates='orderdetails')






class Quiz(db.Model):
    __tablename__ = 'quizzes'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(10), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    
    tasks = db.relationship('Task', back_populates='quiz', cascade='all, delete', order_by='Task.sort_order')

class Task(db.Model):
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    options = db.Column(db.Text) 
    sort_order = db.Column(db.Integer, nullable=False)
    
    quiz = db.relationship('Quiz', back_populates='tasks')