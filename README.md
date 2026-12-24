# 《计算机辅助翻译》课程项目作业报告

项目名称：译助通 TermCAT——英汉辅助翻译网页工具

姓名：张俊轩    学号：102611831    提交日期：2026.12.24

## 一、项目简介

### 1.1 项目背景与要解决的问题

在日常翻译实践中，译者常常面临三类重复劳动：一是同一专业术语在不同句子中译法不一致；二是已经翻译过的句子无法复用，遇到相同或相近原文需要重新翻译；三是机译结果缺少术语约束，需要逐句核对术语表。本项目面向英汉笔译场景，把计算机辅助翻译（CAT）中的术语匹配、翻译记忆和双语对照三项核心能力整合到一个可在浏览器中使用的网页小工具中，帮助译者减少重复核对、保证术语统一、提高翻译效率。

### 1.2 项目目标

提供一个简洁的网页界面，译者输入英文原文即可获得辅助译文。

内置术语库，在翻译前自动匹配原文中的专业术语，并向译者展示标准译法。

建立本地翻译记忆库，相同原文再次翻译时直接复用历史译文。

以原文与译文左右对照的方式呈现结果，支持将定稿译文保存回记忆库。

### 1.3 技术栈与发布方式

项目采用前后端分离的轻量结构：后端使用 Python Flask 提供接口，前端使用原生 HTML、CSS 与 JavaScript 实现页面交互；术语库与记忆库以本地 JSON 文件存储，无需安装数据库；翻译能力通过调用大模型接口实现。项目以网页版形式发布，既可在本地运行演示，也可部署到服务器或静态托管平台后通过网址访问，源代码同步发布在 GitHub 仓库。

## 二、功能介绍

### 2.1 功能总览

项目主要功能如下表所示。

| 功能模块 | 功能说明 | 对应接口/文件 |
| --- | --- | --- |
| 术语库匹配 | 对原文按词边界匹配内置术语，展示命中术语及其标准译法与注释。 | /api/terms、data/terms.json |
| 辅助翻译 | 将术语表随原文一同提交给大模型接口，在术语约束下生成译文。 | /api/translate |
| 翻译记忆复用 | 翻译前先查记忆库，相同原文直接返回历史译文，不再重复调用翻译接口。 | /api/memory、data/memory.json |
| 双语对照展示 | 页面左侧显示原文，右侧显示译文，便于逐句核对。 | templates/index.html |
| 译文保存 | 译者核对后可将定稿原文与译文保存回记忆库，更新已有条目或新增条目。 | /api/memory |

### 2.2 术语库管理与术语匹配

术语库以 terms.json 维护，每条记录包含英文术语（en）、中文译法（zh）和注释（note）。后端在收到原文后，遍历术语表，按英文单词边界进行正则匹配，避免把术语作为普通子串误命中；命中的术语以标签形式显示在翻译结果上方，译者可以先确认术语译法再阅读译文。

### 2.3 辅助翻译与术语约束

翻译接口先把命中的术语整理成“英文术语 → 中文译法”的对照表，连同原文一起提交给大模型接口，并在系统提示中要求其严格沿用术语表中的译法。这样可以在机译阶段就约束专业术语的一致性，减少译后编辑中术语核对的工作量。

### 2.4 翻译记忆库复用

记忆库以 memory.json 存储，每条记录包含原文（source）和译文（translation）。翻译请求到达后，后端先在记忆库中查找与原文完全一致的条目；若命中，则直接返回历史译文并标记“来自记忆库”，不再调用翻译接口；若未命中，再调用接口生成译文。保存译文时，若原文已存在则更新原条目，否则新增一条。

### 2.5 双语对照与译文保存

前端页面分为原文输入区、对照结果区和记忆库列表区。翻译完成后，原文与译文左右并排显示，下方标注本次译文是来自记忆库还是新生成。译者核对修改无误后，点击“保存到记忆库”即可将当前对照结果写回记忆库，页面下方的记忆库列表同步刷新。

## 三、运行说明

### 3.1 环境依赖

Python 3.9 及以上版本。

依赖包：Flask（Web 框架）、openai（调用大模型接口，兼容 DeepSeek 接口协议）。

浏览器：Chrome、Edge 等现代浏览器均可访问页面。

### 3.2 项目目录结构

