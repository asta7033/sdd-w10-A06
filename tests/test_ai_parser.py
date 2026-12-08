"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("【登記】|【雨傘】|圖書館。", "我在圖書館撿到一把雨傘", "action", "登記"),
    ("認領|未知|未知", "我要認領 3 號", "item_id", 3),
    ("查詢|耳機|教室", "我在教室遺失耳機", "category", "耳機"),
    ("查詢|耳機|月球", "我在月球遺失耳機", "location", "未知"),
])
def test_parse_first_round_task_cases(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


def test_parse_report_umbrella():
    result = ai_parser.parse_reply("登記|雨傘|操場", "我在操場撿到一把雨傘")
    assert result == {
        "action": "登記",
        "category": "雨傘",
        "location": "操場",
        "item_id": None,
    }


def test_parse_search_bottle():
    result = ai_parser.parse_reply("查詢|水壺|餐廳", "我的水壺掉在餐廳")
    assert result == {
        "action": "查詢",
        "category": "水壺",
        "location": "餐廳",
        "item_id": None,
    }


def test_parse_claim_item_number():
    result = ai_parser.parse_reply("認領|雨傘|圖書館", "我要認領 23 號雨傘")
    assert result == {
        "action": "認領",
        "category": "雨傘",
        "location": "圖書館",
        "item_id": 23,
    }


# ---------------- 第二輪：邊界與錯誤情況 ----------------

# 編號：兩位數要完整抓到；國字編號抓不到；AI 回覆裡的數字不採用
@pytest.mark.parametrize("reply, user_text, expected_id", [
    ("認領|未知|未知", "我要認領 12 號", 12),
    ("認領|未知|未知", "我要認領三號", None),
    ("認領|雨傘|未知 5", "我要認領雨傘", None),
])
def test_item_id_from_user_text(reply, user_text, expected_id):
    assert ai_parser.parse_reply(reply, user_text)["item_id"] == expected_id


# AI 少回欄位或完全沒回覆時，缺的欄位都是「未知」
@pytest.mark.parametrize("reply, expected", [
    ("查詢|耳機", {"action": "查詢", "category": "耳機", "location": "未知"}),
    ("", {"action": "未知", "category": "未知", "location": "未知"}),
])
def test_missing_fields_are_unknown(reply, expected):
    result = ai_parser.parse_reply(reply, "隨便說說")
    for field, value in expected.items():
        assert result[field] == value


# 類別欄出現兩個類別時，取最早出現的那一個
@pytest.mark.parametrize("reply, expected", [
    ("查詢|雨傘水壺|餐廳", "雨傘"),
    ("查詢|水壺雨傘|餐廳", "水壺"),
])
def test_two_categories_takes_first(reply, expected):
    assert ai_parser.parse_reply(reply, "隨便說說")["category"] == expected


# AI 沒說動作（第一欄不是三種動作之一）時，動作是「未知」
def test_no_action_is_unknown():
    assert ai_parser.parse_reply("未知|雨傘|圖書館", "雨傘")["action"] == "未知"


# 關鍵字版假 AI：「有人撿到」是查詢、「我在…撿到」是登記
@pytest.mark.parametrize("user_text, expected_action", [
    ("有人撿到學生證嗎", "查詢"),
    ("我在操場撿到一個水壺", "登記"),
    ("我要認領 2 號", "認領"),
])
def test_keyword_ask_action(user_text, expected_action):
    ask = ai_parser.make_keyword_ask()
    assert ai_parser.parse_message(user_text, ask)["action"] == expected_action


# ---------------- W12 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected
