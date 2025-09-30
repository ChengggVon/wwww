import sqlite3
from flask_login import UserMixin

class USER(UserMixin):
    def __init__(self, username=None, email=None, password=None):
        self.username = username
        self.email = email
        self.password = password

    def load_user(self):
        conn = sqlite3.connect('./db/pet_adoption_platform.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (self.email,))
        row = cur.fetchone()
        conn.close()
        if row and row[2] == self.email and row[3] == self.password:
            self.username = row[1]
            return True
        return False

    def isExist(self):
        conn = sqlite3.connect('./db/pet_adoption_platform.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (self.email,))
        row = cur.fetchone()
        conn.close()
        return bool(row)

    def register(self):
        if self.isExist():
            raise Exception("User already exists")
        conn = sqlite3.connect('./db/pet_adoption_platform.db', timeout=10)
        cur = conn.cursor()
        cur.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                    (self.username, self.email, self.password))
        conn.commit()
        conn.close()
        return True

    def isAuth(self):
        return self.load_user()

    # Flask-Login 所需方法
    def get_id(self):
        return self.email

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    # 提供給 login_manager.user_loader 使用
    @classmethod
    def get(cls, email):
        conn = sqlite3.connect('./db/pet_adoption_platform.db')
        cur = conn.cursor()
        cur.execute("SELECT username, email, password FROM users WHERE email = ?", (email,))
        row = cur.fetchone()
        conn.close()
        if row:
            return cls(username=row[0], email=row[1], password=row[2])
        return None
