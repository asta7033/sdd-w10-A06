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