源代码目录结构如下：

```text
termcat/
├── app.py                # 后端程序：路由、术语匹配、翻译与记忆库接口
├── requirements.txt       # Python 依赖清单
├── templates/
│   └── index.html         # 前端页面：输入、对照结果、术语标签与记忆库列表
└── data/
    ├── terms.json         # 内置术语库
    └── memory.json        # 翻译记忆库（初始为空）
```

### 3.3 配置说明

翻译接口需要大模型访问密钥。运行前在环境变量中设置 DEEPSEEK_API_KEY；未配置密钥时，页面仍可打开，术语匹配与记忆库功能可正常使用，仅翻译接口会返回“未配置密钥”的提示信息。

Windows 命令行：set DEEPSEEK_API_KEY=你的密钥

macOS / Linux：export DEEPSEEK_API_KEY=你的密钥

### 3.4 启动步骤

第一步：解压或克隆源代码，进入 termcat 目录。

第二步：安装依赖，执行 pip install -r requirements.txt。

第三步：配置环境变量 DEEPSEEK_API_KEY。

第四步：启动后端，执行 python app.py。

第五步：在浏览器访问 http://127.0.0.1:5000 即可使用。

### 3.5 测试示例

在原文输入框中输入包含术语的句子，例如：“The translator should maintain consistency in the terminology and reuse the translation memory.”，点击“翻译”后，页面上方会显示命中的术语（terminology → 术语、translation memory → 翻译记忆库），右侧显示对应译文；核对无误后点击“保存到记忆库”，该句即出现在下方记忆库列表中。再次输入完全相同的句子时，系统将直接复用记忆库中的历史译文。

## 四、代码文件

以下为项目全部源代码文件，可直接复制到对应目录后按第三部分的运行说明启动。

### 4.1 app.py（后端程序）

```python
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
```

