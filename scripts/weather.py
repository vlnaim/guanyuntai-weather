#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""观云台天气：无需 API Key 的全球天气查询（wttr.in + Open-Meteo 双通道）。"""

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (compatible; GuanyuntaiWeather/1.0)"

WMO = {
    0: ("晴", "☀️"), 1: ("大部晴朗", "🌤️"), 2: ("局部多云", "⛅"), 3: ("阴", "☁️"),
    45: ("雾", "🌫️"), 48: ("雾凇", "🌫️"),
    51: ("小毛毛雨", "🌦️"), 53: ("毛毛雨", "🌦️"), 55: ("强毛毛雨", "🌦️"),
    56: ("小冻雨", "🌧️"), 57: ("冻雨", "🌧️"),
    61: ("小雨", "🌧️"), 63: ("中雨", "🌧️"), 65: ("大雨", "🌧️"),
    66: ("小冻雨", "🌧️"), 67: ("冻雨", "🌧️"),
    71: ("小雪", "🌨️"), 73: ("中雪", "❄️"), 75: ("大雪", "❄️"), 77: ("米雪", "🌨️"),
    80: ("小阵雨", "🌦️"), 81: ("阵雨", "🌦️"), 82: ("强阵雨", "🌧️"),
    85: ("小阵雪", "🌨️"), 86: ("阵雪", "❄️"),
    95: ("雷暴", "⛈️"), 96: ("雷暴伴冰雹", "⛈️"), 99: ("强雷暴伴冰雹", "⛈️"),
}


