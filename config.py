# -*- coding: utf-8 -*-
"""
login_types.py
"""
import json
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ConfigData:
    candle_interval: int = 0
    start_time: str = ""
    end_time: str = ""
    test_mode_status: bool = False
    test_mode_delta_days: int = 0

    def __init__(self, candle_interval=0, start_time="", end_time="",
                 test_mode_status=False, test_mode_delta_days=0):
        self.candle_interval = candle_interval
        self.start_time = start_time
        self.end_time = end_time
        self.test_mode_status = test_mode_status
        self.test_mode_delta_days = test_mode_delta_days


def load_config_data(path):
    try:
        with open(path, encoding="utf-8") as config_file:
            config = json.load(config_file)
    except OSError as exc:
        raise ValueError(f"could not read strategy config '{path}': {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid strategy config '{path}': {exc}") from exc

    if not isinstance(config, dict):
        raise ValueError("strategy config must contain a JSON object")

    interval = config.get("candle_interval")
    if isinstance(interval, bool) or not isinstance(interval, int) or interval <= 0:
        raise ValueError("strategy config 'candle_interval' must be a positive integer")

    times = {}
    for field in ("start_time", "end_time"):
        value = config.get(field)
        if not isinstance(value, str):
            raise ValueError(f"strategy config '{field}' must be a string in HH:MM[:SS] format")
        for time_format in ("%H:%M:%S", "%H:%M"):
            try:
                times[field] = datetime.strptime(value, time_format).strftime("%H:%M:%S")
                break
            except ValueError:
                continue
        else:
            raise ValueError(f"strategy config '{field}' must be a valid time in HH:MM[:SS] format")

    test_mode_status = config.get("test_mode_status", False)
    if not isinstance(test_mode_status, bool):
        raise ValueError("strategy config 'test_mode_status' must be true or false")

    test_mode_delta_days = config.get("test_mode_delta_days", 0)
    if (isinstance(test_mode_delta_days, bool) or not isinstance(test_mode_delta_days, int)
            or test_mode_delta_days < 0):
        raise ValueError("strategy config 'test_mode_delta_days' must be a non-negative integer")

    return ConfigData(
        candle_interval=interval,
        start_time=times["start_time"],
        end_time=times["end_time"],
        test_mode_status=test_mode_status,
        test_mode_delta_days=test_mode_delta_days,
    )

