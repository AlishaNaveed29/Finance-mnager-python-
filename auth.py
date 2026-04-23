from db_connection import get_connection

MIN_PASSWORD_LENGTH = 6

def is_valid_password(password):
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, "Password must be at least 6 characters long"

    if not any(char.isdigit() for char in password):
        return False, "Password must contain at least one number"

    return True, ""

def create_user_if_not_exists():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    IF OBJECT_ID('users', 'U') IS NULL
    BEGIN
        CREATE TABLE users(
            username VARCHAR(50) PRIMARY KEY,
            password VARCHAR(50) NOT NULL
        )
    END
    """)
    conn.commit()

    cur.execute("SELECT * FROM users WHERE username=?", ("admin",))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users VALUES (?, ?)",
            ("admin", "admin123")  
        )
        conn.commit()

def validate_login(username, password):
    if not username.strip():
        return False, "Username cannot be empty"

    if not password:
        return False, "Password cannot be empty"

    valid, message = is_valid_password(password)
    if not valid:
        return False, message

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT password_hash FROM users WHERE username=?", (username,))

    row = cur.fetchone()

    if not row:
        return False, "Username does not exist"

    if row[0] != password:
        return False, "Incorrect password"

    return True, "Login successful"
