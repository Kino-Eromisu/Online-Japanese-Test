# 言の葉 / JLPT 日语刷词器 · 网页版

这是一个 **PWA（可安装网页应用）**：放到任意 HTTPS 静态网站后，电脑和手机都能直接打开；安卓 Chrome / Edge 还可以把它“安装到主屏幕”，以近似 App 的独立窗口运行。

## 功能

- N5～N1 词库，支持单级别或全级别混合
- `日 → 中` / `中 → 日` / `中 → 读音` / 真题模式
- 五十音实验室：完整平/片假名图表，逐字标注罗马音并可点选具体假名；另有 22 张图片拼写 + 中文关键词翻译、米津玄師《Lemon》4 行逐句学习（看歌词写假名读音，可「显示注音」与中文翻译）
- 每轮计时，精确到秒：答题过程中显示实时计时，成绩页显示本轮用时（五十音还额外显示平均每题秒数）
- 个人记录排行榜：按「正确率优先、同正确率比用时」保存前 5 名，只存在本机；成绩页直接展示并标出本次成绩
- 本轮语录：每轮结束后按「错题率」区间从 `yulu/*.txt` 里随机抽一条，显示在正确率下面；GLaDOS、老北头、两人的对话都会出现
- 每题四选一，干扰项优先按字形、读音、词性和释义相近程度挑选
- 154 道 N1～N4 历年真题词汇题（N1 12 / N2 30 / N3 90 / N4 22）
- 约 2000 条日语例句，目标词高亮；答题后可看英文翻译
- 界面字号 A− / A+（75%～160%）缩放当前页面全部文字，并本地持久化
- 例句中文翻译（机器翻译，供理解参考）
- 除题目和选项外，所有小字统一 +5px
- 配色预设：默认浅/深、VS Code 伪装、GPT、科技感；支持自定义文字/背景/强调色
- 错题本：答错自动收集，可筛选、移除、清空和集中复习；复习答对后自动移除
- 进度、正确率、连对、累计统计；支持 12 / 30 / 全部题量
- 系统日语语音朗读、自动朗读开关、深色模式

## 文件说明

| 文件 | 用途 |
|---|---|
| `index.html` | 完整应用（单文件内嵌词库、样式和脚本） |
| `yulu/*.txt` | 语录文本（按错题率分区）。联网打开时会读取最新内容，同时也会被打包进 `index.html` 作为离线快照 |
| `yulu/manifest.json` | 语录文件清单，由下面的脚本生成 |
| `tools/build-yulu-corpus.py` | 把 `yulu/*.txt` 重新打包进 `index.html` 的脚本 |
| `manifest.webmanifest` | PWA 名称、图标、启动方式 |
| `sw.js` | Service Worker，首次访问后离线可用 |
| `icon-192.png` / `icon-512.png` | 普通图标 |
| `icon-maskable-512.png` | 安卓自适应图标 |
| `apple-touch-icon.png` | iOS 主屏幕图标 |
| `favicon-32.png` / `favicon.svg` | 浏览器标签页图标 |

## 语录（yulu）

语录放在 `yulu/` 目录，按「错题数占总测试题的比例」分区，例如：

```text
错题数占总测试题的0%：
牛掰
佩服佩服

错题数占总测试题的5%以内：
中吧
挺不错的嘞

错题数占总测试题的5%~10%：
…
```

- 页面会自动识别三种写法：一行一条（老北头语录）、`- ` 开头的列表（GLaDOS 语录，其余行当小标题）、空行分段的 `北：…` / `GLaDOS：…` 对话（GlaDOS+老北头）。新增文件时保持同样的写法即可。
- 区间按 `0%`、`5%以内`、`5%~10%`、`10%~30%`、`30%~60%`、`60%以上` 识别；正确率换算成错题率后落到对应区间，每次随机抽一条（会尽量避免和上一条重复）。
- 部署到 HTTPS（或 localhost）时，页面打开时会按 `yulu/manifest.json` 重新读取 txt；改完语录刷新即可生效。读取失败时自动退回内嵌快照，不会报错。
- 直接双击 `index.html`（file://）或离线时，用 `index.html` 里内嵌的快照。新增/修改 txt 后想让快照也更新、或想更新 `yulu/manifest.json`，运行：

