import os
import pymysql
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

def get_db():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "root"),
        database=os.getenv("DB_NAME", "inventory_db"),
        cursorclass=pymysql.cursors.DictCursor,
    )

def init_db():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                quantity INT NOT NULL DEFAULT 0,
                price DECIMAL(10, 2) NOT NULL DEFAULT 0.00
            )
        """)
    conn.commit()
    conn.close()

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

@app.route("/api/products", methods=["GET"])
def list_products():
    init_db()
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, quantity, CAST(price AS CHAR) AS price FROM products ORDER BY id DESC")
        rows = cur.fetchall()
    conn.close()
    return jsonify(rows), 200

@app.route("/api/products", methods=["POST"])
def add_product():
    init_db()
    data = request.get_json()
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO products (name, quantity, price) VALUES (%s, %s, %s)",
            (data["name"], int(data["quantity"]), float(data["price"])),
        )
    conn.commit()
    conn.close()
    return jsonify({"message": "Product added"}), 201

@app.route("/api/products/<int:pid>", methods=["PUT"])
def update_product(pid):
    data = request.get_json()
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE products SET name=%s, quantity=%s, price=%s WHERE id=%s",
            (data["name"], int(data["quantity"]), float(data["price"]), pid),
        )
    conn.commit()
    conn.close()
    return jsonify({"message": "Product updated"}), 200

@app.route("/api/products/<int:pid>", methods=["DELETE"])
def delete_product(pid):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM products WHERE id=%s", (pid,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Product deleted"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
