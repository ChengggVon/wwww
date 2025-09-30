
from linebot.v3.messaging import (
    ApiClient, MessagingApi, ReplyMessageRequest,
)
from linebot.v3.messaging.models import StickerMessage, TextMessage, Emoji, URIAction, TemplateMessage, CarouselTemplate, CarouselColumn
from src.settings import NGROK_BASE_URL

def handle_group_event(event, content_type, configuration):
    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        if content_type == "text":
            group_text = event.message.text.strip()
            if group_text == "!主選單":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[TextMessage(text="📣 群組目前僅支援圖片通報與位置確認，請直接上傳圖片！")]
                    )
                )
            elif event.message.text.strip() == "!群組ID查詢":
                group_id = event.source.group_id
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[TextMessage(text=f"🔍 本群組 ID 為：{group_id}")]
                        )
                    )
            else:
                # 任何非指定指令的文字，推播網站連結卡片
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TemplateMessage(
                                alt_text="📢 浪浪認養平台連結",
                                template=CarouselTemplate(columns=[
                                    CarouselColumn(
                                        thumbnail_image_url="https://i.pinimg.com/736x/20/0f/36/200f36e39a0c31e3c1876bbf593d0270.jpg",  # 或換成本地端圖片
                                        title="🌐 浪浪認養平台",
                                        text="查看可愛浪浪，找尋你的命定夥伴",
                                        actions=[
                                            URIAction(label="前往平台", uri=NGROK_BASE_URL)
                                        ]
                                    )
                                ])
                            )
                        ]
                    )
                )
                                    

        elif content_type == "image":
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[TextMessage(text="📸 圖片接收中，未來將支援群組通報流程！")]
                )
            )

        elif content_type == "location":
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[TextMessage(text="📍 已收到位置資訊！若為通報用途請使用個人模式。")]
                )
            )
        # 群組加入訊息
        elif content_type == "join":
            with ApiClient(configuration) as api_client:
                line_bot_api = MessagingApi(api_client)
                messages = [
                    StickerMessage(
                        type="sticker",
                        package_id="11537",
                        sticker_id="52002734"
                    ),
                    TextMessage(
                        type="text",
                        text="$ 嗨大家好，我是浪浪通報小助手！我將及時通報浪浪的資訊讓大家知道(˶‾᷄ ⁻̫ ‾᷅˵)",
                        emojis=[Emoji(index=0, product_id="670e0cce840a8236ddd4ee4c", emoji_id="134")]
                    ),
                    TextMessage(
                        type="text",
                        text="想要通報或是獲取更多資訊的話，可以加我好友了解更多ㄛ！ฅ^•ﻌ•^ฅ"
                    )
                ]
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=messages
                    )
                )
