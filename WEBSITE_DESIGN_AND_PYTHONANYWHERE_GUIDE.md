# 可重複使用的網站設計與 PythonAnywhere 部署指南

> 本文件根據 `OutPageTest/IEMS` 的實際架構整理。目標是：以後開發任何 Flask 網站時，都可以依本文件建立一個能在本機獨立執行、也能由外部 WSGI 載入並部署到 PythonAnywhere 的專案。

## 1. IEMS 的核心設計

IEMS 採用下列組合：

- Flask：HTTP 路由、Session、表單及 JSON API。
- Jinja：共用版型與伺服器端 HTML 渲染。
- SQLite：單一檔案資料庫，適合原型、小型站台及 PythonAnywhere。
- 原生 CSS：集中在 `static/site.css`，沒有前端編譯流程。
- Application Factory：以 `create_app()` 建立 Flask application。
- WSGI 匯出：同時提供現成的 `app`，讓外部環境直接 import。

它的重要特性不是某個畫面，而是「同一套程式可用三種方式啟動」：

1. 本機直接執行 `python app.py`。
2. PythonAnywhere 的 WSGI 檔直接載入 `app`。
3. 父系統用 WSGI dispatcher 把它掛在 `/iems` 之類的子路徑。

## 2. IEMS 現有目錄的責任

```text
IEMS/
├─ __init__.py                  # 套件入口，匯出 app、create_app
├─ app.py                       # Factory、設定、DB、路由及程式入口
├─ requirements.txt             # Python 相依套件
├─ README.md                    # 執行與部署摘要
├─ start_iems.bat               # Windows 本機啟動器
├─ instance/
│  └─ iems_mock.db              # 執行後建立，不應提交真實資料
├─ templates/
│  ├─ base.html                 # 登入後共用頁首、側欄及訊息區
│  ├─ login.html
│  └─ ...                       # 各功能頁
├─ static/
│  └─ site.css                  # 全站樣式與元件狀態
└─ tests/
   └─ test_export_api.py        # Factory + 暫存 DB 的 API 測試
```

IEMS 目前將多數後端程式集中在 `app.py`，小型原型很方便；網站變大後，建議依本文件第 5 節拆成 `routes/`、`services/` 與 `db.py`。

## 3. 最關鍵的「可外部載入」設計

### 3.1 Application Factory

不要只在全域寫一個不可設定的 Flask 物件。應提供：

```python
from flask import Flask


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="development-only",
        DATABASE="...",
    )

    if test_config:
        app.config.update(test_config)

    register_database(app)
    register_context(app)
    register_routes(app)
    return app
```

Factory 帶來三個好處：

- 測試可以換用暫存資料庫及測試設定。
- 父系統可以建立獨立 application，不必啟動開發伺服器。
- 正式環境、測試環境、本機環境能共用程式但使用不同設定。

### 3.2 同時匯出 `app` 和 `create_app`

套件的 `__init__.py`：

```python
from .app import app, create_app

__all__ = ["app", "create_app"]
```

`app.py` 尾端：

```python
app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5111, debug=True)
```

因此：

- `python app.py` 才會開啟 Flask 開發伺服器。
- `from app import app` 只會取得 WSGI application，不會執行 `app.run()`。
- `from package_name import create_app` 可由測試或父系統自行建構。

`debug=True` 只能用於本機。正式環境由 PythonAnywhere 管理伺服器，不能呼叫 `app.run()`。

### 3.3 所有網址都用 `url_for()`

模板必須這樣寫：

```html
<link rel="stylesheet" href="{{ url_for('static', filename='site.css') }}">
<a href="{{ url_for('home') }}">Home</a>
<form method="post" action="{{ url_for('logout') }}">
```

後端 redirect 也一樣：

```python
return redirect(url_for("home"))
```

不要把 `/static/site.css`、`/home` 寫死。使用 `url_for()`，當 application 被掛載在 `/iems` 時，WSGI 提供的 `SCRIPT_NAME` 才能讓 Flask 產生 `/iems/home` 等正確網址。

注意：HTML 與 redirect 使用 `url_for()` 並不會自動改寫 API 用戶端寫死的 URL；API 文件仍須清楚標示實際 base URL。

### 3.4 獨立 Session Cookie

多個 Flask 站台共用同一網域時，cookie 名稱不要都使用預設值：

```python
app.config["SESSION_COOKIE_NAME"] = "my_site_session"
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
```

若正式站只走 HTTPS，再設定：

```python
app.config["SESSION_COOKIE_SECURE"] = True
```

