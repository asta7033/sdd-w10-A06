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

# ---------------- W12 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected
