import sqlite3

DB_PATH = "db/animals.db"

def search_animals(city=None, district=None, shelter=None, kind=None, sex=None,
                   colour=None, animal_subid=None, sort='newest', limit=12, offset=0):
    # 這個函式用來搜尋動物資料，依照多個條件過濾、排序，並支援分頁
    query = "SELECT * FROM animals WHERE 1=1"
    params = []

    if city:
        query += " AND animal_place LIKE ?"
        params.append(f'%{city}%')
    if district:
        query += " AND animal_place LIKE ?"
        params.append(f'%{district}%')
    if shelter:
        query += " AND shelter_name LIKE ?"
        params.append(f'%{shelter}%')
    if kind:
        query += " AND animal_kind = ?"
        params.append(kind)
    if sex:
        query += " AND animal_sex = ?"
        params.append(sex)
    if colour:
        query += " AND animal_colour LIKE ?"
        params.append(f'%{colour}%')
    if animal_subid:
        query += " AND animal_subid LIKE ?"
        params.append(f'%{animal_subid}%')

    # ✅ 排序條件
    if sort == 'newest':
        # 依動物資料建立時間倒序排列（最新的在前面）
        query += " ORDER BY animal_createtime DESC"
    elif sort == 'oldest':
         # 依建立時間正序排列（最舊的在前）
        query += " ORDER BY animal_createtime ASC"
    elif sort == 'age_asc':
    # 年齡：CHILD (年輕) < ADULT (年長) < 空白
        query += """ ORDER BY 
        CASE animal_age
            WHEN 'CHILD' THEN 1
            WHEN 'ADULT' THEN 2
            ELSE 3
        END ASC
    """
    elif sort == 'age_desc':
    # 年齡：空白 < ADULT < CHILD（年輕在後面）
        query += """ ORDER BY 
        CASE animal_age
            WHEN 'CHILD' THEN 3
            WHEN 'ADULT' THEN 2
            ELSE 1
        END ASC
    """
    else:
        query += " ORDER BY animal_createtime DESC"

    query += " LIMIT ? OFFSET ?"

    params.extend([limit, offset])

     # 執行查詢並取得結果
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

 # 這個函式用來計算符合條件的動物資料筆數
def count_animals(city=None, district=None, shelter=None, kind=None, sex=None, colour=None, animal_subid=None):
    query = "SELECT COUNT(*) FROM animals WHERE 1=1"
    params = []

    if city:
        query += " AND animal_place LIKE ?"
        params.append(f'%{city}%')
    if district:
        query += " AND animal_place LIKE ?"
        params.append(f'%{district}%')
    if shelter:
        query += " AND shelter_name LIKE ?"
        params.append(f'%{shelter}%')
    if kind:
        query += " AND animal_kind = ?"
        params.append(kind)
    if sex:
        query += " AND animal_sex = ?"
        params.append(sex)
    if colour:
        query += " AND animal_colour LIKE ?"
        params.append(f'%{colour}%')
    if animal_subid:
        query += " AND animal_subid LIKE ?"
        params.append(f'%{animal_subid}%')

    # 執行查詢取得筆數結果
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        result = cursor.fetchone()
        return result[0] if result else 0 # 回傳筆數，若無資料則回傳0

