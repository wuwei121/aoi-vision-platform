# Docker 部署说明

本文档说明本项目的展示级 Docker 容器化部署方式。Docker 只用于本地或服务器演示，不涉及 Kubernetes、YOLO、ONNX、登录注册等扩展能力。

## 服务组成

`docker-compose.yml` 编排三个服务：

- `mysql`：MySQL 8.0，容器内端口 `3306`，本机映射 `3307`
- `backend`：Flask + Gunicorn，容器内端口 `5000`，本机默认映射 `5000`
- `frontend`：Nginx 托管 Vue 构建产物，容器内端口 `80`，本机默认映射 `8080`

持久化卷：

- `mysql_data`：MySQL 数据
- `backend_storage`：上传原图与检测结果图

## 环境变量

项目根目录提供 `.env.docker.example`，里面只放本地容器演示用的示例值，不是真实生产密码。

如需自定义端口或密码，可以复制一份：

```powershell
cd E:\MyProjects\aoi-vision-platform
Copy-Item .env.docker.example .env.docker
notepad .env.docker
```

当前 `docker-compose.yml` 中的服务默认读取 `.env.docker.example`。端口映射使用 Compose 变量插值，因此启动命令建议显式带上 `--env-file .env.docker.example`。如果你改用 `.env.docker`，启动命令也同步改成 `--env-file .env.docker`，并把 compose 文件中的 `env_file` 改成 `.env.docker`。

## 构建并启动

```powershell
cd E:\MyProjects\aoi-vision-platform
docker compose --env-file .env.docker.example up -d --build
```

查看状态：

```powershell
docker compose ps
```

查看日志：

```powershell
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f mysql
```

## 初始化数据库和演示数据

首次启动后，等待 MySQL 显示 healthy，再执行：

```powershell
docker compose exec backend python scripts/init_db.py
docker compose exec backend python scripts/generate_sample_images.py
docker compose exec backend python scripts/create_sample_data.py
```

初始化内容包括：

- 创建数据库表
- 生成 `backend/static/samples/` 演示样例图
- 写入默认检测配方、样例图片、初始检测记录
- 生成初始检测记录对应的结果图

## 访问地址

前端页面：

```text
http://localhost:8080
```

后端健康检查：

```text
http://localhost:5000/api/health
```

通过前端访问时，Nginx 会把 `/api/` 代理到后端容器：

```text
http://localhost:8080/api/health
```

## 停止和清理

停止容器但保留数据：

```powershell
docker compose down
```

停止并删除 MySQL/上传结果数据卷：

```powershell
docker compose down -v
```

只有确认不再需要本地 Docker 演示数据时，才使用 `-v`。

## 常见问题

- 如果 `5000` 或 `8080` 被占用，修改 `.env.docker.example` 中的 `BACKEND_PORT` 或 `FRONTEND_PORT`。
- 如果后端接口提示表不存在，说明还没有执行初始化脚本。
- 如果检测图片无法保存，检查 `backend_storage` 卷是否正常挂载。
- 本地 bat 启动方式仍然保留，Docker 启动不会影响 `启动项目.bat` 和 `关闭项目.bat`。
