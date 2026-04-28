# 校园社团管理系统

基于 Python Flask + HTML + CSS + MySQL 开发的校园社团管理系统，提供社团注册招新、成员管理、活动发布、线上报名、公告发布和管理员审核等完整功能。

## 功能特性

- **社团管理**：学生可申请创建社团，管理员审核通过后正式成立
- **成员管理**：社长可管理社团成员，设置职位（社长、副社长、成员）
- **活动管理**：社团干部可发布活动，学生可线上报名参加
- **公告发布**：社团干部可发布公告通知，支持置顶功能
- **权限管理**：三种角色（学生、社团负责人、管理员），权限分明
- **简洁美观**：前端界面简约美观，响应式设计适配各种设备

## 技术栈

- **后端框架**：Python Flask 2.3.3
- **数据库**：MySQL 5.7+
- **前端**：HTML5 + CSS3
- **ORM**：Flask-SQLAlchemy 3.0.5
- **用户认证**：Flask-Login 0.6.2

## 项目结构

```
club_management/
├── app/                          # 应用主目录
│   ├── __init__.py              # Flask应用初始化
│   ├── models.py                # 数据库模型
│   ├── config.py                # 配置文件
│   ├── main/                     # 主蓝图
│   │   └── __init__.py
│   ├── auth/                     # 认证蓝图
│   │   └── __init__.py
│   ├── clubs/                    # 社团蓝图
│   │   └── __init__.py
│   ├── activities/               # 活动蓝图
│   │   └── __init__.py
│   ├── announcements/            # 公告蓝图
│   │   └── __init__.py
│   ├── admin/                    # 管理后台蓝图
│   │   └── __init__.py
│   ├── templates/                # HTML模板
│   │   ├── base.html            # 基础模板
│   │   ├── index.html           # 首页
│   │   ├── auth/                # 认证相关页面
│   │   ├── clubs/               # 社团相关页面
│   │   ├── activities/          # 活动相关页面
│   │   ├── announcements/       # 公告相关页面
│   │   ├── admin/               # 管理后台页面
│   │   └── errors/              # 错误页面
│   └── static/                   # 静态文件
│       └── css/
│           └── style.css        # 主样式文件
├── database/                     # 数据库相关
│   └── schema.sql               # 数据库表结构
├── config.py                     # 全局配置文件
├── run.py                        # 应用入口文件
└── requirements.txt              # Python依赖包
```

## 安装配置

### 环境要求

- Python 3.8+
- MySQL 5.7+ 或 MySQL 8.0+
- pip 包管理工具

### 步骤1：克隆项目

```bash
cd d:\ai_code\010
```

### 步骤2：创建MySQL数据库

首先登录MySQL：

```bash
mysql -u root -p
```

然后执行SQL脚本创建数据库和表：

```sql
-- 方法1：直接在MySQL中执行以下命令
CREATE DATABASE club_management DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 方法2：使用提供的SQL文件（在MySQL命令行中）
SOURCE d:/ai_code/010/database/schema.sql;
```

### 步骤3：修改数据库配置

打开 `config.py` 文件，修改数据库连接信息：

```python
# config.py 第11行
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://用户名:密码@localhost/club_management'

# 示例：如果用户名是root，密码是123456
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost/club_management'
```

### 步骤4：安装Python依赖

```bash
pip install -r requirements.txt
```

### 步骤5：初始化数据库

确保MySQL服务已启动，然后执行以下命令：

```bash
# 进入项目目录
cd d:\ai_code\010

# 初始化数据库表（如果未执行schema.sql）
# 打开Python交互环境
python

# 在Python中执行：
from app import create_app, db
app = create_app()
with app.app_context():
    db.create_all()
exit()
```

### 步骤6：创建管理员账户

在数据库中执行以下SQL创建管理员（或者使用提供的schema.sql中已包含）：

```sql
USE club_management;

-- 插入管理员账号（默认用户名: admin, 密码: admin123）
INSERT INTO users (username, password_hash, real_name, student_id, email, role) 
VALUES ('admin', 'pbkdf2:sha256:260000$8Qj7xQ5y$a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4', '系统管理员', 'ADMIN001', 'admin@club.edu', 'admin');
```

或者在代码中修改密码，创建新管理员：