def _setup_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def http_get(url, timeout=10, retries=2):
    last = None
    for i in range(retries + 1):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": UA, "Accept": "application/json, text/plain, */*"}
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception as exc:
            last = exc
            if i < retries:
                time.sleep(0.6 * (i + 1))
    raise RuntimeError("请求失败: %s" % last)


def _num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _zh_desc(desc):
    text = (desc or "").strip()
    if not text:
        return "未知"
    special = {
        "Sunny": "晴", "Clear": "晴", "Partly cloudy": "局部多云",
        "Cloudy": "多云", "Overcast": "阴", "Mist": "薄雾", "Fog": "雾",
        "Smoky haze": "烟霾", "Haze": "霾", "Patchy rain nearby": "零星小雨",
        "Light rain shower": "小阵雨", "Light rain": "小雨", "Moderate rain": "中雨",
        "Heavy rain": "大雨", "Light snow": "小雪", "Snow": "雪",
        "Thunderstorm": "雷暴",
    }
    if text in special:
        return special[text]
    low = text.lower()
    for key, zh in (
        ("thunder", "雷暴"), ("blizzard", "暴风雪"), ("snow", "雪"),
        ("drizzle", "毛毛雨"), ("rain", "雨"), ("haze", "霾"), ("mist", "薄雾"),
        ("fog", "雾"), ("overcast", "阴"), ("partly", "局部多云"),
        ("cloudy", "多云"), ("clear", "晴"), ("sunny", "晴"),
    ):
        if key in low:
            return zh
    return text


def _emoji_for_desc(desc):
    text = (desc or "").lower()
    for key, emoji in (
        ("thunder", "⛈️"), ("snow", "❄️"), ("rain", "🌧️"), ("drizzle", "🌦️"),
        ("cloud", "☁️"), ("overcast", "☁️"), ("sunny", "☀️"), ("clear", "☀️"),
        ("mist", "🌫️"), ("fog", "🌫️"),
    ):
        if key in text:
            return emoji
    return "🌤️"


def query_wttr(city, timeout):
    url = "https://wttr.in/" + urllib.parse.quote(city, safe="") + "?format=j1&lang=zh"
    data = json.loads(http_get(url, timeout=timeout))
    cur = (data.get("current_condition") or [{}])[0]
    area = (data.get("nearest_area") or [{}])[0]
    place = ""
    try:
        parts = [area["areaName"][0]["value"]]
        parts.append(area.get("region", [{}])[0].get("value", ""))
        parts.append(area.get("country", [{}])[0].get("value", ""))
        place = " / ".join(p for p in parts if p)
    except Exception:
        place = city

    desc = _zh_desc(cur.get("weatherDesc", [{}])[0].get("value", "未知"))
    days = []
    for day in (data.get("weather") or [])[:3]:
        hours = day.get("hourly") or []
        rain = max([_num(h.get("chanceofrain")) for h in hours] or [0])
        mid = hours[len(hours) // 2] if hours else {}
        day_desc = _zh_desc(mid.get("weatherDesc", [{}])[0].get("value", desc)) if mid else desc
        days.append({
            "date": day.get("date", ""),
            "desc": day_desc,
            "emoji": _emoji_for_desc(day_desc),
            "tmin": _num(day.get("mintempC")),
            "tmax": _num(day.get("maxtempC")),
            "rain": rain,
            "uv": _num(day.get("uvIndex")),
        })

    return {
        "query": city, "place": place or city, "source": "wttr.in",
        "desc": desc, "emoji": _emoji_for_desc(desc),
        "temp": _num(cur.get("temp_C")), "feels": _num(cur.get("FeelsLikeC")),
        "humidity": _num(cur.get("humidity")),
        "wind": _num(cur.get("windspeedKmph")),
        "wind_dir": cur.get("windDir16Point", ""),
        "precip": _num(cur.get("precipMM")),
        "observed": cur.get("observation_time", ""),
        "days": days,
    }


def query_open_meteo(city, timeout):
    geo_url = (
        "https://geocoding-api.open-meteo.com/v1/search?name="
        + urllib.parse.quote(city, safe="") + "&count=1&language=zh&format=json"
    )
    geo = json.loads(http_get(geo_url, timeout=timeout))
    results = geo.get("results") or []
    if not results:
        raise RuntimeError("未找到城市: %s" % city)
    g = results[0]
    place = " / ".join(str(g[k]) for k in ("name", "admin1", "country") if g.get(k))

    fc_url = (
        "https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s"
        "&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m"
        "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,uv_index_max"
        "&timezone=auto&forecast_days=3" % (g["latitude"], g["longitude"])
    )
    data = json.loads(http_get(fc_url, timeout=timeout))
    cur = data.get("current", {})
    daily = data.get("daily", {})
    desc, emoji = WMO.get(int(_num(cur.get("weather_code"), -1)), ("未知", "🌤️"))

    days = []
    for i, date in enumerate(daily.get("time", [])):
        code = int(_num((daily.get("weather_code") or [0])[i]))
        day_desc, day_emoji = WMO.get(code, ("未知", "🌤️"))
        days.append({
            "date": date,
            "desc": day_desc,
            "emoji": day_emoji,
            "tmin": _num((daily.get("temperature_2m_min") or [0])[i]),
            "tmax": _num((daily.get("temperature_2m_max") or [0])[i]),
            "rain": _num((daily.get("precipitation_probability_max") or [0])[i]),
            "uv": _num((daily.get("uv_index_max") or [0])[i]),
        })

    return {
        "query": city, "place": place, "source": "Open-Meteo",
        "desc": desc, "emoji": emoji,
        "temp": _num(cur.get("temperature_2m")),
        "feels": _num(cur.get("apparent_temperature")),
        "humidity": _num(cur.get("relative_humidity_2m")),
        "wind": _num(cur.get("wind_speed_10m")),
        "wind_dir": str(cur.get("wind_direction_10m", "")),
        "precip": _num(cur.get("precipitation")),
        "observed": cur.get("time", ""),
        "days": days,
    }


def fetch(city, primary, timeout):
    order = [primary, "open-meteo" if primary == "wttr" else "wttr"]
    errors = []
    for source in order:
        try:
            data = query_wttr(city, timeout) if source == "wttr" else query_open_meteo(city, timeout)
            return data, errors
        except Exception as exc:
            errors.append("%s: %s" % (source, exc))
    raise RuntimeError(" ; ".join(errors))


def advice(data):
    tips = []
    days = data.get("days") or []
    rain = max([d.get("rain", 0) for d in days] or [0])
    if rain >= 50:
        tips.append("降雨概率较高，记得带伞")
    elif rain >= 25:
        tips.append("可能有阵雨，建议备伞")
    if data["temp"] <= 5:
        tips.append("气温较低，注意添衣保暖")
    elif data["temp"] >= 32:
        tips.append("天气炎热，注意补水防暑")
    if days and days[0].get("uv", 0) >= 7:
        tips.append("紫外线较强，注意防晒")
    if data["wind"] >= 30:
        tips.append("风力较大，出行注意防风")
    return "；".join(tips) if tips else "天气平稳，适合出行"


def report(data):
    lines = [
        "%s 观云台天气 · %s（%s）" % (data["emoji"], data["query"], data["place"]),
        "━" * 26,
        "现状：%s %s" % (data["desc"], data["emoji"]),
        "气温：%.0f°C（体感 %.0f°C）" % (data["temp"], data["feels"]),
        "湿度：%.0f%%  |  风速：%.0f km/h %s" % (data["humidity"], data["wind"], data["wind_dir"]),
        "降水：%.1f mm  |  观测：%s" % (data["precip"], data["observed"]),
        "",
        "📅 未来预报",
    ]
    for d in data["days"]:
        lines.append(
            "• %s：%s %s %.0f~%.0f°C，降雨概率 %.0f%%"
            % (d["date"], d["emoji"], d["desc"], d["tmin"], d["tmax"], d["rain"])
        )
    lines += ["", "💡 出行建议：%s" % advice(data), "数据源：%s（双通道自动容灾）" % data["source"]]
    return "\n".join(lines)


def main():
    _setup_stdout()
    ap = argparse.ArgumentParser(description="观云台天气：全球城市天气查询（无需 API Key）")
    ap.add_argument("cities", nargs="*", help="城市名，支持中文/拼音/英文/机场代码")
    ap.add_argument("--json", action="store_true", help="输出 JSON 而非中文报告")
    ap.add_argument("--timeout", type=float, default=10.0, help="单次请求超时秒数，默认 10")
    ap.add_argument("--primary", choices=["wttr", "open-meteo"], default="wttr", help="主数据源")
    args = ap.parse_args()

    cities = args.cities or [os.environ.get("WEATHER_DEFAULT_CITY", "北京")]
    results, failed = [], []
    for city in cities:
        try:
            data, errors = fetch(city, args.primary, args.timeout)
            if errors:
                data["fallback_notes"] = errors
            results.append(data)
        except Exception as exc:
            failed.append({"city": city, "error": str(exc)})

    if args.json:
        print(json.dumps({"ok": results, "failed": failed}, ensure_ascii=False, indent=2))
    else:
        for data in results:
            print(report(data))
            print()
        for item in failed:
            print("❌ %s: %s" % (item["city"], item["error"]), file=sys.stderr)
    return 1 if not results else 0


if __name__ == "__main__":
    sys.exit(main())
