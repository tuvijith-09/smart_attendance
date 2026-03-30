import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Tuvijith@93",
    database="attendancedb"
)

cursor = db.cursor()
cursor.execute("SELECT * FROM students")

for row in cursor:
    print(row)