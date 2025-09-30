# app.py
from flask import Flask, render_template, request, url_for, redirect, session, flash, jsonify
from flask_login import LoginManager, login_user, logout_user
import requests
import math
from src.db_utils import search_animals,count_animals #備註 新增

from src import USER  # 假設 User 模型在 src/models.py 中

import sqlite3
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from google.auth import jwt
import time

# tasks: 登入
@app.route('/login', methods=['GET', 'POST'])
def login():
    isRegistered = request.args.get('isRegistered', 'False')
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        # Replace this with your actual user authentication logic
        user = USER(email=email, password=password) 
        is_authenticated = user.isAuth()  # 假設 User 模型有 authenticate 方法
        if is_authenticated:
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password')
    if isRegistered=="True":
        return render_template('login.html', isRegistered = True, google_oauth2_client_id = GOOGLE_OAUTH2_CLIENT_ID)
    else:
        return render_template('login.html', isRegistered = False, google_oauth2_client_id = GOOGLE_OAUTH2_CLIENT_ID)

@app.route('/google_sign_in', methods=['POST'])
def google_sign_in():
    token = request.json.get('id_token')
    if not token:
        return jsonify({'status': 'error', 'message': 'No id_token provided'}), 400

    payload = verify_token_google(token, GOOGLE_OAUTH2_CLIENT_ID)
    if not payload:
        return jsonify({'status': 'error', 'message': 'Invalid token'}), 400

    email = payload['email']
    name = payload.get('name', 'GoogleUser')

    user = USER(email=email, username=name)
    isExist = user.isExist()
    if not isExist:
        user = USER(username=name, email=email, password="google-oauth")
        try:
            user.register()
            print("Google 使用者自動註冊成功")
        except Exception as e:
            print("Google 使用者註冊失敗：", e)

    login_user(user)
    return redirect(url_for("index"))

# tasks: 註冊
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        re_password = request.form.get('confirmPassword')
        email = request.form.get('email')
        user = USER(username=username, email=email, password=password)
        if password != re_password:
            flash('Passwords do not match')
            return redirect(url_for('register'))
        try:
            user.register()  # 假設 User 模型有 register 方法
            flash('Registration successful! Please login.')
            print("Registration successful!")
            return redirect(url_for('login?isRegistered=True'))
        except sqlite3.IntegrityError:
            flash('Email already exists. Please use a different email.')
            print("Email already exists.")
            return redirect(url_for('register'))
        except Exception as e:
            flash(f"Registration failed: {e}")
            print(f"Registration failed: {e}")
            return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))