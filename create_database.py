import sqlite3
from datetime import datetime

# สร้างการเชื่อมต่อกับฐานข้อมูล
conn = sqlite3.connect('flowers_store.db')
cursor = conn.cursor()

# สร้างตาราง Categories (ตารางรอง)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS Categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_name TEXT NOT NULL UNIQUE,
        description TEXT
    )
''')

# สร้างตาราง Flowers (ตารางหลัก) - มี FK เชื่อมกับ Categories
cursor.execute('''
    CREATE TABLE IF NOT EXISTS Flowers (
        flower_id INTEGER PRIMARY KEY AUTOINCREMENT,
        flower_name TEXT NOT NULL,
        category_id INTEGER NOT NULL,
        price REAL NOT NULL,
        quantity_in_stock INTEGER NOT NULL,
        color TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_id) REFERENCES Categories(category_id)
    )
''')

# เพิ่มข้อมูลลงในตาราง Categories
categories_data = [
    ('Roses', 'ดอกกุหลาบสวยงาม'),
    ('Tulips', 'ดอกลิลี่สีสวย'),
    ('Sunflowers', 'ดอกทานตะวัน'),
    ('Lilies', 'ดอกลิลี่หอมอย่างรุ่ง')
]

for category in categories_data:
    try:
        cursor.execute('INSERT INTO Categories (category_name, description) VALUES (?, ?)', category)
    except sqlite3.IntegrityError:
        pass  # Skip if already exists

# เพิ่มข้อมูลลงในตาราง Flowers
flowers_data = [
    ('Red Rose Premium', 1, 250.00, 15, 'Red'),
    ('Pink Tulips Bundle', 2, 180.00, 8, 'Pink'),
    ('Yellow Sunflowers', 3, 120.00, 20, 'Yellow'),
    ('White Lilies Deluxe', 4, 300.00, 12, 'White'),
    ('Purple Roses Set', 1, 280.00, 10, 'Purple')
]

for flower in flowers_data:
    try:
        cursor.execute('''
            INSERT INTO Flowers (flower_name, category_id, price, quantity_in_stock, color)
            VALUES (?, ?, ?, ?, ?)
        ''', flower)
    except sqlite3.IntegrityError:
        pass  # Skip if duplicate

# บันทึกการเปลี่ยนแปลง
conn.commit()

# แสดงข้อมูลที่สร้าง
print("=" * 60)
print("ฐานข้อมูล Flower Store สร้างสำเร็จ!")
print("=" * 60)

print("\n📋 โครงสร้างตาราง Categories:")
print("-" * 60)
print("| category_id  | INTEGER  | Primary Key")
print("| category_name| TEXT     | ชื่อหมวดหมู่ดอกไม้ (ไม่ซ้ำกัน)")
print("| description  | TEXT     | คำอธิบายหมวดหมู่")

print("\n📋 โครงสร้างตาราง Flowers:")
print("-" * 60)
print("| flower_id        | INTEGER   | Primary Key")
print("| flower_name      | TEXT      | ชื่อดอกไม้")
print("| category_id      | INTEGER   | Foreign Key อ้างอิงถึง Categories")
print("| price            | REAL      | ราคาดอกไม้ (หน่วย: บาท)")
print("| quantity_in_stock| INTEGER   | จำนวนในคลัง")
print("| color            | TEXT      | สีของดอกไม้")
print("| created_at       | TIMESTAMP | วันที่สร้างรายการ")

print("\n📊 ข้อมูลตัวอย่างในตาราง Categories:")
print("-" * 60)
cursor.execute('SELECT * FROM Categories')
for row in cursor.fetchall():
    print(f"ID: {row[0]:2d} | {row[1]:15s} | {row[2]}")

print("\n🌸 ข้อมูลตัวอย่างในตาราง Flowers:")
print("-" * 60)
cursor.execute('''
    SELECT f.flower_id, f.flower_name, c.category_name, f.price, f.quantity_in_stock, f.color
    FROM Flowers f
    JOIN Categories c ON f.category_id = c.category_id
''')
for row in cursor.fetchall():
    print(f"ID: {row[0]} | {row[1]:20s} | {row[2]:12s} | ฿{row[3]:7.2f} | {row[4]:3d}ชิ้น | {row[5]}")

print("\n✅ ไฟล์ฐานข้อมูล: flowers_store.db สร้างสำเร็จ!")
print("=" * 60)

# ปิดการเชื่อมต่อ
conn.close()
