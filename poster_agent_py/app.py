"""海报生成 Agent - Flask Web 界面"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, render_template_string, send_from_directory

from graph import build_graph
import history
from config import Config

app = Flask(__name__)

@app.after_request
def add_no_cache(response):
    """禁用浏览器缓存，确保不会展示旧的 Streamlit 页面"""
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# ── HTML 模板 ──────────────────────────────────────────────

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>海报生成 Agent</title>
<style>
  :root { --primary: #6366f1; --primary-hover: #4f46e5; --bg: #f8fafc; --card: #fff; --border: #e2e8f0; --text: #1e293b; --text-secondary: #64748b; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }
  .container { max-width: 960px; margin: 0 auto; padding: 24px 16px; }
  header { text-align: center; padding: 32px 0 24px; }
  header h1 { font-size: 28px; font-weight: 700; }
  header p { color: var(--text-secondary); margin-top: 4px; }
  .tabs { display: flex; gap: 0; border-bottom: 2px solid var(--border); margin-bottom: 24px; }
  .tab-btn { padding: 10px 24px; cursor: pointer; border: none; background: transparent; font-size: 15px; font-weight: 500; color: var(--text-secondary); border-bottom: 2px solid transparent; margin-bottom: -2px; transition: all .15s; }
  .tab-btn.active { color: var(--primary); border-bottom-color: var(--primary); }
  .tab-btn:hover { color: var(--text); }
  .tab-content { display: none; }
  .tab-content.active { display: block; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 24px; margin-bottom: 16px; box-shadow: 0 1px 3px rgba(0,0,0,.04); }
  label { display: block; font-weight: 600; margin-bottom: 6px; font-size: 14px; }
  textarea, input[type=text] { width: 100%; padding: 10px 12px; border: 1px solid var(--border); border-radius: 8px; font-size: 14px; font-family: inherit; resize: vertical; transition: border .15s; }
  textarea:focus, input[type=text]:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px rgba(99,102,241,.1); }
  .btn { display: inline-flex; align-items: center; gap: 6px; padding: 10px 20px; border: none; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; transition: all .15s; background: var(--primary); color: #fff; }
  .btn:hover { background: var(--primary-hover); }
  .btn:disabled { opacity: .6; cursor: not-allowed; }
  .btn-secondary { background: var(--border); color: var(--text); }
  .btn-secondary:hover { background: #cbd5e1; }
  .progress-bar { width: 100%; height: 8px; background: var(--border); border-radius: 4px; overflow: hidden; margin: 12px 0; display: none; }
  .progress-bar.active { display: block; }
  .progress-fill { height: 100%; width: 0%; background: linear-gradient(90deg, var(--primary), #a78bfa); border-radius: 4px; transition: width .3s; }
  .progress-text { font-size: 13px; color: var(--text-secondary); margin-bottom: 4px; }
  .log-box { background: #1e293b; color: #e2e8f0; padding: 16px; border-radius: 8px; font-family: 'SF Mono','Consolas',monospace; font-size: 12px; line-height: 1.6; max-height: 240px; overflow-y: auto; white-space: pre-wrap; margin: 12px 0; display: none; }
  .log-box.active { display: block; }
  .result-img { max-width: 100%; border-radius: 8px; border: 1px solid var(--border); margin: 12px 0; }
  .result-json { background: #f1f5f9; padding: 12px; border-radius: 8px; font-family: monospace; font-size: 13px; white-space: pre-wrap; }
  .error-box { background: #fef2f2; color: #dc2626; padding: 12px 16px; border-radius: 8px; border: 1px solid #fecaca; margin: 12px 0; }
  .records { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
  .record-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; transition: box-shadow .15s; }
  .record-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,.08); }
  .record-card img { width: 100%; height: 200px; object-fit: cover; border-bottom: 1px solid var(--border); }
  .record-card .record-body { padding: 12px 16px; }
  .record-card .record-body h4 { font-size: 14px; margin-bottom: 4px; }
  .record-card .record-body p { font-size: 12px; color: var(--text-secondary); }
  .record-detail { background: #f1f5f9; padding: 12px; border-radius: 8px; font-family: monospace; font-size: 12px; white-space: pre-wrap; margin-top: 8px; max-height: 300px; overflow-y: auto; }
  .search-bar { display: flex; gap: 8px; margin-bottom: 16px; }
  .search-bar input { flex: 1; }
  .spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid #fff; border-top-color: transparent; border-radius: 50%; animation: spin .6s linear infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }
  .empty { text-align: center; padding: 48px; color: var(--text-secondary); }
  .empty svg { width: 64px; height: 64px; margin-bottom: 12px; opacity: .3; }
  .record-count { font-size: 13px; color: var(--text-secondary); margin-bottom: 12px; }
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>🎨 海报生成 Agent</h1>
    <p>AI 驱动的海报设计工作流 · LangGraph + GPT-4o + DALL·E</p>
  </header>

  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('generate')">🖼 生成新海报</button>
    <button class="tab-btn" onclick="switchTab('history')">📋 搜索已做海报</button>
  </div>

  <!-- Tab 1: 生成 -->
  <div id="tab-generate" class="tab-content active">
    <div class="card">
      <form id="genForm" onsubmit="return generatePoster(event)">
        <label for="userInput">海报需求</label>
        <textarea id="userInput" rows="4" placeholder="例：萧山头马周三晚 meeting 海报，商务简约风，主标题《领导力的边界》"></textarea>
        <div style="margin-top:16px">
          <button type="submit" class="btn" id="genBtn"><span id="genBtnText">开始生成</span></button>
        </div>
      </form>
    </div>
    <div id="progressArea" style="display:none">
      <div class="progress-text" id="progressText">启动中...</div>
      <div class="progress-bar active"><div class="progress-fill" id="progressFill"></div></div>
      <div class="log-box" id="logBox"></div>
    </div>
    <div id="resultArea"></div>
  </div>

  <!-- Tab 2: 搜索 -->
  <div id="tab-history" class="tab-content">
    <div class="card">
      <div class="search-bar">
        <input type="text" id="searchInput" placeholder="关键词搜索（主题/文案/输入）" onkeydown="if(event.key==='Enter') searchHistory()">
        <button class="btn" onclick="searchHistory()">搜索</button>
      </div>
      <div id="historyResult"></div>
    </div>
  </div>
</div>

<script>
function switchTab(name) {
  document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(c=>c.classList.remove('active'));
  document.querySelector(`.tab-btn[onclick*='${name}']`).classList.add('active');
  document.getElementById('tab-'+name).classList.add('active');
  if (name === 'history') searchHistory();
}

async function generatePoster(e) {
  e.preventDefault();
  const input = document.getElementById('userInput').value.trim();
  if (!input) return false;

  const btn = document.getElementById('genBtn');
  const btnText = document.getElementById('genBtnText');
  btn.disabled = true;
  btnText.innerHTML = '<span class="spinner"></span> 生成中...';

  const progressArea = document.getElementById('progressArea');
  const progressFill = document.getElementById('progressFill');
  const progressText = document.getElementById('progressText');
  const logBox = document.getElementById('logBox');
  const resultArea = document.getElementById('resultArea');

  progressArea.style.display = 'block';
  logBox.classList.remove('active');
  resultArea.innerHTML = '';
  progressFill.style.width = '0%';
  progressText.textContent = '启动中...';

  try {
    const resp = await fetch('/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_input: input })
    });
    const data = await resp.json();

    if (data.error) {
      resultArea.innerHTML = `<div class="error-box">❌ 生成失败：${data.error}</div>`;
      return false;
    }

    progressFill.style.width = '100%';
    progressText.textContent = '✅ 完成';

    if (data.logs && data.logs.length) {
      logBox.textContent = data.logs.join('\n');
      logBox.classList.add('active');
    }

    let html = '';
    if (data.result) {
      html += `<div class="result-json">${JSON.stringify(data.result, null, 2)}</div>`;
    }
    if (data.poster_path) {
      html += `<img class="result-img" src="/output/${data.poster_filename}" alt="最终海报">`;
    }
    resultArea.innerHTML = `<div class="card">${html}</div>`;
  } catch (err) {
    resultArea.innerHTML = `<div class="error-box">❌ 请求失败：${err.message}</div>`;
  } finally {
    btn.disabled = false;
    btnText.textContent = '开始生成';
  }
  return false;
}

async function searchHistory() {
  const kw = document.getElementById('searchInput').value.trim();
  const container = document.getElementById('historyResult');
  container.innerHTML = '<div class="empty">加载中...</div>';

  try {
    const resp = await fetch('/history/search?q=' + encodeURIComponent(kw));
    const data = await resp.json();

    if (!data.records || data.records.length === 0) {
      container.innerHTML = '<div class="empty"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg><p>暂无记录</p></div>';
      return;
    }

    let html = `<div class="record-count">共 ${data.records.length} 条</div><div class="records">`;
    for (const r of data.records) {
      const title = r.topic || (r.user_input || '').slice(0, 30);
      const imgHtml = r.poster_exists
        ? `<img src="${r.poster_url}" alt="海报" onerror="this.style.display='none'">`
        : '<div style="height:120px;display:flex;align-items:center;justify-content:center;color:var(--text-secondary);font-size:13px;background:#f1f5f9">无海报</div>';
      html += `<div class="record-card">
        ${imgHtml}
        <div class="record-body">
          <h4>${title}</h4>
          <p>${r.style || ''} ${r.qa_passed ? '✅ 通过质检' : '⚠️ 未质检'}</p>
          <details><summary>详情</summary>
          <div class="record-detail">${JSON.stringify(r, null, 2)}</div>
          </details>
        </div>
      </div>`;
    }
    html += '</div>';
    container.innerHTML = html;
  } catch (err) {
    container.innerHTML = `<div class="error-box">搜索失败：${err.message}</div>`;
  }
}

// 初始加载时自动搜索
document.addEventListener('DOMContentLoaded', () => {
  // 如果 tab 已激活，搜索历史
});
</script>
</body>
</html>"""

