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
| Python | 后端开发语言 |
| Django 6.1.4 | Web 开发框架 |
| SQLite | 数据库 |
| HTML | 页面结构 |
| CSS | 页面样式 |
| JavaScript | 前端交互 |
| Pillow | 图片处理 |
| Git | 版本管理 |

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
├── media/
├── manage.py
├── requirements.txt
├── .gitignore
└── db.sqlite3
```

## 5. 环境要求

- Windows 10/11
- Python 3.14
- Django 6.1.4
- pip

## 6. 安装与运行

### 6.1 获取项目

下载项目源代码并进入项目根目录。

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

### 6.5 创建管理员账户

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
.\.venv\Scripts\python.exe manage.py test -v 2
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

## 9. 项目说明

本项目为 Django 博客系统课程项目。

项目主要用于展示 Django Web 开发、数据库模型设计、用户认证、权限控制、模板渲染以及多应用协作等技术的综合应用。

项目运行时请使用虚拟环境，并确保数据库迁移已经完成。