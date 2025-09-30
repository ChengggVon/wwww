
from flask import Blueprint, request, abort, send_from_directory
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.webhooks import (
    MessageEvent, TextMessageContent, ImageMessageContent,
    LocationMessageContent, FollowEvent,
    JoinEvent,
    PostbackEvent
)
import configparser, sys
from linebot.v3.messaging import (
    Configuration, 
    ApiClient, 
    MessagingApi,
    ReplyMessageRequest,
)
from linebot.v3.messaging.models import StickerMessage, TextMessage, Emoji

from src.handlers.personal import handle_personal_event, handle_personal_postback  # 處理個人事件
from src.handlers.group import handle_group_event        # 處理群處事件

from src.settings import (
    CHANNEL_SECRET,
    CHANNEL_ACCESS_TOKEN,
    ALLOWED_GROUP_IDS,
    NGROK_BASE_URL
)


linebot_bp = Blueprint('linebot', __name__)

# config = configparser.ConfigParser()
# config.read('config.ini')

# channel_access_token = config['Line']['CHANNEL_ACCESS_TOKEN']
# channel_secret = config['Line']['CHANNEL_SECRET']

# if channel_secret is None:
#     print('Specify LINE_CHANNEL_SECRET as environment variable.')
#     sys.exit(1)
# if channel_access_token is None:
#     print('Specify LINE_CHANNEL_ACCESS_TOKEN as environment variable.')
#     sys.exit(1)

handler = WebhookHandler(CHANNEL_SECRET)
configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)

# Webhook 入口 
@linebot_bp.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

@linebot_bp.route('/data/<path:filename>')
def serve_file(filename):
    return send_from_directory('.', f"data/{filename}")



# 將個人與群組事件分開處理
@handler.add(FollowEvent)
def handle_follow(event):
    handle_personal_event(event, 'follow', configuration=configuration, channel_access_token=CHANNEL_ACCESS_TOKEN)


@handler.add(JoinEvent)
def handle_join(event):
    handle_group_event(event, 'join', configuration=configuration)


@handler.add(MessageEvent, message=TextMessageContent)
def handle_text(event):
    if event.source.type == 'user':
        handle_personal_event(event, 'text', configuration=configuration, channel_access_token=CHANNEL_ACCESS_TOKEN)
    else:
        handle_group_event(event, 'text', configuration=configuration)

@handler.add(MessageEvent, message=ImageMessageContent)
def handle_image(event):
    if event.source.type == 'user':
        handle_personal_event(event, 'image', configuration=configuration, channel_access_token=CHANNEL_ACCESS_TOKEN)
    else:
        handle_group_event(event, 'image', configuration=configuration)

@handler.add(MessageEvent, message=LocationMessageContent)
def handle_location(event):
    if event.source.type == 'user':
        handle_personal_event(event, 'location', configuration=configuration, channel_access_token=CHANNEL_ACCESS_TOKEN)
    else:
        handle_group_event(event, 'location', configuration=configuration)

@handler.add(PostbackEvent)
def handle_postback(event):
    if event.source.type == 'user':
        handle_personal_postback(event, configuration)