# ── 路由 ──────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template_string(INDEX_HTML)


@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json(silent=True) or {}
    user_input = data.get("user_input", "").strip()
    if not user_input:
        return jsonify({"error": "输入不能为空"}), 400

    try:
        app_graph = build_graph()
        final = app_graph.invoke({
            "user_input": user_input,
            "qa_retry_count": 0,
            "logs": [],
        })
        poster_path = final.get("final_poster_path")
        poster_filename = None
        if poster_path and os.path.exists(poster_path):
            poster_filename = os.path.basename(poster_path)

        return jsonify({
            "error": None,
            "result": final.get("result"),
            "poster_path": poster_path,
            "poster_filename": poster_filename,
            "logs": final.get("logs", []),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/history/search")
def search_history():
    kw = request.args.get("q", "").strip()
    records = history.search(kw)
    output_dir = os.path.abspath(Config.OUTPUT_DIR)
    result = []
    for r in records:
        fp = r.get("final_poster_path", "")
        poster_exists = bool(fp) and os.path.exists(fp)
        poster_url = f"/output/{os.path.basename(fp)}" if poster_exists else None
        result.append({
            **r,
            "poster_exists": poster_exists,
            "poster_url": poster_url,
        })
    return jsonify({"records": result})


@app.route("/output/<path:filename>")
def serve_output(filename):
    return send_from_directory(Config.OUTPUT_DIR, filename)


# ── 启动 ──────────────────────────────────────────────────

if __name__ == "__main__":
    import os
    port = int(os.environ.get("DEPLOY_RUN_PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)