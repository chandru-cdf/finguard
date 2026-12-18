import os
import sys
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

# Add backend directory to sys.path
sys.path.insert(0, os.path.dirname(__file__))

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def seed_database_tables():
    from app import create_app, db
    from app.models.user import User
    from app.models.company import Company
    from app.utils.security import hash_password

    app = create_app()
    with app.app_context():
        print("Creating database tables via SQLAlchemy ORM...")
        db.create_all()

        # Check if users already exist
        if User.query.first() is not None:
            print("Database already contains seed data!")
            return

        print("Seeding initial Companies...")
        c1 = Company(
            id=1,
            company_name='FinGuard Enterprise Corp',
            gst_number='22AAAAA0000A1Z5',
            email='contact@finguard.org',
            phone_number='+91 9876543210',
            address='100 Tech Park, Silicon Valley, Bengaluru, KA 560100',
            is_active=True
        )
        c2 = Company(
            id=2,
            company_name='Apex Global Logistics Pvt Ltd',
            gst_number='33BBBCA1111B1Z9',
            email='finance@apexglobal.com',
            phone_number='+91 9812345678',
            address='45 Logistics Hub, Port Road, Chennai, TN 600001',
            is_active=True
        )
        db.session.add_all([c1, c2])
        db.session.commit()

        print("Seeding initial Users...")
        pw_hash = hash_password('Password123!')
        
        u1 = User(
            id=1,
            company_id=1,
            full_name='System Administrator',
            email='admin@finguard.com',
            password_hash=pw_hash,
            phone_number='+91 9999988888',
            role='Admin',
            is_active=True
        )
        u2 = User(
            id=2,
            company_id=1,
            full_name='Sarah Jenkins (Finance Manager)',
            email='sarah@finguard.org',
            password_hash=pw_hash,
            phone_number='+91 9876543210',
            role='Company',
            is_active=True
        )
        u3 = User(
            id=3,
            company_id=2,
            full_name='David Miller (Auditor)',
            email='david.auditor@compliance.org',
            password_hash=pw_hash,
            phone_number='+91 9777766666',
            role='Auditor',
            is_active=True
        )
        db.session.add_all([u1, u2, u3])
        db.session.commit()

        print("Database seeded successfully with Admin, Company, and Auditor accounts!")

def main():
    db_url = os.getenv('DATABASE_URL', '')
    
    # If MySQL connection fails or DATABASE_URL uses SQLite, initialize via ORM
    use_sqlite = False
    
    if db_url.startswith('sqlite') or not db_url:
        use_sqlite = True
    else:
        try:
            import pymysql
            from urllib.parse import urlparse
            clean_url = db_url.replace('mysql+pymysql://', 'http://')
            parsed = urlparse(clean_url)
            user = parsed.username or 'root'
            password = parsed.password if parsed.password is not None else ''
            host = parsed.hostname or 'localhost'
            port = parsed.port or 3306

            conn = pymysql.connect(
                host=host,
                user=user,
                password=password,
                port=port,
                connect_timeout=3
            )
            cursor = conn.cursor()
            dbname = parsed.path.lstrip('/') or 'finguard_db'
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{dbname}`;")
            cursor.close()
            conn.close()
            print(f"MySQL connection established and database `{dbname}` ready!")
        except Exception as e:
            print(f"MySQL Connection Notice: {e}")
            print("Falling back to SQLite embedded database engine for instant operational mode...")
            use_sqlite = True

    if use_sqlite:
        sqlite_url = 'sqlite:///' + os.path.join(os.path.dirname(__file__), 'finguard.db')
        os.environ['DATABASE_URL'] = sqlite_url
        env_path = os.path.join(os.path.dirname(__file__), '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r', encoding='utf-8') as f:
                content = f.read()
            lines = content.splitlines()
            new_lines = []
            for line in lines:
                if line.startswith('DATABASE_URL='):
                    new_lines.append(f"DATABASE_URL={sqlite_url}")
                else:
                    new_lines.append(line)
            with open(env_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(new_lines) + '\n')

    seed_database_tables()

if __name__ == '__main__':
    main()
