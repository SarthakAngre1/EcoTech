# fix_payment_table.py
import sqlite3

def fix_payment_table():
    try:
        print("🛠️ Fixing myapp_payment table...")
        
        conn = sqlite3.connect('db.sqlite3')
        cursor = conn.cursor()
        
        # Check current columns
        cursor.execute("PRAGMA table_info(myapp_payment)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print("Current columns:", column_names)
        
        # Add missing user_id column
        if 'user_id' not in column_names:
            print("➕ Adding user_id column...")
            cursor.execute("ALTER TABLE myapp_payment ADD COLUMN user_id INTEGER REFERENCES auth_user(id)")
            print("✅ user_id column added successfully")
        else:
            print("✅ user_id column already exists")
        
        # Commit changes
        conn.commit()
        print("✅ Database changes committed")
        
        # Verify the fix
        cursor.execute("PRAGMA table_info(myapp_payment)")
        new_columns = cursor.fetchall()
        print("📋 Updated columns in myapp_payment table:")
        for col in new_columns:
            print(f"  - {col[1]} ({col[2]})")
            
    except Exception as e:
        print(f"❌ Error fixing table: {e}")
        
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    fix_payment_table()