# solve_payment_error.py
import sqlite3

def main():
    print("🚀 SOLVING: 'table myapp_payment has no column named user_id'")
    print("=" * 60)
    
    # Step 1: Check current state
    print("\n📊 STEP 1: Checking current database state...")
    try:
        conn = sqlite3.connect('db.sqlite3')
        cursor = conn.cursor()
        
        # Check payment table
        cursor.execute("PRAGMA table_info(myapp_payment)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print("Current myapp_payment columns:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        if 'user_id' not in column_names:
            print("❌ PROBLEM CONFIRMED: user_id column is missing")
            
            # Step 2: Fix the table
            print("\n🔧 STEP 2: Adding missing user_id column...")
            cursor.execute("ALTER TABLE myapp_payment ADD COLUMN user_id INTEGER REFERENCES auth_user(id)")
            conn.commit()
            print("✅ user_id column added successfully")
            
            # Step 3: Verify fix
            print("\n✅ STEP 3: Verifying the fix...")
            cursor.execute("PRAGMA table_info(myapp_payment)")
            new_columns = cursor.fetchall()
            print("Updated myapp_payment columns:")
            for col in new_columns:
                print(f"  - {col[1]} ({col[2]})")
                
            print("\n🎉 PROBLEM SOLVED! The user_id column has been added.")
            print("You can now try the payment process again.")
            
        else:
            print("✅ user_id column already exists")
            print("The error might be coming from somewhere else.")
            
    except sqlite3.OperationalError as e:
        if "no such table" in str(e):
            print("❌ myapp_payment table doesn't exist yet")
            print("You need to run migrations first:")
            print("python manage.py makemigrations")
            print("python manage.py migrate")
        else:
            print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()