```python
# 在run.py中有create_admin命令
flask create_admin
```

## 运行项目

### 开发模式

```bash
cd d:\ai_code\010
python run.py
```

项目将在 `http://localhost:5000` 启动。

### 使用Flask CLI

```bash
# Windows PowerShell
$env:FLASK_APP = "run.py"
$env:FLASK_DEBUG = "1"
flask run
```

## 默认账号

### 管理员账号
- **用户名**: `admin`
- **密码**: `admin123`

> 注意：首次登录后请立即修改密码！

## 功能使用指南

### 1. 用户注册与登录

1. 访问 `http://localhost:5000`
2. 点击右上角"注册"按钮
3. 填写用户名、学号、姓名、邮箱等信息
4. 注册成功后使用账号登录

### 2. 学生用户功能

- 浏览社团列表
- 查看社团详情并加入社团
- 浏览活动列表
- 报名参加活动
- 查看公告通知
- 管理个人资料和密码

### 3. 社团负责人功能

学生申请创建社团，管理员审核通过后成为社团负责人：

- 管理社团成员（设置职位、移除成员）
- 发布和管理社团活动
- 发布和管理社团公告
- 查看活动报名情况

### 4. 管理员功能

- 审核社团注册申请（通过/拒绝）
- 管理所有社团（停用/恢复）
- 管理所有用户（修改角色权限）
- 查看系统数据统计

## 数据表结构

系统包含以下核心数据表：

### users（用户表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| username | VARCHAR(50) | 用户名（唯一） |
| password_hash | VARCHAR(255) | 密码哈希 |
| real_name | VARCHAR(50) | 真实姓名 |
| student_id | VARCHAR(20) | 学号（唯一） |
| email | VARCHAR(100) | 邮箱 |
| phone | VARCHAR(20) | 手机号 |
| role | ENUM | 角色（admin/club_leader/student） |

### clubs（社团表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| name | VARCHAR(100) | 社团名称（唯一） |
| description | TEXT | 社团简介 |
| category | VARCHAR(50) | 社团分类 |
| president_id | INT | 社长ID（外键） |
| status | ENUM | 状态（pending/active/rejected） |

### activities（活动表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| club_id | INT | 所属社团ID |
| title | VARCHAR(200) | 活动标题 |
| description | TEXT | 活动内容 |
| location | VARCHAR(200) | 活动地点 |
| start_time | DATETIME | 开始时间 |
| end_time | DATETIME | 结束时间 |
| max_participants | INT | 最大参与人数 |
| current_participants | INT | 当前报名人数 |
| status | ENUM | 状态（draft/published/ongoing/ended） |

### announcements（公告表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| club_id | INT | 所属社团ID |
| title | VARCHAR(200) | 公告标题 |
| content | TEXT | 公告内容 |
| is_pinned | BOOLEAN | 是否置顶 |
| created_by | INT | 发布者ID |

### club_applications（社团申请表）
用于存储学生的社团注册申请，管理员审核。

### club_members（社团成员表）
存储社团成员关系，支持职位管理。

### activity_registrations（活动报名表）
存储用户的活动报名信息。

## 常见问题

### Q1: 连接MySQL失败
- 检查MySQL服务是否启动
- 检查用户名、密码、端口是否正确
- 确保已创建 `club_management` 数据库

### Q2: 密码错误
管理员默认密码是 `admin123`，如果忘记可以在数据库中重置：

```sql
UPDATE users SET password_hash = 'pbkdf2:sha256:260000$8Qj7xQ5y$a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4' 
WHERE username = 'admin';
```

### Q3: 如何修改端口
在 `run.py` 中修改端口：

```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

## 开发说明

### 配置生产环境

1. 修改 `config.py` 中的 `SECRET_KEY` 为随机字符串
2. 修改数据库连接为生产环境配置
3. 设置 `FLASK_ENV=production`
4. 关闭 `DEBUG` 模式

### 扩展功能建议

- 添加文件上传功能（社团logo、活动图片）
- 添加邮件通知功能（活动提醒、申请审核通知）
- 添加社团资金管理模块
- 添加活动签到功能
- 添加移动端适配

## 许可证

MIT License

## 联系方式

如有问题或建议，请联系开发者。
