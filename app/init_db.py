import time
from app.database import get_db_connection
#from passlib.context import CryptContext

#pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def setup_database():
    
    print("[INIT_DB] Initializing database...")
    
    conn = None
    for attempt in range(1, 11):
        try:
            conn = get_db_connection()
            if conn:
                print(f"[INIT_DB] Connected to database on attempt {attempt}.")
                break
        except Exception as e:
            print(f"[INIT_DB] Waiting for database (attempt {attempt}/10)... Error: {e}")
            time.sleep(3)

    if not conn:
        print("[INIT_DB] Failed to connect to database after 10 attempts.")
        return

    cursor = conn.cursor()

    try:
        # ۱. جدول کاربران (dbo.Users)
        cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Users' AND schema_id = SCHEMA_ID('dbo'))
        BEGIN
            CREATE TABLE dbo.Users (
                user_id INT IDENTITY(1,1) PRIMARY KEY,
                username NVARCHAR(100) NOT NULL UNIQUE,
                email NVARCHAR(255) NOT NULL UNIQUE,
                password_hash NVARCHAR(255) NOT NULL,
                is_admin BIT NOT NULL DEFAULT 0,
                is_active BIT NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL DEFAULT GETDATE(),
                last_login_at DATETIME NULL
            );
        END;
        """)

        # ۲. جدول لاگ فعالیت کاربران (dbo.UserActivityLogs)
        cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'UserActivityLogs' AND schema_id = SCHEMA_ID('dbo'))
        BEGIN
            CREATE TABLE dbo.UserActivityLogs (
                id INT IDENTITY(1,1) PRIMARY KEY,
                user_id INT NULL,
                action NVARCHAR(100) NULL,
                details NVARCHAR(MAX) NULL,
                ip_address NVARCHAR(50) NULL,
                created_at DATETIME NOT NULL DEFAULT GETDATE()
            );
        END;
        """)

        # ۳. جدول کدهای بازنشانی پسورد (dbo.PasswordResetCodes)
        cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'PasswordResetCodes' AND schema_id = SCHEMA_ID('dbo'))
        BEGIN
            CREATE TABLE dbo.PasswordResetCodes (
                id INT IDENTITY(1,1) PRIMARY KEY,
                user_id INT NOT NULL,
                code NVARCHAR(50) NOT NULL,
                expires_at DATETIME NOT NULL,
                created_at DATETIME NOT NULL DEFAULT GETDATE()
            );
        END;
        """)

        # ۴. جدول لاگ آپلودها (dbo.UploadLogs)
        cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'UploadLogs' AND schema_id = SCHEMA_ID('dbo'))
        BEGIN
            CREATE TABLE dbo.UploadLogs (
                id INT IDENTITY(1,1) PRIMARY KEY,
                filename NVARCHAR(255) NOT NULL,
                file_hash VARCHAR(128) NOT NULL,
                uploaded_by NVARCHAR(150) NULL,
                data_start_date NVARCHAR(50) NULL,
                data_end_date NVARCHAR(50) NULL,
                record_count INT NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL DEFAULT GETDATE()
            );
        END;
        """)

        # ۵. جدول داده‌های سایت (dbo.Sitelogs)
        cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Sitelogs' AND schema_id = SCHEMA_ID('dbo'))
        BEGIN
            CREATE TABLE dbo.Sitelogs (
                id INT IDENTITY(1,1) PRIMARY KEY,
                site_name NVARCHAR(255) NULL,
                start_time NVARCHAR(100) NULL,
                end_time NVARCHAR(100) NULL,
                time_delta NVARCHAR(100) NULL,
                created_at DATETIME NOT NULL DEFAULT GETDATE()
            );
        END;
        """)

        # ۶. ساخت کاربر پیش‌فرض admin در صورت عدم وجود
        cursor.execute("SELECT user_id FROM dbo.Users WHERE username = 'admin'")
        if not cursor.fetchone():
            default_hashed_pwd = pwd_context.hash("admin123")
            cursor.execute("""
                INSERT INTO dbo.Users (username, email, password_hash, is_admin, is_active)
                VALUES ('admin', 'admin@example.com', ?, 1, 1)
            """, default_hashed_pwd)
            print("[INIT_DB] Default admin user created successfully.")

        conn.commit()
        print("[INIT_DB] All tables and defaults verified/created successfully!")

    except Exception as ex:
        print(f"[INIT_DB] Error creating tables: {ex}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    setup_database()
