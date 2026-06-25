# AGENTS.md - Poster Agent Python

## 项目概览

纯 Python + LangGraph 实现的海报生成 Agent，单线程、无数据库、无 Redis。
配套 Streamlit 前端 + JSON 文件持久化 + pytest TDD 体系。

### 业务流程

```
START → N1输入解析 → N2主题风格 → N3文案 → N4图片生成
      → N5视觉LLM质检 ─┬─ passed=True            → N6文字排布 → N7海报合成 → N8输出 → END
                       ├─ passed=False且retry<3  → 回到 N4 重新生成
                       └─ passed=False且retry>=3 → N8（标记 success=False）→ END
```

## 项目结构

```
poster_agent_py/
├── state.py           # PosterState TypedDict
├── errors.py          # 自定义异常体系
├── config.py          # 配置（环境变量）
├── graph.py           # LangGraph 图编排
├── history.py         # JSON 文件持久化
├── main.py            # CLI 入口
├── app.py             # Streamlit 主界面
├── nodes/
│   ├── n1_input.py    # 输入解析
│   ├── n2_topic.py    # 主题风格
│   ├── n3_copywriting.py  # 文案生成
│   ├── n4_image_gen.py    # 图片生成
│   ├── n5_vision_qa.py    # 视觉质检
│   ├── n6_layout.py       # 文字排布
│   ├── n7_compose.py      # 海报合成
│   └── n8_output.py       # 输出+落库
├── tools/
│   ├── llm_client.py      # LLM 调用
│   ├── image_api.py       # 图片生成 API
│   └── vision_client.py   # 视觉质检 API
└── tests/
    ├── conftest.py
    ├── unit/nodes/     # 8 个节点单元测试
    ├── unit/tools/     # 3 个工具单元测试
    ├── unit/test_history.py
    └── integration/    # 3 个集成测试
```

## 关键设计决策

1. **惰性 OpenAI 初始化**：tools/ 中的 `_get_client()` 延迟创建 OpenAI client，避免 import-time 报错
2. **节点级 import mock**：由于 `from X import Y` 创建本地绑定，测试必须在节点模块级 patch
3. **Types 全覆盖**：state 使用 TypedDict，节点签名统一 `def run(state: PosterState) -> dict`
4. **N5 异常降级**：视觉检测 API 异常时标记 `qa_passed=False, reason="vision_error"` 而非崩溃
5. **N8 success 规则**：`qa_passed=False 且 retry >= MAX_QA_RETRY` 时 success=False

## 构建和测试命令

```bash
# 安装依赖
pip install -r requirements.txt

# 全量测试
pytest

# 仅单元测试
pytest -m unit

# 仅集成测试
pytest -m integration

# 带覆盖率报告
pytest --cov --cov-report=html && open htmlcov/index.html

# CLI 运行
python main.py "海报需求描述"

# Streamlit 前端
streamlit run app.py
```

## 配置环境变量

复制 `.env.example` 为 `.env`，填写 OpenAI API Key 等参数。

## 代码风格

- Python 3.10+ type hints
- 节点函数统一签名 `run(state: PosterState) -> dict`
- 每节点 print 输入输出关键字段
- pytest markers: `unit`, `integration`, `slow`
- 覆盖率阈值：整体 ≥ 80%