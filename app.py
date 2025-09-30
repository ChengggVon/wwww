# app.py
from flask import Flask, render_template, request, url_for, redirect, session, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, current_user, login_required
import requests
import math
from src.db_utils import search_animals,count_animals 
from src.saved_animals import get_saved_animal_ids, save_animal, get_animal_by_ids, delete_saved_animal#cheng
from src.linebot_app import linebot_bp   

from src.init_db import create_table, update_animals_job, scheduler_thread
from threading import Thread

from src import USER  # 假設 User 模型在 src/models.py 中

from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from google.auth import jwt
import time
from datetime import timedelta

import os #cheng
import sqlite3
import random

app = Flask(__name__)
#app.secret_key = os.urandom(24) #cheng 重新啟動app.py 會是登出的狀態
app.secret_key = 'mysecret'

# 登入期限一天，超過則登出
app.permanent_session_lifetime = timedelta(days=1)

# 將每個模組的 routes、邏輯、事件處理分開寫，以方便維護
app.register_blueprint(linebot_bp)


# 登入管理器
login_manager = LoginManager()
login_manager.login_view = "google_sign_in"
login_manager.init_app(app)

GOOGLE_OAUTH2_CLIENT_ID = '872217234448-qm8c4is4e4p46dnaib4ka1bhqh3r45id.apps.googleusercontent.com'
@login_manager.user_loader
def load_user(email):
    return USER.get(email)


def verify_token_google(token, client_id):
    try:
        idinfo = id_token.verify_oauth2_token(token, google_requests.Request(), client_id, clock_skew_in_seconds=10)
        if idinfo['iss'] not in ['accounts.google.com', 'https://accounts.google.com']:
            raise ValueError('Wrong issuer.')
        return idinfo
    except Exception as e:
        print("Google token 驗證失敗:", e)
        return None


@app.route('/')
def index():

    page = int(request.args.get('page', 1))
    per_page = 12
    offset = (page - 1) * per_page

    animals = search_animals(limit=per_page, offset=offset)  
    total = count_animals()
    total_pages = math.ceil(total / per_page)
    featured_animals = search_animals(limit=5, offset=0)
    featured_ids = [a['animal_id'] for a in featured_animals]

    return render_template("index.html", animals=animals, page=page, total_pages=total_pages, featured_ids=featured_ids)


#備註 新增search route (head)
@app.route('/search')
def search():

    city = request.args.get('place')
    district = request.args.get('district')
    shelter = request.args.get('shelter')
    kind = request.args.get('kind')
    sex = request.args.get('sex')
    color = request.args.get('color')  
    animal_subid = request.args.get('animal_subid')  
    sort = request.args.get('sort', 'newest')  

    page = int(request.args.get('page', 1))
    if page < 1:
        page = 1
    per_page = 12
    offset = (page - 1) * per_page

    total = count_animals(city, district, shelter, kind, sex, color, animal_subid)
    
    
    results = search_animals(city, district, shelter, kind, sex, color, animal_subid,
                             sort=sort, limit=per_page, offset=offset)

    total_pages = (total + per_page - 1) // per_page

    return render_template('search.html',
                           results=results,
                           total=total,
                           page=page,
                           total_pages=total_pages,
                           place=city,
                           district=district,
                           shelter=shelter,
                           kind=kind,
                           sex=sex,
                           color=color,
                           animal_subid=animal_subid,
                           sort=sort)  


# 通報浪浪
@app.route("/report_stray")
def report_stray():

    return render_template("report_stray.html")#cheng
    


@app.route('/shelter') # 收容所
def shelter():


    url = "https://data.moa.gov.tw/Service/OpenData/TransService.aspx?UnitId=2thVboChxuKs&IsTransData=1"
    response = requests.get(url)
    raw_data = response.json()

    shelters = []
    for s in raw_data:
        try:
            shelters.append({
                "name": s["ShelterName"],
                "city": s["CityName"],
                "lat": float(s["Lat"]),
                "lon": float(s["Lon"]),
                "address": s["Address"],
                "phone": s["Phone"],
                "opening_hours": s.get("OpenTime", "")
            })
        except (KeyError, ValueError):
            continue  # 跳過資料不完整或無法轉換的條目

    return render_template("shelter.html", shelters=shelters) 


