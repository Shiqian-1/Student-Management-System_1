# 学生会人员变动系统 - 免费长期部署方案

本指南提供多个免费的长期部署方案，让你无需支付任何费用即可让系统长期运行。

## 🎯 推荐方案对比

| 方案 | 免费期限 | 配置 | 难度 | 推荐度 |
|------|---------|------|------|--------|
| Oracle Cloud Free Tier | **永久免费** | 4核24G ARM | 中等 | ⭐⭐⭐⭐⭐ |
| Render.com | 永久免费 | 512MB RAM | 简单 | ⭐⭐⭐⭐ |
| Railway.app | 永久免费 | 512MB RAM | 简单 | ⭐⭐⭐⭐ |
| PythonAnywhere | 免费套餐 | 512MB RAM | 简单 | ⭐⭐⭐ |

---

## 🏆 方案一：Oracle Cloud Free Tier（强烈推荐）

### 为什么选择Oracle Cloud？
- ✅ **永久免费** - 不是试用，是真正的永久免费
- ✅ **配置强大** - 4核CPU、24GB内存、200GB存储
- ✅ **稳定可靠** - Oracle官方服务，99.9%可用性
- ✅ **固定IP** - 可以申请固定公网IP
- ✅ **适合长期使用** - 完全适合生产环境

### 免费套餐包含
- 2个AMD计算实例（各1/8 OCPU）或4个ARM Ampere A1实例（各4 OCPU）
- 最多200GB块存储卷
- 2个负载均衡器
- 每月10TB出站流量
- 每月2TB对象存储

### 部署步骤

#### 1. 注册Oracle Cloud账号

1. 访问 https://www.oracle.com/cloud/free/
2. 点击"Try Free"或"Start for Free"
3. 填写注册信息（需要信用卡，但不会扣费）
4. 验证邮箱和手机号
5. 创建云账户

#### 2. 创建计算实例

1. 登录Oracle Cloud控制台
2. 点击菜单 → Compute → Instances
3. 点击"Create Instance"
4. 填写实例信息：
   - **Name**: `student-council`
   - **Compartment**: 选择你的compartment
   - **Availability Domain**: 选择任意一个
   - **Shape**: 选择"Always Free Eligible"
     - 推荐: `VM.Standard.A1.Flex` (ARM架构)
     - OCPU数量: 4（最大免费）
     - Memory: 24GB（最大免费）
   - **Operating System**: Ubuntu 22.04
   - **SSH Key**: 上传你的SSH公钥

5. 点击"Create"创建实例（等待5-10分钟）

#### 3. 配置网络安全

1. 在实例详情页，点击"Virtual Cloud Network"
2. 点击"Security List"
3. 添加入站规则：
   - **Source CIDR**: `0.0.0.0/0`
   - **IP Protocol**: TCP
   - **Destination Port**: `5000`
   - **Description**: `Flask App`

#### 4. 连接到服务器

```bash
ssh -i 你的私钥 ubuntu@你的公网IP
```

#### 5. 安装必要软件

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Python和pip
sudo apt install python3 python3-pip python3-venv -y

# 安装Git
sudo apt install git -y

# 安装Nginx（可选，用于反向代理）
sudo apt install nginx -y

# 安装Supervisor（用于进程管理）
sudo apt install supervisor -y
```

#### 6. 创建项目目录

```bash
# 创建应用目录
sudo mkdir -p /var/www/student-council
sudo chown ubuntu:ubuntu /var/www/student-council
cd /var/www/student-council

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate
```

#### 7. 上传项目文件

**方法一：使用Git（推荐）**

```bash
# 将项目推送到GitHub/Gitee
git init
git add .
git commit -m "Initial commit"
git remote add origin 你的仓库地址
git push -u origin main

# 在服务器上克隆
git clone 你的仓库地址 .
```

**方法二：使用SCP上传**

```bash
# 在本地执行
scp -r "Student Management System_1" ubuntu@你的服务器IP:/var/www/student-council/
```

#### 8. 安装依赖

```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

#### 9. 配置环境变量

```bash
nano .env
```

添加以下内容：

```env
SECRET_KEY=生成一个随机字符串
DATABASE_URL=sqlite:///student_council.db
DEBUG=False
HOST=0.0.0.0
PORT=5000
```

生成SECRET_KEY：

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

#### 10. 创建Gunicorn配置文件

```bash
sudo nano /etc/systemd/system/student-council.service
```

添加以下内容：

```ini
[Unit]
Description=Student Council Flask App
After=network.target

[Service]
User=ubuntu
Group=ubuntu
WorkingDirectory=/var/www/student-council
Environment="PATH=/var/www/student-council/venv/bin"
ExecStart=/var/www/student-council/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

#### 11. 启动服务

```bash
# 重载systemd配置
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start student-council

# 设置开机自启
sudo systemctl enable student-council

