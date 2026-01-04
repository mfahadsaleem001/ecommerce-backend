from flask import Flask, render_template, redirect
import sqlite3

app = Flask(__name__)

conn = sqlite3.connect("database.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER, description TEXT)")
conn.commit()
conn.close()

conn = sqlite3.connect("database.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS cart (id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER, quantity INTEGER)")
conn.commit()
conn.close()

conn = sqlite3.connect("database.db")
cursor = conn.cursor()
products = [
    (1, "Laptop", 83000, "High performance laptop"),
    (2, "Mobile Phone", 50000, "Latest model mobile"),
    (3, "Tablet", 30000, "Lightweight tablet"),
    (4, "Headphones", 5000, "Noise-cancelling headphones"),
    (5, "Keyboard", 2500, "Mechanical keyboard"),
    (6, "Mouse", 1500, "Wireless mouse"),
    (7, "Monitor", 20000, "Full HD monitor")
]
cursor.executemany("INSERT OR IGNORE INTO products (id, name, price, description) VALUES (?, ?, ?, ?)", products)
conn.commit()
conn.close()

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/product')
def product_page():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products_table = cursor.fetchall()
    conn.close()
    products_list = []
    for p in products_table:
        products_list.append({"id": p[0], "name": p[1], "price": p[2], "description": p[3]})
    return render_template("products.html", products=products_list)

@app.route('/product/<id>')
def product_detail(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (id,))
    product_row = cursor.fetchone()
    conn.close()
    if product_row:
        product = {"id": product_row[0], "name": product_row[1], "price": product_row[2], "description": product_row[3]}
    else:
        product = None
    return render_template("product.html", product=product)

@app.route('/add_to_cart/<id>')
def add_to_cart(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (id,))
    product = cursor.fetchone()

    if not product:
        conn.close()
        return "Product Not Found"
    cursor.execute("SELECT quantity FROM cart WHERE product_id = ?", (id,))
    row = cursor.fetchone()
    
    if row:
        cursor.execute("UPDATE cart SET quantity = quantity + 1 WHERE product_id = ?", (id,))
    else:
        cursor.execute("INSERT INTO cart (product_id, quantity) VALUES (?, 1)", (id,))
    conn.commit()
    conn.close()
    return f"{product[1]} added to cart successfully!"

@app.route('/cart')
def cart():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT c.product_id, c.quantity, p.name, p.price FROM cart c JOIN products p ON c.product_id = p.id")
    rows = cursor.fetchall()
    conn.close()
    cart_items = []
    grand_total = 0
    for row in rows:
        item_total = row[3] * row[1]
        grand_total += item_total
        cart_items.append({"product_id": row[0], "quantity": row[1], "name": row[2], "price": row[3], "item_total": item_total})
    return render_template("cart.html", cart=cart_items, grand_total=grand_total)

@app.route('/increase_quantity/<product_id>')
def increase_quantity(product_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE cart SET quantity = quantity + 1 WHERE product_id = ?", (product_id,))
    conn.commit()
    conn.close()
    return redirect("/cart")

@app.route('/decrease_quantity/<product_id>')
def decrease_quantity(product_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT quantity FROM cart WHERE product_id = ?", (product_id,))
    row = cursor.fetchone()
    if row:
        if row[0] > 1:
            cursor.execute("UPDATE cart SET quantity = quantity - 1 WHERE product_id = ?", (product_id,))
        else:
            cursor.execute("DELETE FROM cart WHERE product_id = ?", (product_id,))
    conn.commit()
    conn.close()
    return redirect('/cart')


@app.route('/clear_cart')
def clear_cart():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cart")
    conn.commit()
    conn.close()
    return "Cart clear Successfully"

if __name__ == "__main__":
    app.run(debug=True)