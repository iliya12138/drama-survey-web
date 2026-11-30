# AI漫剧 & 真人短剧 用户观看偏好分析平台

数据科学与大数据技术专业导论 · 创意作品

基于 **Streamlit + Pandas + Plotly** 的交互式问卷数据分析网页：读取问卷调研导出的 CSV，生成可交互的统计图表，支持按人群维度筛选查看。

## 页面功能

- 侧边栏筛选：偏好类型、年龄段、性别、身份
- 顶部 KPI：有效样本数、AI漫剧/真人短剧偏好人数、高频观看人数
- 五大板块切换：用户画像 / 观看习惯 / 偏好与题材 / 影响因素与认知 / 原始数据
- 图表交互：悬浮查看明细、点击图例筛选、框选缩放、右上角导出图片
- 原始数据板块支持导出当前筛选结果 CSV

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `main.py` | 网页主程序 |
| `survey.csv` | 问卷调研原始数据 |
| `requirements.txt` | 依赖清单 |

## 本地运行

```bash
pip install -r requirements.txt
streamlit run main.py
```

## 在线访问

Streamlit Community Cloud 部署地址：见仓库 About 中的链接。
