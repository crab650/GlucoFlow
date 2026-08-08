# Flask `SECRET_KEY` 與 GlucoFlow 部署說明

## 1. `SECRET_KEY` 是什麼？

`SECRET_KEY` 是 Flask 伺服器內部使用的秘密簽章金鑰。它不是使用者登入密碼、API key，也不是資料庫密碼。

Flask 會使用它確認瀏覽器送回的 Session Cookie 是否由網站簽發，以及內容是否遭到修改。只要網站使用 Session、登入狀態、Flash message 或 CSRF protection，正式環境就必須提供一組不可預測的密鑰。

## 2. GlucoFlow 為什麼需要？

GlucoFlow 使用以下功能：

- 登入及登出狀態。
- `session` 保存使用者 ID 與顯示名稱。
- Flash message 顯示儲存成功或輸入錯誤。
- CSRF token 保護資料修改表單。

如果沒有 `SECRET_KEY`，Flask 無法安全地簽署 Session，這些功能便不能安全運作。因此 GlucoFlow 在 production 模式發現沒有密鑰時會直接停止啟動，並顯示：

```text
RuntimeError: GLUCOFLOW_SECRET_KEY is required in production
```

這是安全檢查，不是程式損壞。

## 3. 為什麼另一個 Flask 網站可能不需要？

只有公開頁面、靜態檔案或無狀態 JSON API 的網站，即使建立了：

```python
app = Flask(__name__)
```

只要沒有使用 `session`、`flash`、Flask-WTF 或其他需要簽章的功能，通常可以在未設定 `SECRET_KEY` 的情況下執行。

這不代表所有 Flask 網站都不需要密鑰，而是該網站目前沒有使用依賴密鑰的功能。未來若加入登入或 Session，也應補上獨立密鑰。

## 4. 如何產生安全密鑰？

在 PythonAnywhere Bash Console 或本機終端機執行：

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

它會產生 64 個十六進位字元。每次執行結果都不同。

不要使用姓名、生日、網站名稱或容易猜到的句子，也不要讓不同網站共用同一組密鑰。

## 5. PythonAnywhere 如何設定？

開啟 PythonAnywhere 的 WSGI configuration file，在匯入 `flask_app` 前設定：

```python
import os
import sys

os.environ["GLUCOFLOW_SECRET_KEY"] = "貼上自行產生的隨機密鑰"
os.environ["GLUCOFLOW_ENV"] = "production"
os.environ["GLUCOFLOW_DATABASE"] = (
    "/home/mamahow/ai_server/GlucoFlow/instance/glucoflow.sqlite3"
)
os.environ["GLUCOFLOW_SECURE_COOKIE"] = "1"

project_home = "/home/mamahow/ai_server"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from flask_app import application
```

設定順序很重要：環境變數必須在 `from flask_app import application` 之前建立，因為 Python 在 import GlucoFlow 時就會讀取設定。

修改後要到 PythonAnywhere 的 Web 頁面按 **Reload**。

## 6. 會影響同一個 Dispatcher 內的其他網站嗎？

不會。環境變數名稱是：

```text
GLUCOFLOW_SECRET_KEY
```

只有 GlucoFlow 主動讀取這個名稱。原本的主網站、ERP、問卷與 HoaNguVN 不會自動把它當成自己的 Flask `SECRET_KEY`。

不過這些網站共用同一個外層 WSGI application。如果其中一個 application 在 import 時發生錯誤，整個 WSGI 載入可能失敗，因此更新前應保留舊 WSGI 設定，以便需要時快速還原。

## 7. 密鑰可以公開嗎？

不可以。以下位置都不應保存真正密鑰：

- GitHub 或其他公開 repository。
- `.env.example`。
- README 或部署教學。
- 公開聊天、截圖及 log。
- 前端 HTML、CSS 或 JavaScript。

密鑰只能存在伺服器的受保護設定中。程式庫只保留環境變數名稱，不保存實際值。

## 8. 更換密鑰會發生什麼？

更換密鑰不會刪除帳號、血糖紀錄或 SQLite 資料，但舊 Session Cookie 將無法通過簽章驗證，所有已登入使用者需要重新登入。

更換方式：

1. 重新產生一組密鑰。
2. 更新 WSGI configuration file 的 `GLUCOFLOW_SECRET_KEY`。
3. 儲存後按 Reload。
4. 重新登入並測試資料讀寫。

如果密鑰曾出現在公開 repository、公開訊息或可能被其他人取得，應立即更換。

## 9. 常見問題

### 出現 `GLUCOFLOW_SECRET_KEY is required in production`

代表環境變數沒有設定，或設定程式寫在 import 之後。把設定移到：

```python
from flask_app import application
```

之前，再 Reload。

### Reload 後所有人都被登出

通常是密鑰被更換。這是預期行為，資料庫資料不會消失。

### 可以每次啟動時自動產生嗎？

不建議。如果每次 worker 重啟都產生新密鑰，已簽發的 Session 會立即失效，造成使用者反覆被登出。正式密鑰應固定保存於伺服器設定，只有在輪替或疑似外洩時更換。

### 可以把所有網站設成同一組密鑰嗎？

不建議。每個網站應使用獨立密鑰與獨立 Session Cookie 名稱，避免一個網站的密鑰外洩後影響其他網站。

