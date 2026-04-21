from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.models.user_model import get_user_by_name, create_user
import bcrypt

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('user.index'))
    
    if request.method == 'POST':
        name = request.form['name']
        password = request.form['password']
        
        user = get_user_by_name(name)
        
        if not user or not user.get('password'):
            return render_template('login.html', error='Nama atau password salah')
        
        try:
            if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
                from app.models.user_model import User
                login_user(User(user['id'], user['name'], user['realname'], user['email'], user['password']))
                return render_template('login.html', login_success=True)
            else:
                return render_template('login.html', error='Nama atau password salah')
        except Exception:
            return render_template('login.html', error='Nama atau password salah')
    
    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('user.index'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        realname = request.form.get('realname')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not name or not realname or not password:
            return render_template('login.html', error='Nama, Realname, dan password wajib diisi', mode='register')
        
        if len(password) < 6:
            return render_template('login.html', error='Password minimal 6 karakter', mode='register')
        
        try:
            create_user(name, realname, email, password)
            return render_template('login.html', success='User berhasil dibuat! Silakan login.')
        except Exception as e:
            print(f"Error: {e}")
            return render_template('login.html', error='Nama sudah digunakan', mode='register')
    
    return redirect(url_for('auth.login'))


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login', logout_success=True))
