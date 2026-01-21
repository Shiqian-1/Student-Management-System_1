# 学生会人员变动系统 - 部署指南

本指南提供多种部署方案，让其他人可以在不同网络下访问系统。

## 方案一：使用ngrok快速测试（推荐用于临时测试）

### 优点
- 免费且简单
- 无需购买服务器
- 5分钟内即可完成

### 缺点
- 每次重启电脑需要重新配置
- 免费版域名会变化
- 适合临时测试，不适合长期使用

### 步骤

1. **下载ngrok**
   - 访问 https://ngrok.com/download
   - 下载Windows版本
   - 解压到任意目录

2. **注册账号**
   - 访问 https://ngrok.com/signup
   - 注册免费账号
   - 获取authtoken

3. **配置ngrok**
   ```bash
   ngrok config add-authtoken 你的authtoken
   ```

4. **启动隧道**
   ```bash
   ngrok http 5000
   ```

5. **获取公网地址**
   - ngrok会显示一个公网地址，例如：https://xxxx-xx-xx-xx-xx.ngrok-free.app
   - 将这个地址分享给其他人即可访问

6. **注意事项**
   - 确保本地Flask应用正在运行
   - 每次重启ngrok，地址会变化
   - 免费版有流量限制

---

## 方案二：部署到云服务器（推荐用于长期使用）

### 优点
- 稳定可靠
- 固定域名
- 适合长期使用

### 缺点
- 需要购买服务器
- 需要一定的技术知识

### 推荐云服务商

1. **阿里云/腾讯云**（国内访问快）
   - 1核2G服务器约 50-100元/月
   - 带宽1M足够使用

2. **AWS/Google Cloud**（国际访问快）
   - 免费套餐可用12个月
   - 全球访问速度快

### 部署步骤（以阿里云为例）

1. **购买服务器**
   - 选择Ubuntu 20.04或22.04
   - 1核2G配置即可
   - 开放5000端口

2. **连接服务器**
   ```bash
   ssh root@你的服务器IP
   ```

3. **安装Python环境**
   ```bash
   apt update
   apt install python3 python3-pip -y
   ```

4. **上传项目文件**
   ```bash
   # 在本地使用scp上传
   scp -r "Student Management System_1" root@你的服务器IP:/root/
   ```

5. **安装依赖**
   ```bash
   cd /root/Student\ Management\ System_1
   pip3 install -r requirements.txt
   pip3 install gunicorn
   ```

6. **使用Gunicorn运行**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

7. **配置防火墙**
   ```bash
   ufw allow 5000
   ```

8. **访问系统**
   - 在浏览器访问：http://你的服务器IP:5000

---

## 方案三：使用Docker容器化部署

### 优点
- 环境一致
- 易于迁移
- 便于管理

### 步骤

1. **创建Dockerfile**
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY . .
   
   EXPOSE 5000
   
   CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
   ```

2. **构建镜像**
   ```bash
   docker build -t student-council .
   ```

3. **运行容器**
   ```bash
   docker run -d -p 5000:5000 --name student-council student-council
   ```

---

## 方案四：使用PythonAnywhere（最简单）

### 优点
- 免费套餐可用
- 无需配置服务器
- 支持自定义域名

### 步骤

1. **注册账号**
   - 访问 https://www.pythonanywhere.com
   - 注册免费账号

2. **创建Web应用**
   - 在控制台选择"Web"标签
   - 点击"Add a new web app"
   - 选择"Flask"框架
   - 选择Python版本

3. **上传代码**
   - 使用Web界面或git上传代码

4. **配置WSGI**
   - 在WSGI配置文件中设置：
   ```python
   import sys
   path = '/home/你的用户名/Student Management System_1'
   if path not in sys.path:
       sys.path.append(path)
   
   from app import app as application
   ```

5. **访问系统**
   - 系统会提供一个域名：你的用户名.pythonanywhere.com

---

## 安全建议

### 1. 修改默认密码
```python
# 在app.py中修改
admin.set_password('你的强密码')
```

### 2. 修改SECRET_KEY
```python
# 在app.py中修改
app.config['SECRET_KEY'] = '生成一个随机的长字符串'
```

### 3. 使用HTTPS
- 在云服务器上配置SSL证书
- 使用Let's Encrypt免费证书

### 4. 限制访问
- 使用防火墙限制访问IP
- 配置Nginx反向代理

### 5. 定期备份
```bash
# 备份数据库
cp instance/student_council.db backup/student_council_$(date +%Y%m%d).db
```

---

## 推荐方案

### 测试阶段
- 使用ngrok快速测试
- 无需成本，快速验证

### 生产环境
- 购买云服务器（阿里云/腾讯云）
- 使用Gunicorn + Nginx
- 配置SSL证书
- 定期备份数据

---

## 常见问题

### Q1: ngrok连接失败
A: 检查本地Flask应用是否正在运行，端口5000是否被占用

### Q2: 云服务器无法访问
A: 检查防火墙设置，确保5000端口已开放

### Q3: 数据库丢失
A: 定期备份数据库文件，使用自动备份脚本

### Q4: 性能问题
A: 增加Gunicorn工作进程数，或升级服务器配置

---

## 联系支持

如有问题，请查看：
- Flask官方文档：https://flask.palletsprojects.com/
- ngrok文档：https://ngrok.com/docs
- Gunicorn文档：https://docs.gunicorn.org/
