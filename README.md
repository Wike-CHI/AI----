# AIterminal.cn - AI商机挖掘网站

## 项目概述
一个专注于AI应用商机信息展示的网站，提供用户注册、付费会员和内容管理功能。

## 推荐技术栈（优先开发速度）

### 前端
- **HTML5 + CSS3 + JavaScript**
- **Bootstrap 5** - 快速响应式布局
- **jQuery** - 简化DOM操作
- **Chart.js** - 数据可视化

### 后端
- **Flask** - 轻量级Python Web框架
- **Flask-SQLAlchemy** - ORM数据库操作
- **Flask-Login** - 用户认证管理
- **Flask-WTF** - 表单处理
- **Flask-Admin** - 快速后台管理

### 数据库
- **SQLite** - 开发阶段（零配置）
- **PostgreSQL** - 生产环境（可选升级）

### 部署
- **Vercel/Netlify** - 静态资源
- **Railway/Render** - 后端服务
- **或使用 Docker** - 一键部署

## 核心页面结构

```
/
├── 首页 (index.html)
│   ├── Hero区域 - 网站介绍
│   ├── 热门商机展示
│   ├── 统计数据可视化
│   └── 会员特权介绍
│
├── 商机列表 (/opportunities)
│   ├── 分类筛选
│   ├── 搜索功能
│   ├── 排序选项
│   └── 分页展示
│
├── 商机详情 (/opportunity/<id>)
│   ├── 详细信息展示
│   ├── 相关推荐
│   └── 会员专享内容
│
├── 用户系统
│   ├── 注册 (/register)
│   ├── 登录 (/login)
│   ├── 个人中心 (/profile)
│   └── 会员升级 (/upgrade)
│
├── 会员中心 (/member)
│   ├── 专属商机
│   ├── 数据分析
│   ├── 下载中心
│   └── 专家咨询
│
└── 管理后台 (/admin)
    ├── 商机管理
    ├── 用户管理
    ├── 订单管理
    └── 数据统计
```

## 数据库设计

### 用户表 (users)
```sql
id (主键)
email (邮箱，唯一)
password_hash (密码哈希)
username (用户名)
is_premium (是否会员)
premium_expires (会员到期时间)
created_at (注册时间)
last_login (最后登录)
```

### 商机表 (opportunities)
```sql
id (主键)
title (标题)
description (描述)
category (分类)
tags (标签，JSON)
market_size (市场规模)
investment_level (投资级别)
difficulty (难度等级)
is_premium (是否会员专享)
views (浏览量)
likes (点赞数)
created_at (创建时间)
updated_at (更新时间)
```

### 分类表 (categories)
```sql
id (主键)
name (分类名称)
description (描述)
icon (图标)
sort_order (排序)
```

### 订单表 (orders)
```sql
id (主键)
user_id (用户ID，外键)
plan_type (套餐类型)
amount (金额)
status (状态)
payment_method (支付方式)
created_at (创建时间)
paid_at (支付时间)
```

### 用户行为表 (user_actions)
```sql
id (主键)
user_id (用户ID，外键)
opportunity_id (商机ID，外键)
action_type (行为类型：view/like/download)
created_at (时间)
```

## 部署方案

### 方案一：云平台部署（推荐）
1. **后端**: Railway/Render 部署Flask应用
2. **数据库**: 使用平台提供的PostgreSQL
3. **静态文件**: Cloudflare CDN
4. **域名**: 配置DNS指向服务

### 方案二：Docker容器化
```dockerfile
# 使用官方Python镜像
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .
RUN pip install -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 5000

# 启动应用
CMD ["python", "app.py"]
```

### 方案三：传统VPS部署
1. **服务器**: 阿里云/腾讯云 ECS
2. **Web服务器**: Nginx + Gunicorn
3. **数据库**: MySQL/PostgreSQL
4. **SSL证书**: Let's Encrypt

## 开发优先级

### 第一阶段（MVP）
1. 基础页面框架
2. 用户注册/登录
3. 商机展示列表
4. 简单的管理后台

### 第二阶段
1. 付费会员功能
2. 高级搜索筛选
3. 数据可视化
4. 用户行为统计

### 第三阶段
1. API接口开发
2. 移动端适配
3. 性能优化
4. SEO优化

## 预估开发时间
- **MVP版本**: 2-3周
- **完整功能**: 4-6周
- **优化完善**: 2-3周

## 成本预估
- **开发成本**: 主要是时间投入
- **服务器成本**: $10-50/月
- **域名成本**: $10-15/年
- **第三方服务**: $0-100/月（支付、邮件等）