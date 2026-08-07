import sqlite3
import bcrypt
DB_NAME="resume_app.db"
def get_connection():
    conn=sqlite3.connect(DB_NAME)
    conn.row_factory=sqlite3.Row
    return conn
# connecting the tables
def init_db():
    conn= get_connection()
    cursor=conn.cursor()
    with open("schema.sql","r") as f:
        schema_script=f.read()
    cursor.executescript(schema_script)

    conn.commit()
    conn.close()
# here i am convrting the password into bytes and storing it in hash table 
def hash_password(plain_code):
    hashed=bcrypt.hashpw(plain_code.encode("utf-8"),bcrypt.gensalt())
    return hashed.decode("utf-8")
#verify the password 
def verify_password(plain_code,password_hash):
    return bcrypt.checkpw(plain_code.encode("utf-8"),password_hash.encode("utf-8"))
#for new registers these 
def create_user(user_name,plain_password):
    conn=get_connection()
    cursor=conn.cursor()
    try:
        password=hash_password(plain_password)
        cursor.execute(
            "INSERT INTO USER(username,password) VALUES (?, ?)",(user_name,password)
        )
        conn.commit()
        return True, "Account Created Successful"
    except:
        return False,"Account Already Existed"
    finally:
        conn.close()
#for loggin I am creating authencation so the details or true or false
def Authenticate_user(username,plain_password):
    conn=get_connection()
    coursor=conn.cursor()
    coursor.execute("SELECT * FROM USER WHERE USERNAME=?",(username,))
    row=coursor.fetchone()
    conn.close()
    if row is None:
        return None
    if verify_password(plain_password,row["PASSWORD"]):
        return dict(row)
    return None
#for saving hestory
def save_history(USER_ID,RESUME_NAME,JOB_DESCRIPTION,SIMILARITY_SCORE,SKILL_SCORE,FINAL_SCORE,MATCHED_SCORE):
    conn=get_connection()
    cursor=conn.cursor()
    cursor.execute("""
        INSERT INTO HISTORY 
        (USER_ID,RESUME_NAME,JOB_DESCRIPTION,SIMILARITY_SCORE,SKILL_SCORE,FINAL_SCORE,MATCHED_SCORE)
        VALUES (?,?,?,?,?,?,?)
""",(USER_ID,RESUME_NAME,JOB_DESCRIPTION,SIMILARITY_SCORE,SKILL_SCORE,FINAL_SCORE,MATCHED_SCORE))
    conn.commit()
    conn.close()
#for retreiving history
def retreive_history(user_id):
    conn=get_connection()
    cursor=conn.cursor()
    cursor.execute("""
    SELECT * FROM HISTORY
    WHERE USER_ID = ?
    ORDER BY CREATED_AT DESC    
    """,(user_id,))
    row=cursor.fetchall()
    conn.close()
    return [dict(r) for r in row]
#for deleting history
def delete_history_entry(entry_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM HISTORY WHERE id = ? AND USER_ID = ?", (entry_id, user_id,))
    conn.commit()
    conn.close()