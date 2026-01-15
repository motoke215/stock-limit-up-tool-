# GitHub部署 - 完整详细指南

## 📋 目录
1. [准备工作](#准备工作)
2. [注册GitHub账号](#注册github账号)
3. [安装Git](#安装git)
4. [配置Git](#配置git)
5. [创建GitHub仓库](#创建github仓库)
6. [上传代码到GitHub](#上传代码到github)
7. [验证上传](#验证上传)
8. [常见问题](#常见问题)

---

## 准备工作

### 需要准备的东西：
- ✅ 一个邮箱地址（用于注册GitHub）
- ✅ 电脑可以上网
- ✅ 5-10分钟时间

---

## 注册GitHub账号

### 步骤1: 访问GitHub

1. 打开浏览器（Chrome、Edge、Firefox等）
2. 访问：https://github.com
3. 点击右上角的 **"Sign up"**（注册）按钮

### 步骤2: 填写注册信息

1. **用户名** (Username)
   - 输入你想要的用户名，例如：`yourname` 或 `stock-tool-user`
   - 系统会提示是否可用
   - 建议使用：`stock-limit-up-tool` 或你的名字拼音

2. **邮箱** (Email)
   - 输入你的邮箱地址
   - 例如：`yourname@gmail.com`

3. **密码** (Password)
   - 至少8个字符
   - 包含字母和数字
   - 建议使用强密码

4. **验证** (Verify)
   - 完成人机验证（可能需要点击图片）

5. 点击 **"Create account"**（创建账号）

### 步骤3: 验证邮箱

1. 检查你的邮箱收件箱
2. 找到GitHub发送的验证邮件
3. 点击邮件中的验证链接
4. 完成邮箱验证

### 步骤4: 完成设置

1. 选择你的使用目的（可选）：
   - 选择 "Just me"（仅个人使用）
2. 选择免费计划：
   - 选择 **"Free"**（免费版）
3. 完成注册

**✅ 恭喜！GitHub账号注册完成！**

---

## 安装Git

### 检查是否已安装Git

1. 按 `Win + R` 键
2. 输入 `cmd` 并回车
3. 在命令行输入：
   ```bash
   git --version
   ```
4. 如果显示版本号（如 `git version 2.40.0`），说明已安装，**跳过安装步骤**
5. 如果显示 `'git' 不是内部或外部命令`，需要安装

### 安装Git（如果未安装）

#### 方法1: 官方安装包（推荐）

1. **下载Git**
   - 访问：https://git-scm.com/download/win
   - 点击下载按钮（会自动下载适合Windows的版本）

2. **运行安装程序**
   - 找到下载的 `Git-2.x.x-64-bit.exe` 文件
   - 双击运行

3. **安装步骤**
   - 点击 "Next"（下一步）
   - 选择安装位置（默认即可），点击 "Next"
   - 选择组件（默认即可），点击 "Next"
   - 选择默认编辑器（默认即可），点击 "Next"
   - 选择分支名称（默认即可），点击 "Next"
   - 选择环境变量（默认即可），点击 "Next"
   - 选择HTTPS后端（默认即可），点击 "Next"
   - 选择行尾转换（默认即可），点击 "Next"
   - 选择终端模拟器（默认即可），点击 "Next"
   - 选择默认行为（默认即可），点击 "Next"
   - 点击 "Install"（安装）
   - 等待安装完成
   - 点击 "Finish"（完成）

4. **验证安装**
   - 重新打开命令行（cmd）
   - 输入：`git --version`
   - 如果显示版本号，说明安装成功

#### 方法2: 使用包管理器（高级用户）

如果你使用Chocolatey：
```bash
choco install git
```

**✅ Git安装完成！**

---

## 配置Git

### 步骤1: 设置用户名和邮箱

打开命令行（cmd），执行以下命令：

```bash
# 设置你的用户名（替换为你的GitHub用户名）
git config --global user.name "你的GitHub用户名"

# 设置你的邮箱（替换为你的GitHub邮箱）
git config --global user.email "your-email@example.com"
```

**示例**：
```bash
git config --global user.name "zhangsan"
git config --global user.email "zhangsan@gmail.com"
```

### 步骤2: 验证配置

```bash
# 查看配置
git config --global user.name
git config --global user.email
```

应该显示你刚才设置的用户名和邮箱。

**✅ Git配置完成！**

---

## 创建GitHub仓库

### 步骤1: 登录GitHub

1. 访问：https://github.com
2. 点击右上角 **"Sign in"**（登录）
3. 输入你的用户名和密码
4. 点击 "Sign in"

### 步骤2: 创建新仓库

1. 点击右上角的 **"+"** 号
2. 选择 **"New repository"**（新建仓库）

### 步骤3: 填写仓库信息

1. **Repository name**（仓库名称）
   - 输入：`stock-limit-up-tool`
   - 或你喜欢的名字

2. **Description**（描述，可选）
   - 输入：`早盘竞价打板工具 - A股涨停板分析工具`

3. **Visibility**（可见性）
   - 选择 **"Public"**（公开，免费用户只能创建公开仓库）
   - 或 **"Private"**（私有，需要付费，但可以免费试用）

4. **不要勾选以下选项**：
   - ❌ Add a README file（我们已经有代码了）
   - ❌ Add .gitignore（我们已经有.gitignore了）
   - ❌ Choose a license（可选，但先不选）

5. 点击 **"Create repository"**（创建仓库）

### 步骤4: 复制仓库地址

创建完成后，你会看到一个页面，上面有仓库地址，例如：
```
https://github.com/你的用户名/stock-limit-up-tool.git
```

**📋 复制这个地址，稍后会用到！**

**✅ GitHub仓库创建完成！**

---

## 上传代码到GitHub

### 方法1: 使用命令行（推荐，最可靠）

#### 步骤1: 打开命令行并进入项目目录

1. 按 `Win + R` 键
2. 输入 `cmd` 并回车
3. 输入以下命令进入项目目录：
   ```bash
   cd C:\Users\motok\stock_limit_up_tool
   ```

#### 步骤2: 初始化Git仓库

```bash
git init
```

应该看到：`Initialized empty Git repository in C:\Users\motok\stock_limit_up_tool\.git`

#### 步骤3: 添加所有文件

```bash
git add .
```

这个命令会添加所有文件到Git。

#### 步骤4: 提交文件

```bash
git commit -m "Initial commit: 早盘竞价打板工具"
```

应该看到类似：
```
[main (root-commit) xxxxxxx] Initial commit: 早盘竞价打板工具
 X files changed, X insertions(+)
```

#### 步骤5: 添加远程仓库

**替换下面的URL为你刚才复制的仓库地址**：

```bash
git remote add origin https://github.com/你的用户名/stock-limit-up-tool.git
```

**示例**：
```bash
git remote add origin https://github.com/zhangsan/stock-limit-up-tool.git
```

#### 步骤6: 重命名分支为main（如果需要）

```bash
git branch -M main
```

#### 步骤7: 推送到GitHub

```bash
git push -u origin main
```

**⚠️ 重要：这一步可能需要登录GitHub**

**如果提示输入用户名和密码**：
- **用户名**：输入你的GitHub用户名
- **密码**：**不是GitHub密码！** 需要使用Personal Access Token

#### 步骤8: 创建Personal Access Token（如果需要）

如果提示需要密码，按以下步骤：

1. 访问：https://github.com/settings/tokens
2. 点击 **"Generate new token"** → **"Generate new token (classic)"**
3. 填写信息：
   - **Note**（备注）：`Git Push Token`
   - **Expiration**（过期时间）：选择 `90 days` 或 `No expiration`
   - **Select scopes**（选择权限）：勾选 `repo`（全部仓库权限）
4. 点击 **"Generate token"**（生成令牌）
5. **📋 复制生成的token**（只显示一次，务必保存！）
6. 回到命令行，在密码提示处粘贴这个token

**✅ 代码上传完成！**

---

### 方法2: 使用GitHub Desktop（图形界面，更简单）

#### 步骤1: 下载GitHub Desktop

1. 访问：https://desktop.github.com
2. 点击 **"Download for Windows"**
3. 运行下载的安装程序
4. 安装完成后启动GitHub Desktop

#### 步骤2: 登录GitHub

1. 启动GitHub Desktop
2. 点击 **"Sign in to GitHub.com"**
3. 输入你的GitHub账号和密码
4. 完成登录

#### 步骤3: 添加本地仓库

1. 点击 **"File"** → **"Add Local Repository"**
2. 点击 **"Choose..."** 按钮
3. 选择项目文件夹：`C:\Users\motok\stock_limit_up_tool`
4. 点击 **"Add repository"**

#### 步骤4: 提交代码

1. 在GitHub Desktop左侧，你会看到所有更改的文件
2. 在左下角填写提交信息：
   ```
   Initial commit: 早盘竞价打板工具
   ```
3. 点击 **"Commit to main"**（提交到main分支）

#### 步骤5: 发布到GitHub

1. 点击右上角的 **"Publish repository"**（发布仓库）
2. 填写信息：
   - **Name**：`stock-limit-up-tool`
   - **Description**：`早盘竞价打板工具`
   - **Keep this code private**：根据需要勾选
3. 点击 **"Publish Repository"**（发布仓库）

**✅ 代码上传完成！**

---

## 验证上传

### 步骤1: 检查GitHub仓库

1. 访问你的GitHub仓库页面：
   ```
   https://github.com/你的用户名/stock-limit-up-tool
   ```

2. 你应该能看到所有文件：
   - ✅ `app.py`
   - ✅ `requirements.txt`
   - ✅ `templates/index.html`
   - ✅ 等等...

### 步骤2: 检查文件数量

在仓库页面，你应该能看到：
- 文件列表
- 提交历史（1个commit）
- 代码统计

**✅ 如果能看到文件，说明上传成功！**

---

## 更新代码（后续操作）

以后修改代码后，需要更新GitHub：

### 使用命令行：

```bash
cd C:\Users\motok\stock_limit_up_tool

# 添加更改的文件
git add .

# 提交更改
git commit -m "更新描述：修改了什么"

# 推送到GitHub
git push origin main
```

### 使用GitHub Desktop：

1. 打开GitHub Desktop
2. 左侧会显示更改的文件
3. 填写提交信息
4. 点击 "Commit to main"
5. 点击 "Push origin"（推送到远程）

---

## 常见问题

### Q1: 提示 "git不是内部或外部命令"

**A**: Git未安装，请按照"安装Git"章节操作。

### Q2: 提示 "Permission denied" 或 "Authentication failed"

**A**: 
- 检查用户名和密码是否正确
- 如果使用密码，需要使用Personal Access Token
- 参考"步骤8: 创建Personal Access Token"

### Q3: 提示 "remote origin already exists"

**A**: 远程仓库已存在，先删除再添加：
```bash
git remote remove origin
git remote add origin https://github.com/你的用户名/stock-limit-up-tool.git
```

### Q4: 提示 "failed to push some refs"

**A**: 可能是GitHub仓库有文件而本地没有，先拉取：
```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### Q5: 忘记GitHub密码

**A**: 
- 访问：https://github.com/login
- 点击 "Forgot password?"
- 按提示重置密码

### Q6: 想删除仓库重新开始

**A**: 
1. 访问你的仓库页面
2. 点击 "Settings"（设置）
3. 滚动到底部
4. 点击 "Delete this repository"
5. 输入仓库名称确认删除
6. 重新创建仓库

### Q7: 上传了不想上传的文件

**A**: 
1. 编辑 `.gitignore` 文件，添加要忽略的文件/文件夹
2. 执行：
   ```bash
   git rm -r --cached .
   git add .
   git commit -m "更新.gitignore"
   git push origin main
   ```

---

## ✅ 完成！

现在你的代码已经上传到GitHub了！

**下一步**：
1. 查看 `部署到Render-详细步骤.md`
2. 在Render上部署你的应用
3. 享受随时随地访问的便利！

---

## 📞 需要帮助？

如果遇到问题：
1. 查看GitHub官方文档：https://docs.github.com
2. 查看Git官方文档：https://git-scm.com/doc
3. 检查错误信息，通常会有提示

祝部署顺利！🚀
