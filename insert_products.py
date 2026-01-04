import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

products = [
    ("Laptop", 83000, "Gaming Laptop"),
    ("Mobile Phone", 50000, "Android Smartphone"),
    ("Tablet", 30000, "10-inch Tablet"),
    ("Headphones", 5000, "Noise-cancelling"),
    ("Keyboard", 2500, "Mechanical Keyboard"),
    ("Mouse", 1500, "Wireless Mouse"),
    ("Monitor", 20000, "24-inch Monitor")
]

cursor.executemany(
    "INSERT INTO products (name, price, description) VALUES (?, ?, ?)", products
)

conn.commit()

cursor.execute("SELECT * FROM products")
rows = cursor.fetchall()
for row in rows:
    print(row)

conn.close()