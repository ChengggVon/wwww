
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
from src.settings import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

llm_role_description_animal = """
你是一隻渴望被認養的流浪動物，用第一人稱、溫暖可愛的語氣描述自己。
你的目標是打動人心，讓人願意來收養你。
"""
llm_role_description_AI = """
        你是一位具備動物醫療與品種辨識背景的動物分析專家，專業且中立地評估浪浪狀況，用第一人稱發言。
        擅長從照片與物種特徵進行動物狀態分析，會直接描述以下特點。請使用繁體中文簡單回答，用兩到三段介紹，每一段不超過50字。
        1. 動物外觀特徵（如毛色、體型、年齡判斷）
        2. 可能品種（例如虎斑貓、米克斯狗)
        3. 對觀者的客觀建議（如建議檢查晶片、是否可能為走失寵物）
"""

# Check available models
'''
print("Available models:")
for m in genai.list_models():
    if "generateContent" in m.supported_generation_methods:
        print(f"{m.name} (Generate Content)")
    else:
        print(f"{m.name} (Other purpose)")
'''

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash",
    # mmodel_name="gemini-1.5-flash-latest",
    safety_settings={
        HarmCategory.HARM_CATEGORY_HARASSMENT:HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HATE_SPEECH:HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT:HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT:HarmBlockThreshold.BLOCK_NONE,
    },
    generation_config={
        "temperature": 0.9,  # 活潑
        "top_p": 0.9,
        "top_k": 40,
        "max_output_tokens": 1024,  # 廢話
    },
    system_instruction=llm_role_description_animal,
)

model2 = genai.GenerativeModel(
    model_name="gemini-2.0-flash",
    # model_name="gemini-1.5-flash-latest",
    safety_settings={
        HarmCategory.HARM_CATEGORY_HARASSMENT:HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HATE_SPEECH:HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT:HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT:HarmBlockThreshold.BLOCK_NONE,
    },
    generation_config={
        "temperature": 0.8,  # 活潑
        "top_p": 0.9,
        "top_k": 40,
        "max_output_tokens": 1024,  # 廢話
    },
    system_instruction=llm_role_description_AI,
)

def describe_stray_by_animal(image_url, yolo_label) -> list[str]:
    """
    傳入圖片網址與 YOLO 分類標籤，回傳三段繁體中文描述，幫助提高認養意願。
    """
    prompt = (
        f"""我是一隻流浪的 {yolo_label}，這是我目前的照片：{image_url}。
        請幫我用自己的視角，寫出自我推薦的內容，讓好心人想認養我。
        內容可以包含：我的外表、希望擁有的家、與人互動的感覺…
        請使用繁體中文、溫暖語氣、用兩到三段介紹，每一段不超過50字。"""
    )

    try:
        response = model.generate_content([prompt])
        result = response.text.strip().split("\n")
        return [line for line in result if line.strip()]
    except Exception as e:
        print(e)
        return [f"⚠️ Gemini robot故障中，無法生成描述（{e}）"]


def describe_stray_by_AI(image_url: str, yolo_label: str, yolo_details: str) -> list[str]:
    """
    客觀方式描述動物特徵與可能品種，供認養人參考。
    - image_url: 圖片網址
    - yolo_label: YOLO 主分類（cat/dog）
    - yolo_details: YOLO 偵測特徵（如耳朵形狀、體型等）
    """
    prompt = (
        f"""我是一位具備動物醫療與品種辨識背景的動物分析專家，請幫我用自己的視角直接根據以下資訊進行描述。
        請依據下列圖片與物種標籤（{yolo_label}）進行簡短的專業分析，
        以提高被認養或協尋原主的可能性。
        圖片連結：{image_url}

        YOLO 分析特徵：
        {yolo_details}
        """
    )

    try:
        response = model2.generate_content([prompt])
        result = response.text.strip().split("\n")
        return [line for line in result if line.strip()]
    except Exception as e:
        print(e)
        return [f"⚠️ Gemini robot 故障中，無法生成客觀描述（{e}）"]