這可避免掛載站台覆蓋父系統的登入 Session。

## 4. 畫面與互動的設計方法

IEMS 的 UI 是典型後台系統：固定頁首、左側功能選單、右側工作區。設計時可以沿用以下原則。

### 4.1 Base Template

`base.html` 只負責全站框架：

- `<head>`、CSS 和預設標題。
- 使用者資訊、登出按鈕。
- 導覽列及 active 狀態。
- Flash message 顯示區。
- `{% block content %}` 頁面插槽。

功能頁只需繼承：

```jinja2
{% extends "base.html" %}

{% block title %}Orders{% endblock %}

{% block content %}
  <h1>Orders</h1>
{% endblock %}
```

### 4.2 共用資料由 Context Processor 注入

版本、登入者、語言等每頁都使用的資料，不要每條 route 重複傳入：

```python
@app.context_processor
def inject_layout_data():
    return {
        "app_version": APP_VERSION,
        "current_user": session.get("display_name"),
    }
```

### 4.3 CSS 建立視覺系統，而不是逐頁堆樣式

建議先定義：

- 顏色變數：品牌色、資訊、成功、警告、錯誤。
- 版面元件：topbar、sidebar、workspace、section。
- 資料元件：table、field grid、status badge、alert。
- 操作元件：primary、secondary、danger button。
- 狀態 class：`.pending`、`.approved`、`.rejected`、`.invalid`。
- RWD breakpoint：桌機資料表與手機版的顯示策略。

頁面顯示狀態應由後端資料轉換成明確 class，而不是在 HTML 裡複製大量 inline style。

### 4.4 Route、驗證與資料庫的分工

每個請求建議依此順序處理：

```text
Request
  → 驗證身份或 API key
  → 驗證並正規化輸入
  → 執行 service / business rule
  → 寫入 transaction
  → HTML：flash + redirect（POST/Redirect/GET）
    或 API：回傳一致的 JSON + HTTP status
```

IEMS API 使用 API key、idempotency key 與 correlation ID，這是整合型網站值得保留的做法：

- API key：呼叫端認證。
- Idempotency key：重送相同請求不重複建立資料。
- Correlation ID：跨系統追蹤同一次流程。
- Payload hash：相同 idempotency key 卻不同內容時可拒絕，避免資料歧義。
- Pull 與 ACK 分開：只有接收端成功提交後才停止提供同步資料。

## 5. 新網站建議的標準目錄

小網站可以沿用 IEMS 單檔模式；預期會持續擴充時，建議從一開始採用：

```text
my_site/
├─ __init__.py
├─ app.py                       # create_app 與 app 匯出
├─ config.py                    # 設定類別或讀取環境變數
├─ db.py                        # connect、teardown、migration/init
├─ auth.py                      # 登入與授權
├─ routes/
│  ├─ web.py                    # HTML routes
│  └─ api.py                    # /api/v1 routes
├─ services/                    # 商業邏輯，不依賴 request/template
├─ templates/
│  ├─ base.html
│  ├─ errors/
│  └─ ...
├─ static/
│  ├─ css/site.css
│  ├─ js/site.js
│  └─ images/
├─ instance/                    # DB、執行期檔案；加入 .gitignore
├─ tests/
├─ requirements.txt
├─ .env.example                 # 只放變數名稱與假值
├─ .gitignore
└─ README.md
```

路由多時應使用 Blueprint，避免所有 endpoint 擠在同一檔案。掛載子路徑仍由 WSGI dispatcher 處理；Blueprint 的 `url_prefix` 是 application 內部模組前綴，兩者用途不同。

## 6. 設定與秘密資料

秘密資料不得寫死在 Git 中。至少使用：

```python
import os

app.config.from_mapping(
    SECRET_KEY=os.environ.get("MY_SITE_SECRET_KEY"),
    API_KEY=os.environ.get("MY_SITE_API_KEY"),
)

if not app.config["SECRET_KEY"]:
    raise RuntimeError("MY_SITE_SECRET_KEY is required")
```

本機需要便利預設值時，只能在明確的 development mode 使用。正式環境至少要設定：

- 強隨機 `SECRET_KEY`。
- API key 或外部服務憑證。
- 資料庫路徑或連線字串。
- `SESSION_COOKIE_SECURE=True`（HTTPS）。
- 必要的 host、proxy 或 logging 設定。

正式帳號不得在 `init_db()` 自動建立固定的公開密碼。首位管理者應用一次性管理指令建立，或在首次登入後強制改密碼。

