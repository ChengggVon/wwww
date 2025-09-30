
from linebot.v3.messaging import (
    ApiClient, 
    MessagingApi, 
    ReplyMessageRequest, 
    TextMessage,
    ImageMessage, 
    MessagingApiBlob, 
    LocationAction, 
    QuickReply, 
    QuickReplyItem,
    PushMessageRequest,
    TemplateMessage,
    CarouselTemplate,
    CarouselColumn,
    PostbackAction,
)
from src.utils.yolo import is_dog_or_cat_yolo
from src.line_menu import get_main_menu, handle_menu_selection
import requests
from src.settings import (
    ALLOWED_GROUP_IDS,
    NGROK_BASE_URL
)
from src.utils.gemini import describe_stray_by_animal, describe_stray_by_AI
import os, json
from datetime import datetime, timedelta



#####     Global Variable     #####
personal_status = {} # 使用者狀態紀錄（user_id: 是否已成功上傳貓狗圖片）
personal_image_info = {}  # 紀錄圖片與座標對應資訊
pending_push = {}  # user_id -> dict with lat, lng, url, gemini_text, gemini_text_ai
# personal_yolo_label = {}
# personal_group_id = {}    # 新增：紀錄使用者對應的群組 ID
#####     ---------------     #####

# thinking anime
def send_loading_animation(user_id, channel_access_token):
    url = "https://api.line.me/v2/bot/chat/loading/start"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {channel_access_token}"
    }
    data = {
        "chatId": user_id,
        "loadingSeconds": 5  # 顯示動畫秒數，可調整
    }
    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 202:
        print("Loading animation sent successfully")
    else:
        print(f"Error sending loading animation: {response.status_code}, {response.text}")

def convert_local_path_to_url(image_path):
    relative_path = os.path.relpath(image_path, start='.')
    return relative_path.replace("\\", "/")


def handle_personal_event(event, content_type, configuration, channel_access_token):
    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        # Follow event
        if content_type == "follow":
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[get_main_menu()]
                )
            )

        # 文字處理
        elif content_type == "text":
            user_text = event.message.text
            print(user_text)
            if user_text == "!主選單":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[get_main_menu()]
                    )
                )
                return
            
            if user_text.startswith("!"):
                reply = handle_menu_selection(user_text[1:])
                if reply:
                    # 若 reply 為 list（多訊息）才展開，否則包進 list 中
                    messages = reply if isinstance(reply, list) else [reply]
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=messages
                        )
                    )

        # 圖片處理
        elif content_type == "image":
            message_id = event.message.id
            os.makedirs("data/receive_image", exist_ok=True)
            os.makedirs("data/result_image", exist_ok=True)

            save_path = os.path.join("data/receive_image", f"received_{message_id}.jpg")
            output_path = os.path.join("data/result_image", f"result_{message_id}.jpg")


            # loading 動畫 (若為個人聊天，發送思考動畫)
            if event.source.user_id:
                send_loading_animation(event.source.user_id, channel_access_token)

            blob_api = MessagingApiBlob(api_client)
            content = blob_api.get_message_content(message_id) # 已是 bytes
            with open(save_path, "wb") as f:
                f.write(content)

            # YOLOv8模型判斷是否為貓或狗
            found, yolo_label, yolo_detail= is_dog_or_cat_yolo(save_path, output_path)

            if found:
                # 更新使用者上傳狀態為 True
                personal_status[event.source.user_id] = True
                personal_image_info[event.source.user_id] = {
                    "ori_path": save_path,
                    "yolo_path": output_path,
                    "yolo_label": yolo_label,
                    "yolo_detail": yolo_detail
                }

                output_path = convert_local_path_to_url(output_path)
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="✅ 圖片已接收，我們將進行分析，感謝通報！"),
                            ImageMessage(
                                original_content_url=f"{NGROK_BASE_URL}/{output_path}",
                                preview_image_url=f"{NGROK_BASE_URL}/{output_path}"
                            ),
                            TextMessage(
                                text="📍 請分享您目前的位置：",
                                quick_reply=QuickReply(items=[
                                    QuickReplyItem(action=LocationAction(label="傳送位置"))
                                ])
                            )
                        ]
                    )
                )
            else:
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[TextMessage(text="⚠️ 請拍攝浪浪，或拍攝更清晰的照片，謝謝！")]
                    )
                )

        # 定位處理
        elif content_type == "location":
            sender = event.source.user_id

            # 檢查是否為有效使用者上傳過圖片
            if not personal_status.get(sender):
                print(f"[位置忽略] 尚未上傳有效圖片 user={sender}")
                return
            
            if event.source.user_id:
                send_loading_animation(event.source.user_id, channel_access_token)

            
            lat = event.message.latitude
            lng = event.message.longitude
            print(f"[位置通報] user={sender}, lat={lat}, lng={lng}")

            # 清除狀態（避免多次送位置）
            personal_status[sender] = False
            image_info = personal_image_info.get(sender)
            yolo_label = image_info.get("yolo_label", "動物")
            yolo_detail = image_info.get("yolo_detail", "")
            image_url = f"{NGROK_BASE_URL}/{convert_local_path_to_url(image_info['ori_path'])}"
            image_yolo_url = f"{NGROK_BASE_URL}/{convert_local_path_to_url(image_info['yolo_path'])}"
            print("[✅ 圖片 URL 回傳]", image_url)

            # 建立地圖與 gemini 文案
            caption_list = describe_stray_by_animal(image_url, yolo_label)
            gemini_text = "✨ 浪浪自我介紹：\n" + "\n".join(f"• {line}" for line in caption_list)

            caption_list_ai = describe_stray_by_AI(image_url, yolo_label, yolo_detail)
            gemini_text_ai = "🔍 浪浪AI推薦：\n" + "\n".join(f"• {line}" for line in caption_list_ai)

            # 儲存待推播資料
            pending_push[sender] = {
                "class": yolo_label,
                "lat": lat,
                "lng": lng,
                "image_url": image_url,
                "image_yolo_url": image_yolo_url,
                "gemini_text": gemini_text,
                "gemini_text_ai": gemini_text_ai
            }
            def safe_text_excerpt(text, limit=60):
                return (text.replace("\n", " ")[:limit - 3] + "...") if len(text) > limit else text

            

            try:
                carousel = TemplateMessage(
                    alt_text="請選擇你要推播的描述版本",
                    template=CarouselTemplate(
                        columns=[
                            CarouselColumn(
                                title="客觀描述",
                                text=safe_text_excerpt(gemini_text),
                                actions=[
                                    PostbackAction(label="使用此描述", data="push=objective")
                                ]
                            ),
                            CarouselColumn(
                                title="AI推薦",
                                text=safe_text_excerpt(gemini_text_ai),
                                actions=[
                                    PostbackAction(label="使用此描述", data="push=ai")
                                ]
                            )
                        ]
                    )
                )

                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[carousel]
                    )
                )

            # debug 
            except Exception as e:
                import traceback
                print("[❌ handle_personal_event 發生錯誤]", e)
                traceback.print_exc()

