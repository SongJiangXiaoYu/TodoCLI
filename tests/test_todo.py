import unittest
from pathlib import Path

from src.todo.core import load_data, save_data, cmd_add, cmd_rm, cmd_done, cmd_ls


FIXTURE = Path(__file__).parent / "tmp_fixture.json"


class TestCore(unittest.TestCase):

    def setUp(self):
        """每条用例跑之前清理残留的临时文件，保证互不干扰。"""
        if FIXTURE.exists():
            FIXTURE.unlink()

    def tearDown(self):
        """每条用例跑完之后清理，避免污染下一次运行。"""
        if FIXTURE.exists():
            FIXTURE.unlink()

    # 1. load_data 返回字典
    def test_load_returns_dict(self):
        todos = load_data(FIXTURE)
        self.assertIsInstance(todos, dict)

    # 2. 文件不存在时返回空字典（load_data 内部的 except 分支）
    def test_load_missing_file_returns_empty(self):
        self.assertEqual(load_data(FIXTURE), {})

    # 3. 文件内容不是对象时返回空字典（isinstance 校验分支）
    def test_load_ignores_non_dict(self):
        FIXTURE.write_text("[1, 2, 3]", encoding="utf-8")
        self.assertEqual(load_data(FIXTURE), {})

    # 4. 完整流程：add → done → ls
    def test_add_then_done_then_ls(self):
        todos = {}
        new_id = cmd_add(todos, "写测试", category="学习", tags=["pytest"])
        self.assertEqual(new_id, 1)
        self.assertEqual(todos[new_id]["title"], "写测试")
        self.assertFalse(todos[new_id]["done"])

        msg = cmd_done(todos, new_id)
        self.assertIn("更新完成", msg)
        self.assertTrue(todos[new_id]["done"])

        listing = cmd_ls(todos)
        self.assertIn("写测试", listing)
        self.assertIn("[*]", listing)

    # 5. 删除不存在的编号：给出提示而不抛异常
    def test_rm_missing_returns_message(self):
        todos = {1: {"id": 1, "title": "买牛奶", "category": "",
                     "tags": [], "done": False}}
        msg = cmd_rm(todos, 99)
        self.assertIn("不存在", msg)
        self.assertIn(1, todos)          # 原数据不该被改动

    # 6.（附赠）save 之后能原样读回来
    def test_save_then_load_roundtrip(self):
        data = {1: {"id": 1, "title": "收尾", "category": "",
                    "tags": ["a"], "done": True}}
        save_data(data, FIXTURE)
        self.assertEqual(load_data(FIXTURE), data)


if __name__ == "__main__":
    unittest.main()