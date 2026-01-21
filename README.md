# 学生会人员变动系统

一个功能完整的学生会人员管理系统，支持部门管理、职位管理、成员管理和人员变动记录。

## 功能特性

### 1. 用户认证
- 管理员登录/登出
- 密码加密存储
- 会话管理

### 2. 部门管理
- 添加、编辑、删除部门
- 查看部门成员数量
- 部门信息展示

### 3. 职位管理
- 添加、编辑、删除职位
- 查看职位成员数量
- 职位信息展示

### 4. 成员管理
- 添加、编辑、删除成员
- 成员信息展示（姓名、学号、部门、职位、联系方式等）
- 成员搜索和筛选
- 成员状态管理（在职/离职）

### 5. 人员变动记录
- 自动记录入职、离职、调岗等变动
- 变动历史查询
- 变动原因记录
- 变动时间记录

### 6. 数据统计
- 仪表板展示系统概览
- 各部门人数统计
- 最近变动记录

## 技术栈

- **后端**: Python + Flask
- **数据库**: SQLite
- **前端**: HTML5 + CSS3 + JavaScript

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行应用

#### Windows用户（推荐）

双击运行 `start.bat` 文件，或在命令行中执行：

```bash
python app.py
```

#### Linux/Mac用户

```bash
python app.py
```

### 3. 访问系统

在浏览器中打开: http://127.0.0.1:5000

## 让其他人访问系统

### 🎯 免费长期部署方案（推荐）

#### 方案一：Oracle Cloud Free Tier（强烈推荐）

**完全免费，永久使用！**

- ✅ 4核CPU、24GB内存
- ✅ 200GB存储
- ✅ 固定公网IP
- ✅ 适合长期生产环境

**快速开始**：
1. 访问 https://www.oracle.com/cloud/free/ 注册账号
2. 创建ARM实例（Always Free）
3. 运行自动化部署脚本：
   ```bash
   bash deploy-oracle.sh
   ```
4. 上传项目文件并启动服务

**详细指南**: 查看 [FREE_DEPLOYMENT.md](FREE_DEPLOYMENT.md)

#### 方案二：Render.com（最简单）

**免费，一键部署！**

- ✅ 连接GitHub自动部署
- ✅ 自动HTTPS
- ✅ 512MB RAM免费套餐

**快速开始**：
1. 将代码推送到GitHub（详细步骤请查看 [GITHUB_GUIDE.md](GITHUB_GUIDE.md)）
2. 访问 https://render.com
3. 连接GitHub仓库
4. 自动部署完成

**一键推送脚本**：双击运行 `push-to-github.bat`（Windows用户）

**详细指南**: 查看 [FREE_DEPLOYMENT.md](FREE_DEPLOYMENT.md) 和 [GITHUB_GUIDE.md](GITHUB_GUIDE.md)

### 方法三：使用ngrok（快速测试）

1. **下载ngrok**
   - 访问 https://ngrok.com/download
   - 下载并安装ngrok

2. **启动系统**
   - 运行 `start.bat` 启动Flask应用

3. **启动ngrok**
   - Windows用户：双击运行 `start-ngrok.bat`
   - 或在命令行执行：`ngrok http 5000`

4. **分享地址**
   - ngrok会显示一个公网地址，例如：https://xxxx.ngrok-free.app
   - 将这个地址分享给其他人即可访问

**注意**: ngrok适合临时测试，每次重启地址会变化

**详细部署指南**: 查看 [DEPLOYMENT.md](DEPLOYMENT.md) 和 [FREE_DEPLOYMENT.md](FREE_DEPLOYMENT.md)

## 默认登录信息

- 用户名: `admin`
- 密码: `admin123`

## 项目结构

```
Student Management System_1/
├── app.py                 # Flask应用主文件
├── models.py             # 数据模型
├── database.py           # 数据库操作
├── requirements.txt      # Python依赖
├── static/
│   ├── css/
│   │   └── style.css     # 样式文件
│   ├── js/
│   │   └── main.js       # 前端逻辑
│   └── uploads/          # 上传文件目录
└── templates/
    ├── base.html         # 基础模板
    ├── login.html        # 登录页面
    ├── dashboard.html    # 仪表板
    ├── departments.html  # 部门管理
    ├── positions.html    # 职位管理
    ├── members.html      # 成员管理
    └── records.html      # 变动记录
```

## 使用说明

### 首次使用

1. 启动应用后，系统会自动创建数据库和默认管理员账号
2. 使用默认账号登录系统
3. 首先创建部门和职位
4. 然后添加成员

### 部门管理

1. 点击"部门管理"菜单
2. 点击"添加部门"按钮
3. 填写部门名称和描述
4. 可以编辑或删除部门（部门下有成员时无法删除）

### 职位管理

1. 点击"职位管理"菜单
2. 点击"添加职位"按钮
3. 填写职位名称和描述
4. 可以编辑或删除职位（职位下有成员时无法删除）

### 成员管理

1. 点击"成员管理"菜单
2. 点击"添加成员"按钮
3. 填写成员信息（姓名、学号、部门、职位为必填项）
4. 可以编辑成员信息或标记为离职
5. 支持按姓名、学号搜索和按部门筛选

### 查看变动记录

1. 点击"变动记录"菜单
2. 查看所有人员变动历史
3. 变动类型包括：入职、调岗、离职

## 安全特性

- 密码使用Werkzeug进行加密存储
- 所有页面都需要登录认证
- 输入验证防止SQL注入
- 表单验证确保数据完整性

## 注意事项

- 生产环境请修改`app.py`中的`SECRET_KEY`
- 生产环境请使用生产级WSGI服务器（如Gunicorn）
- 建议定期备份数据库文件`student_council.db`

## 开发环境

- Python 3.11+
- Flask 3.0.0
- Flask-SQLAlchemy 3.1.1
- Werkzeug 3.0.1

## 许可证

MIT License
