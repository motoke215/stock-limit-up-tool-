# 部署到Render - 详细步骤指南

## 准备工作

### 1. 确保所有文件已准备好

检查以下文件是否存在：
- ✅ `app.py` - Flask应用主文件
- ✅ `requirements.txt` - Python依赖
- ✅ `Procfile` - 启动命令（可选，Render会自动检测）
- ✅ `templates/index.html` - 前端页面
- ✅ `morning_auction_tool.py` - 核心分析模块
- ✅ `data_fetcher.py` - 数据获取模块
- ✅ `limit_up_analyzer.py` - 分析模块
- ✅ `strategy.py` - 策略模块
- ✅ `config.py` - 配置文件
- ✅ `monitor.py` - 监控模块（可选）
- ✅ `visualizer.py` - 可视化模块（可选）

## 部署步骤

### 步骤1: 注册Render账号

1. **访问Render官网**
   - 打开 https://render.com
   - 点击右上角 "Get Started for Free"

2. **注册账号**
   - 推荐使用GitHub账号登录（最简单）
   - 或使用邮箱注册

3. **验证邮箱**（如果使用邮箱注册）
   - 检查邮箱并点击验证链接

### 步骤2: 准备GitHub仓库（推荐方法）

#### 方法A: 创建新仓库并上传代码

1. **创建GitHub仓库**
   - 访问 https://github.com/new
   - 仓库名称：`stock-limit-up-tool`（或你喜欢的名字）
   - 选择 Public（免费用户）或 Private
   - 点击 "Create repository"

2. **上传代码到GitHub**

   在项目目录打开PowerShell或CMD：

   ```bash
   cd C:\Users\motok\stock_limit_up_tool
   
   # 初始化Git（如果还没有）
   git init
   
   # 添加所有文件
   git add .
   
   # 提交
   git commit -m "Initial commit for Render deployment"
   
   # 添加远程仓库（替换为你的仓库地址）
   git remote add origin https://github.com/你的用户名/stock-limit-up-tool.git
   
   # 推送代码
   git branch -M main
   git push -u origin main
   ```

#### 方法B: 使用GitHub Desktop（图形界面）

1. 下载GitHub Desktop: https://desktop.github.com
2. 登录GitHub账号
3. 点击 "File" → "Add Local Repository"
4. 选择项目文件夹：`C:\Users\motok\stock_limit_up_tool`
5. 点击 "Publish repository"
6. 输入仓库名称并发布

### 步骤3: 在Render创建Web Service

1. **登录Render Dashboard**
   - 访问 https://dashboard.render.com
   - 使用GitHub账号登录

2. **创建新Web Service**
   - 点击 "New +" 按钮
   - 选择 "Web Service"

3. **连接GitHub仓库**
   - 点击 "Connect account"（如果还没连接）
   - 授权Render访问你的GitHub账号
   - 选择仓库：`stock-limit-up-tool`

4. **配置服务**

   填写以下信息：

   **基本信息**：
   - **Name**: `stock-limit-up-tool`（或你喜欢的名字）
   - **Region**: 选择离你最近的区域（如 `Singapore` 或 `Oregon`）
   - **Branch**: `main`（或 `master`）

   **构建和部署**：
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`

   **计划**：
   - **Plan**: 选择 `Free`（免费版）

5. **高级设置（可选）**

   点击 "Advanced" 可以设置：
   - **Environment Variables**: 环境变量（通常不需要）
   - **Health Check Path**: `/`（默认即可）

6. **创建服务**
   - 点击 "Create Web Service"
   - Render会自动开始构建和部署

### 步骤4: 等待部署完成

1. **查看构建日志**
   - 部署过程中会显示构建日志
   - 可以看到依赖安装进度
   - 首次部署可能需要3-5分钟

2. **检查部署状态**
   - 看到 "Your service is live" 表示部署成功
   - 会显示一个URL（如：`https://stock-limit-up-tool.onrender.com`）

3. **访问应用**
   - 点击URL或复制到浏览器访问
   - 首次访问可能需要等待几秒（免费版有休眠机制）

### 步骤5: 测试应用

1. **访问主页**
   - 在浏览器打开提供的URL
   - 应该能看到应用界面

2. **测试功能**
   - 点击 "刷新状态" 按钮
   - 如果不在竞价时间段，会显示相应提示
   - 如果在竞价时间段，可以点击 "开始分析"

## 重要提示

### Render免费版限制

1. **休眠机制**
   - 15分钟无访问会自动休眠
   - 首次访问休眠服务需要等待30-60秒启动
   - 这是正常的，不是错误

2. **资源限制**
   - CPU和内存有限制
   - 对于本应用完全够用

3. **自动部署**
   - 每次推送代码到GitHub会自动重新部署
   - 非常方便更新应用

### 优化建议

1. **减少休眠等待**
   - 可以使用Uptime Robot等免费服务定期ping你的URL
   - 保持服务活跃状态

2. **性能优化**
   - 代码中已实现30秒缓存机制
   - 减少不必要的API调用

## 更新应用

更新代码后：

```bash
cd C:\Users\motok\stock_limit_up_tool

# 修改代码后
git add .
git commit -m "Update description"
git push origin main
```

Render会自动检测到更新并重新部署。

## 故障排除

### 问题1: 部署失败

**检查**：
- 查看构建日志中的错误信息
- 确认 `requirements.txt` 完整
- 确认 `app.py` 存在且正确

**常见错误**：
- 缺少依赖：检查 `requirements.txt`
- Python版本不匹配：确认Python 3.11
- 端口错误：Render会自动设置PORT环境变量

### 问题2: 应用无法启动

**检查**：
- 查看日志输出
- 确认Start Command正确：`python app.py`
- 确认所有依赖文件都存在

### 问题3: 首次访问很慢

**说明**：
- 这是正常的！免费版有休眠机制
- 15分钟无访问会休眠
- 首次访问需要等待30-60秒启动

**解决方案**：
- 使用Uptime Robot保持服务活跃
- 或升级到付费版（$7/月起）

### 问题4: 数据获取失败

**检查**：
- 查看应用日志
- 确认akshare数据源可访问
- 检查网络连接

## 使用Uptime Robot保持服务活跃（可选）

1. **注册Uptime Robot**
   - 访问 https://uptimerobot.com
   - 注册免费账号

2. **添加监控**
   - 点击 "Add New Monitor"
   - Monitor Type: `HTTP(s)`
   - Friendly Name: `Stock Tool`
   - URL: 你的Render应用URL
   - Monitoring Interval: `5 minutes`

3. **保存**
   - 这样每5分钟会ping一次你的服务
   - 保持服务活跃，避免休眠

## 完成！

部署完成后，你会得到一个URL，例如：
```
https://stock-limit-up-tool.onrender.com
```

**现在你可以**：
- ✅ 随时随地访问（不需要电脑开着）
- ✅ 任何网络都可以访问（不需要同一WiFi）
- ✅ 实时数据更新（自动刷新）
- ✅ 手机、平板、电脑都可以使用

享受你的云端打板工具吧！🚀

## 下一步

1. 将URL添加到手机浏览器书签
2. 或添加到手机主屏幕（类似APP）
3. 在竞价时间段（9:20-9:24:50）使用
4. 享受随时随地访问的便利！
