# API 文档 (API Documentation)

## 📋 概述

汉字学习应用提供RESTful API，支持用户认证、汉字数据管理、学习功能和进度跟踪。

### 基础信息
- **Base URL**: `http://localhost:8000/api`
- **API版本**: v1
- **认证方式**: JWT Bearer Token
- **数据格式**: JSON
- **字符编码**: UTF-8

### 通用响应格式
```json
{
  "success": true,
  "data": {...},
  "message": "操作成功"
}
```

### 错误响应格式
```json
{
  "detail": "错误描述",
  "code": "ERROR_CODE"
}
```

## 🔐 认证 API

### 用户注册
```http
POST /api/auth/register
```

**请求体**:
```json
{
  "username": "string",
  "email": "string",
  "password": "string"
}
```

**响应**:
```json
{
  "access_token": "jwt_token",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com"
  }
}
```

### 用户登录
```http
POST /api/auth/login
```

**请求体**:
```json
{
  "username": "string",
  "password": "string"
}
```

**响应**:
```json
{
  "access_token": "jwt_token",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com"
  }
}
```

### 刷新Token
```http
POST /api/auth/refresh
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**响应**:
```json
{
  "access_token": "new_jwt_token",
  "token_type": "bearer"
}
```

### 获取当前用户信息
```http
GET /api/auth/me
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**响应**:
```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "created_at": "2025-01-10T10:00:00Z"
}
```

## 📚 汉字 API

### 获取汉字列表
```http
GET /api/characters
```

**查询参数**:
- `level` (可选): 汉字级别 (1, 2, 3)
- `limit` (可选): 返回数量限制 (默认: 20)
- `offset` (可选): 偏移量 (默认: 0)
- `search` (可选): 搜索关键词

**响应**:
```json
{
  "characters": [
    {
      "id": 1,
      "character": "一",
      "pinyin": "yī",
      "meaning": "数字1；一个；全部",
      "level": 1,
      "frequency_rank": 1
    }
  ],
  "total": 8105,
  "page": 1,
  "per_page": 20
}
```

### 按级别获取汉字
```http
GET /api/characters/level/{level}
```

**路径参数**:
- `level`: 汉字级别 (1, 2, 3)

**查询参数**:
- `limit` (可选): 返回数量限制
- `offset` (可选): 偏移量

**响应**:
```json
{
  "characters": [...],
  "total": 3000,
  "level": 1
}
```

### 获取单个汉字详情
```http
GET /api/characters/{character_id}
```

**路径参数**:
- `character_id`: 汉字ID

**响应**:
```json
{
  "id": 1,
  "character": "一",
  "pinyin": "yī",
  "meaning": "数字1；一个；全部",
  "level": 1,
  "frequency_rank": 1,
  "sentences": [
    {
      "id": 1,
      "content": "一个苹果",
      "pinyin": "yī gè píng guǒ",
      "meaning": "One apple",
      "difficulty_level": 1
    }
  ]
}
```

### 搜索汉字
```http
GET /api/characters/search
```

**查询参数**:
- `q`: 搜索关键词 (必需)
- `type` (可选): 搜索类型 (character, pinyin, meaning)
- `limit` (可选): 返回数量限制

**响应**:
```json
{
  "characters": [...],
  "total": 10,
  "query": "水",
  "search_type": "character"
}
```

## 🎓 学习 API

### 开始学习会话
```http
POST /api/study/session/start
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**请求体**:
```json
{
  "session_type": "adaptive",
  "target_count": 10,
  "character_id": 123
}
```

**响应**:
```json
{
  "session_id": "uuid",
  "session_type": "adaptive",
  "total_characters": 10,
  "current_character": {
    "id": 123,
    "character": "水",
    "pinyin": "shuǐ",
    "meaning": "水；液体",
    "sentences": [...]
  }
}
```

### 提交学习结果
```http
POST /api/study/session/{session_id}/submit
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**请求体**:
```json
{
  "character_id": 123,
  "result": "correct",
  "response_time": 2.5,
  "confidence": "high"
}
```

**响应**:
```json
{
  "success": true,
  "next_character": {
    "id": 124,
    "character": "火",
    "pinyin": "huǒ",
    "meaning": "火；燃烧"
  },
  "session_progress": {
    "completed": 5,
    "total": 10,
    "correct_rate": 0.8
  }
}
```

### 结束学习会话
```http
POST /api/study/session/{session_id}/end
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**响应**:
```json
{
  "session_summary": {
    "session_id": "uuid",
    "total_characters": 10,
    "correct_answers": 8,
    "accuracy": 0.8,
    "total_time": 120.5,
    "average_response_time": 12.05
  }
}
```

### 获取学习会话历史
```http
GET /api/study/sessions
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**查询参数**:
- `limit` (可选): 返回数量限制
- `offset` (可选): 偏移量

