# 天气数据源参考

本技能使用两个免费、无需 API Key 的数据源。`scripts/weather.py` 已封装双通道容灾；以下内容用于排查问题或临时手写请求。

## wttr.in

- JSON 接口：`https://wttr.in/<城市>?format=j1&lang=zh`
- 城市写法：中文名、拼音、英文名、机场代码均可；含空格需 URL 编码。
- 常用字段（`current_condition[0]`）：
  - `temp_C` 气温、`FeelsLikeC` 体感温度、`humidity` 湿度
  - `windspeedKmph` 风速、`windDir16Point` 风向、`precipMM` 降水量
  - `weatherDesc[0].value` 天气现象、`observation_time` 观测时间
- 预报字段（`weather[0..2]`）：`date`、`mintempC`、`maxtempC`、`uvIndex`、`hourly[].chanceofrain`
- 文本格式：`https://wttr.in/<城市>?format=<格式串>`
  - `%c` 天气图标、`%t` 温度、`%f` 体感、`%w` 风速、`%h` 湿度、`%p` 降水、`%l` 地点
- 限制：公共免费服务有频率限制，请勿高频请求；网络波动时脚本自动重试两次。

## Open-Meteo

- 地理编码：`https://geocoding-api.open-meteo.com/v1/search?name=<城市>&count=1&language=zh&format=json`
- 预报：`https://api.open-meteo.com/v1/forecast?latitude=..&longitude=..&current=...&daily=...&timezone=auto&forecast_days=3`
- `current` 常用字段：`temperature_2m`、`apparent_temperature`、`relative_humidity_2m`、`precipitation`、`weather_code`、`wind_speed_10m`、`wind_direction_10m`
- `daily` 常用字段：`weather_code`、`temperature_2m_max`、`temperature_2m_min`、`precipitation_probability_max`、`uv_index_max`
- 无需注册、无需 Key，商业使用请查阅其官网服务条款。

## WMO weather_code 对照

| code | 中文 | code | 中文 |
|------|------|------|------|
| 0 | 晴 | 61/63/65 | 小雨/中雨/大雨 |
| 1/2/3 | 大部晴朗/局部多云/阴 | 71/73/75 | 小雪/中雪/大雪 |
| 45/48 | 雾/雾凇 | 80/81/82 | 小阵雨/阵雨/强阵雨 |
| 51/53/55 | 毛毛雨 | 95/96/99 | 雷暴/雷暴伴冰雹 |

## 故障排查

- 城市查不到：改用拼音或英文，如 `Beijing`、`Guangzhou`。
- 请求超时：增大 `--timeout`，或改用 `--primary open-meteo`。
- 输出乱码：确保终端为 UTF-8；脚本已主动重配 stdout 编码。
- 双源都失败：多为网络不可达，稍后重试。
