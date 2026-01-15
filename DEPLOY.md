# 云端部署指南 - 早盘竞价打板工具

本指南将帮助你将应用部署到云端，实现随时随地访问，无需依赖本地电脑。

## 部署选项

### 方案1: Railway（推荐，免费额度充足）

**优点**: 
- 免费额度：$5/月
- 部署简单
- 自动HTTPS
- 支持自定义域名

**部署步骤**:

1. **注册Railway账号**
   - 访问 https://railway.app
   - 使用GitHub账号登录

2. **创建新项目**
   - 点击 "New Project"
   - 选择 "Deploy from GitHub repo"
   - 选择你的代码仓库（如果没有，先上传到GitHub）

3. **配置项目**
   - Railway会自动检测Python项目
   - 确保 `Procfile` 文件存在
   - 确保 `requirements.txt` 完整

4. **部署**
   - Railway会自动构建和部署
   - 部署完成后会提供一个URL（如：`https://your-app.railway.app`）

5. **访问**
   - 在任何设备浏览器访问提供的URL即可

### 方案2: Render（免费，但有限制）

**优点**:
- 完全免费
- 部署简单
- 自动HTTPS

**缺点**:
- 免费版有休眠限制（15分钟无访问会休眠）
- 首次访问可能需要等待启动

**部署步骤**:

1. **注册Render账号**
   - 访问 https://render.com
   - 使用GitHub账号登录

2. **创建Web Service**
   - 点击 "New +" → "Web Service"
   - 连接GitHub仓库
   - 选择仓库和分支

3. **配置**
   - **Name**: 你的应用名称
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
   - **Plan**: Free

4. **部署**
   - 点击 "Create Web Service"
   - 等待部署完成
   - 获得URL（如：`https://your-app.onrender.com`）

### 方案3: PythonAnywhere（适合Python项目）

**优点**:
- 专为Python设计
- 免费版可用
- 稳定可靠

**部署步骤**:

1. **注册账号**
   - 访问 https://www.pythonanywhere.com
   - 注册免费账号

2. **上传代码**
   - 使用Files标签页上传代码
   - 或使用Git克隆仓库

3. **配置Web App**
   - 进入Web标签页
   - 点击 "Add a new web app"
   - 选择Flask和Python版本
   - 设置WSGI配置文件

4. **安装依赖**
   - 在Bash控制台运行：`pip3.10 install --user -r requirements.txt`

5. **配置WSGI**
   - 编辑WSGI文件，指向app.py

### 方案4: Heroku（需要信用卡验证）

**优点**:
- 老牌平台
- 功能完善

**缺点**:
- 免费版已停止
- 需要信用卡验证

**部署步骤**:

1. **安装Heroku CLI**
   ```bash
   # Windows
   # 下载安装: https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **登录Heroku**
   ```bash
   heroku login
   ```

3. **创建应用**
   ```bash
   heroku create your-app-name
   ```

4. **部署**
   ```bash
   git push heroku main
   ```

## 快速部署（Railway推荐）

### 步骤1: 准备代码

确保以下文件存在：
- `app.py` - Flask应用
- `requirements.txt` - Python依赖
- `Procfile` - 启动命令
- `templates/index.html` - 前端页面
- `morning_auction_tool.py` - 核心分析模块
- 其他依赖文件

### 步骤2: 上传到GitHub

```bash
# 初始化Git仓库（如果还没有）
git init
git add .
git commit -m "Initial commit"

# 创建GitHub仓库并推送
git remote add origin https://github.com/your-username/your-repo.git
git push -u origin main
```

### 步骤3: 部署到Railway

1. 访问 https://railway.app
2. 登录并创建新项目
3. 选择 "Deploy from GitHub repo"
4. 选择你的仓库
5. 等待部署完成
6. 获得URL并访问

## 环境变量配置

如果需要配置环境变量（Railway/Render都支持）：

- `PORT`: 端口（通常自动设置）
- `FLASK_ENV`: 环境（production/development）

## 自定义域名（可选）

### Railway
1. 在项目设置中找到 "Domains"
2. 添加自定义域名
3. 按照提示配置DNS

### Render
1. 在服务设置中找到 "Custom Domains"
2. 添加域名
3. 配置DNS记录

## 功能说明

部署后的应用具有以下功能：

1. **实时数据更新**
   - 在竞价时间段（9:20-9:24:50）自动刷新
   - 每30秒更新一次分析结果

2. **随时随地访问**
   - 任何设备、任何网络都可以访问
   - 支持手机、平板、电脑

3. **自动刷新**
   - 页面会自动检测竞价时间段
   - 自动执行分析并更新结果

## 注意事项

1. **免费额度限制**
   - Railway: $5/月免费额度
   - Render: 免费版有休眠限制
   - PythonAnywhere: 免费版有使用限制

2. **数据源**
   - 确保数据源（akshare）在云端可以访问
   - 某些平台可能需要配置代理

3. **性能**
   - 首次分析可能需要10-30秒
   - 建议使用缓存机制（已实现）

4. **安全性**
   - 应用不涉及敏感数据
   - 建议使用HTTPS（平台自动提供）

## 故障排除

### 问题1: 部署失败

**检查**:
- `requirements.txt` 是否完整
- `Procfile` 格式是否正确
- Python版本是否匹配

### 问题2: 应用无法启动

**检查**:
- 日志输出查看错误信息
- 端口配置是否正确
- 依赖是否安装成功

### 问题3: 数据获取失败

**检查**:
- 网络连接是否正常
- akshare数据源是否可访问
- 是否需要配置代理

## 更新应用

更新代码后：

**Railway**: 自动检测并重新部署

**Render**: 
```bash
git push origin main
# Render会自动重新部署
```

**PythonAnywhere**: 
- 上传新文件或使用Git pull
- 重新加载Web应用

## 监控和维护

- **Railway**: 提供日志和监控面板
- **Render**: 提供日志查看
- **PythonAnywhere**: 提供日志和错误报告

## 推荐配置

对于本应用，推荐使用 **Railway**：
- 免费额度充足
- 部署简单
- 性能稳定
- 自动HTTPS
- 支持自定义域名

部署完成后，你就可以随时随地通过手机浏览器访问应用了！
