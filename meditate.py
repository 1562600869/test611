#!/usr/bin/env python3
import sys
import os
import json
import time
import signal
import datetime
import math

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meditate_data.json")

GREEN = "\033[32m"
RESET = "\033[0m"


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"records": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {"records": []}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def fmt_duration(seconds):
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h}小时{m}分{s}秒"
    if m > 0:
        return f"{m}分{s}秒"
    return f"{s}秒"


def cmd_start(minutes):
    total_sec = int(minutes * 60)
    start_ts = time.time()
    cancelled = False

    def handle_sigint(signum, frame):
        nonlocal cancelled
        cancelled = True
        raise KeyboardInterrupt()

    signal.signal(signal.SIGINT, handle_sigint)

    try:
        while True:
            elapsed = time.time() - start_ts
            if elapsed >= total_sec:
                elapsed = total_sec
                break
            mm, ss = divmod(int(elapsed), 60)
            print(
                f"\r{GREEN}已冥想：{mm:02d}:{ss:02d}{RESET}",
                end="",
                flush=True,
            )
            time.sleep(1)
    except KeyboardInterrupt:
        pass

    actual_elapsed = int(time.time() - start_ts)
    print(RESET)

    if actual_elapsed < 60:
        print("冥想时间不足1分钟，未记录")
        return

    if cancelled and actual_elapsed < total_sec:
        print(f"已取消，实际冥想时长: {fmt_duration(actual_elapsed)}")

    print("\a", end="")
    sys.stdout.flush()
    time.sleep(0.05)

    data = load_data()
    data["records"].append({
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "duration_minutes": round(actual_elapsed / 60, 2),
    })
    save_data(data)
    print(f"冥想完成！记录已保存，时长: {fmt_duration(actual_elapsed)}")


def cmd_log():
    data = load_data()
    records = data.get("records", [])
    recent = records[-7:]
    if not recent:
        print("暂无冥想记录")
        return
    print(f"最近 {len(recent)} 次冥想记录：")
    for i, rec in enumerate(recent, 1):
        print(f"  {i}. {rec['date']}  时长: {rec['duration_minutes']} 分钟")


def cmd_total():
    data = load_data()
    total_min = sum(r.get("duration_minutes", 0) for r in data.get("records", []))
    hours = total_min / 60
    print(f"累计冥想时长：{total_min:.2f} 分钟（约 {hours:.2f} 小时）")


def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python meditate.py start <分钟数>")
        print("  python meditate.py log")
        print("  python meditate.py total")
        sys.exit(1)

    sub = sys.argv[1]
    if sub == "start":
        if len(sys.argv) < 3:
            print("请指定冥想分钟数，例如: python meditate.py start 10")
            sys.exit(1)
        try:
            minutes = float(sys.argv[2])
        except ValueError:
            print("分钟数必须是数字")
            sys.exit(1)
        if minutes <= 0:
            print("分钟数必须大于 0")
            sys.exit(1)
        cmd_start(minutes)
    elif sub == "log":
        cmd_log()
    elif sub == "total":
        cmd_total()
    else:
        print(f"未知命令: {sub}")
        sys.exit(1)


if __name__ == "__main__":
    main()
