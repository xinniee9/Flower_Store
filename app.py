from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

# กำหนดตำแหน่งฐานข้อมูล
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flowers_store.db')

def get_db_connection():
    """สร้างการเชื่อมต่อกับฐานข้อมูล"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """หน้าแรก - แสดงสินค้าทั้งหมด"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # ดึงข้อมูลดอกไม้พร้อมหมวดหมู่
    cursor.execute('''
        SELECT f.flower_id, f.flower_name, c.category_name, f.price, 
               f.quantity_in_stock, f.color, f.category_id
        FROM Flowers f
        JOIN Categories c ON f.category_id = c.category_id
        ORDER BY f.flower_id DESC
    ''')
    flowers = cursor.fetchall()
    
    # ดึงข้อมูลหมวดหมู่
    cursor.execute('SELECT * FROM Categories ORDER BY category_id')
    categories = cursor.fetchall()
    
    conn.close()
    
    return render_template('index.html', 
                         flowers=flowers, 
                         categories=categories,
                         current_page='home')

@app.route('/flowers')
def flowers_list():
    """แสดงรายการสินค้าทั้งหมด"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT f.flower_id, f.flower_name, c.category_name, f.price, 
               f.quantity_in_stock, f.color, f.category_id
        FROM Flowers f
        JOIN Categories c ON f.category_id = c.category_id
        ORDER BY f.flower_id DESC
    ''')
    flowers = cursor.fetchall()
    
    cursor.execute('SELECT * FROM Categories')
    categories = cursor.fetchall()
    
    conn.close()
    
    return render_template('index.html', 
                         flowers=flowers, 
                         categories=categories,
                         current_page='flowers')

@app.route('/add-flower', methods=['GET', 'POST'])
def add_flower():
    """เพิ่มสินค้าใหม่"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        flower_name = request.form['flower_name']
        category_id = request.form['category_id']
        price = request.form['price']
        quantity = request.form['quantity']
        color = request.form['color']
        
        try:
            cursor.execute('''
                INSERT INTO Flowers (flower_name, category_id, price, quantity_in_stock, color)
                VALUES (?, ?, ?, ?, ?)
            ''', (flower_name, category_id, price, quantity, color))
            conn.commit()
            conn.close()
            return redirect(url_for('index'))
        except Exception as e:
            conn.close()
            return f"Error: {str(e)}", 400
    
    cursor.execute('SELECT * FROM Categories')
    categories = cursor.fetchall()
    conn.close()
    
    return render_template('index.html', 
                         categories=categories,
                         current_page='add_flower')

@app.route('/edit-flower/<int:flower_id>', methods=['GET', 'POST'])
def edit_flower(flower_id):
    """แก้ไขข้อมูลสินค้า"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        flower_name = request.form['flower_name']
        category_id = request.form['category_id']
        price = request.form['price']
        quantity = request.form['quantity']
        color = request.form['color']
        
        try:
            cursor.execute('''
                UPDATE Flowers 
                SET flower_name=?, category_id=?, price=?, quantity_in_stock=?, color=?
                WHERE flower_id=?
            ''', (flower_name, category_id, price, quantity, color, flower_id))
            conn.commit()
            conn.close()
            return redirect(url_for('index'))
        except Exception as e:
            conn.close()
            return f"Error: {str(e)}", 400
    
    cursor.execute('SELECT * FROM Flowers WHERE flower_id=?', (flower_id,))
    flower = cursor.fetchone()
    
    cursor.execute('SELECT * FROM Categories')
    categories = cursor.fetchall()
    
    conn.close()
    
    if flower is None:
        return "Flower not found", 404
    
    return render_template('index.html', 
                         flower=flower,
                         categories=categories,
                         current_page='edit_flower')

@app.route('/delete-flower/<int:flower_id>', methods=['POST'])
def delete_flower(flower_id):
    """ลบสินค้า"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('DELETE FROM Flowers WHERE flower_id=?', (flower_id,))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    except Exception as e:
        conn.close()
        return f"Error: {str(e)}", 400

@app.route('/categories')
def categories_list():
    """แสดงรายการหมวดหมู่"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM Categories ORDER BY category_id')
    categories = cursor.fetchall()
    
    conn.close()
    
    return render_template('index.html', 
                         categories=categories,
                         current_page='categories')

@app.route('/add-category', methods=['GET', 'POST'])
def add_category():
    """เพิ่มหมวดหมู่ใหม่"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        category_name = request.form['category_name']
        description = request.form['description']
        
        try:
            cursor.execute('''
                INSERT INTO Categories (category_name, description)
                VALUES (?, ?)
            ''', (category_name, description))
            conn.commit()
            conn.close()
            return redirect(url_for('categories_list'))
        except sqlite3.IntegrityError:
            conn.close()
            return "Category name already exists!", 400
        except Exception as e:
            conn.close()
            return f"Error: {str(e)}", 400
    
    conn.close()
    return render_template('index.html', current_page='add_category')

@app.route('/edit-category/<int:category_id>', methods=['GET', 'POST'])
def edit_category(category_id):
    """แก้ไขหมวดหมู่"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        category_name = request.form['category_name']
        description = request.form['description']
        
        try:
            cursor.execute('''
                UPDATE Categories 
                SET category_name=?, description=?
                WHERE category_id=?
            ''', (category_name, description, category_id))
            conn.commit()
            conn.close()
            return redirect(url_for('categories_list'))
        except sqlite3.IntegrityError:
            conn.close()
            return "Category name already exists!", 400
        except Exception as e:
            conn.close()
            return f"Error: {str(e)}", 400
    
    cursor.execute('SELECT * FROM Categories WHERE category_id=?', (category_id,))
    category = cursor.fetchone()
    
    conn.close()
    
    if category is None:
        return "Category not found", 404
    
    return render_template('index.html', 
                         category=category,
                         current_page='edit_category')

@app.route('/delete-category/<int:category_id>', methods=['POST'])
def delete_category(category_id):
    """ลบหมวดหมู่"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('DELETE FROM Categories WHERE category_id=?', (category_id,))
        conn.commit()
        conn.close()
        return redirect(url_for('categories_list'))
    except Exception as e:
        conn.close()
        return f"Error: {str(e)}", 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