# 查看服务状态
sudo systemctl status student-council
```

#### 12. 配置Nginx反向代理（可选但推荐）

```bash
sudo nano /etc/nginx/sites-available/student-council
```

添加以下内容：

```nginx
server {
    listen 80;
    server_name 你的域名或IP;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

启用配置：

```bash
sudo ln -s /etc/nginx/sites-available/student-council /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 13. 配置SSL证书（使用Let's Encrypt）

```bash
# 安装Certbot
sudo apt install certbot python3-certbot-nginx -y

# 获取SSL证书
sudo certbot --nginx -d 你的域名

# 自动续期
sudo certbot renew --dry-run
```

#### 14. 测试访问

在浏览器访问：
- http://你的服务器IP
- 或 http://你的域名

#### 15. 设置自动备份

创建备份脚本：

```bash
nano /home/ubuntu/backup.sh
```

添加以下内容：

```bash
#!/bin/bash
BACKUP_DIR="/home/ubuntu/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# 备份数据库
cp /var/www/student-council/instance/student_council.db $BACKUP_DIR/student_council_$DATE.db

# 保留最近7天的备份
find $BACKUP_DIR -name "student_council_*.db" -mtime +7 -delete

echo "Backup completed: $DATE"
```

设置定时任务：

```bash
chmod +x /home/ubuntu/backup.sh
crontab -e
```

添加：

```
0 2 * * * /home/ubuntu/backup.sh >> /home/ubuntu/backup.log 2>&1
```

### 维护和管理

#### 查看日志

```bash
# 应用日志
sudo journalctl -u student-council -f

# Nginx日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

#### 更新应用

```bash
cd /var/www/student-council
git pull
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart student-council
```

#### 重启服务

```bash
sudo systemctl restart student-council
sudo systemctl restart nginx
```

---

## 🌟 方案二：Render.com（最简单）

### 为什么选择Render？
- ✅ 完全免费
- ✅ 部署极其简单（只需连接GitHub）
- ✅ 自动HTTPS
- ✅ 自动部署
- ✅ 内置数据库

### 免费套餐限制
- 512MB RAM
- 0.1 CPU
- 每月750小时运行时间
- 适合小型应用

### 部署步骤

#### 1. 准备代码

在项目根目录创建 `render.yaml`：

```yaml
services:
  - type: web
    name: student-council
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
    envVars:
      - key: SECRET_KEY
        generateValue: true
      - key: DATABASE_URL
        value: sqlite:///student_council.db
      - key: DEBUG
        value: False
```

#### 2. 创建requirements.txt

确保包含：

```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Werkzeug==3.0.1
gunicorn==21.2.0
python-dotenv==1.0.0
```

#### 3. 推送到GitHub

```bash
git init
git add .
git commit -m "Ready for Render"
git branch -M main
git remote add origin https://github.com/你的用户名/你的仓库名.git
git push -u origin main
```

#### 4. 在Render部署

1. 访问 https://render.com
2. 注册账号（使用GitHub登录）
3. 点击"New +"
4. 选择"Web Service"
5. 连接你的GitHub仓库
6. 配置：
   - **Name**: `student-council`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: `Free`
7. 点击"Create Web Service"

#### 5. 等待部署

Render会自动构建和部署你的应用，完成后会提供一个URL。

---

## 🚀 方案三：Railway.app

### 为什么选择Railway？
- ✅ 免费套餐
- ✅ 支持多种语言
- ✅ 内置数据库
- ✅ 简单易用

### 部署步骤

1. 访问 https://railway.app
2. 注册账号
3. 点击"New Project"
4. 选择"Deploy from GitHub repo"
5. 选择你的仓库
6. Railway会自动检测Flask应用
7. 配置环境变量
8. 点击"Deploy"

---

## 📊 方案对比总结

| 特性 | Oracle Cloud | Render | Railway |
|------|--------------|--------|---------|
| 永久免费 | ✅ | ✅ | ✅ |
| 配置 | 4核24G | 512MB | 512MB |
| 自定义域名 | ✅ | ✅ | ✅ |
| SSL证书 | ✅ | ✅ | ✅ |
| 数据库 | SQLite/MySQL | 内置 | 内置 |
| 难度 | 中等 | 简单 | 简单 |
| 适合场景 | 长期生产 | 小型应用 | 小型应用 |

---

## 💡 推荐选择

### 如果你想要长期稳定运行
**选择Oracle Cloud Free Tier**
- 配置最强
- 完全免费
- 适合生产环境
- 可以运行多个应用

### 如果你想要快速部署
**选择Render.com**
- 最简单
- 自动HTTPS
- 自动部署
- 适合小型应用

---

## 🔧 通用优化建议

### 1. 使用数据库连接池

修改 `app.py`：

```python
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_size': 10,
    'pool_recycle': 120,
    'pool_pre_ping': True
}
```

### 2. 启用压缩

```python
from flask_compress import Compress
Compress(app)
```

### 3. 使用CDN

将静态文件上传到CDN（如Cloudflare）。

### 4. 定期备份

无论选择哪个方案，都要定期备份数据。

---

## 📞 获取帮助

- Oracle Cloud文档: https://docs.oracle.com/en-us/iaas/
- Render文档: https://render.com/docs
- Railway文档: https://docs.railway.app/

---

## ✅ 部署检查清单

部署完成后，确认以下事项：

- [ ] 应用可以正常访问
- [ ] 登录功能正常
- [ ] 所有功能可用
- [ ] SSL证书已配置
- [ ] 自动备份已设置
- [ ] 日志记录正常
- [ ] 性能监控已配置

---

## 🎉 总结

**最佳选择**：Oracle Cloud Free Tier

理由：
1. 永久免费，不是试用
2. 配置强大（4核24G）
3. 可以运行多个应用
4. 完全适合生产环境
5. 支持自定义域名和SSL

虽然配置稍复杂，但一次配置，长期受益！
