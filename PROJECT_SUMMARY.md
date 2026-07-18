# 自然拼读英语老师 - 项目总结 (Project Summary)

## 🎯 项目概述

自然拼读英语老师是一个本地化 Web 应用，通过系统化自然拼读法帮助学习者掌握英语读音与拼写。应用引导学习者将印刷单词解码为声音（print-to-sound），也将听到或提示的单词编码回拼写（sound-to-spelling）。

## 📊 项目规模统计

### 代码和文件统计
- **总文件数**: 约 200 个文件
- **代码行数**: 约 18,000 行
- **文档文件**: 8 个主要文档
- **配置文件**: 12 个配置和部署文件

### 课程数据规模
- **自然拼读规则**: 覆盖辅音、短元音、长元音、分裂双元音、元音团队、R 控制元音
- **课程单词**: 274 个精选可解码单词（含中文释义）
- **音素音频**: 经核验的真人美式英语教学录音

### 功能模块
- **用户系统**: 注册、登录、个人资料管理、密码修改
- **学习系统**: 教师指导学习会话、诊断测试、基础声音导入
- **进度管理**: 证据追踪掌握度、学习路径、每日计划
- **规则库**: 课程浏览、单词分析、音素家族视图
- **发音练习**: 浏览器语音合成、朗读检查
- **管理后台**: 管理员账号管理控制台

## 🏗️ 技术架构

### 前端技术栈
- **Vue.js 3**: 现代化前端框架
- **TypeScript**: 类型安全的开发
- **Element Plus**: 专业 UI 组件库（按需引入）
- **Vite**: 快速构建工具
- **Pinia**: 状态管理
- **Web Speech API**: 浏览器语音合成与识别

### 后端技术栈
- **FastAPI**: 高性能 Python Web 框架
- **SQLAlchemy 2**: 现代化 ORM
- **Pydantic 2**: 数据验证
- **SQLite**: 轻量级数据库
- **JWT**: 安全认证机制
- **Uvicorn**: ASGI 服务器

### 部署和运维
- **Docker**: 容器化部署
- **Nginx**: 反向代理和静态文件服务
- **Docker Compose**: 多容器编排
- **PWA**: 可安装的渐进式 Web 应用

## 🎉 主要功能

### 1. 教师指导学习循环
- 每个学习项包含：提示文本、预期答案、教师讲解、解码步骤、拼写提示、常见错误
- 解码练习使用三选一声音选择，无需输入 IPA 字符
- 编码练习要求输入完整单词拼写
- 错误后提供针对性讲解和下一步指导

### 2. 诊断掌握系统
- 跨课程单元的诊断测试
- 解码和编码独立追踪证据
- 证据驱动的学习路径和单元解锁状态
- 掌握认证需要：不同单词、重复正确、跨天复测

### 3. 基础声音导入
- 入门阶段 s a t p i n m d 等基础音素
- 听音→代表词→跟读三步引导
- 导入进度独立于掌握认证

### 4. 发音练习
- 每个可见单词提供英语语音合成播放
- 浏览器语音识别朗读检查
- 听清→慢速→朗读三步引导流程

### 5. 规则库与单词分析
- 四个初学者友好阶段浏览
- 双向视图：字母找声音 / 声音找拼写
- 任意单词的完整音素拆分分析

### 6. 证据驱动进度追踪
- 学习、独立练习、迁移待测、复测到期等中间状态
- 每日目标与实际教学行为关联
- 连续学习天数追踪

## 🚀 部署信息

### 服务器部署
- **服务端口**: 8088 (frontend) / 18089 (backend)
- **健康检查**: http://127.0.0.1:8088/health
- **容器状态**: Docker Compose 管理

### 本地开发
```bash
# 后端
cd backend && pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8018

# 前端
cd frontend && npm install && npm run dev
```

### Docker 部署
```bash
docker compose -f docker-compose.server.yml build
docker compose -f docker-compose.server.yml up -d
```

## 📚 文档体系

| 文档 | 说明 |
|------|------|
| README.md | 项目主页和快速开始 |
| design.md | 详细设计文档 |
| tasks.md | 开发任务清单 |
| DEPLOYMENT.md | 部署指南 |
| THIRD_PARTY_NOTICES.md | 第三方资源声明 |

## 🎯 教学设计原则

1. **系统化合成自然拼读**: 从简单到复杂的累积教学路径
2. **双向可观察**: 解码和编码独立评估，不互相替代
3. **证据驱动**: 掌握需要多单词、多轮次、跨天复测的证据
4. **诚实标注**: 不确定的音素标注为不明确，不伪装确定
5. **教师引导**: 每个学习项都包含讲解、步骤和纠错指导
6. **中文界面**: 所有导航、讲解、反馈使用中文，英语仅作为学习对象

## 🔧 运维信息

### 备份
```bash
docker compose -f docker-compose.server.yml exec backend \
  python scripts/database_backup.py backup \
  --database app/database/hanzi_learning.db \
  --backup-dir backups
```

### 恢复
```bash
# 先停止应用
docker compose -f docker-compose.server.yml down

# 恢复数据库
python backend/scripts/database_backup.py restore \
  --backup backups/hanzi_learning-YYYYMMDDTHHMMSSffffffZ.db \
  --database backend/app/database/hanzi_learning.db \
  --backup-dir backups \
  --confirm-application-stopped

# 重启应用
docker compose -f docker-compose.server.yml up -d
```

## 📈 当前状态

### ✅ 已完成
- 自然拼读课程体系（辅音、短元音、长元音、元音团队、R 控制元音等）
- 教师指导学习会话
- 诊断掌握系统
- 基础声音导入
- 发音练习（语音合成与识别）
- 规则库与单词分析
- 学习者设置中心
- 管理员控制台
- Docker 容器化部署
- 中文界面本地化

### 🔄 待完成
- PWA 可安装支持
- 完整测试和验证套件
- 服务器部署最终验证

---

**最后更新**: 2026-06-27
**项目状态**: 运行中
