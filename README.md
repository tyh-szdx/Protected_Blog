# Protected Blog —— 基于 Django 的个人博客与社交系统

## 1. 项目简介

Protected Blog 是一个基于 Python Django 框架开发的博客管理与社交平台。

项目实现了用户注册与登录、博客文章管理、个人资料管理、文章评论与回复、点赞、用户关注以及消息通知等功能。

系统采用 Django 的 MTV 架构，通过多个独立应用组织项目代码，实现功能模块化管理，并通过用户身份认证和对象所有权检查保护用户数据。

## 2. 主要功能

### 2.1 用户账户管理
- 用户注册
- 用户登录与退出
- 登录状态管理
- 用户身份认证

### 2.2 博客文章管理
- 浏览公开文章
- 创建博客文章
- 编辑自己的文章
- 删除自己的文章
- 文章搜索
- 文章分页展示
- 按发布时间倒序排列

### 2.3 Protected Blog 权限管理
- 文章与作者建立关联
- 用户只能编辑自己的文章
- 用户只能删除自己的文章
- 未登录用户可以浏览公开文章
- 未登录用户不能创建、编辑或删除文章
- 其他用户不能修改或删除他人的文章

### 2.4 个人资料管理
- 查看个人主页
- 编辑个人资料
- 设置头像
- 编辑个人简介
- 设置所在地
- 设置个人网站
- 浏览其他用户的公开主页

### 2.5 评论与互动
- 发表评论
- 回复评论
- 删除自己的评论或回复
- 文章点赞与取消点赞
- 评论点赞与取消点赞

### 2.6 用户关注系统
- 关注其他用户
- 取消关注
- 查看关注列表
- 查看粉丝列表

### 2.7 消息通知系统
- 新关注通知
- 文章点赞通知
- 新评论通知
- 评论回复通知
- 评论点赞通知
- 查看通知列表
- 单条通知标记为已读
- 全部通知标记为已读
- 删除通知
- 实时未读数量查询
- 首页通知数量定时轮询

## 3. 技术栈

| 技术 | 用途 |
|---|---|
| Python 3.14 | 后端开发语言 |
| Django 6.1.4 | Web 开发框架 |
| SQLite | 本地开发数据库 |
| HTML、CSS、JavaScript | 页面结构、样式与交互 |
| Pillow | 图片处理 |
| Git、GitHub | 版本管理与代码托管 |

## 4. 项目目录结构

```text
Blog/
├── Blog/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── blogs/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── tests.py
├── profiles/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── urls.py
├── follows/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
├── notifications/
│   ├── migrations/
│   ├── templatetags/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   └── urls.py
├── manage.py
├── requirements.txt
└── .gitignore
```

说明：`.venv/`、`db.sqlite3`、`media/` 和 `staticfiles/` 属于本地环境或运行时生成内容，已通过 `.gitignore` 排除，不作为源代码提交。运行项目时，Django 会在本地创建数据库及所需媒体目录。

## 5. 环境要求

- Windows 10/11
- Python 3.14
- pip

项目依赖以 `requirements.txt` 为准。除 Django、Pillow 等本地开发所需依赖外，文件中还保留了 Gunicorn、WhiteNoise、dj-database-url 和 psycopg 等可选部署相关依赖；本课程项目在本地运行时不需要配置云服务器或 PostgreSQL。

## 6. 安装与运行

### 6.1 获取项目

在 GitHub 仓库下载项目源代码，解压后进入项目根目录。

### 6.2 创建虚拟环境

```powershell
python -m venv .venv
```

### 6.3 安装依赖

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 6.4 数据库迁移

```powershell
.\.venv\Scripts\python.exe manage.py migrate
```

### 6.5 创建管理员账户（可选）

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

根据终端提示设置管理员用户名和密码。

### 6.6 启动项目

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

浏览器访问：

http://127.0.0.1:8000/

管理员后台：

http://127.0.0.1:8000/admin/

### 6.7 通过管理员后台创建示例文章

完成管理员账户创建并启动项目后，可以通过 Django Admin 创建文章。具体步骤如下：

1. 在浏览器中访问 http://127.0.0.1:8000/admin/。
2. 使用第 6.5 节创建的超级用户账户登录后台。
3. 在后台管理页面找到博客文章（Blog posts）管理入口，进入文章列表。
4. 点击新增文章（Add），填写文章标题和正文。
5. 在作者（Owner）字段中选择当前登录的管理员用户，保存文章。
6. 按照相同步骤再创建至少一篇文章，并确认两篇文章均显示对应作者。

由于文章作者字段为必填项，创建文章时必须选择作者。完成后可返回博客首页，检查新增文章是否正常显示。

## 7. 测试方法

### 7.1 Django 系统检查

```powershell
.\.venv\Scripts\python.exe manage.py check
```

### 7.2 数据库迁移检查

```powershell
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

### 7.3 自动化测试

```powershell
.\.venv\Scripts\python.exe manage.py test
```

### 7.4 手动功能测试

建议分别使用管理员账户、普通用户账户和未登录状态测试：

- 用户注册、登录和退出
- 文章创建、编辑和删除
- 文章搜索和分页
- 评论、回复和点赞
- 个人资料编辑
- 用户关注与取消关注
- 通知生成、读取和删除
- 用户权限保护

## 8. 数据安全与权限说明

项目通过 Django 身份认证机制保护需要登录的操作。

文章编辑和删除操作均检查当前用户与文章作者之间的关联，避免普通用户修改或删除其他用户的文章。

通知数据按照接收用户进行隔离，用户只能管理属于自己的通知。

项目设置中的默认密钥仅用于本地开发。若将项目用于正式生产环境，应通过环境变量设置独立的 `SECRET_KEY`，并关闭 `DEBUG`；不要将真实密钥提交到代码仓库。

## 9. 项目说明

本项目为 Django 博客系统课程项目，主要用于展示 Django Web 开发、数据库模型设计、用户认证、权限控制、模板渲染以及多应用协作等技术的综合应用。

本项目按本地开发方式运行，完成依赖安装和数据库迁移后即可启动。