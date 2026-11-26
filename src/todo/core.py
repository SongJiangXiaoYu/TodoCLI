# 任务：开发Todo的核心程序

# 我的思路就是：
# 1、先将文件的存储位置确定下来
# 2、定义load、save数据两个函数
# 3、定义增删改查基本功能以及分类功能
# 4、确保用户通过命令获取信息

import json
import logging
import argparse
from pathlib import Path

file_path = Path(__file__).parents[2] / "todo.json"


# 读取数据（先判断是否有文件以及文件内容是否为空）
def load_data(file_path):
    """读取待办数据文件，返回以整数 id 为键的字典。

    文件不存在或内容损坏时返回空字典并记日志，不抛异常——
    保证程序首次运行、或 json 被手改坏时仍能启动。

    Args:
        file_path: 数据文件的 Path 对象（不是字符串；函数内部调用
            .open()，传字符串会报 AttributeError）。

    Returns:
        dict: {id(int): 待办条目(dict)}；异常时为空字典。
    """
    try:
        with file_path.open("r", encoding="utf-8") as f:
            raw = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, dict):
        logging.warning("todo.json 内容不是对象，已忽略：%r", type(raw).__name__)
        return {}
    # 根据JSON格式规范，输出的key为字符串，所以在这里要进行转化一下
    # 再加一个try判断key的值是否为Number
    # 对每个字段都进行循环检查，这样就能确保不是一条错误信息坏了一锅粥了
    result = {}
    for k, v in raw.items():
        try:
            result[int(k)] = v
        except ValueError:
            logging.warning(
                "跳过一条损坏的待办：key=%r（数据已丢失）", k
            )  # 比起“priint”，会将错误数据单独领出来放入存储进单独通道，不会污染源数据
    return result


# 保存数据
def save_data(value, file_path):
    """把待办数据写入 JSON 文件。

    覆盖写，不追加；indent=2 让文件可手改可读。

    Args:
        value: 要写入的数据（通常是 {id(int): 条目(dict)}）。
        file_path: 目标文件的 Path 对象（不是字符串）。

    Returns:
        None

    这里不用补上 try 因为“保存文件”的前提就是“查询文件”完成运行，所以不会出现磁盘爆满等情况
    """
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)


# 先确定argparse的基本股价
def build_parser():
    """构建命令行解析器，定义全部子命令与参数。

    只负责"长什么样"，不执行任何逻辑；实际分发在
    __main__ 里按 args.cmd 走 if/elif。

    Returns:
        argparse.ArgumentParser: 配好 add/ls/rm/update/done 五个子命令。

    --tag 为什么用 action="append" 而不是
    nargs="*"？  因为对于数据标签，可能会出现一条数据多个标签的情况
    """
    # 选定执行程序
    parser = argparse.ArgumentParser(prog="todo", description="命令行待办清单")
    # 造一个命令容器，dest="cmd" = 认出来的命令名存进 args.cmd
    sub = parser.add_subparsers(dest="cmd", required=True)

    # --- add 子命令 ---
    p_add = sub.add_parser("add", help="添加一条待办")
    p_add.add_argument("title", help="待办标题")
    p_add.add_argument("--category", default="", help="分类")
    p_add.add_argument("--tag", action="append", default=[], help="标签，可重复传")

    # --- ls 子命令 ---
    p_ls = sub.add_parser("ls", help="查看待办清单")
    p_ls.add_argument("--category", default=None, help="分类依据")
    p_ls.add_argument("--tag", action="append", default=None, help="分类依据")

    # --- rm 子命令 ---
    p_rm = sub.add_parser("rm", help="删除代办事项")
    p_rm.add_argument("num", type=int, help="代办序号")

    # --- update 子命令 ---
    p_up = sub.add_parser("update", help="修改一条待办")
    p_up.add_argument("num", type=int, help="待办序号")
    p_up.add_argument("title", nargs="?", default=None, help="新标题")
    p_up.add_argument("--category", default=None, help="新分类")
    p_up.add_argument("--tag", action="append", default=None, help="新标签，可重复传")

    # --- done 子命令 ---
    p_done = sub.add_parser("done", help="更改状态")
    p_done.add_argument("num", type=int, help="序号")

    return parser


# add命令
def cmd_add(
        todos: dict, title: str, category: str = "", tags: list | None = None
) -> int:
    """新增一条待办，直接改传入的字典并返回新 id。

    id 取当前最大键 +1，删除过的编号不复用。

    Args:
        todos: 待办字典 {id: 条目}。会被原地修改。
        title: 待办标题，必填。
        category: 分类，默认空串。
        tags: 标签列表；传 None 时按空列表处理。

    Returns:
        int: 新条目的 id。

    【待补】标注原来是 list，这里已改成 dict（函数
    内用了 .keys()，实际就是字典）。顺带说一句：
    id 不复用是刻意的吗？ 是刻意的，有利于查询数据以及避免数据id重复
    """
    new_id = max(todos.keys(), default=0) + 1
    todos[new_id] = {
        "id": new_id,
        "title": title,
        "category": category,
        "tags": tags or [],
        "done": False,
    }

    return new_id


