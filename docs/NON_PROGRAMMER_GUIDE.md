# 非程序员操作指南 (Non-Programmer Guide)

## 🎯 本指南适合谁？

如果您：
- 不是程序员，但想使用这个汉字学习应用
- 想把项目复制到另一台电脑
- 想制作成手机APP或微信小程序
- 需要详细的一步一步操作指南

那么这个指南就是为您准备的！

## 📱 跨平台部署选项

### 选项1：复制到另一台电脑 ⭐ (最简单)
**适合**: 想在家里和办公室都能使用
**难度**: ⭐☆☆☆☆ (很简单)
**时间**: 30分钟

### 选项2：制作成网站 ⭐⭐ (推荐)
**适合**: 想让别人也能通过网址访问
**难度**: ⭐⭐☆☆☆ (简单)
**时间**: 1小时

### 选项3：制作成手机APP ⭐⭐⭐
**适合**: 想在手机上使用，像其他APP一样
**难度**: ⭐⭐⭐☆☆ (中等)
**时间**: 2-3小时

### 选项4：制作成微信小程序 ⭐⭐⭐⭐
**适合**: 想在微信中使用
**难度**: ⭐⭐⭐⭐☆ (较难)
**时间**: 4-6小时

---

## 🖥️ 选项1：复制到另一台电脑

### 准备工作
**您需要**：
- 原电脑（已经运行项目的电脑）
- 新电脑（想要复制到的电脑）
- U盘或移动硬盘（至少8GB）

### 第一步：从原电脑复制文件
1. **打开原电脑**，找到项目文件夹（通常在 `Learning` 文件夹）
2. **右键点击** `Learning` 文件夹
3. **选择"复制"**
4. **插入U盘**，等待电脑识别
5. **打开U盘**，右键选择"粘贴"
6. **等待复制完成**（可能需要10-20分钟）

### 第二步：在新电脑上安装必要软件
1. **下载并安装Python**：
   - 访问：https://www.python.org/downloads/
   - 点击"Download Python"按钮
   - 下载完成后双击安装
   - ⚠️ **重要**：安装时勾选"Add Python to PATH"

2. **下载并安装Node.js**：
   - 访问：https://nodejs.org/
   - 点击"LTS"版本下载
   - 下载完成后双击安装
   - 一路点击"下一步"即可

### 第三步：复制项目到新电脑
1. **插入U盘**到新电脑
2. **复制** `Learning` 文件夹到新电脑的桌面
3. **等待复制完成**

### 第四步：启动项目
1. **打开命令提示符**：
   - Windows：按 `Win + R`，输入 `cmd`，按回车
   - Mac：按 `Cmd + 空格`，输入 `终端`，按回车

2. **进入项目文件夹**：
   ```bash
   cd Desktop/Learning
   ```

3. **启动后端**：
   ```bash
   cd backend
   pip install -r requirements.txt
   python -m uvicorn app.main:app --reload
   ```
   看到"Uvicorn running on http://127.0.0.1:8000"就成功了

4. **新开一个命令提示符窗口**，启动前端：
   ```bash
   cd Desktop/Learning/frontend
   npm install
   npm run dev
   ```
   看到网址链接就成功了

5. **打开浏览器**，访问显示的网址（通常是 http://localhost:5173）

---

## 🌐 选项2：制作成网站

### 方案A：使用免费托管服务 (推荐)

#### 准备工作
- 注册GitHub账号：https://github.com
- 注册Vercel账号：https://vercel.com

#### 第一步：上传代码到GitHub
1. **登录GitHub**，点击"New repository"
2. **填写信息**：
   - Repository name: `hanzi-learning`
   - 选择"Public"
   - 点击"Create repository"

3. **上传文件**：
   - 点击"uploading an existing file"
   - 将整个 `Learning` 文件夹拖拽到页面上
   - 等待上传完成
   - 点击"Commit changes"

#### 第二步：部署到Vercel
1. **登录Vercel**，点击"New Project"
2. **连接GitHub**，选择刚才创建的仓库
3. **配置项目**：
   - Framework Preset: 选择"Vue.js"
   - Root Directory: 选择"frontend"
   - 点击"Deploy"

4. **等待部署完成**（约5-10分钟）
5. **获得网址**：部署完成后会显示一个网址，任何人都可以访问

### 方案B：使用云服务器
**推荐服务商**：
- 阿里云：https://www.aliyun.com
- 腾讯云：https://cloud.tencent.com
- 华为云：https://www.huaweicloud.com

**详细步骤**：
1. 购买云服务器（最低配置即可，约100元/年）
2. 按照 [部署指南](./DEPLOYMENT.md) 操作
3. 获得独立域名和网址

---

## 📱 选项3：制作成手机APP

### 方案A：使用Cordova (推荐)

#### 准备工作
1. **确保已安装Node.js**（参考选项1的步骤）
2. **安装Cordova**：
   ```bash
   npm install -g cordova
   ```

