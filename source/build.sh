#!/bin/sh
# 改完 extra.css / extra.js / restyle.py / data.json 後執行，會重做 ../index.html 和字型
cd "$(dirname "$0")" && pip install -q -r requirements.txt && python restyle.py && python mkpage.py
