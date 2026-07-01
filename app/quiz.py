import sqlite3
import json
QUIZ_DATA = [
    {
        "id": 1,
        "type": "M",
        "title": "Сопоставьте модель автомобиля с её производителем (productVendor).",
        "tasks": [
            {"question": "1969 Harley Davidson Ultimate Chopper", "answer": "Min Lin Diecast"},
            {"question": "1952 Alpine Renault 1300", "answer": "Classic Metal Creations"},
            {"question": "1996 Moto Guzzi 1100i", "answer": "Highway 66 Mini Classics"},
            {"question": "2003 Harley-Davidson Eagle Drag Bike", "answer": "Red Start Diecast"},
        ]
    },
    {
        "id": 2,
        "type": "M",
        "title": "Сопоставьте модель с её типом (productLine).",
        "tasks": [
            {"question": "1969 Harley Davidson Ultimate Chopper", "answer": "Motorcycles"},
            {"question": "1952 Alpine Renault 1300", "answer": "Classic Cars"},
            {"question": "1958 Setra Bus", "answer": "Trucks and Buses"},
            {"question": "1937 Lincoln Berline", "answer": "Vintage Cars"},
        ]
    },
    {
        "id": 3,
        "type": "S",
        "title": "Расположите модели по возрастанию цены MSRP (от самой дешёвой к самой дорогой).",
        "tasks": [
            {"question": "1969 Harley Davidson Ultimate Chopper (MSRP 95.7)", "answer": "1"},
            {"question": "1996 Moto Guzzi 1100i (MSRP 118.94)", "answer": "2"},
            {"question": "1972 Alfa Romeo GTA (MSRP 136)", "answer": "3"},
            {"question": "2001 Ferrari Enzo (MSRP 207.8)", "answer": "4"},
            {"question": "1952 Alpine Renault 1300 (MSRP 214.3)", "answer": "5"},
        ]
    },
    {
        "id": 4,
        "type": "SC",
        "title": "Какая из перечисленных моделей имеет самую высокую цену MSRP?",
        "tasks": [
            {"question": "1969 Harley Davidson Ultimate Chopper", "answer": "0"},
            {"question": "2001 Ferrari Enzo", "answer": "0"},
            {"question": "2003 Harley-Davidson Eagle Drag Bike", "answer": "0"},
            {"question": "1952 Alpine Renault 1300", "answer": "1"},
        ]
    },
    {
        "id": 5,
        "type": "MC",
        "title": "Какие из этих моделей относятся к категории «Classic Cars»?",
        "tasks": [
            {"question": "1952 Alpine Renault 1300", "answer": "1"},
            {"question": "1972 Alfa Romeo GTA", "answer": "1"},
            {"question": "1968 Ford Mustang", "answer": "1"},
            {"question": "2002 Suzuki XREO", "answer": "0"},
            {"question": "1969 Ford Falcon", "answer": "0"},
        ]
    },
    {
        "id": 6,
        "type": "S",
        "title": "Отсортируйте модели по убыванию количества на складе (quantityInStock): от наибольшего остатка к наименьшему.",
        "tasks": [
            {"question": "2002 Suzuki XREO (9997 шт.)", "answer": "1"},
            {"question": "1969 Harley Davidson Ultimate Chopper (7933 шт.)", "answer": "2"},
            {"question": "1952 Alpine Renault 1300 (7305 шт.)", "answer": "3"},
            {"question": "1962 Lancia Delta 16V (6791 шт.)", "answer": "4"},
            {"question": "1996 Moto Guzzi 1100i (6625 шт.)", "answer": "5"},
        ]
    }
]


def create_tables(conn):
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS tasks")
    cursor.execute("DROP TABLE IF EXISTS quizzes")
    
    cursor.execute("""
        CREATE TABLE quizzes (
            id INTEGER PRIMARY KEY,
            type TEXT NOT NULL,
            title TEXT NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id INTEGER NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            options TEXT,           -- можно хранить JSON-массив, но пока NULL
            sort_order INTEGER NOT NULL,
            FOREIGN KEY (quiz_id) REFERENCES quizzes(id) ON DELETE CASCADE
        )
    """)
    conn.commit()


def insert_data(conn):
    cursor = conn.cursor()
    
    for quiz in QUIZ_DATA:
        cursor.execute(
            "INSERT INTO quizzes (id, type, title) VALUES (?, ?, ?)",
            (quiz["id"], quiz["type"], quiz["title"])
        )
        

        for idx, task in enumerate(quiz["tasks"], start=1):
            cursor.execute(
                """INSERT INTO tasks 
                   (quiz_id, question, answer, options, sort_order) 
                   VALUES (?, ?, ?, ?, ?)""",
                (quiz["id"], task["question"], task["answer"], None, idx)
            )
    
    conn.commit()
    print("готовченко")


def main():
    db_path = "../instance/structure.sqlite"   
    
    conn = sqlite3.connect(db_path)
    try:
        create_tables(conn)
        insert_data(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()