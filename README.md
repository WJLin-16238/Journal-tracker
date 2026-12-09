# 期刊新文章追蹤

自動追蹤 34 本生物、微生物、害蟲與生態期刊的新文章，整理成一個網頁，手機和電腦都能看。

- 資料來源：[Crossref](https://www.crossref.org/)（所有期刊登記 DOI 的資料庫），依 ISSN 查詢，不用一本一本找 RSS 網址
- 每 6 小時自動更新一次（台灣時間約 02:17、08:17、14:17、20:17）
- 網頁功能：分類篩選、單一期刊篩選、搜尋、關鍵字標示與篩選、NEW 未讀標記、★ 收藏、可展開摘要、在網頁上新增或刪除期刊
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

## 個人化設定

網頁右上角的「⚙ 管理期刊」可以調整要看哪些期刊。設定分成兩種：

| 想做的事 | 怎麼做 | 影響範圍 | 需要權杖 |
|---|---|---|---|
| 暫時不想看某本期刊 | 在「我的期刊」取消勾選 | 只有這台裝置、這個瀏覽器 | 不用 |
| 關鍵字標示或篩選 | 在首頁關鍵字欄輸入，按「只看符合」 | 只有這台裝置 | 不用 |
| 收藏、已讀 | 按 ☆，或按「全部標為已讀」 | 只有這台裝置 | 不用 |
| 加自己想看的期刊 | 「新增期刊」搜尋名稱 → 選分類 → **加到個人清單** | 只有這台裝置 | 不用 |
| 移除個人期刊 | 「個人期刊」那一區按 ✕ 移除 | 只有這台裝置 | 不用 |
| 新增共用期刊 | 搜尋 → **加到共用清單** → 儲存到 GitHub | 網站本身（所有人看到的都會變） | 要 |
| 刪除共用期刊 | 共用清單的期刊按 ✕ 刪除 → 儲存到 GitHub | 網站本身 | 要 |

**個人期刊**：任何來看網站的人都能加，不需要 GitHub 帳號。這些期刊由瀏覽器在打開網頁時直接向 Crossref 抓最近 30 天的文章（每小時最多抓一次），第一次會慢幾秒，文章旁會標「個人」。如果之後管理者把同一本期刊加進共用清單，就會自動改用共用的資料。

「加到共用清單」按鈕只有在設定好 GitHub 權杖的瀏覽器上才會出現，所以其他人只會看到「加到個人清單」。

**綜合期刊只顯示生物相關文章**：Nature、Science、PNAS、Nature Communications、Science Advances 等「綜合」分類的期刊會刊出物理、化學、材料、AI 等文章，網頁會自動只顯示標題或摘要含生物相關詞彙（基因、細胞、微生物、昆蟲、植物、動物、生態、演化、疾病等約 150 個詞根）的文章（Cell、Current Biology、eLife、PLOS Biology 本來就全是生物，不篩）；其他分類不受影響。想調整詞彙，可以編輯 `docs/index.html` 裡的 `BIO_TERMS`；想讓其他分類也套用，就把分類名稱加進 `BIO_CATS`。

分類欄位可以從現有分類中選，也可以直接打新的名稱（例如「植物病理」），首頁就會多一個分類按鈕。

### 建立 GitHub 權杖（只有網站管理者需要，只要做一次）

修改共用清單時，網頁需要權限去修改你 repo 裡的 `journals.json`，並啟動更新。

1. GitHub 右上角頭像 → **Settings** → 左側最下方 **Developer settings**
2. **Personal access tokens** → **Fine-grained tokens** → **Generate new token**
3. 填寫：
   - Token name：隨意，例如 `journal-tracker`
   - Expiration：建議選 1 年，到期再重新建立
   - Repository access：選 **Only select repositories**，然後選你的期刊追蹤 repo
   - Permissions → Repository permissions：
     - **Contents** → Read and write
     - **Actions** → Read and write
4. 按 **Generate token**，複製以 `github_pat_` 開頭的那串字（只會顯示一次）
5. 在網址最後加上 `#admin` 打開網站（例如 `https://你的帳號.github.io/journal-tracker/#admin`）→ ⚙ 管理期刊 → 最下方「GitHub 連線設定」貼上 → 儲存設定。看到「連線成功」就完成了。
   一般訪客看不到這個設定區；設定好權杖後，你這台裝置以後不用加 `#admin` 也會看到管理功能（刪除按鈕、加到共用清單）。

repo 欄位通常會自動填好（格式是 `帳號/repo名稱`）。

**安全提醒：** 權杖存在這台裝置的瀏覽器裡，而且只能改這一個 repo。請不要在公用電腦上設定。如果擔心外洩，到 GitHub 同一個頁面把權杖刪掉即可，網頁其他功能不受影響。

### 換電腦或手機

- 個人期刊、隱藏、關鍵字、收藏、已讀：每台裝置各自記錄，不會同步。
- 共用清單：在任何一台設定好權杖的裝置上修改都可以，改完所有裝置、所有人都會看到。

## 手動編輯期刊清單（進階）

也可以直接在 GitHub 上編輯 `journals.json`，每本期刊一行：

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
