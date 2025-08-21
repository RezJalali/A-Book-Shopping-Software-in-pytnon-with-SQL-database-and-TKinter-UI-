import sqlite3
from datetime import datetime

class Database:
    def __init__(self,db):
        self.conn =sqlite3.connect(db)
        self.curs = self.conn.cursor()

        def dropTable(table_name):
            self.curs.execute(f"DROP TABLE {table_name}")
            self.conn.commit()
        # dropTable('Transactions')
        self.curs.execute("""CREATE TABLE IF NOT EXISTS Products ( 
        Id INTEGER PRIMARY KEY,
        Name TEXT,
        Purchase_P DECIMAL,
        Sale_P DECIMAL,
        Stock INTEGER
        )""")

        self.curs.execute("""CREATE TABLE IF NOT EXISTS Transactions (
        Id INTEGER PRIMARY KEY,
        T_date TIMESTAMP,
        Transaction_type TEXT,
        Quantity INTEGER,
        Product_id INTEGER,
        FOREIGN KEY (Product_id) REFERENCES Products(Id) 
        )""")
        self.conn.commit()

    def pragma_table (self):
        self.curs.execute("PRAGMA table_info(Products)")
        print(self.curs.fetchall())

    def select_all(self,table:str):
        self.curs.execute(f"SELECT * FROM {table}")
        return self.curs.fetchall()

    def select(self,Q,P=None):
        if P:
            self.curs.execute(Q,P)
        else:
            self.curs.execute(Q)
        return self.curs.fetchall()

    def insert(self,Q,P):
        self.curs.execute(Q,P)
        self.conn.commit()

    def search(self,Q,P):
        self.curs.execute(Q,P)
        return self.curs.fetchall()

    def update_values(self,Q,P):
        self.curs.execute(Q,P)
        self.conn.commit()


    def __del__(self):
        self.conn.close()
