# 登录功能设计文档

## 概述

为后端 API 服务实现用户注册与登录认证功能，基于 FastAPI 框架，使用 JWT Token 进行身份验证，SQLite 存储用户数据。

## 技术栈

- **框架**: FastAPI
- **ORM**: SQLAlchemy
- **数据库**: SQLite
- **认证**: JWT (python-jose)
- **密码哈希**: bcrypt (passlib)
- **数据校验**: Pydantic

## 项目结构

```
superpowers-demo/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 入口，挂载路由
│   ├── config.py            # 配置（JWT 密钥、过期时间等）
│   ├── database.py          # SQLite 连接
│   ├── models.py            # SQLAlchemy 用户模型
│   ├── schemas.py           # Pydantic 请求/响应模型
│   ├── auth.py              # JWT 生成/验证、密码哈希
│   └── routers/
│       └── auth.py          # 登录/注册/获取当前用户 路由
├── requirements.txt
└── tests/
    └── test_auth.py
```

## API 端点

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/auth/register` | 用户注册 | 无 |
| POST | `/auth/login` | 用户登录，返回 JWT | 无 |
| GET | `/auth/me` | 获取当前用户信息 | 需要 JWT |

### 注册请求/响应

**POST /auth/register**

请求体:
```json
{
  "username": "string",
  "password": "string"
}
```

成功响应 (201):
```json
{
  "id": 1,
  "username": "string",
  "created_at": "2026-04-14T00:00:00"
}
```

### 登录请求/响应

**POST /auth/login**

请求体:
```json
{
  "username": "string",
  "password": "string"
}
```

成功响应 (200):
```json
{
  "access_token": "jwt_token_string",
  "token_type": "bearer"
}
```

### 获取当前用户

**GET /auth/me**

请求头: `Authorization: Bearer <token>`

成功响应 (200):
```json
{
  "id": 1,
  "username": "string",
  "is_active": true,
  "created_at": "2026-04-14T00:00:00"
}
```

## 数据模型

### User 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | Integer | 主键, 自增 | 用户 ID |
| username | String | 唯一, 非空 | 用户名 |
| hashed_password | String | 非空 | bcrypt 哈希后的密码 |
| is_active | Boolean | 默认 True | 用户状态 |
| created_at | DateTime | 默认当前时间 | 创建时间 |

## JWT 策略

- **算法**: HS256
- **Access Token 有效期**: 30 分钟
- **Token 载荷**: `{"sub": username, "exp": 过期时间}`
- **传递方式**: HTTP Header `Authorization: Bearer <token>`

## 密码安全

- 使用 bcrypt 算法哈希存储密码
- 登录时比对哈希值，不存储明文
- 注册时校验用户名唯一性

## 错误处理

| 场景 | HTTP 状态码 | 错误信息 |
|------|-------------|----------|
| 用户名已存在 | 400 | Username already registered |
| 用户名或密码错误 | 401 | Incorrect username or password |
| Token 缺失或无效 | 401 | Not authenticated / Invalid token |
| Token 过期 | 401 | Token expired |

## 依赖

```
fastapi
uvicorn
sqlalchemy
python-jose[cryptography]
passlib[bcrypt]
pydantic
```
