# AI漫剧 & 真人短剧 用户观看偏好分析

> 在线体验：**https://iliya12138.github.io/drama-survey-web/**

数据科学与大数据技术专业导论 · 创意作品

一个交互式问卷数据分析网页：读取问卷调研导出的 CSV，生成可交互的统计图表，支持按人群维度筛选查看。提供两个版本：

| 版本 | 文件 | 说明 |
| --- | --- | --- |
| 在线版（推荐，免安装） | `docs/index.html` | 纯前端，数据内嵌，浏览器打开即用，已通过 GitHub Pages 公开托管 |
| 本地版 | `main.py` | Streamlit + Pandas + Plotly，本地跑 `streamlit run main.py` |

## 页面功能

- 侧边栏筛选：年龄段、偏好类型（可多选，筛选后所有图表实时联动）
- 顶部 KPI：有效样本数、AI漫剧/真人短剧/无明显偏好人数与占比
- 五大板块：用户画像 / 观看习惯 / 偏好与题材 / 影响因素 / 原始数据
- 偏好与题材板块含「不同偏好人群的题材差异」分组对比

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `docs/index.html` | 在线静态网页（GitHub Pages 发布源） |
| `gen_site.py` | 由 `survey.csv` 生成 `docs/index.html` 的脚本 |
| `main.py` | Streamlit 版主程序 |
| `survey.csv` | 问卷调研原始数据 |
| `requirements.txt` | Streamlit 版依赖 |

## 更新数据

1. 用新版问卷导出的 CSV 覆盖根目录 `survey.csv`（表头含「年龄 / 时段 / 偏向 / 题材 / 因素」等关键词即可自动识别）
2. 运行 `python gen_site.py` 重新生成 `docs/index.html`
3. 提交并推送，GitHub Pages 约 1 分钟后自动更新

## 本地运行（Streamlit 版）

```bash
pip install -r requirements.txt
streamlit run main.py
```

## 技术栈

- 在线版：HTML + CSS + 原生 JavaScript（无外部依赖，零 CDN）
- 本地版：Python + Streamlit + Pandas + Plotly
