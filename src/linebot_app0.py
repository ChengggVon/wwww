# linebot_app.py
from flask import Blueprint, request, abort
from flask import send_from_directory
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import (
    InvalidSignatureError
)
from linebot.v3.messaging import (
    Configuration, 
    ApiClient, 
    MessagingApi,
    ReplyMessageRequest, 
    TextMessage,
    MessagingApiBlob,
    ImageMessage,
    LocationAction, 
    QuickReply, QuickReplyItem
)
from linebot.v3.webhooks import (
    MessageEvent, 
    TextMessageContent, 
    FollowEvent,
    ImageMessageContent,
    LocationMessageContent
)
from src.line_menu import get_main_menu, handle_menu_selection
import os, sys
import configparser
import requests


#####     Global Variable     #####
user_upload_status = {} # 使用者狀態紀錄（user_id: 是否已成功上傳貓狗圖片）
#####     ---------------     #####


linebot_bp = Blueprint('linebot', __name__)

config = configparser.ConfigParser()
config.read('config.ini')

channel_access_token = config['Line']['CHANNEL_ACCESS_TOKEN']
channel_secret = config['Line']['CHANNEL_SECRET']
if channel_secret is None:
    print('Specify LINE_CHANNEL_SECRET as environment variable.')
    sys.exit(1)
if channel_access_token is None:
    print('Specify LINE_CHANNEL_ACCESS_TOKEN as environment variable.')
    sys.exit(1)
handler = WebhookHandler(channel_secret)
configuration = Configuration(access_token=channel_access_token)

@linebot_bp.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    # parse webhook body
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

# Follow event
@handler.add(FollowEvent)
def handle_follow(event):
    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)
        line_bot_api.reply_message_with_http_info(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[get_main_menu()]
            )
        )

# 文字處理
@handler.add(MessageEvent, message=TextMessageContent)
def handle_text(event):
    user_text = event.message.text
    print(user_text)
    if user_text == "!主選單":
        with ApiClient(configuration) as api_client:
            line_bot_api = MessagingApi(api_client)
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[get_main_menu()]
                )
            )
        return
    if user_text[0] == '!':
        reply = handle_menu_selection(user_text[1:])
        if reply:
            with ApiClient(configuration) as api_client:
                line_bot_api = MessagingApi(api_client)
                # 若 reply 為 list（多訊息）才展開，否則包進 list 中
                messages = reply if isinstance(reply, list) else [reply]
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=messages
                    )
                )

# thinking anime
def send_loading_animation(user_id):
    url = "https://api.line.me/v2/bot/chat/loading/start"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {channel_access_token}",
    }
    data = {
        "chatId": user_id,
        "loadingSeconds": 5  # 顯示動畫秒數，可調整
    }
    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 202:
        print("✅ Loading animation sent successfully")
    else:
        print(f"❌ Error sending loading animation: {response.status_code}, {response.text}")


# 圖片處理
from ultralytics import YOLO
import cv2
yolo_model = YOLO("yolov8n.pt")

def is_dog_or_cat_yolo(image_path: str, output_path: str) -> bool:
    results = yolo_model.predict(source=image_path, save=False, conf=0.25)
    image = cv2.imread(image_path)
    names = results[0].names
    boxes = results[0].boxes
    found = False
    for box in boxes:
        cls_id = int(box.cls[0])
        label = names[cls_id].lower()
        if label in ["cat", "dog"]:
            found = True
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.imwrite(output_path, image)
    return found

@linebot_bp.route('/<path:filename>')
def serve_file(filename):
    return send_from_directory('.', filename)

@handler.add(MessageEvent, message=ImageMessageContent)
def handle_image(event):
    message_id = event.message.id
    print(f"[收到圖片] message_id = {message_id}")

    save_path = f"received_{message_id}.jpg"
    output_path = f"result_{message_id}.jpg"

    # 若為個人聊天，發送思考動畫
    if event.source.type == "user" and event.source.user_id:
        send_loading_animation(event.source.user_id)

    # 用 MessagingApiBlob 下載圖片內容
    with ApiClient(configuration) as api_client:
        blob_api = MessagingApiBlob(api_client)
        content = blob_api.get_message_content(message_id)  # 已是 bytes

        with open(save_path, "wb") as f:
            f.write(content)

    # YOLOv8模型判斷是否為貓或狗
    found = is_dog_or_cat_yolo(save_path, output_path)

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        if found:
            # 更新使用者上傳狀態為 True
            if event.source.type == "user":
                user_id = event.source.user_id
                user_upload_status[user_id] = True

            # 如果是貓或狗，請求使用者分享位置
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[
                        TextMessage(text="✅ 圖片已接收，我們將進行分析，感謝通報！"),
                        ImageMessage(
                            original_content_url=f"https://7a16-61-222-106-115.ngrok-free.app/{output_path}",
                            preview_image_url=f"https://7a16-61-222-106-115.ngrok-free.app/{output_path}"
                        ),
                        TextMessage(
                            text="📍 請分享您目前的位置，以利後續通報地點確認：",
                            quick_reply=QuickReply(items=[
                                QuickReplyItem(action=LocationAction(label="傳送目前位置"))
                            ])
                        )
                    ]
                )
            )
        else:
            # 無法辨識為貓狗
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[
                        TextMessage(text="⚠️ 請拍攝浪浪，或拍攝更清晰的照片，謝謝！")
                    ]
                )
            )



# 定位處理
@handler.add(MessageEvent, message=LocationMessageContent)
def handle_location(event):
    lat = event.message.latitude
    lng = event.message.longitude

    # 檢查是否為有效使用者上傳過圖片
    if event.source.type != "user" or event.source.user_id not in user_upload_status or not user_upload_status[event.source.user_id]:
        print(f"[位置忽略] 尚未上傳有效圖片，user={event.source.user_id}")
        return  # 忽略此位置訊息

    print(f"[位置通報] lat={lat}, lng={lng} by user={event.source.user_id}")

    # 清除狀態（避免多次送位置）
    user_upload_status[event.source.user_id] = False

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)
        line_bot_api.reply_message_with_http_info(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[
                    TextMessage(text=f"✅ 位置已收到，感謝協助通報！我們將持續追蹤此區域浪浪活動")
                ]
            )
        )


