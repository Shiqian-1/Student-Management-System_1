#!/bin/bash

# Oracle Cloud 自动化部署脚本
# 使用方法: bash deploy-oracle.sh

set -e

echo "=========================================="
echo "学生会人员变动系统 - Oracle Cloud部署脚本"
echo "=========================================="
echo ""

# 检查是否为root用户
if [ "$EUID" -eq 0 ]; then
    echo "请不要使用root用户运行此脚本"
    exit 1
fi

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# 项目配置
PROJECT_DIR="/var/www/student-council"
SERVICE_NAME="student-council"
DOMAIN=""
USE_NGINX="n"

# 询问域名
read -p "是否配置域名？(y/n): " USE_DOMAIN
if [ "$USE_DOMAIN" = "y" ] || [ "$USE_DOMAIN" = "Y" ]; then
    read -p "请输入域名: " DOMAIN
fi

# 询问是否安装Nginx
read -p "是否安装Nginx反向代理？(y/n): " USE_NGINX

echo ""
echo -e "${YELLOW}[1/8] 更新系统...${NC}"
sudo apt update && sudo apt upgrade -y

echo ""
echo -e "${YELLOW}[2/8] 安装必要软件...${NC}"
sudo apt install python3 python3-pip python3-venv git nginx certbot python3-certbot-nginx supervisor -y

echo ""
echo -e "${YELLOW}[3/8] 创建项目目录...${NC}"
sudo mkdir -p $PROJECT_DIR
sudo chown $USER:$USER $PROJECT_DIR
cd $PROJECT_DIR

echo ""
echo -e "${YELLOW}[4/8] 创建虚拟环境...${NC}"
python3 -m venv venv
source venv/bin/activate

echo ""
echo -e "${YELLOW}[5/8] 安装Python依赖...${NC}"
pip install --upgrade pip
pip install gunicorn python-dotenv

echo ""
echo -e "${YELLOW}[6/8] 配置环境变量...${NC}"
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
cat > .env << EOF
SECRET_KEY=$SECRET_KEY
DATABASE_URL=sqlite:///student_council.db
DEBUG=False
HOST=0.0.0.0
PORT=5000
EOF

echo "SECRET_KEY已生成: $SECRET_KEY"

echo ""
echo -e "${YELLOW}[7/8] 创建systemd服务...${NC}"
sudo tee /etc/systemd/system/$SERVICE_NAME.service > /dev/null <<EOF
[Unit]
Description=Student Council Flask App
After=network.target

[Service]
User=$USER
Group=$USER
WorkingDirectory=$PROJECT_DIR
Environment="PATH=$PROJECT_DIR/venv/bin"
ExecStart=$PROJECT_DIR/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 重载并启动服务
sudo systemctl daemon-reload
sudo systemctl enable $SERVICE_NAME

echo ""
echo -e "${YELLOW}[8/8] 配置防火墙...${NC}"
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable

# 配置Nginx
if [ "$USE_NGINX" = "y" ] || [ "$USE_NGINX" = "Y" ]; then
    echo ""
    echo -e "${YELLOW}配置Nginx...${NC}"
    
    if [ -n "$DOMAIN" ]; then
        sudo tee /etc/nginx/sites-available/$SERVICE_NAME > /dev/null <<EOF
server {
    listen 80;
    server_name $DOMAIN;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
        
        sudo ln -sf /etc/nginx/sites-available/$SERVICE_NAME /etc/nginx/sites-enabled/
        sudo nginx -t
        sudo systemctl restart nginx
        
        echo ""
        read -p "是否配置SSL证书？(y/n): " USE_SSL
        if [ "$USE_SSL" = "y" ] || [ "$USE_SSL" = "Y" ]; then
            sudo certbot --nginx -d $DOMAIN --non-interactive --agree-tos --email admin@$DOMAIN
        fi
    else
        SERVER_IP=$(curl -s ifconfig.me)
        sudo tee /etc/nginx/sites-available/$SERVICE_NAME > /dev/null <<EOF
server {
    listen 80;
    server_name $SERVER_IP;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
        
        sudo ln -sf /etc/nginx/sites-available/$SERVICE_NAME /etc/nginx/sites-enabled/
        sudo nginx -t
        sudo systemctl restart nginx
    fi
fi

# 创建备份脚本
echo ""
echo -e "${YELLOW}创建备份脚本...${NC}"
mkdir -p ~/backups
cat > ~/backup.sh <<EOF
#!/bin/bash
BACKUP_DIR="$HOME/backups"
DATE=\$(date +%Y%m%d_%H%M%S)
mkdir -p \$BACKUP_DIR

if [ -f "$PROJECT_DIR/instance/student_council.db" ]; then
    cp $PROJECT_DIR/instance/student_council.db \$BACKUP_DIR/student_council_\$DATE.db
fi

find \$BACKUP_DIR -name "student_council_*.db" -mtime +7 -delete
echo "Backup completed: \$DATE"
EOF

chmod +x ~/backup.sh

# 添加定时任务
(crontab -l 2>/dev/null; echo "0 2 * * * ~/backup.sh >> ~/backup.log 2>&1") | crontab -

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}部署完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "下一步："
echo "1. 将项目文件上传到 $PROJECT_DIR"
echo "2. 在 $PROJECT_DIR 目录下运行:"
echo "   source venv/bin/activate"
echo "   pip install -r requirements.txt"
echo "   sudo systemctl start $SERVICE_NAME"
echo ""
if [ -n "$DOMAIN" ]; then
    echo "访问地址: http://$DOMAIN"
else
    SERVER_IP=$(curl -s ifconfig.me)
    echo "访问地址: http://$SERVER_IP"
fi
echo ""
echo "查看日志: sudo journalctl -u $SERVICE_NAME -f"
echo "重启服务: sudo systemctl restart $SERVICE_NAME"
echo ""
