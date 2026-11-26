# 观云台天气 (guanyuntai-weather)

<img src="icon.png" alt="观云台天气" width="96" />

一个 Claude / Agent Skill：用一条命令查询全球城市的实时天气与未来三天预报，输出中文可读报告或结构化 JSON。

**无需 API Key**，脚本内置 wttr.in 与 Open-Meteo 两个免费数据源，主源失败时自动切换备用源。

## 特性

- 实况：天气现象、气温、体感温度、湿度、风速风向、降水量、观测时间
- 预报：未来三天，含最低/最高气温、降雨概率、紫外线指数
- 建议：根据降雨概率、气温、紫外线与风速自动生成出行建议
- 城市输入：中文、拼音、英文、机场代码（如 `北京`、`Shenzhen`、`PEK`）
- 双通道容灾：主源异常自动切换，失败自动重试
- 零依赖：仅使用 Python 3 标准库

## 安装

把本仓库克隆到 Claw/Claude Code 的技能目录即可，目录名需与 `name` 一致（`guanyuntai-weather`）。

个人级（所有项目可用）：

```powershell
git clone https://github.com/vlnaim/guanyuntai-weather.git "$env:USERPROFILE\.claude\skills\guanyuntai-weather"
```

项目级（仅当前项目）：

```powershell
git clone https://github.com/vlnaim/guanyuntai-weather.git ".claude\skills\guanyuntai-weather"
```

macOS / Linux：

```bash
git clone https://github.com/vlnaim/guanyuntai-weather.git ~/.claude/skills/guanyuntai-weather
```

## 使用

```bash
# 查询单个城市（默认北京）
python scripts/weather.py 北京

# 一次查询多个城市
python scripts/weather.py 北京 上海 广州

# 英文 / 拼音 / 机场代码 / 日文城市名
python scripts/weather.py Shenzhen PEK 东京

# 输出结构化 JSON，便于后续程序处理
python scripts/weather.py 北京 --json
```

### 参数

| 参数 | 说明 |
| --- | --- |
| `cities` | 一个或多个城市名，支持中文、拼音、英文、机场代码 |
| `--json` | 输出结构化 JSON（`ok` 为成功结果，`failed` 为失败项及原因） |
| `--timeout N` | 单次请求超时秒数，默认 10 |
| `--primary {wttr,open-meteo}` | 指定主数据源，默认 `wttr`，失败自动切换另一个 |

默认城市可通过环境变量 `WEATHER_DEFAULT_CITY` 设置。

### 输出示例

```
🌤️ 观云台天气 · 北京（Beijing / Beijing / China）
━━━━━━━━━━━━━━━━━━━━━━━━━━
现状：Smoke 🌤️
气温：8°C（体感 7°C）
湿度：38%  |  风速：6 km/h
降水：0.0 mm  |  观测：10:18 AM

📅 未来预报
• 2026-11-26：🌤️ 烟霾 1~11°C，降雨概率 8%
• 2026-11-27：🌤️ 晴 4~9°C，降雨概率 3%
• 2026-11-28：🌤️ 晴 1~8°C，降雨概率 3%

💡 出行建议：天气平稳，适合出行
数据源：wttr.in（双通道自动容灾）
```

## 目录结构

```
guanyuntai-weather/
├── SKILL.md              # 技能定义（frontmatter + 使用说明）
├── scripts/weather.py    # 查询脚本（仅标准库）
├── references/api_notes.md # 数据源与字段说明
├── icon.png
├── LICENSE
└── README.md
```

## 数据源

| 数据源 | 用途 | 说明 |
| --- | --- | --- |
| [wttr.in](https://wttr.in) | 默认主源 | 实况 + 三天预报，支持多语言城市名 |
| [Open-Meteo](https://open-meteo.com) | 备用源 | 免注册免费接口，字段更结构化 |

更详细的接口说明与 WMO 天气代码表见 [references/api_notes.md](references/api_notes.md)。

## 注意事项

- 两个数据源均免费且无需 Key，请控制请求频率
- 中文城市名在 wttr.in 上偶有歧义，失败时改用拼音或英文
- 天气数据存在延迟，出行决策请以当地气象部门发布为准

## License

[MIT](LICENSE)
