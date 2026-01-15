# Render部署 - 5分钟快速指南

## 🚀 超简单3步部署法

### 第1步: 上传代码到GitHub（2分钟）

**选项A: 使用快速脚本（推荐）**
```bash
# 双击运行
快速部署到Render.bat
```

**选项B: 手动操作**
```bash
cd C:\Users\motok\stock_limit_up_tool

# 初始化Git
git init
git add .
git commit -m "Deploy to Render"

# 添加GitHub仓库（替换为你的仓库地址）
git remote add origin https://github.com/你的用户名/stock-limit-up-tool.git

# 推送代码
git branch -M main
git push -u origin main
```

> 💡 **提示**: 如果没有GitHub仓库，先到 https://github.com/new 创建一个

### 第2步: 在Render创建服务（2分钟）

1. **访问Render**
   - 打开 https://render.com
   - 点击 "Get Started for Free"
   - 使用GitHub账号登录

2. **创建Web Service**
   - 点击 "New +" → "Web Service"
   - 选择你的GitHub仓库：`stock-limit-up-tool`

3. **配置（复制粘贴）**
   ```
   Name: stock-limit-up-tool
   Region: Singapore（或你附近的）
   Branch: main
   Runtime: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: python app.py
   Plan: Free
   ```

4. **点击 "Create Web Service"**
   - 等待3-5分钟部署完成

### 第3步: 获取URL并访问（1分钟）

部署完成后，你会看到一个URL：
```
https://stock-limit-up-tool.onrender.com
```

**复制这个URL，在任何设备浏览器打开即可使用！**

---

## ✅ 完成！

现在你可以：
- 📱 随时随地用手机访问
- 🌐 任何网络都可以使用
- 🔄 实时自动刷新数据
- 💰 完全免费

---

## ⚠️ 重要提示

### 免费版休眠机制
- 15分钟无访问会自动休眠
- 首次访问需要等待30-60秒启动
- **这是正常的，不是错误！**

### 保持服务活跃（可选）
使用免费服务 Uptime Robot 每5分钟ping一次：
1. 访问 https://uptimerobot.com
2. 注册账号
3. 添加监控：你的Render URL
4. 设置间隔：5分钟

---

## 🆘 遇到问题？

### 部署失败？
- 查看构建日志中的错误
- 确认 `requirements.txt` 完整
- 确认 `app.py` 存在

### 访问很慢？
- 首次访问需要等待（休眠启动）
- 这是正常的，等待30-60秒

### 需要帮助？
查看详细文档：`部署到Render-详细步骤.md`

---

## 📱 添加到手机主屏幕

**iOS (Safari)**:
1. 打开应用URL
2. 点击分享按钮
3. 选择"添加到主屏幕"

**Android (Chrome)**:
1. 打开应用URL
2. 点击菜单（三个点）
3. 选择"添加到主屏幕"

现在就像真正的APP一样使用！
