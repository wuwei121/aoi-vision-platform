# AOI Vision Platform

工业 AOI 视觉检测与质量分析平台，用于机器视觉 / 工业质检方向的项目展示。项目围绕真实 AOI 流程组织：检测配方管理、OpenCV 缺陷定位、金属垫片尺寸测量、OK/NG 判定、检测记录留存、产线节拍模拟和质量统计看板。

当前版本定位为本地演示和简历项目，提供 Windows bat 启动和 Docker Compose 展示级部署配置；不包含 YOLO/ONNX 模型训练、登录注册、Kubernetes 等扩展能力。

## 功能概览

- 检测工作台：上传图片、选择配方、执行检测，展示原图、结果图、缺陷框、缺陷面积、尺寸测量和判定原因。
- 产线模拟：循环读取样例图片，约每 1 秒触发一次检测，实时刷新总数、OK/NG 数量和合格率。
- 配方管理：维护产品类型、缺陷数量阈值、单个/总缺陷面积阈值、尺寸阈值、像素换算比例和灵敏度。
- 检测记录：查看历史记录，支持 OK/NG 筛选、CSV 导出，以及原图/结果图查看。
- 质量看板：展示检测总量、OK/NG 比例、缺陷数量分布、平均耗时和最近记录。

## 技术栈

- 后端：Python 3.10、Flask、Flask-SQLAlchemy、MySQL、OpenCV
- 前端：Vue 3、Vite、Element Plus、Axios、ECharts
- 部署参考：Gunicorn、Nginx、systemd、Docker Compose
- 本地推荐环境：Anaconda 环境 `aoi`

## 目录结构

```text
aoi-vision-platform/
+-- backend/
|   +-- api/                 # Flask API
|   +-- app/                 # 应用配置与工厂
|   +-- models/              # SQLAlchemy 模型
|   +-- scripts/             # 数据库与样例初始化脚本
|   +-- services/            # 业务逻辑
|   +-- static/samples/      # 可提交的演示样例图
|   +-- vision/              # OpenCV 检测算法
|   +-- .env.example
|   +-- requirements.txt
|   +-- run.py
+-- frontend/
|   +-- src/api/
|   +-- src/pages/
+-- deploy/
+-- docs/
+-- docker-compose.yml
+-- 启动项目.bat
+-- 关闭项目.bat
+-- README.md
```

## 本地初始化

1. 准备后端环境变量：

```powershell
cd E:\MyProjects\aoi-vision-platform
Copy-Item backend\.env.example backend\.env
notepad backend\.env
```

`backend/.env` 用于填写本机 MySQL 连接信息，已被 `.gitignore` 排除，不要上传到 GitHub。

2. 安装后端依赖：

```powershell
cd E:\MyProjects\aoi-vision-platform\backend
C:\Users\18435\.conda\envs\aoi\python.exe -m pip install -r requirements.txt
```

3. 初始化数据库、样例图和演示数据：

```powershell
cd E:\MyProjects\aoi-vision-platform\backend
C:\Users\18435\.conda\envs\aoi\python.exe scripts\init_db.py
C:\Users\18435\.conda\envs\aoi\python.exe scripts\generate_sample_images.py
C:\Users\18435\.conda\envs\aoi\python.exe scripts\create_sample_data.py
```

4. 安装前端依赖：

```powershell
cd E:\MyProjects\aoi-vision-platform\frontend
npm install
```

## 启动方式

推荐直接双击项目根目录下的：

- `启动项目.bat`：启动 Flask 后端和 Vite 前端，并打开 `http://localhost:5173`
- `关闭项目.bat`：关闭本地演示占用的 `5000` 和 `5173` 端口

也可以手动启动：

```powershell
cd E:\MyProjects\aoi-vision-platform\backend
C:\Users\18435\.conda\envs\aoi\python.exe run.py
```

```powershell
cd E:\MyProjects\aoi-vision-platform\frontend
npm run dev
```

访问地址：

```text
http://localhost:5173
```

## Docker 启动方式

Docker 方式用于展示级容器化部署，会启动 MySQL、Flask 后端和 Nginx 前端三个服务。它不影响原来的 `启动项目.bat` 和 `关闭项目.bat`。

构建并启动：

```powershell
cd E:\MyProjects\aoi-vision-platform
docker compose --env-file .env.docker.example up -d --build
```

首次启动后初始化数据库和演示数据：

```powershell
docker compose exec backend python scripts/init_db.py
docker compose exec backend python scripts/generate_sample_images.py
docker compose exec backend python scripts/create_sample_data.py
```

访问地址：

```text
前端：http://localhost:8080
后端健康检查：http://localhost:5000/api/health
前端代理健康检查：http://localhost:8080/api/health
```

停止容器：

```powershell
docker compose down
```

更多说明见 `docs/Docker部署说明.md`。

## 演示流程

1. 打开“检测工作台”，选择“金属垫片标准检测”。
2. 上传 `backend/static/samples/washer_001.png`，点击“开始检测”，预期结果为 OK。
3. 上传 `backend/static/samples/washer_002.png`，再次检测，预期结果为 NG，并显示红色缺陷框。
4. 切换到“产线模拟”，点击“开始模拟”，观察样例图循环检测和 OK/NG 统计变化。
5. 切换到“检测记录”，查看刚才写入的检测记录并测试 CSV 导出。
6. 切换到“质量看板”，刷新看板，展示统计图表和最近检测记录。

## 核心检测流程

后端检测入口为 `POST /api/detect`，业务整合位于 `backend/services/detect_service.py`，算法位于 `backend/vision/defect_detector.py`。

主要步骤：

- 灰度化、滤波和背景估计
- 阈值分割和形态学开闭运算
- 轮廓提取、缺陷框标注和缺陷面积统计
- 金属垫片外径、内径、圆心偏移测量
- 按配方阈值输出 OK/NG 和判定原因
- 保存原图、结果图，并写入检测记录

## 主要接口

- `GET /api/health`
- `GET /api/recipes`
- `POST /api/recipes`
- `PUT /api/recipes/<id>`
- `DELETE /api/recipes/<id>`
- `POST /api/detect`
- `GET /api/records`
- `GET /api/records/export`
- `GET /api/dashboard/summary`
- `GET /api/dashboard/charts`
- `GET /api/samples`
- `GET /api/files/<folder>/<filename>`

## GitHub 上传前注意事项

- 不要上传 `backend/.env`、`backend/storage/`、`frontend/node_modules/`、`frontend/dist/`、`__pycache__/`。
- `backend/static/samples/` 是演示样例图，可以保留并上传。
- `.env.docker.example` 只包含 Docker 本地演示用示例值；如果复制出 `.env.docker` 或 `.env`，不要提交。
- 上传前建议执行：

```powershell
git status --short
git check-ignore -v backend\.env backend\storage frontend\node_modules frontend\dist .env.docker
npm --prefix frontend run build
C:\Users\18435\.conda\envs\aoi\python.exe -m compileall backend
docker compose --env-file .env.docker.example config
```

## 部署说明

`deploy/` 目录提供 Gunicorn、Nginx、systemd 示例配置，详细步骤见 `deploy/deploy.md`。Docker Compose 部署说明见 `docs/Docker部署说明.md`。生产部署时建议后端监听 `127.0.0.1:8000`，Nginx 托管前端 `dist` 并代理 `/api/`。
