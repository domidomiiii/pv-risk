# PV-Risk 运行手册

光伏上市公司财务风险预警系统。主程序为 Streamlit 应用，测试与工具脚本可直接用 python 运行。

## 1. 环境准备

Python 3.11—3.13 均可（云端部署为 3.12）。在项目根目录执行：

```bash
pip install -r requirements.txt
```

依赖：streamlit、pandas、numpy、plotly、openpyxl。SQLite 为标准库，无需安装。

## 2. 启动系统

```bash
streamlit run app.py
```

浏览器自动打开 http://localhost:8501 。未自动打开时手动访问该地址。

注意：`python app.py` 不能启动服务，Streamlit 应用必须用 `streamlit run` 启动。

端口被占用时换端口：

```bash
streamlit run app.py --server.port 8502
```

## 3. 页面说明

- 首页 · 研究概览：关键数字与模型对比。
- 企业风险评估：手动输入 / Excel 导入 / 内置案例 / 交互沙盘四种录入方式，输出评分、等级与风险来源。
- 实证研究：论文第 3—7 章表格与图表。
- 数据管理：导入模板下载、历史记录、结果导出。

## 4. 直接运行测试与工具脚本

```bash
python tests/test_core.py        # 核心算法单元测试，10 项
python tools/make_sample_data.py # 生成 data/sample/ 示例与模板 Excel
python tools/verify_import.py    # 生成验证 Excel 并跑通导入评估全链路
```

以上脚本均需在项目根目录下运行。

## 5. 命令行单次评分

不启动界面、直接调用评分卡：

```bash
python -c "from core.firth_scoring import score_indicators; r = score_indicators({'lev': 0.86, 'cr': 0.62, 'roa': -0.31, 'ocf': -0.18, 'cip_fa': 0.05, 'reta': -1.351, 'asset_turn': 0.28, 'growth': -0.42}); print(r.logit, r.score, r.level)"
```

输入为八项指标值，键名：lev、cr、roa、ocf、cip_fa、reta、asset_turn、growth。
core/ 下各模块为库文件，供 app 与脚本导入，不单独作为脚本运行。

## 6. 数据与配置

- 参数与实证数据：config/ 下五份 JSON，改参数不需要改代码。
- 评估历史：data/pv_risk.db（SQLite）。目录可用环境变量 PV_RISK_DB_DIR 指定；目录不可写时自动回退系统临时目录。
- 上传文件：data/uploads/。

## 7. 常见问题

- 提示 ModuleNotFoundError：确认在项目根目录运行，且已安装 requirements.txt。
- 页面空白或报错：查看启动终端的 traceback；删除 data/pv_risk.db 可重置历史（不影响评分）。
- Excel 导入失败：用数据管理页下载的模板，表头须与模板一致。
- 云端部署：代码推送 GitHub main 分支后由 Streamlit Community Cloud 构建；未自动更新时在 share.streamlit.io 管理台对该应用执行 Reboot app。