#### 第一步：准备APP项目
1. **进入项目目录**：
   ```bash
   cd Desktop/Learning
   ```

2. **构建前端**：
   ```bash
   cd frontend
   npm run build
   ```

3. **创建Cordova项目**：
   ```bash
   cd ..
   cordova create hanzi-app com.example.hanzilearning "汉字学习"
   cd hanzi-app
   ```

#### 第二步：配置APP
1. **复制网页文件**：
   - 删除 `hanzi-app/www` 文件夹中的所有文件
   - 将 `frontend/dist` 文件夹中的所有文件复制到 `hanzi-app/www`

2. **添加平台支持**：
   ```bash
   # 安卓APP
   cordova platform add android
   
   # 苹果APP (仅Mac电脑)
   cordova platform add ios
   ```

#### 第三步：生成APP
1. **安装Android Studio**（制作安卓APP）：
   - 下载：https://developer.android.com/studio
   - 安装并配置

2. **构建APP**：
   ```bash
   # 生成安卓APP
   cordova build android
   
   # 生成调试版本
   cordova build android --debug
   ```

3. **找到APP文件**：
   - 安卓：`platforms/android/app/build/outputs/apk/debug/app-debug.apk`
   - 将这个文件传输到手机安装即可

### 方案B：使用在线服务
**推荐平台**：
- PhoneGap Build：https://build.phonegap.com
- AppGyver：https://www.appgyver.com

**步骤**：
1. 注册账号
2. 上传项目文件
3. 选择平台（iOS/Android）
4. 等待构建完成
5. 下载APP文件

---

## 🔧 选项4：制作成微信小程序

### 准备工作
1. **注册微信小程序账号**：
   - 访问：https://mp.weixin.qq.com
   - 选择"小程序"
   - 按提示注册（需要身份证和手机号）

2. **下载微信开发者工具**：
   - 访问：https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html
   - 下载并安装

### 第一步：创建小程序项目
1. **打开微信开发者工具**
2. **新建项目**：
   - 项目名称：汉字学习
   - 目录：选择一个空文件夹
   - AppID：填写您的小程序AppID
   - 开发模式：小程序
   - 后端服务：不使用云服务

### 第二步：转换代码
**注意**：微信小程序使用特殊的语法，需要将Vue.js代码转换

1. **使用uni-app框架**（推荐）：
   - 访问：https://uniapp.dcloud.io
   - 下载HBuilderX编辑器
   - 创建uni-app项目
   - 将现有代码逐步转换为uni-app格式

2. **或使用转换工具**：
   - 搜索"Vue转微信小程序工具"
   - 使用在线转换服务

### 第三步：调试和发布
1. **在开发者工具中调试**
2. **上传代码**：点击"上传"按钮
3. **提交审核**：在微信公众平台提交审核
4. **等待审核通过**（通常1-7天）
5. **发布上线**

---

## 🆘 遇到问题怎么办？

### 常见问题解决

#### 问题1：命令提示符显示"不是内部或外部命令"
**解决方法**：
1. 重新安装Python和Node.js
2. 安装时确保勾选"Add to PATH"
3. 重启电脑后再试

#### 问题2：网页打不开或显示错误
**解决方法**：
1. 检查后端是否正常运行（命令提示符窗口不能关闭）
2. 检查网址是否正确
3. 尝试刷新浏览器

#### 问题3：手机APP安装失败
**解决方法**：
1. 确保手机允许安装"未知来源"的应用
2. 检查APP文件是否完整
3. 尝试使用其他手机测试

### 获取帮助的方式
1. **查看错误信息**：仔细阅读红色的错误提示
2. **搜索解决方案**：将错误信息复制到百度搜索
3. **寻求技术支持**：
   - 联系懂技术的朋友
   - 在技术论坛提问
   - 找专业的技术服务

---

## 💡 小贴士

### 成功的关键
1. **耐心**：每个步骤都需要时间，不要着急
2. **仔细**：按照步骤一步一步来，不要跳过
3. **备份**：重要操作前先备份文件
4. **记录**：遇到问题时记录错误信息

### 推荐顺序
1. **先试选项1**：在另一台电脑上运行，熟悉项目
2. **再试选项2**：制作成网站，让更多人使用
3. **最后试选项3和4**：制作APP和小程序

### 预算参考
- **复制到另一台电脑**：免费
- **制作网站**：免费（使用免费服务）或100-500元/年（云服务器）
- **制作APP**：免费（自己制作）或500-2000元（找人制作）
- **微信小程序**：300元认证费 + 开发成本

---

**记住**：不要害怕尝试！即使出错了也不会损坏您的电脑，最多重新开始就好。技术的世界就是在不断尝试中学习的！

**需要帮助时**：将具体的错误信息和您正在进行的步骤告诉技术人员，他们会更容易帮助您解决问题。
