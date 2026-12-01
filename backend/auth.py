import re
from werkzeug.security import generate_password_hash,check_password_hash
from database import execute
def register(full_name,email,password):
    email=email.strip().lower()
    if not full_name.strip() or not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$',email): return False,'Enter a valid name and email.'
    if len(password)<8: return False,'Password must contain at least 8 characters.'
    try:
        execute('INSERT INTO users(full_name,email,password_hash,created_at) VALUES(?,?,?,datetime("now"))',(full_name.strip(),email,generate_password_hash(password)))
        return True,'Account created.'
    except Exception: return False,'Email already exists.'
def login(email,password):
    row=execute('SELECT id,full_name,email,password_hash,role FROM users WHERE email=?',(email.strip().lower(),),True,True)
    return {'id':row['id'],'full_name':row['full_name'],'email':row['email'],'role':row['role']} if row and check_password_hash(row['password_hash'],password) else None
