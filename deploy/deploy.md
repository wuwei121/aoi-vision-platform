# 部署说明

本文档用于后续部署准备，不会连接服务器，也不会修改线上已有项目。

## 推荐部署结构

```text
/var/www/aoi-vision-platform/
+-- backend/
+-- frontend/dist/
+-- deploy/
```

推荐运行方式：

- Gunicorn 监听 `127.0.0.1:8000`
- Nginx 托管 `frontend/dist`
- Nginx 将 `/api/` 反向代理到 Gunicorn
- systemd 管理后端进程

## 服务器准备

安装基础软件：

```bash
sudo apt update
sudo apt install -y nginx mysql-server
```

准备 Python 环境：

```bash
conda create -n aoi python=3.10
conda activate aoi
```

安装后端依赖：

```bash
cd /var/www/aoi-vision-platform/backend
pip install -r requirements.txt
```

## 环境变量

复制环境变量模板：

```bash
cp .env.example .env
vim .env
```

至少检查：

```text
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=aoi_platform
DB_USERNAME=你的数据库用户
DB_PASSWORD=你的数据库密码
CORS_ORIGINS=http://你的域名
```

不要把 `.env` 上传到 GitHub。

## 初始化数据

```bash
cd /var/www/aoi-vision-platform/backend
python scripts/init_db.py
python scripts/generate_sample_images.py
python scripts/create_sample_data.py
```

`create_sample_data.py` 会写入演示配方、样例、初始记录，并为初始记录生成结果图到 `backend/storage/results/`。

## 前端构建

如果在服务器上构建：

```bash
cd /var/www/aoi-vision-platform/frontend
npm install
npm run build
```

也可以在本地构建后只上传 `frontend/dist/`。

## Gunicorn

可参考 `deploy/aoi-vision-platform.service.example`。核心命令形态：

```bash
cd /var/www/aoi-vision-platform/backend
gunicorn -w 2 -b 127.0.0.1:8000 run:app
```

启用 systemd：

```bash
sudo cp deploy/aoi-vision-platform.service.example /etc/systemd/system/aoi-vision-platform.service
sudo systemctl daemon-reload
sudo systemctl enable aoi-vision-platform
sudo systemctl start aoi-vision-platform
sudo systemctl status aoi-vision-platform
```

按实际服务器路径和 Conda 路径修改 service 文件。

## Nginx

可参考 `deploy/nginx.conf.example`。目标：

- `/` 指向 `frontend/dist`
- `/api/` 代理到 `http://127.0.0.1:8000`

检查并重载：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

## 部署后验证

```bash
curl http://127.0.0.1:8000/api/health
curl http://你的域名/api/health
```

浏览器访问：

```text
http://你的域名
```

检查页面右上角是否显示后端已连接，并在“检测工作台”上传样例图跑一次检测。

## 注意事项

- 本项目当前不使用 Docker。
- `backend/storage/` 是运行时上传原图和检测结果图目录，需要保证运行用户有写入权限。
- `backend/static/samples/` 是演示样例图目录，可以随代码上传。
- 如果部署到子路径，需要同步调整 Vite `base`、Nginx location 和前端访问路径。
- 上传到 GitHub 前确认 `.env`、`storage`、`node_modules`、`dist`、`__pycache__` 均被忽略。
