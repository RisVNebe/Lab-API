from .models import models
from .extensions import db

def create():
    item = models('Небоскрёб')
    db.session.add(item)
    db.session.commit()


def read():
   query = models.query.all()
   print(query)

def __repr__(self):
        return f'\nid: {self.id}, Тип: {self.name}'

def update():
    (models.query.filter(models.name == 'Мост')
             .update({models.name: "Мосты"})
    )             
    db.session.commit()

    query = models.query.all()
    print(query)

def delete():
    models.query.filter(models.id == 9).delete()
     
    db.session.commit()

    query = models.query.all()
    print(query)
   