## 7. SQLite 的正確使用方式

SQLite 適合低到中等流量、寫入並發不高的網站。基本模式：

```python
from flask import current_app, g
import sqlite3


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def register_database(app):
    @app.teardown_appcontext
    def close_db(_error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()
```

規則：

- 每個 request 共用 `g.db`，結束時關閉。
- SQL 一律使用 `?` 參數，不拼接使用者輸入。
- 多步驟寫入使用 transaction；全部成功才 commit。
- DB 放在可寫且持久化的 `instance/`，不要放 `/tmp`。
- 部署前備份；schema 變更要有版本化 migration，不能永遠依靠臨時 `ALTER TABLE`。
- 高並發或多 worker 大量寫入時，改用 MySQL/PostgreSQL。

## 8. PythonAnywhere 部署

### 8.1 建立環境

在 PythonAnywhere Bash console：

```bash
cd /home/<account>/<project>
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

在 Web 頁面把 Virtualenv 指向：

```text
/home/<account>/<project>/.venv
```

實際 Python 版本必須與 virtualenv 及 Web app 選擇的版本一致。

### 8.2 方式 A：直接載入單一網站

PythonAnywhere WSGI configuration file：

```python
import sys

project_path = "/home/<account>/OutPageTest/IEMS"
if project_path not in sys.path:
    sys.path.insert(0, project_path)

from app import app as application
```

這正是 IEMS README 提供的模式。`application` 是 WSGI 平台要求的變數名。

若專案上一層本身是 Python package，較建議把 package 的父目錄加入 `sys.path`：

```python
import sys

project_root = "/home/<account>/<project-root>"
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from my_site import app as application
```

不要同時把多個含有同名 `app.py` 的目錄插到 `sys.path`，否則可能 import 到錯誤站台。

### 8.3 方式 B：由父 application 掛載多個網站

```python
from flask import Flask
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.wrappers import Response

from IEMS import create_app as create_iems_app
from another_site import create_app as create_another_app


parent_app = Flask(__name__)

application = DispatcherMiddleware(
    parent_app,
    {
        "/iems": create_iems_app(),
        "/another": create_another_app(),
    },
)
```

若父層本身沒有首頁，也可以用簡單的 404 application：

```python
application = DispatcherMiddleware(
    Response("Not Found", status=404),
    {"/iems": create_iems_app()},
)
```

子站要能正確掛載，必須符合：

- 模板、表單和 redirect 全部使用 `url_for()`。
- 不把站台根路徑寫死成 `/`。
- 靜態檔透過 Flask static endpoint 或正確配置的 static mapping。
- 每個站台使用不同 `SESSION_COOKIE_NAME`。
- 如果真的要在不同子站共享登入，必須另外設計共同 secret、cookie path、身份模型及安全邊界，不能偶然共用 cookie。

### 8.4 靜態檔與 Reload

小型網站可讓 Flask 處理 `static/`。流量增加時，可在 PythonAnywhere Web 頁面建立 static mapping，例如：

```text
URL:       /static/
Directory: /home/<account>/<project>/my_site/static/
```

若站台掛在 `/iems`，mapping 應配合實際產生的 URL（通常是 `/iems/static/`），先在瀏覽器檢查 `url_for('static', ...)` 的結果再設定。

更新程式、相依套件或環境變數後，在 PythonAnywhere Web 頁面按 Reload。不要在 WSGI 檔呼叫 `app.run()`。

### 8.5 環境變數注意事項

PythonAnywhere Web worker 不一定繼承 Bash console 的暫時 `export`。應使用平台支援的環境變數方式，或在 WSGI 設定載入受權限保護的設定；不可把 secret 提交到 repository。部署後應在 Web worker 實際確認變數存在，但 log 不可輸出 secret 值。

## 9. 登入與安全基線

IEMS 已使用 password hash、HttpOnly cookie、SameSite 及 login decorator。正式網站還應補齊：

- 所有修改資料的 HTML form 使用 CSRF protection（例如 Flask-WTF）。
- 登入與敏感 API 加 rate limiting。
- 權限檢查不只驗證「已登入」，也要驗證角色與資源所有權。
- 不接受任意外部 `next` URL，避免 open redirect。
- 上傳檔案驗證副檔名、MIME、大小及儲存路徑。
- 錯誤頁不顯示 stack trace、SQL、secret 或使用者個資。
- API 回應格式與 HTTP status 一致。
- JSON、表單、query string 全部在 server side 驗證。
- 重要操作保存 audit log，但避免記錄密碼、token 和完整敏感 payload。
- 定期備份 DB，並實際演練還原。

## 10. 測試策略

Factory 讓每個測試建立隔離 application：

```python
def setUp(self):
    self.app = create_app({
        "TESTING": True,
        "DATABASE": temporary_database_path,
        "API_KEY": "test-key",
    })
    self.client = self.app.test_client()