def handle_personal_postback(event, configuration):
    with ApiClient(configuration) as api_client:
        sender = event.source.user_id
        data = event.postback.data

        if data.startswith("push="):
            push_data = pending_push.get(sender)
            if not push_data:
                MessagingApi(api_client).reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[TextMessage(text="⚠️ 找不到可推播資料，請重新上傳圖片與位置")]
                    )
                )
                return

            style = data.split("=")[1]
            text_to_send = push_data["gemini_text"] if style == "objective" else push_data["gemini_text_ai"]
            maps_url = f"https://www.google.com/maps?q={push_data['lat']},{push_data['lng']}"
            for group_id in ALLOWED_GROUP_IDS:
                MessagingApi(api_client).push_message_with_http_info(
                    PushMessageRequest(
                        to=group_id,
                        messages=[
                            TextMessage(text="🚨 有熱心市民通報浪浪！"),
                            TextMessage(text=f"📍 點我查看地圖：\n{maps_url}"),
                            ImageMessage(
                                original_content_url=push_data["image_yolo_url"],
                                preview_image_url=push_data["image_yolo_url"]
                            ),
                            TextMessage(text=text_to_send)
                        ]
                    )
                )

            MessagingApi(api_client).reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[TextMessage(text="✅ 成功推播至群組，感謝您的協助！")]
                )
            )

            # 確保資料夾存在
            os.makedirs("data", exist_ok=True)

            # 當下時間（台灣時間）
            now = datetime.utcnow() + timedelta(hours=8)
            record = {
                "user_id": sender,
                "class": push_data["class"],
                "lat": push_data['lat'],
                "lng": push_data['lng'],
                "image_url": push_data["image_url"],
                "text": text_to_send,
                "type": "objective" if style == "objective" else "ai",
                "timestamp": now.strftime("%Y-%m-%d %H:%M:%S")
            }


            # 讀取舊資料
            json_path = "data/reported_cases.json"
            if os.path.exists(json_path):
                with open(json_path, "r", encoding="utf-8") as f:
                    records = json.load(f)
            else:
                records = []

            # 加入新紀錄並寫回檔案
            records.append(record)
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(records, f, ensure_ascii=False, indent=2)


            del pending_push[sender]




    #         caption_list = describe_stray_by_animal(full_image_url, yolo_label)
    #         gemini_text = "✨ 浪浪自我介紹：\n" + "\n".join(f"• {line}" for line in caption_list)

    #         caption_list_ai = describe_stray_by_AI(full_image_url, yolo_label, yolo_detail)
    #         gemini_text_ai = "🔍 浪浪AI推薦：\n" + "\n".join(f"• {line}" for line in caption_list_ai)

    #         for group_id in ALLOWED_GROUP_IDS:
    #             group_bot_api = MessagingApi(api_client)
    #             group_bot_api.push_message_with_http_info(
    #                 PushMessageRequest(
    #                     to=group_id,
    #                     messages=[
    #                        TextMessage(text=(
    #                             f"🚨 有熱心市民回報疑似浪浪\n"
    #                             f"📍 位置：{lat:.5f}, {lng:.5f}"
    #                         )),
    #                         TextMessage(text=
    #                                     f"查看地圖：https://www.google.com/maps?q={lat},{lng}"),
    #                         ImageMessage(
    #                             original_content_url=full_image_url,
    #                             preview_image_url=full_image_url
    #                         ),
    #                         TextMessage(text=gemini_text),
    #                         TextMessage(
    #                             text=f"📸 查看完整圖片：{full_image_url}"
    # )
    #                     ]
    #                 )
    #             )


    #         line_bot_api.reply_message_with_http_info(
    #             ReplyMessageRequest(
    #                 reply_token=event.reply_token,
    #                 messages=[TextMessage(text="✅ 位置已收到，我們會持續關注該區域，感謝通報")]
    #             )
    #         )
