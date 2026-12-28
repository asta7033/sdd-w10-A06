"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest

import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------

# 第一輪：請從這裡開始加

# 測試登記物品時，不同類別與地點是否符合規則
@pytest.mark.parametrize("category, location, expected_ok", [
    ("水壺", "餐廳", True),    # 正常登記
    ("飛機", "圖書館", False), # 不存在的類別
    ("雨傘", None, False),     # 沒有提供地點
    ("雨傘", "月球", False),   # 不合法的地點
])
def test_report_found_cases(db, category, location, expected_ok):
    result = service.report_found(db, category, location)
    assert result["ok"] is expected_ok


# 測試認領時沒有提供物品編號
def test_claim_without_item_id(sample_db):
    result = service.claim(sample_db, None, "王小明")
    assert result["ok"] is False


# 測試搜尋雨傘是否能找到兩件物品
def test_search_umbrella(sample_db):
    result = service.search(sample_db, "雨傘", None)
    assert len(result["data"]["items"]) == 2



# ---------------- 第二輪：邊界與錯誤情況 ----------------

# 描述長度：剛好 50 字可以、51 字和很多字都不行
@pytest.mark.parametrize("length, expected_ok", [
    (50, True),
    (51, False),
    (200, False),
])
def test_description_length(db, length, expected_ok):
    assert service.report_found(db, "雨傘", "圖書館", "藍" * length)["ok"] is expected_ok


# 同一個人認領第 3 件要被拒絕（每人上限 2 件）
def test_third_claim_is_rejected(sample_db):
    assert service.claim(sample_db, 1, "王小明")["ok"] is True
    assert service.claim(sample_db, 2, "王小明")["ok"] is True
    assert service.claim(sample_db, 3, "王小明")["ok"] is False


# 別人不受上一個人的上限影響
def test_other_person_can_still_claim(sample_db):
    service.claim(sample_db, 1, "王小明")
    service.claim(sample_db, 2, "王小明")
    assert service.claim(sample_db, 3, "李小華")["ok"] is True


# 認領人名字是空字串、只有空白、None 時都失敗
@pytest.mark.parametrize("claimer", ["", "   ", None])
def test_claim_without_name(sample_db, claimer):
    assert service.claim(sample_db, 1, claimer)["ok"] is False


# 已經被認領的東西不能再認領
def test_claim_twice_fails(sample_db):
    assert service.claim(sample_db, 1, "王小明")["ok"] is True
    assert service.claim(sample_db, 1, "李小華")["ok"] is False


# 什麼條件都不給就查詢，應該失敗
def test_search_without_condition(sample_db):
    assert service.search(sample_db, None, None)["ok"] is False


# 用假 AI 問「有人在餐廳撿到東西嗎」（AI 只回地點），找得到 2 號
def test_handle_message_search_by_location(sample_db, fake_ai):
    ask = fake_ai({"有人在餐廳撿到東西嗎": "查詢|未知|餐廳"})
    result = service.handle_message(sample_db, "有人在餐廳撿到東西嗎", "", ask)
    assert [it["id"] for it in result["data"]["items"]] == [2]



# ---------------- W12 第一輪 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3


# W12 第二輪
@pytest.mark.parametrize("claim_ids, expected", [
    ([], 3),
    ([1], 2),
    ([1, 2], 1),
])
def test_w12_count_waiting_after_claims(sample_db, claim_ids, expected):
    for item_id in claim_ids:
        service.claim(sample_db, item_id, "小明")
    assert service.count_waiting(sample_db) == expected