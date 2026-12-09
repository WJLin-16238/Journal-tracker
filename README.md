# 期刊新文章追蹤

自動追蹤 34 本生物、微生物、害蟲與生態期刊的新文章，整理成一個網頁，手機和電腦都能看。

- 資料來源：[Crossref](https://www.crossref.org/)（所有期刊登記 DOI 的資料庫），依 ISSN 查詢，不用一本一本找 RSS 網址
- 每 6 小時自動更新一次（台灣時間約 02:17、08:17、14:17、20:17）
- 網頁功能：分類篩選、單一期刊篩選、搜尋、關鍵字標示與篩選、NEW 未讀標記、★ 收藏、可展開摘要
- 完全免費：用 GitHub Actions 更新資料、GitHub Pages 放網頁

## 架設步驟（約 10 分鐘，只需要一個 GitHub 帳號）

1. **建立 repository**
   到 GitHub 按右上角「+」→「New repository」，名稱例如 `journal-tracker`，選 **Public**，按「Create repository」。
   （GitHub Pages 對免費帳號只開放 Public repo。）

2. **上傳檔案**
   在新 repo 頁面點「uploading an existing file」，把解壓縮後資料夾裡的**所有內容**拖進去（包含 `.github` 資料夾），按「Commit changes」。
   如果拖曳時 `.github` 資料夾沒上傳到（有些系統會隱藏點開頭的資料夾），可以按「Add file」→「Create new file」，檔名輸入 `.github/workflows/update.yml`，再把該檔內容貼上。

3. **允許 Actions 寫入**
   Settings → Actions → General → 最下方「Workflow permissions」選 **Read and write permissions** → Save。

4. **開啟網頁**
   Settings → Pages → Source 選「Deploy from a branch」，Branch 選 `main`、資料夾選 `/docs` → Save。

5. **第一次抓資料**
   上方「Actions」分頁 → 左側「Update journal articles」→ 右側「Run workflow」。
   第一次會抓過去 30 天的文章，大約需要幾分鐘。

6. **打開網站**
   網址是 `https://你的帳號.github.io/journal-tracker/`（Settings → Pages 頁面上會顯示）。可以加到手機主畫面當成 App 使用。

（選用）到 Settings → Secrets and variables → Actions → Variables，新增 `CROSSREF_MAILTO`，值填你的 email。Crossref 對附上 email 的請求比較穩定。

## 增減期刊

編輯 `journals.json`，每本期刊一行：

```json
{"name": "Journal of Applied Ecology", "category": "生態", "issn": ["1365-2664", "0021-8901"]}
```

- `issn` 可以放多個（電子版和印刷版），程式會依序嘗試
- `category` 可以自訂，網頁上的分類按鈕會自動跟著變
- ISSN 可在期刊官網或 [portal.issn.org](https://portal.issn.org/) 查到

其他設定：
- `lookback_days`：第一次執行往回抓幾天（預設 30）
- `keep_days`：文章保留幾天（預設 90）
- `keywords`：網頁上預設的關鍵字，例如 `["insecticide", "microbiome"]`（網頁上也可以直接改）

## 檢查是否正常

每次執行後，到 Actions 點進最新一次的紀錄，可以看到每本期刊抓到幾篇。標示 `[ERR]` 的期刊代表 ISSN 查不到，請修正 `journals.json`。網頁最下方也會列出失敗的期刊。

ISSN 是我依記憶整理的，第一次執行後請看一下是否全部成功。

## 注意事項

- Crossref 的資料通常在文章上線當天到一兩天內出現，偶爾會比期刊官網慢一點。
- Nature、Science 會把新聞、評論等短文也登記為文章，所以會一起出現。勘誤、撤稿這類標題已經自動濾掉。
- 「已讀」和「收藏」存在你的瀏覽器裡，不同裝置之間不會同步。
- 如果 repo 長時間沒有任何活動，GitHub 可能會暫停排程。屆時到 Actions 頁面按「Enable workflow」即可恢復。