@app.route("/shelter_stats")
def shelter_stats():
    shelter = request.args.get("shelter")
    if not shelter:
        return jsonify({"error": "missing shelter"}), 400

    with sqlite3.connect("db/animals.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # 圓餅圖：花色分布前 8 名
        cursor.execute("""
            SELECT animal_colour AS category, COUNT(*) as count
            FROM animals
            WHERE shelter_name = ?
              AND animal_colour IS NOT NULL
              AND animal_colour != ''
            GROUP BY animal_colour
            ORDER BY count DESC
            LIMIT 8
        """, (shelter,))
        pie_data = [{"kind": row["category"], "count": row["count"]} for row in cursor.fetchall()]

        # 折線圖：近一年內每月各物種數量
        cursor.execute("""
            SELECT substr(animal_createtime, 1, 7) AS month,
                   animal_kind,
                   COUNT(*) AS count
            FROM animals
            WHERE shelter_name = ?
              AND substr(animal_createtime, 1, 7) >= strftime('%Y-%m', 'now', '-12 months')
            GROUP BY month, animal_kind
            ORDER BY month ASC
        """, (shelter,))
        raw_line = cursor.fetchall()

    # 整理折線資料
    months = sorted(set(row["month"] for row in raw_line))
    kind_map = {"貓": "貓", "狗": "狗"}
    data_by_kind = {"貓": {}, "狗": {}, "其他": {}}

    for row in raw_line:
        month = row["month"]
        kind = row["animal_kind"] or ""
        label = kind_map[kind] if kind in kind_map else "其他"
        data_by_kind[label][month] = row["count"]

    # 組裝資料為固定格式
    line_data = {
        "months": months,
        "series": [
            {"label": k, "data": [data_by_kind[k].get(m, 0) for m in months]}
            for k in ["貓", "狗", "其他"]
        ]
    }

    return jsonify({
        "pie": pie_data,
        "line": line_data
    })

@app.route('/hospital')
def hospital():


    with sqlite3.connect("db/hospital.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM hospital
            WHERE 
                typeof(lat) IN ('real', 'integer') AND
                typeof(lon) IN ('real', 'integer') AND
                lat BETWEEN 21 AND 26 AND
                lon BETWEEN 119 AND 123
        """)
        rows = cursor.fetchall()

    hospitals = [{
        "name": row["name"],
        "city": row["city"],
        "address": row["address"],
        "phone": row["phone"],
        "lat": row["lat"],
        "lon": row["lon"]
    } for row in rows]

    return render_template("hospital.html", hospitals=hospitals) #cheng

# tasks: 登入

@app.route('/login', methods=['GET', 'POST'])
def login():

    #cheng到登入頁面 先清楚之前登入的
    session.pop('email', None)  # 清掉 session 的 email
    logout_user()               # 登出 Flask-Login 的使用者

    if 'email' in session:
        return redirect(url_for('index'))
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    isRegistered = request.args.get('isRegistered', 'False')
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        # Replace this with your actual user authentication logic
        user = USER(email=email, password=password) 
        if user.isAuth():
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password')
    if isRegistered=="True":
        return render_template('login.html', isRegistered = True, google_oauth2_client_id = GOOGLE_OAUTH2_CLIENT_ID)
    else:
        return render_template('login.html', isRegistered = False, google_oauth2_client_id = GOOGLE_OAUTH2_CLIENT_ID)


# ...cheng...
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
            user.register()
            flash('Registration successful! Please login.')
            print("Registration successful!")
            return redirect(url_for('login', isRegistered='True'))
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



@app.route('/match', methods=['GET', 'POST'])
def match():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    saved_ids = get_saved_animal_ids(current_user.email)
    if request.method == 'POST':
        skip_id = request.form.get('skip_animal_id')
        if skip_id:
            save_animal(skip_id, current_user.email)
            saved_ids.add(skip_id)
    all_animals = search_animals(limit=500)
    available_animals = [a for a in all_animals if str(a['animal_id']) not in saved_ids]
    animal = random.choice(available_animals) if available_animals else None
    return render_template("match.html", animal=animal)


@app.route('/save', methods=['GET', 'POST'])
def save():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    if request.method == 'POST':
        animal_id = request.form.get('animal_id')
        if animal_id:
            save_animal(animal_id, current_user.email)
        return redirect(url_for('save'))
    saved_ids = list(get_saved_animal_ids(current_user.email))
    saved_animals = get_animal_by_ids(saved_ids, current_user.email)
    page = int(request.args.get('page', 1))
    per_page = 12
    total_items = len(saved_animals)
    total_pages = max(1, math.ceil(total_items / per_page))
    start = (page - 1) * per_page
    end = start + per_page
    animals = saved_animals[start:end]
    return render_template("save.html", animals=animals, page=page, total_pages=total_pages)



@app.route("/quizstart")
def quiz_start():
    return render_template("quiz_start_page.html")


@app.route("/quiz")
def quiz():
    return render_template("quiz.html")


@app.route("/recommend")
def recommend():
    animal_type = request.args.get("type")
    conn = sqlite3.connect("db/animals.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM animals
        WHERE animal_kind = ?
        AND album_file IS NOT NULL
        AND animal_status = 'OPEN'
        ORDER BY RANDOM() LIMIT 1
    """, (animal_type,))
    row = cur.fetchone()
    conn.close()
    return jsonify(dict(row)) if row else jsonify({"error": "找不到符合條件的動物"}), 404

#cheng刪除
@app.route('/delete_save/<animal_id>', methods=['POST'])
@login_required
def delete_save(animal_id):
    email = current_user.email  # 假設你用 Flask-Login 且 user 有 email 屬性
    delete_saved_animal(animal_id, email)
    return jsonify({'success': True})



if __name__ == '__main__':

    create_table()        # 建表
    update_animals_job()  # 先同步更新一次
    
    # 啟動排程背景執行緒
    t = Thread(target=scheduler_thread, daemon=True)
    t.start()
    app.run(debug=True)