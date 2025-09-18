import sqlite3 as sql
from main import MainApp

class DB:
    def __init__(self, root: MainApp=None, *, db_path='main.db'):
        try:
            self.path = db_path
            self.root : MainApp = root
            self.conn = sql.connect(db_path)
            self.cursor = self.conn.cursor()
            
            if not self.table_exists("products"):
                self.create_products_table()
        except sql.Error as e:
            print(f"Error connecting to database: {e}")
            self.conn = None
            self.cursor = None
        
    def table_exists(self, table_name):
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        return self.cursor.fetchone() is not None
    
    def create_products_table(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Name TEXT NOT NULL,
                Description TEXT NOT NULL,
                Price TEXT NOT NULL,
                Image TEXT NOT NULL
            )
        ''')
        self.conn.commit()
        
    def get_products(self):
        self.cursor.execute('SELECT * FROM products')
        return self.cursor.fetchall()
    
    def add_product(self, name, description, price, image):
        self.cursor.execute('''
            INSERT INTO products (Name, Description, Price, Image) VALUES (?, ?, ?, ?)
        ''', (name, description, price, image))
        self.conn.commit()
        
    def get_product_by_id(self, product_id):
        self.cursor.execute('SELECT * FROM products WHERE id=?', (product_id,))
        return self.cursor.fetchone()
    
    def delete_product(self, product_id):
        self.cursor.execute('DELETE FROM products WHERE id=?', (product_id,))
        self.conn.commit()
    
    def delete_table(self, table_name):
        self.cursor.execute(f'DROP TABLE IF EXISTS {table_name}')
        self.conn.commit()
    
    def edit_product_name(self, product_id, name):
        self.cursor.execute('''
            UPDATE products SET Name=? WHERE id=?
        ''', (name, product_id))
        self.conn.commit()
    
    def edit_product_description(self, product_id, description):
        self.cursor.execute('''
            UPDATE products SET Description=? WHERE id=?
        ''', (description, product_id))
        self.conn.commit()
    
    def edit_product_price(self, product_id, price):
        self.cursor.execute('''
            UPDATE products SET Price=? WHERE id=?
        ''', (price, product_id))
        self.conn.commit()
    
    def edit_product_image(self, product_id, image):
        self.cursor.execute('''
            UPDATE products SET Image=? WHERE id=?
        ''', (image, product_id))
        self.conn.commit()
        
    def product_id_exists(self, product_id):
        self.cursor.execute('SELECT id FROM products WHERE id=?', (product_id,))
        return self.cursor.fetchone() is not None
    
    def close(self):
        self.cursor.close()
        self.conn.close()
        
    def __del__(self):
        return self.close()