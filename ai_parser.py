"""AI 解讀層：把使用者的一句話，轉成程式看得懂的欄位。


這一層的規矩：
- 不碰資料庫、不判斷商業規則。
- AI 的回覆一律「不直接相信」：從回覆中找允許清單裡的值，找不到就當「未知」。
- 真的 AI 與假的 AI 都是「給一句話、回一行字」的函式，可以互換。
"""
import re
import time
from config import ACTIONS, CATEGORIES, LOCATIONS


SYSTEM_PROMPT = f"""你是校園失物招領系統的解讀助手。請從使用者的話判斷三件事：
1. 動作：登記（撿到東西要交出）、查詢（找自己掉的東西）、認領（要領回某個編號的物品）
2. 物品類別：{"、".join(CATEGORIES)}
3. 地點：{"、".join(LOCATIONS)}
只回覆一行，格式：動作|類別|地點
看不出來的欄位寫「未知」。不要解釋。"""




def make_groq_ask(client, model, reasoning_effort="low", max_retries=2):
    """真的 AI：回傳一個 ask(使用者的話) 函式。失敗時回傳空字串。"""
    def ask(user_text):
        for attempt in range(max_retries + 1):
            try:
                resp = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "system", "content": SYSTEM_PROMPT},
                              {"role": "user", "content": user_text}],
                    reasoning_effort=reasoning_effort)
                return resp.choices[0].message.content or ""

def to_halfwidth_digits(text):
    """W12 新增：把全形數字（０～９）換成半形（0～9）。"""
    table = str.maketrans("０１２３４５６７８９", "1234567890")
    return text.translate(table)
