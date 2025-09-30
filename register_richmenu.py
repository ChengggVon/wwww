import requests
import json
import configparser
import sys

def main():
    config = configparser.ConfigParser()
    config.read('config.ini', encoding='utf-8')

    channel_access_token = config['Line']['CHANNEL_ACCESS_TOKEN']
    if channel_access_token is None:
        print('Specify LINE_CHANNEL_ACCESS_TOKEN as environment variable.')
        sys.exit(1)

    # 建立 Rich Menu
    with open("./data/richmenu.json", "r", encoding="utf-8") as f:
        richmenu_config = json.load(f)

    create_url = "https://api.line.me/v2/bot/richmenu"
    headers = {
        "Authorization": f"Bearer {channel_access_token}",
        "Content-Type": "application/json"
    }
    res = requests.post(create_url, headers=headers, json=richmenu_config)
    print("建立 RichMenu 回應：", res.status_code, res.text)

    richmenu_id = res.json().get("richMenuId")
    if not richmenu_id:
        print("無法取得 richMenuId，請確認 token 與格式")
        exit()

    # 上傳圖片
    image_url = f"https://api-data.line.me/v2/bot/richmenu/{richmenu_id}/content"
    headers_img = {
        "Authorization": f"Bearer {channel_access_token}",
        "Content-Type": "image/jpeg"
    }
    with open("./data/richmenu_demo2.jpg", "rb") as f:
        res_img = requests.post(image_url, headers=headers_img, data=f)
        print("圖片上傳結果：", res_img.status_code, res_img.text)

    # 綁定所有使用者
    bind_url = f"https://api.line.me/v2/bot/user/all/richmenu/{richmenu_id}"
    res_bind = requests.post(bind_url, headers={"Authorization": f"Bearer {channel_access_token}"})
    print("綁定所有使用者結果：", res_bind.status_code, res_bind.text)


if __name__ == "__main__":
    # 當再次更改richmenu時才需要再次執行
    main()