```bash
python3 tools/build-yulu-corpus.py
```

## 单文件分发版（发给他人的极简版）

`start/` 是完整工程（含 PWA 图标、`sw.js`、`yulu/`）。如果要发给别人，只要一个 HTML，可以生成“单文件分发版”：

```bash
cd start
python3 tools/build-yulu-corpus.py      # 先把最新语录打进 start/index.html
python3 tools/build-standalone.py       # 再生成 ../index.html（与 start/ 同级）
```

生成的 `../index.html` 是一个纯单文件：

- 语录用页面内嵌的快照，**不再依赖 `yulu/` 目录**；
- 图标换成内联 SVG，不再依赖 png；
- 去掉 `manifest.webmanifest` 和 Service Worker，不会产生 404；
- 词库、真题、五十音、图片、歌词照旧全部内嵌，双击即可使用。

代价：不能“安装到主屏幕”、没有 Service Worker 离线缓存（本来就单机打开），改了语录要重新生成一次。

## 本地预览

在 `web/` 目录运行：

```powershell
python -m http.server 8080
```

然后打开 <http://localhost:8080>。

> 直接双击 `index.html` 也能做题，但 Service Worker 和“安装应用”需要 `http://localhost` 或 HTTPS 环境。

## 免费发布到公网

### 方式 1：Netlify Drop（最快）

1. 打开 <https://app.netlify.com/drop>
2. 把整个 `web` 文件夹拖进去
3. 得到一个 `https://xxx.netlify.app` 网址，发给别人即可
4. 在安卓 Chrome 打开该网址 → 菜单 → **安装应用 / 添加到主屏幕**

### 方式 2：GitHub Pages

1. 新建一个 GitHub 仓库
2. 把 `web/` 里的文件上传到仓库根目录
3. Settings → Pages → Deploy from a branch → `main` / `/ (root)`
4. 等待生成 `https://用户名.github.io/仓库名/` 网址

### 方式 3：Cloudflare Pages / Vercel

把 `web/` 目录作为静态站点上传即可，不需要构建命令。

## 安卓上使用

### 不需要 APK 的方式（推荐）

1. 用安卓 Chrome / Edge 打开部署后的 HTTPS 网址
2. 点右上角菜单
3. 选择 **安装应用** 或 **添加到主屏幕**
4. 桌面会出现“言”字图标，点开就是独立窗口，可离线使用

### 语音朗读

- 安卓使用系统 TTS。若没有日语发音，请安装日语语音数据：
  **设置 → 系统 → 语言和输入法 → 文字转语音输出 → Google 语音服务 → 安装语音数据 → 日本語**
- iOS：**设置 → 辅助功能 → 朗读内容 → 声音 → 日语**
- 页面会优先使用本地日语语音；没有日语语音时会提示。

## 更新应用

修改 `index.html` 后，把 `sw.js` 里的 `CACHE_NAME` 版本号加一（当前 `kotonoha-pwa-v15`），再重新部署，可确保旧缓存被替换。

> `yulu/*.txt` 走的是「网络优先」，改语录一般不需要动 `CACHE_NAME`；但如果浏览器里仍然是旧语录，也可以顺手升一版缓存。

## 数据与许可

词库数据来自 [OpenJLPT](https://github.com/evanclan/OpenJLPT)（CC BY-SA 4.0），参考 JMdict / KANJIDIC2（EDRDG）与 Tatoeba。例句来自 Tatoeba（CC BY 2.0 FR）。中文释义为本页教学补充。






