```markdown
# QieGent - 你的个性化 AI 伙伴

一个基于 DeepSeek API 的终端 AI 助手，支持自定义人格、角色扮演和沉浸式对话。

## 功能

- 🎭 **多角色扮演** — 内置多种人格模板（朋友、助手、言官、DeepSeek娘等），支持自定义
- 🧠 **沉浸式思考** — AI 会在内部进行角色思考，对话更有沉浸感
- 💬 **会话管理** — 多轮对话历史保存，支持新建会话
- ⚙️ **个性化配置** — 可自由组合关系、性格、对话模式
- 📝 **自定义 Prompt** — 支持补充自定义提示词

## 快速开始

### 1. 安装依赖

```bash
pip install requests rich
```

### 2. 首次运行

```bash
python main.py
```

首次运行会自动进入初始化流程：
1. 选择模型（目前支持 DeepSeek）
2. 输入 API Key（从 DeepSeek 官网获取）
3. 个性化配置你的 AI 伙伴

### 3. 开始对话

初始化完成后即可开始对话。输入 `/help` 查看可用命令。

## 命令

| 命令 | 说明 |
|------|------|
| `/help` | 帮助信息 |
| `/new_session` | 开启新会话（重新配置角色） |
| `/setting` | 打开设置菜单 |
| `/init` | 重新初始化 |
| `/resend` | 重新发送上一条对话 |

## 自定义人格

编辑 `res/prompt.json` 文件，可以添加自定义关系、性格和对话模式：

```json
{
"relationship": {
"你的角色名": "[关系] 你的角色设定描述..."
}
}
```

## 打包为 EXE

```bash
pip install pyinstaller
pyinstaller --onefile --name qiegent main.py --add-data "res;res" --add-data "config;config"
```

打包后的文件在 `dist/qiegent.exe`。

## 项目结构

```
QieGent/
├── main.py # 主程序入口
├── init.py # 初始化流程
├── agent_manager.py # AI 核心（消息管理、API 请求）
├── config_manager.py # 配置管理器
├── CLI.py # 终端交互界面
├── debug.py # 日志系统
├── res/
│ └── prompt.json # 角色模板库
├── config/
│ └── init.json # 用户配置（自动生成）
└── session/
└── main.session # 对话历史（自动生成）
```

## 注意事项

- API Key 自备，前往 [DeepSeek 官网](https://platform.deepseek.com) 获取
- API 调用为自费，注意控制使用量
- 生成的对话内容由用户自行负责

## 许可证

MIT
```