**响应**:
```json
{
  "sessions": [
    {
      "id": "uuid",
      "session_type": "adaptive",
      "start_time": "2025-01-10T10:00:00Z",
      "end_time": "2025-01-10T10:05:00Z",
      "total_characters": 10,
      "correct_answers": 8,
      "accuracy": 0.8
    }
  ],
  "total": 25
}
```

## 📊 进度 API

### 获取学习进度
```http
GET /api/progress
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**响应**:
```json
{
  "overall_progress": {
    "total_characters_learned": 150,
    "mastered_characters": 120,
    "reviewing_characters": 25,
    "reinforcement_characters": 5,
    "overall_accuracy": 0.85
  },
  "level_progress": [
    {
      "level": 1,
      "total_characters": 3000,
      "learned_characters": 100,
      "mastered_characters": 80,
      "progress_percentage": 3.33
    }
  ],
  "recent_activity": [
    {
      "date": "2025-01-10",
      "characters_learned": 10,
      "accuracy": 0.8,
      "study_time": 300
    }
  ]
}
```

### 获取汉字掌握状态
```http
GET /api/progress/characters
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**查询参数**:
- `status` (可选): 掌握状态 (mastered, reviewing, reinforcement)
- `level` (可选): 汉字级别

**响应**:
```json
{
  "characters": [
    {
      "character_id": 1,
      "character": "一",
      "status": "mastered",
      "last_studied": "2025-01-10T10:00:00Z",
      "study_count": 5,
      "accuracy": 0.9
    }
  ],
  "total": 120,
  "status": "mastered"
}
```

### 更新汉字掌握状态
```http
PUT /api/progress/characters/{character_id}
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**请求体**:
```json
{
  "status": "mastered",
  "confidence": "high"
}
```

**响应**:
```json
{
  "success": true,
  "character_id": 1,
  "new_status": "mastered",
  "updated_at": "2025-01-10T10:00:00Z"
}
```

## 📈 统计 API

### 获取学习统计
```http
GET /api/stats
```

**Headers**:
```
Authorization: Bearer <access_token>
```

**查询参数**:
- `period` (可选): 统计周期 (day, week, month, year)
- `start_date` (可选): 开始日期
- `end_date` (可选): 结束日期

**响应**:
```json
{
  "study_time": {
    "total_minutes": 1200,
    "average_per_day": 20,
    "streak_days": 7
  },
  "character_stats": {
    "total_learned": 150,
    "new_this_period": 10,
    "accuracy_trend": [0.7, 0.75, 0.8, 0.85]
  },
  "session_stats": {
    "total_sessions": 25,
    "average_session_length": 8.5,
    "favorite_study_time": "19:00"
  }
}
```

## 🔧 系统 API

### 健康检查
```http
GET /api/health
```

**响应**:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-10T10:00:00Z",
  "version": "1.0.0",
  "database": "connected"
}
```

### 获取系统信息
```http
GET /api/info
```

**响应**:
```json
{
  "app_name": "汉字学习应用",
  "version": "1.0.0",
  "total_characters": 8105,
  "total_sentences": 16025,
  "supported_levels": [1, 2, 3]
}
```

## 📝 错误代码

| 错误代码 | HTTP状态码 | 描述 |
|----------|------------|------|
| AUTH_001 | 401 | 未授权访问 |
| AUTH_002 | 403 | 权限不足 |
| AUTH_003 | 401 | Token已过期 |
| CHAR_001 | 404 | 汉字不存在 |
| CHAR_002 | 400 | 无效的汉字级别 |
| STUDY_001 | 404 | 学习会话不存在 |
| STUDY_002 | 400 | 无效的学习结果 |
| VALID_001 | 422 | 数据验证失败 |
| SERVER_001 | 500 | 服务器内部错误 |

## 🔄 API版本控制

当前API版本为v1，所有端点都以 `/api/` 开头。未来版本将使用 `/api/v2/` 等路径。

## 📊 速率限制

- 认证端点: 5次/分钟
- 汉字查询: 100次/分钟
- 学习功能: 50次/分钟
- 其他端点: 200次/分钟

## 🧪 测试API

### 使用Swagger UI
访问 `http://localhost:8000/docs` 可以使用交互式API文档进行测试。

### 使用curl
```bash
# 登录获取token
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass"}'

# 使用token访问受保护的端点
curl -X GET "http://localhost:8000/api/progress" \
  -H "Authorization: Bearer <your_token>"
```

---

**更多信息**: 查看 [DEVELOPER.md](./DEVELOPER.md) 了解开发环境配置和调试技巧。
