import mysql.connector
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

try:
    # Connect to MySQL
    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DB")
    )

    if connection.is_connected():
        print("✅ Connected to MySQL successfully!")
        print("Database:", os.getenv("MYSQL_DB"))

except Exception as e:
    print("❌ Connection failed:", e)

finally:
    if 'connection' in locals() and connection.is_connected():
        connection.close()
