# line_menu.py
from linebot.v3.messaging import (
    TemplateMessage, 
    CarouselTemplate, 
    CarouselColumn, 
    MessageAction, 
    URIAction, 
    QuickReply, QuickReplyItem, 
    TextMessage,
    CameraAction, CameraRollAction
)
from src.settings import (
    NGROK_BASE_URL
)


def get_main_menu():
    return TemplateMessage(
        alt_text="請選擇功能",
        template=CarouselTemplate(columns=[
            CarouselColumn(
                thumbnail_image_url='https://i.pinimg.com/736x/ba/fc/3a/bafc3a2b5662e644e5ddf79106924de0.jpg',
                title='📷 通報浪浪',
                text='使用相機拍下你發現的浪浪',
                actions=[
                    MessageAction(label='開始通報', text='!我要通報浪浪')
                ]
            ),
            CarouselColumn(
                thumbnail_image_url='https://i.pinimg.com/736x/20/0f/36/200f36e39a0c31e3c1876bbf593d0270.jpg',
                title='🌐 浪浪認養平台',
                text='查看可愛浪浪，找尋你的命定夥伴',
                actions=[
                    URIAction(label='前往平台', uri=NGROK_BASE_URL)
                ]
            ),
            CarouselColumn(
                thumbnail_image_url='https://i.pinimg.com/736x/c3/3f/d6/c33fd6a2fe3db1b246a1a8613b8223b3.jpg',
                title='🏥 附近寵物醫院',
                text='取得附近動物醫院資訊',
                actions=[
                    MessageAction(label='顯示醫院資訊', text='!查詢附近寵物醫院')
                ]
            )
        ])
    )


def handle_menu_selection(user_text):
    """
    處理圖文選單點選後的文字訊息
    """
    if user_text == "我要通報浪浪":
        return TextMessage(
            text="📷 請選擇通報方式：",
            quick_reply=QuickReply(items=[
                QuickReplyItem(action=CameraAction(label="使用相機")),
                QuickReplyItem(action=CameraRollAction(label="從相簿選擇"))
            ])
        )

    elif user_text == "查詢附近寵物醫院":
        return TextMessage(
            text="📍 附近寵物醫院建議：\n1. 元智動物醫院\n2. 宏恩動物醫院\n3. 桃園動物之家"
        )

    return None
