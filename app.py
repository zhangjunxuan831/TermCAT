# -*- coding: utf-8 -*-
"""译助通 TermCAT —— 英汉辅助翻译网页工具（后端）

功能：术语库匹配、大模型辅助翻译、翻译记忆库复用、双语对照与译文保存。
运行：python app.py，浏览器访问 http://127.0.0.1:5000
"""
import json
import os
import re
from flask import Flask, request, jsonify, render_template
from openai import OpenAI

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
TERMS_PATH = os.path.join(DATA_DIR, "terms.json")
MEMORY_PATH = os.path.join(DATA_DIR, "memory.json")

app = Flask(__name__)


def load_json(path, default):
    """读取本地 JSON 文件；文件不存在时返回默认值。"""
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    """将数据写回本地 JSON 文件。"""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_terms():
    return load_json(TERMS_PATH, [])


def load_memory():
    return load_json(MEMORY_PATH, [])


def match_terms(source_text, terms):
    """在源文本中按词边界匹配术语，返回命中术语列表（英文术语 -> 中文译法）。"""
    hits = []
    text = source_text.lower()
    for t in terms:
        pattern = r"\b" + re.escape(t["en"].lower()) + r"\b"
        if re.search(pattern, text):
            hits.append({"en": t["en"], "zh": t["zh"], "note": t.get("note", "")})
    return hits


def translate_with_model(source, terms):
    """调用大模型接口完成辅助翻译；未配置密钥时返回提示信息。"""
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    term_glossary = "\n".join(f"- {t['en']} → {t['zh']}" for t in terms)
    if not api_key:
        return "【未配置 DEEPSEEK_API_KEY】请在环境变量中填入密钥后再调用翻译接口。"

    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
    system_prompt = "你是专业的英汉翻译助手。请严格参考给定术语表翻译，术语译法不得改动。"
    user_prompt = f"术语表：\n{term_glossary}\n\n原文：{source}\n请给出译文："
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
    )
    return resp.choices[0].message.content.strip()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/terms", methods=["GET"])
def api_terms():
    return jsonify(load_terms())


@app.route("/api/translate", methods=["POST"])
def api_translate():
    body = request.get_json(force=True)
    source = (body.get("source") or "").strip()
    if not source:
        return jsonify({"error": "原文为空"}), 400

    terms = match_terms(source, load_terms())

    # 先查翻译记忆库，命中则直接复用历史译文
    memory = load_memory()
    for m in memory:
        if m["source"].strip() == source:
            return jsonify({
                "source": source,
                "translation": m["translation"],
                "terms": terms,
                "from_memory": True,
            })

    translation = translate_with_model(source, terms)
    return jsonify({
        "source": source,
        "translation": translation,
        "terms": terms,
        "from_memory": False,
    })


@app.route("/api/memory", methods=["GET", "POST"])
def api_memory():
    if request.method == "GET":
        return jsonify(load_memory())

    body = request.get_json(force=True)
    source = (body.get("source") or "").strip()
    translation = (body.get("translation") or "").strip()
    if not source or not translation:
        return jsonify({"error": "原文或译文为空"}), 400

    memory = load_memory()
    for m in memory:
        if m["source"].strip() == source:
            m["translation"] = translation
            save_json(MEMORY_PATH, memory)
            return jsonify({"ok": True, "updated": True})

    memory.append({"source": source, "translation": translation})
    save_json(MEMORY_PATH, memory)
    return jsonify({"ok": True, "updated": False})


if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    app.run(host="127.0.0.1", port=5000, debug=True)
