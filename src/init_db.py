import sqlite3
import requests
import schedule
import time

DB_PATH = "db/animals.db"

def create_table():
    # 建立資料表，若不存在就新建一個名為 animals 的表
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS animals (
            animal_id TEXT PRIMARY KEY,
            animal_subid TEXT,
            animal_area_pkid TEXT,
            animal_shelter_pkid TEXT,
            animal_place TEXT,
            animal_kind TEXT,
            animal_Variety TEXT,
            animal_sex TEXT,
            animal_bodytype TEXT,
            animal_colour TEXT,
            animal_age TEXT,
            animal_sterilization TEXT,
            animal_bacterin TEXT,
            animal_foundplace TEXT,
            animal_title TEXT,
            animal_status TEXT,
            animal_remark TEXT,
            animal_caption TEXT,
            animal_opendate TEXT,
            animal_closeddate TEXT,
            animal_update TEXT,
            animal_createtime TEXT,
            shelter_name TEXT,
            album_file TEXT,
            album_update TEXT,
            cDate TEXT,
            shelter_address TEXT,
            shelter_tel TEXT
        )
        ''')
        conn.commit()

def fetch_data_from_api():
     # 從指定的API網址取得動物資料（JSON格式）
    url = "https://data.moa.gov.tw/Service/OpenData/TransService.aspx?UnitId=QcbUEzN6E6DL&IsTransData=1"
    response = requests.get(url)
    response.raise_for_status()  # 若回傳狀態非200，則拋出錯誤
    return response.json()       # 以JSON格式解析回傳資料並回傳


# 根據API資料進行資料庫資料的新增、更新與刪除
def insert_data(data):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()

        # 先查詢資料庫目前已有的 animal_id 與 cDate (資料日期)
        cursor.execute('SELECT animal_id, cDate FROM animals')
        existing = {str(row[0]).strip(): row[1] for row in cursor.fetchall()}

        api_ids = set()  # 用來記錄API回傳所有的 animal_id
        to_insert = []   # 待新增資料清單
        to_update = []    # 待更新資料清單

        # 逐筆處理API資料
        for item in data:
            animal_id = str(item.get("animal_id", "")).strip()  # 取動物ID
            cDate = item.get("cDate", "")                        # 取資料日期
            api_ids.add(animal_id)                             # 記錄此ID

            if not animal_id:
                continue                       # 若無ID，跳過該筆資料

            # 將欄位整理成tuple，方便插入資料庫
            record = (
                animal_id,
                item.get("animal_subid", ""),
                item.get("animal_area_pkid", ""),
                item.get("animal_shelter_pkid", ""),
                item.get("animal_place", ""),
                item.get("animal_kind", ""),
                item.get("animal_Variety", "").strip(),
                item.get("animal_sex", ""),
                item.get("animal_bodytype", ""),
                item.get("animal_colour", ""),
                item.get("animal_age", ""),
                item.get("animal_sterilization", ""),
                item.get("animal_bacterin", ""),
                item.get("animal_foundplace", ""),
                item.get("animal_title", ""),
                item.get("animal_status", ""),
                item.get("animal_remark", ""),
                item.get("animal_caption", ""),
                item.get("animal_opendate", ""),
                item.get("animal_closeddate", ""),
                item.get("animal_update", ""),
                item.get("animal_createtime", ""),
                item.get("shelter_name", ""),
                item.get("album_file") or "https://via.placeholder.com/300x200?text=No+Image",
                item.get("album_update", ""),
                cDate,
                item.get("shelter_address", ""),
                item.get("shelter_tel", "")
            )

             # 判斷此animal_id是否已存在資料庫中
            if animal_id not in existing:
                # 不存在就加入新增清單
                to_insert.append(record)
            elif cDate and cDate > (existing[animal_id] or ""):
                 # 已存在且API資料日期較新，加入更新清單
                to_update.append(record)

        # 插入新資料
        if to_insert:
            cursor.executemany('''
                INSERT INTO animals VALUES (
                    ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
                )
            ''', to_insert)
            print(f"✅ 插入了 {len(to_insert)} 筆新資料")

        # 更新資料
        if to_update:
            cursor.executemany('''
                UPDATE animals SET
                    animal_subid = ?, animal_area_pkid = ?, animal_shelter_pkid = ?, animal_place = ?,
                    animal_kind = ?, animal_Variety = ?, animal_sex = ?, animal_bodytype = ?, animal_colour = ?,
                    animal_age = ?, animal_sterilization = ?, animal_bacterin = ?, animal_foundplace = ?,
                    animal_title = ?, animal_status = ?, animal_remark = ?, animal_caption = ?, animal_opendate = ?,
                    animal_closeddate = ?, animal_update = ?, animal_createtime = ?, shelter_name = ?, album_file = ?,
                    album_update = ?, cDate = ?, shelter_address = ?, shelter_tel = ?
                WHERE animal_id = ?
            ''', [r[1:] + (r[0],) for r in to_update])
            print(f"🔁 更新了 {len(to_update)} 筆資料")

        # 刪除已不存在的資料
        to_delete = set(existing.keys()) - api_ids
        if to_delete:
            cursor.executemany('DELETE FROM animals WHERE animal_id = ?', [(aid,) for aid in to_delete])
            print(f"🗑️ 刪除了 {len(to_delete)} 筆已不存在的資料（可能已被認養）")

        if not to_insert and not to_update and not to_delete:
            print("✅ 沒有變更")

        conn.commit()

def update_animals_job():
     # 排程任務執行：抓API資料並更新資料庫
    print("Updating animal data...")
    try:
        data = fetch_data_from_api()
        insert_data(data)
        print(f"✔ 更新完成：{time.strftime('%Y-%m-%d %H:%M:%S')}")
    except Exception as e:
        print(f"❌ 更新失敗：{e}")

def scheduler_thread():
    # 啟動排程工作，每10分鐘執行一次update_animals_job
    import schedule
    import time

    schedule.every(10).minutes.do(update_animals_job)
    print("📅 排程啟動中，每10分鐘更新一次")
    while True:
        schedule.run_pending()
        time.sleep(1)