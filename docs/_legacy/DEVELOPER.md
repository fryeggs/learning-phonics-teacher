# 开发者指南 (Developer Guide)

## 🚀 开发环境搭建

### 系统要求
- **操作系统**: Windows 10+, macOS 10.15+, Ubuntu 18.04+
- **Python**: 3.8+ (推荐 3.11+)
- **Node.js**: 16+ (推荐 18+)
- **Git**: 2.20+

### 开发工具推荐
- **IDE**: VS Code, PyCharm, WebStorm
- **数据库工具**: DB Browser for SQLite, DBeaver
- **API测试**: Postman, Insomnia
- **版本控制**: Git + GitHub Desktop

## 📁 项目结构详解

### 后端结构 (backend/)
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI应用入口
│   ├── api/                 # API路由模块
│   │   ├── __init__.py
│   │   └── v1/              # API版本1
│   ├── core/                # 核心配置
│   │   ├── config.py        # 应用配置
│   │   ├── security.py      # 安全相关
│   │   └── database.py      # 数据库配置
│   ├── models/              # 数据模型
│   │   ├── __init__.py
│   │   ├── user.py          # 用户模型
│   │   ├── character.py     # 汉字模型
│   │   └── study.py         # 学习记录模型
│   ├── routes/              # 路由定义
│   │   ├── auth.py          # 认证路由
│   │   ├── characters.py    # 汉字路由
│   │   ├── study_session.py # 学习会话路由
│   │   └── progress.py      # 进度路由
│   ├── services/            # 业务逻辑
│   │   ├── auth_service.py  # 认证服务
│   │   ├── character_service.py # 汉字服务
│   │   └── study_service.py # 学习服务
│   ├── utils/               # 工具函数
│   │   ├── helpers.py       # 通用助手函数
│   │   └── validators.py    # 数据验证
│   └── database/            # 数据库文件
│       └── hanzi_learning.db
├── requirements.txt         # Python依赖
├── .env.example            # 环境变量示例
└── pytest.ini             # 测试配置
```

### 前端结构 (frontend/)
```
frontend/
├── src/
│   ├── main.ts              # 应用入口
│   ├── App.vue              # 根组件
│   ├── components/          # 可复用组件
│   │   ├── common/          # 通用组件
│   │   ├── character/       # 汉字相关组件
│   │   └── study/           # 学习相关组件
│   ├── views/               # 页面视图
│   │   ├── Home.vue         # 首页
│   │   ├── Characters.vue   # 汉字库
│   │   ├── Study.vue        # 学习页面
│   │   └── Progress.vue     # 进度页面
│   ├── stores/              # 状态管理
│   │   ├── auth.ts          # 认证状态
│   │   ├── character.ts     # 汉字状态
│   │   └── learning.ts      # 学习状态
│   ├── services/            # API服务
│   │   ├── api.ts           # API配置
│   │   ├── auth.ts          # 认证API
│   │   └── character.ts     # 汉字API
│   ├── router/              # 路由配置
│   │   └── index.ts
│   ├── types/               # TypeScript类型
│   │   ├── auth.ts
│   │   ├── character.ts
│   │   └── study.ts
│   └── assets/              # 静态资源
│       ├── styles/          # 样式文件
│       └── images/          # 图片资源
├── package.json             # Node.js依赖
├── vite.config.ts          # Vite配置
├── tsconfig.json           # TypeScript配置
└── .env.example            # 环境变量示例
```

## 🔧 开发环境配置

### 1. 克隆项目
```bash
git clone <repository-url>
cd Learning
```

### 2. 后端环境配置
```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 复制环境变量文件
cp .env.example .env

# 编辑环境变量
# 设置SECRET_KEY, DATABASE_URL等
```

### 3. 前端环境配置
```bash
cd frontend

# 安装依赖
npm install

# 复制环境变量文件
cp .env.example .env

# 编辑环境变量
# 设置VITE_API_BASE_URL等
```

### 4. 数据库初始化
```bash
cd backend

# 运行数据库迁移（如果有）
python -m alembic upgrade head

# 或者直接启动应用（会自动创建表）
uvicorn app.main:app --reload
```

## 🏃‍♂️ 运行开发服务器

### 启动后端服务器
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 启动前端开发服务器
```bash
cd frontend
npm run dev
```

### 访问应用
- 前端应用: http://localhost:5173
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs
- 交互式API文档: http://localhost:8000/redoc

## 🧪 测试

### 后端测试
```bash
cd backend

# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_auth.py

# 运行测试并生成覆盖率报告
pytest --cov=app tests/
```

### 前端测试
```bash
cd frontend

# 运行单元测试
npm run test

# 运行E2E测试
npm run test:e2e

# 运行测试并监听文件变化
npm run test:watch
```

## 📝 代码规范

### Python代码规范
- 使用 **Black** 进行代码格式化
- 使用 **isort** 进行导入排序
- 使用 **flake8** 进行代码检查
- 遵循 **PEP 8** 规范

```bash
# 格式化代码
black app/
isort app/

# 检查代码
flake8 app/
```

### TypeScript/Vue代码规范
- 使用 **Prettier** 进行代码格式化
- 使用 **ESLint** 进行代码检查
- 遵循 **Vue 3** 最佳实践

```bash
# 格式化代码
npm run format

# 检查代码
npm run lint

# 自动修复
npm run lint:fix
```

## 🗃️ 数据库操作

### 查看数据库状态
```bash
cd backend
python -c "
import sqlite3
conn = sqlite3.connect('app/database/hanzi_learning.db')
cursor = conn.cursor()
cursor.execute('SELECT name FROM sqlite_master WHERE type=\"table\"')
print('Tables:', [row[0] for row in cursor.fetchall()])
conn.close()
"
```

### 数据库备份
```bash
cd backend
cp app/database/hanzi_learning.db app/database/backup_$(date +%Y%m%d_%H%M%S).db
```

### 数据库恢复
```bash
cd backend
cp app/database/backup_YYYYMMDD_HHMMSS.db app/database/hanzi_learning.db
```

## 🔌 API开发

### 添加新的API端点
1. 在 `app/models/` 中定义数据模型
2. 在 `app/routes/` 中添加路由
3. 在 `app/services/` 中实现业务逻辑
4. 在 `app/api/v1/` 中注册路由

### API响应格式
```python
# 成功响应
{
    "success": True,
    "data": {...},
    "message": "操作成功"
}

# 错误响应
{
    "success": False,
    "error": "错误信息",
    "code": "ERROR_CODE"
}
```

## 🎨 前端开发

### 添加新页面
1. 在 `src/views/` 中创建Vue组件
2. 在 `src/router/index.ts` 中添加路由
3. 在 `src/types/` 中定义TypeScript类型
4. 在 `src/services/` 中添加API调用

### 状态管理
使用Pinia进行状态管理：
```typescript
// stores/example.ts
import { defineStore } from 'pinia'

export const useExampleStore = defineStore('example', {
  state: () => ({
    data: []
  }),
  actions: {
    async fetchData() {
      // API调用
    }
  }
})
```

## 🚀 构建和部署

### 构建前端
```bash
cd frontend
npm run build
```

### 构建后端
```bash
cd backend
pip install -r requirements.txt
```

### Docker部署
```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

## 🐛 调试技巧

### 后端调试
- 使用 `print()` 或 `logging` 进行日志输出
- 使用 `pdb` 进行断点调试
- 查看FastAPI自动生成的API文档

### 前端调试
- 使用浏览器开发者工具
- 使用Vue DevTools扩展
- 查看Network面板检查API调用

## 📚 学习资源

### 官方文档
- [FastAPI文档](https://fastapi.tiangolo.com/)
- [Vue.js文档](https://vuejs.org/)
- [Element Plus文档](https://element-plus.org/)
- [Pinia文档](https://pinia.vuejs.org/)

### 推荐教程
- FastAPI官方教程
- Vue 3 Composition API指南
- TypeScript入门教程
- SQLAlchemy ORM教程

## 🤝 贡献指南

### 提交代码流程
1. 创建功能分支
2. 编写代码和测试
3. 运行代码检查
4. 提交Pull Request
5. 代码审查
6. 合并到主分支

### 提交信息格式
```
type(scope): description

feat(auth): add user registration
fix(api): resolve character loading issue
docs(readme): update installation guide
```

---

**需要帮助？** 请查看 [PROJECT_MEMORY.md](./PROJECT_MEMORY.md) 了解项目历史和重要决策。