```

每個網站至少測試：

- 首頁與登入、登出。
- 未登入不能進入保護頁。
- 正確與錯誤輸入。
- DB commit、rollback 與唯一鍵衝突。
- API 認證、idempotency、重送和錯誤格式。
- 404、405、500 的處理。
- 在子路徑掛載後，HTML link、form action、redirect 和 static URL 都保留 prefix。

最後一項可用 `DispatcherMiddleware` 搭配 Werkzeug test client 做整合測試，不能只靠目視判斷。

## 11. 建立新網站的實作順序

1. 定義網站目的、使用者、角色、核心資料及成功條件。
2. 建立標準目錄、virtualenv、`requirements.txt` 和 `.gitignore`。
3. 寫 `create_app()`，將設定改由環境變數提供。
4. 建立 DB connection、schema migration 與 seed 策略。
5. 完成登入、權限、CSRF 和錯誤處理。
6. 建立 `base.html`、導覽、flash message 和 CSS design tokens。
7. 依功能垂直完成 route → validation → service → DB → template。
8. API 一開始就定義版本、認證、錯誤格式及 idempotency。
9. 撰寫單元與整合測試，特別測試子路徑掛載。
10. 本機以 production-like 設定 smoke test。
11. 部署到 PythonAnywhere，配置 virtualenv、WSGI、secret、static mapping。
12. Reload 後檢查登入、靜態檔、寫入、API、log 和備份。

## 12. 每次完成前的檢查表

### 架構

- [ ] 有 `create_app()`，也有 WSGI 可 import 的 `app` 或 `application`。
- [ ] `app.run()` 只在 `if __name__ == "__main__"` 裡。
- [ ] 所有內部 URL、表單 action、redirect、static path 使用 `url_for()`。
- [ ] DB 與執行期檔案放在可寫、持久化的位置。
- [ ] 大型功能已拆成 Blueprint/service，不把所有邏輯塞在 route。

### 安全

- [ ] Git 中沒有 secret、正式密碼、token 或真實資料庫。
- [ ] 密碼使用可靠 hash，不以明文儲存。
- [ ] HTML 修改操作有 CSRF；API 有適當認證。
- [ ] 有角色/資源權限，而不只是登入檢查。
- [ ] production 關閉 debug，cookie 配置符合 HTTPS。

### 品質

- [ ] 輸入驗證、錯誤訊息與 HTTP status 一致。
- [ ] POST 成功後採 POST/Redirect/GET，避免重新整理重複提交。
- [ ] 寫入使用 transaction，外部重送有 idempotency 策略。
- [ ] 測試使用隔離 DB，不碰正式資料。
- [ ] 已測直接部署與子路徑掛載。

### PythonAnywhere

- [ ] Python/virtualenv 版本一致，requirements 已安裝。
- [ ] WSGI 匯入路徑唯一且正確。
- [ ] WSGI 沒有 `app.run()`。
- [ ] Web worker 能取得必要環境變數。
- [ ] static URL/mapping、資料庫寫入權限及 Reload 均已驗證。
- [ ] 有 log 檢查、備份和還原方案。

## 13. IEMS 值得沿用與應改善之處

值得沿用：

- Factory 與現成 `app` 雙匯出。
- Jinja `url_for()`，支援掛載 prefix。
- 獨立 Session cookie。
- request-scoped SQLite connection。
- 共用 base template、context processor 和狀態化 CSS。
- API key、idempotency、correlation、payload hash、pull/ACK。
- 測試時注入暫存 DB。

新網站應改善：

- 不在 production 保留固定開發 secret、API key 或預設帳密。
- CSRF、rate limiting、角色授權及統一錯誤處理要在初期加入。
- schema 演進改用正式 migration 工具或版本化 migration script。
- `app.py` 變大後拆 Blueprint、service、repository/db 層。
- 避免 import application 時執行大量 schema migration 或昂貴初始化；將 migration/seed 改成明確部署步驟。
- 加入 logging、健康檢查、備份與掛載 prefix 的自動測試。

依照以上架構，新網站不會綁死在本機開發伺服器，也不會因為改成 PythonAnywhere 或掛到子路徑就必須重寫頁面與路由。
