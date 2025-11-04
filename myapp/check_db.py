# check_db.py
import sqlite3

def check_database():
    try:
        print("🔍 Checking database schema...")
        
        # Connect to database
        conn = sqlite3.connect('db.sqlite3')
        cursor = conn.cursor()
        
        # Check if myapp_payment table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='myapp_payment'")
        table_exists = cursor.fetchone()
        
        if table_exists:
            print("✅ myapp_payment table exists")
            
            # Get table schema
            cursor.execute("PRAGMA table_info(myapp_payment)")
            columns = cursor.fetchall()
            
            print("📋 Current columns in myapp_payment table:")
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
                
            # Check if user_id column exists
            user_id_exists = any('user_id' in col for col in columns)
            if user_id_exists:
                print("✅ user_id column exists")
            else:
                print("❌ user_id column is missing - THIS IS THE PROBLEM")
        else:
            print("❌ myapp_payment table does not exist")
            
        conn.close()
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")

if __name__ == "__main__":
    check_database()