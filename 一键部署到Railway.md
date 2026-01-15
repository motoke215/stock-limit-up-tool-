# 一键部署到Railway - 最简单方法

## 方法1: 通过GitHub部署（推荐）

### 步骤1: 上传代码到GitHub

1. **创建GitHub仓库**
   - 访问 https://github.com/new
   - 创建新仓库（如：`stock-limit-up-tool`）

2. **上传代码**
   ```bash
   cd C:\Users\motok\stock_limit_up_tool
   
   # 初始化Git（如果还没有）
   git init
   
   # 添加所有文件
   git add .
   
   # 提交
   git commit -m "Initial commit"
   
   # 添加远程仓库（替换为你的仓库地址）
   git remote add origin https://github.com/你的用户名/stock-limit-up-tool.git
   
   # 推送代码
   git push -u origin main
   ```

### 步骤2: 部署到Railway

1. **访问Railway**
   - 打开 https://railway.app
   - 使用GitHub账号登录

2. **创建项目**
   - 点击 "New Project"
   - 选择 "Deploy from GitHub repo"
   - 选择你刚创建的仓库

3. **自动部署**
   - Railway会自动检测Python项目
   - 自动安装依赖
   - 自动部署

4. **获取URL**
   - 部署完成后，点击项目
   - 找到 "Domains" 或 "Settings"
   - 复制提供的URL（如：`https://your-app.up.railway.app`）

5. **完成！**
   - 在任何设备浏览器访问这个URL即可使用

## 方法2: 使用Railway CLI（高级）

### 安装Railway CLI

```bash
# Windows (使用PowerShell)
iwr https://railway.app/install.ps1 | iex
```

### 部署

```bash
# 登录
railway login

# 初始化项目
railway init

# 部署
railway up
```

## 重要文件检查清单

部署前确保以下文件存在：

- ✅ `app.py` - Flask应用主文件
- ✅ `requirements.txt` - Python依赖列表
- ✅ `Procfile` - 启动命令（内容：`web: python app.py`）
- ✅ `templates/index.html` - 前端页面
- ✅ `morning_auction_tool.py` - 核心分析模块
- ✅ `data_fetcher.py` - 数据获取模块
- ✅ `limit_up_analyzer.py` - 分析模块
- ✅ `strategy.py` - 策略模块
- ✅ `config.py` - 配置文件

## 部署后访问

部署成功后，你会得到一个URL，例如：
```
https://your-app-name.up.railway.app
```

在任何设备的浏览器访问这个URL即可使用！

## 常见问题

### Q: 部署失败怎么办？
A: 查看Railway的日志输出，检查：
- requirements.txt是否完整
- Procfile格式是否正确
- Python版本是否匹配

### Q: 如何更新应用？
A: 推送新代码到GitHub，Railway会自动重新部署

### Q: 可以自定义域名吗？
A: 可以，在Railway项目设置中添加自定义域名

### Q: 免费额度够用吗？
A: Railway提供$5/月免费额度，对于本应用完全够用

## 完成！

部署完成后，你就可以：
- ✅ 随时随地访问（不需要电脑开着）
- ✅ 任何网络都可以访问（不需要同一WiFi）
- ✅ 实时数据更新（自动刷新）
- ✅ 手机、平板、电脑都可以使用

享受你的云端打板工具吧！🚀
