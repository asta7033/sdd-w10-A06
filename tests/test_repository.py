"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_get_item_returns_all_fields(sample_db):
    item = repository.get_item(sample_db, 2)
    assert item["category"] == "水壺"
    assert item["location"] == "餐廳"
    assert item["status"] == "待認領"
    assert item["claimer"] is None


def test_find_items_by_category(sample_db):
    ids = [it["id"] for it in repository.find_items(sample_db, category="雨傘")]
    assert ids == [1, 3]


def test_mark_claimed_returns_true(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True


def test_mark_claimed_changes_status(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    assert repository.get_item(sample_db, 1)["status"] == "已認領"


# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 已認領的物品，查詢時不應該再出現
def test_find_items_excludes_claimed(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    ids = [it["id"] for it in repository.find_items(sample_db, category="雨傘")]
    assert ids == [3]


# 不給條件時列出全部待認領的物品，依編號排序
def test_find_items_without_filter_lists_all_unclaimed(sample_db):
    repository.mark_claimed(sample_db, 2, "王小明")
    assert [it["id"] for it in repository.find_items(sample_db)] == [1, 3]


# 同時給類別和地點，兩個條件都要符合
@pytest.mark.parametrize("category, location, expected_ids", [
    ("雨傘", "教室", [3]),
    ("雨傘", "圖書館", [1]),
    ("雨傘", "餐廳", []),
    (None, "餐廳", [2]),
    ("鑰匙", None, []),
])
def test_find_items_by_category_and_location(sample_db, category, location, expected_ids):
    items = repository.find_items(sample_db, category=category, location=location)
    assert [it["id"] for it in items] == expected_ids


# 同一件不能被標記兩次，第一位認領人也不會被蓋掉
def test_mark_claimed_twice_fails(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    assert repository.mark_claimed(sample_db, 1, "李小華") is False
    assert repository.get_item(sample_db, 1)["claimer"] == "王小明"


# 不存在的編號不能標記
def test_mark_claimed_unknown_id_fails(sample_db):
    assert repository.mark_claimed(sample_db, 99, "王小明") is False


# 標記一件不會影響其他件
def test_mark_claimed_only_changes_that_item(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    other = repository.get_item(sample_db, 3)
    assert other["status"] == "待認領"
    assert other["claimer"] is None


# 認領過的人與沒認領過的人，各回傳正確件數
def test_count_claimed_by(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    repository.mark_claimed(sample_db, 2, "王小明")
    assert repository.count_claimed_by(sample_db, "王小明") == 2
    assert repository.count_claimed_by(sample_db, "李小華") == 0


# 新增的物品編號依序遞增，內容也存對
def test_add_item_saves_fields(db):
    assert repository.add_item(db, "耳機", "體育館", "白色耳機") == 1
    assert repository.add_item(db, "鑰匙", "操場", "") == 2
    item = repository.get_item(db, 1)
    assert (item["category"], item["location"], item["description"]) == ("耳機", "體育館", "白色耳機")


# 統計表：沒有物品的類別也要列出，數字為 0
def test_stats_lists_empty_category(sample_db):
    rows = {r["類別"]: r for r in repository.category_stats(sample_db)}
    assert "鑰匙" in rows
    assert rows["鑰匙"]["總件數"] == 0
    assert rows["鑰匙"]["待認領"] == 0


# 統計表：雨傘那一列的件數，認領前後都要正確
def test_stats_umbrella_counts(sample_db):
    rows = {r["類別"]: r for r in repository.category_stats(sample_db)}
    assert (rows["雨傘"]["總件數"], rows["雨傘"]["待認領"]) == (2, 2)
    repository.mark_claimed(sample_db, 1, "王小明")
    rows = {r["類別"]: r for r in repository.category_stats(sample_db)}
    assert (rows["雨傘"]["總件數"], rows["雨傘"]["待認領"]) == (2, 1)


# 統計表每個類別都只出現一次
def test_stats_each_category_once(sample_db):
    names = [r["類別"] for r in repository.category_stats(sample_db)]
    assert len(names) == len(set(names))
    for c in ["雨傘", "水壺", "學生證", "耳機", "鑰匙", "其他"]:
        assert c in names

# ---------------- W12 第一輪 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1


# ---------------- W12 第二輪 ----------------
@pytest.mark.parametrize("location, expected_ids", [
    ("圖書館", [1]),
    ("教室", [3]),
    ("操場", []),
])
def test_w12_find_items_by_location(sample_db, location, expected_ids):
    items = repository.find_items(sample_db, None, location)
    assert [it["id"] for it in items] == expected_ids
