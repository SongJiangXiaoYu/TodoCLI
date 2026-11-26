# TodoCLI
命令行待办清单，数据存本地 JSON。

## 安装
git clone https://github.com/SongJiangXiaoYu/TodoCLI.git 
cd TodoCLI  
python -m venv .venv  
.venv\Scripts\activate

## 使用
python src\todo\core.py add "写周报" --category 工作 --tag 紧急  
python src\todo\core.py ls  
python src\todo\core.py update 1 "写周报并发出" --category 工作  
python src\todo\core.py done 1  
python src\todo\core.py rm 1

## 命令一览
| 命令 | 作用 | 关键参数 |
|---|---|---|
| add | 新增 | title、--category、--tag（可重复） |
| ls | 查看 | --category、--tag |
| rm | 删除 | num |
| update | 修改 | num、title、--category、--tag |
| done | 标记完成 | num |

## 项目结构
TodoCLI/  
├── src/todo/core.py      # 核心逻辑 + 命令行入口  
├── tests/test_todo.py    # unittest 用例  
├── todo.json             # 数据文件（运行后生成）  
└── README.md

## 测试
python -m unitinue tests.test_todo -v

## 已知限制
- 只支持标记完成，暂不支持取消完成（undo）
- 数据文件损坏时会返回空清单，原内容不自动备份