# ls命令
def cmd_ls(todos: dict, is_category: str = None, is_tags: list | None = None) -> str:
    """按条件筛选并格式化待办清单。

    Args:
        todos: 待办字典 {id: 条目}。
        is_category: 只保留该分类；None 表示不过滤。
        is_tags: 只保留含任一标签的条目；None 表示不过滤。

    Returns:
        str: 格式化后的多行文本；无数据时返回提示字符串。
    """
    lines = []
    if not todos:
        return "暂无待办事项"
    for k, v in todos.items():
        # 添加category过滤功能
        if is_category is not None and v.get("category", "") != is_category:
            continue
        # 添加tag过滤功能
        if is_tags is not None and not any(t in v.get("tags", []) for t in is_tags):
            continue
        is_done = "[*]" if v.get("done", False) else "[ ]"
        lines.append(f"{k:>3}. {is_done}  {v['title']}")

    if not lines:
        return "没有符合条件的待办"

    return "\n".join(lines)


# rm命令
def cmd_rm(todos: dict, num: int) -> str:
    """按编号删除一条待办。

    Args:
        todos: 待办字典 {id: 条目}。会被原地修改。
        num: 要删除的编号。

    Returns:
        str: 成功或"不存在"的提示语；编号不存在时不抛异常。

    【待补】"不存在"为什么返回字符串而不是抛异常？
    这个决定影响了上层怎么调用。另外：删除是直接的
    del，不做二次确认，为什么？ 对于第一个问题是因为要提醒用户而不是提醒机器，对于第二个问题确实是我的问题，没有做二次验证
    """
    if num in todos.keys():
        del todos[num]
        return f"#{num} 删除成功！"
    else:
        return f"#{num} 不存在！"


# update命令
def cmd_update(
        todos: dict,
        num: int,
        title: str | None = None,
        category: str | None = None,
        tags: list | None = None,
) -> str:
    """修改指定待办的标题 / 分类 / 标签。

    只更新传了值的字段，None 表示"不改"。

    Args:
        todos: 待办字典 {id: 条目}。会被原地修改。
        num: 目标编号。
        title: 新标题；None 表示不改。
        category: 新分类；None 表示不改。
        tags: 新标签列表；None 表示不改。

    Returns:
        str: 成功或"不存在"的提示语。
    """
    if num in todos.keys():
        if title is not None:
            todos[num]["title"] = title
        if category is not None:
            todos[num]["category"] = category
        if tags is not None:
            todos[num]["tags"] = tags
        return f"#{num} 修改成功！"
    else:
        return f"#{num} 不存在！"


# done 命令
def cmd_done(todos: dict, num: int) -> str:
    """把待办标记为已完成。

    已经是完成状态时提示无需重复操作，不报错。

    Args:
        todos: 待办字典 {id: 条目}。会被原地修改。
        num: 目标编号。

    Returns:
        str: 状态变更结果或"不存在"的提示语。

    【待补】为什么只做"标记完成"而不做"取消完成"
    （undo）？路线图验收里是有 undo 的。 这也是我一点疏忽，而且是很严重的事故
    """
    if num in todos.keys():
        if todos[num]["done"]:
            return f"#{num} 已经是完成状态，无需重复操作"
        else:
            todos[num]["done"] = True
            return f"#{num} 状态更新完成！"
    else:
        return f"#{num} 不存在！"


if __name__ == "__main__":
    # 思路：load → cmd_ls
    # 获取json数据
    todos = load_data(file_path)
    # 状态前拍照
    before = json.dumps(
        todos, ensure_ascii=False, sort_keys=True
    )  # 返回的是字符串，所以可以进行是否等于验证

    # 获取指令
    parser = build_parser()
    # 解析指令
    args = parser.parse_args()

    if args.cmd == "add":
        new_id = cmd_add(todos, args.title, args.category, args.tag)
        print(f"已添加 #{new_id} {args.title}")
    elif args.cmd == "ls":
        print(cmd_ls(todos, args.category, args.tag))
    elif args.cmd == "rm":
        print(cmd_rm(todos, args.num))
    elif args.cmd == "update":
        print(cmd_update(todos, args.num, args.title, args.category, args.tag))
    elif args.cmd == "done":
        print(cmd_done(todos, args.num))

    # 状态后拍照，若对比不一样则进行保存
    if json.dumps(todos, ensure_ascii=False, sort_keys=True) != before:
        save_data(todos, file_path)
