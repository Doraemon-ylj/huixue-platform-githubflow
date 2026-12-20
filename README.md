# 慧学课程与考试服务平台（GitHub Flow 配置库）

本仓库为软件配置管理实验项目，模拟“慧学”平台的持续交付，采用 **GitHub Flow** 分支模型，在真实仓库与真实制品上验证配置管理体系。

## 项目背景

- v1.5 已在三所高校上线，v2.0 需在 6 周内交付题库模块重构、移动端、成绩分析报表及等保二级合规材料；
- 四个小组并行：Web 前端、后端服务、移动端、部署运维，代码统一存放于本仓库；
- 配置管理目标：主干受控、变更可评审、基线可追溯、制品可对应、30 分钟内可回退。

## 目录结构

| 目录 | 责任小组 | 说明 |
|---|---|---|
| `docs/` | 配置管理员/全员 | 需求、设计、测试、项目管理与变更控制文档 |
| `web/` | Web 前端组 | 题库与成绩分析静态页面 |
| `backend/` | 后端服务组 | Python Flask API 服务与单元测试 |
| `mobile/` | 移动端组 | 移动端精简页面 |
| `ops/` | 部署运维组 | 构建、回退脚本 |
| `screenshots/` | 配置管理员 | 配置管理过程截图 |

## 本地运行

```powershell
# 启动后端
pip install -r backend/requirements.txt
python backend/app.py

# 访问前端：直接用浏览器打开 web/index.html
# 运行测试
cd backend; python -m pytest -q

# 构建制品
./ops/build.ps1 -Version 2.0.0
```

## 分支模型

采用 GitHub Flow：`main` 是唯一长期分支且始终保持可发布；任何工作从 main 拉 `feature/*` 分支，经 PR 评审通过后合并 main，合并即部署并按发布点打 tag。
