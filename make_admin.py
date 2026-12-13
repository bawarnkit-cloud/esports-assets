import psycopg2, os
from dotenv import load_dotenv
load_dotenv()

db = psycopg2.connect(os.environ["DATABASE_URL"])
c = db.cursor()
c.execute("UPDATE users SET role='admin' WHERE username='Bossmap'")
db.commit()
print(f"Updated {c.rowcount} row(s) - Bossmap is now admin!")
db.close()