### 4.2 templates/index.html（前端页面）

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>译助通 TermCAT · 英汉辅助翻译工具</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: "Microsoft YaHei", sans-serif; background: #f4f6f8; color: #222; padding: 24px; }
        .container { max-width: 960px; margin: 0 auto; }
        h1 { font-size: 22px; margin-bottom: 4px; }
        .subtitle { color: #666; font-size: 13px; margin-bottom: 20px; }
        .card { background: #fff; border-radius: 10px; padding: 18px; margin-bottom: 18px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }
        textarea { width: 100%; height: 90px; border: 1px solid #d0d7de; border-radius: 6px; padding: 10px; font-size: 14px; resize: vertical; }
        button { background: #1f6feb; color: #fff; border: none; border-radius: 6px; padding: 9px 18px; font-size: 14px; cursor: pointer; margin-right: 10px; }
        button.secondary { background: #6e7781; }
        .row { display: flex; gap: 18px; }
        .row > div { flex: 1; }
        .label { font-weight: bold; margin-bottom: 6px; font-size: 14px; }
        .panel { border: 1px solid #e5e7eb; border-radius: 6px; padding: 12px; min-height: 70px; font-size: 14px; line-height: 1.7; white-space: pre-wrap; }
        .terms { margin-top: 12px; }
        .term-chip { display: inline-block; background: #eef4ff; color: #1f6feb; border-radius: 12px; padding: 3px 10px; margin: 3px 6px 3px 0; font-size: 13px; }
        table { width: 100%; border-collapse: collapse; font-size: 13px; }
        th, td { border: 1px solid #e5e7eb; padding: 8px 10px; text-align: left; }
        th { background: #f2f2f2; }
        .tip { color: #888; font-size: 12px; margin-top: 8px; }
    </style>
</head>
<body>
<div class="container">
    <h1>译助通 TermCAT</h1>
    <div class="subtitle">面向译者的英汉辅助翻译网页工具：术语匹配 · 辅助翻译 · 记忆复用 · 双语对照</div>

    <div class="card">
        <div class="label">原文（English）</div>
        <textarea id="source" placeholder="请输入需要翻译的英文原文……"></textarea>
        <div style="margin-top: 12px;">
            <button onclick="translate()">翻译</button>
            <button class="secondary" onclick="saveMemory()">保存到记忆库</button>
        </div>
        <div class="terms" id="termsBox"></div>
    </div>

    <div class="card">
        <div class="row">
            <div>
                <div class="label">原文</div>
                <div class="panel" id="srcPanel">—</div>
            </div>
            <div>
                <div class="label">译文（中文）</div>
                <div class="panel" id="tgtPanel">—</div>
            </div>
        </div>
        <div class="tip" id="memTip"></div>
    </div>

    <div class="card">
        <div class="label">翻译记忆库</div>
        <table>
            <thead><tr><th>原文</th><th>译文</th></tr></thead>
            <tbody id="memoryBody"></tbody>
        </table>
    </div>
</div>

<script>
const Q = window.location.search || "";

async function translate() {
    const source = document.getElementById("source").value.trim();
    if (!source) { alert("请先输入原文"); return; }
    const res = await fetch("/api/translate" + Q, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({source: source})
    });
    const data = await res.json();
    document.getElementById("srcPanel").textContent = data.source;
    document.getElementById("tgtPanel").textContent = data.translation;
    document.getElementById("memTip").textContent = data.from_memory ? "该句命中翻译记忆库，直接复用历史译文。" : "本次译文由辅助翻译接口生成。";
    const box = document.getElementById("termsBox");
    box.innerHTML = "";
    (data.terms || []).forEach(t => {
        const chip = document.createElement("span");
        chip.className = "term-chip";
        chip.textContent = `${t.en} → ${t.zh}`;
        box.appendChild(chip);
    });
}

async function saveMemory() {
    const source = document.getElementById("srcPanel").textContent;
    const translation = document.getElementById("tgtPanel").textContent;
    if (!source || source === "—" || !translation || translation === "—") { alert("请先完成翻译再保存"); return; }
    const res = await fetch("/api/memory" + Q, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({source: source, translation: translation})
    });
    const data = await res.json();
    if (data.ok) { alert("已保存到记忆库"); loadMemory(); }
}

async function loadMemory() {
    const res = await fetch("/api/memory" + Q);
    const list = await res.json();
    const body = document.getElementById("memoryBody");
    body.innerHTML = "";
    if (!list.length) {
        const tr = document.createElement("tr");
        tr.innerHTML = '<td colspan="2" style="color:#888;text-align:center;">暂无记忆库条目，完成翻译后可点击「保存到记忆库」添加</td>';
        body.appendChild(tr);
        return;
    }
    list.forEach(m => {
        const tr = document.createElement("tr");
        tr.innerHTML = `<td>${m.source}</td><td>${m.translation}</td>`;
        body.appendChild(tr);
    });
}

loadMemory();
</script>
</body>
</html>
```

### 4.3 data/terms.json（术语库）

```json
[
  { "en": "translation memory", "zh": "翻译记忆库", "note": "CAT 工具中存储历史译文的数据库" },
  { "en": "terminology", "zh": "术语", "note": "特定领域中具有明确含义的专业词汇" },
  { "en": "glossary", "zh": "术语表", "note": "术语及其对应译法的对照表" },
  { "en": "machine translation", "zh": "机器翻译", "note": "利用计算机自动将一种语言翻译成另一种语言" },
  { "en": "CAT tool", "zh": "计算机辅助翻译工具", "note": "Computer-Assisted Translation 工具" },
  { "en": "segment", "zh": "句段", "note": "翻译时被切分的最小文本单位" },
  { "en": "concordance", "zh": "术语检索", "note": "在记忆库中检索某词历史译文的功能" },
  { "en": "post-editing", "zh": "译后编辑", "note": "对机器翻译结果进行人工修改润色" },
  { "en": "source text", "zh": "原文", "note": "待翻译的源语文本" },
  { "en": "target text", "zh": "译文", "note": "翻译完成后的目标语文本" }
]
```

### 4.4 data/memory.json（记忆库）

```json
[]
```

### 4.5 requirements.txt（依赖清单）

```text
Flask>=2.2.0
openai>=1.0.0
```

## 五、网站网址与仓库地址

本地运行地址：http://127.0.0.1:5000

在线网页版网址：https://termcat-translation.app.workbuddy.host/?sharecode=VUC7FKOJZ7

GitHub 仓库地址：https://github.com/zhangjunxuan831/TermCAT

说明：项目源代码已按第四部分完整给出；在线网址用于演示部署后的访问链接，GitHub 仓库地址用于提交完整源代码。
