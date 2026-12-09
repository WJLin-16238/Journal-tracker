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

**研究論文／新聞與評論兩個分頁**：新聞、評論、社論、書評、讀者投書、人物專訪、職涯文章等放在「新聞與評論」分頁。判斷方式：Nature 系列用 DOI（`10.1038/d4xxxx-` 開頭的都是這類文章）；Science、PNAS、Cell、Current Biology、PLOS Biology 則把只有 1～2 位作者的文章歸到這一類（少數 1～2 位作者的研究論文可能被分錯）。綜合期刊的新聞與評論，除了生物相關，也會保留研究職涯、讀博與博後、經費與政策、學術出版、身心健康、職場文化等議題（詞彙在 `BROAD_TERMS`）。

**主題按鈕**：分兩排，可以同時各選一個（例如 Plants + Ecology），再按一次取消，按 All 全部清除。
- 第一排是生物類群：All / Microbes / Plants / Animals / Insects & Pests（Microbes 包含細菌、病毒、真菌）。期刊本身屬於該類群的文章一定會出現（微生物期刊 → Microbes、New Phytologist → Plants、害蟲期刊 → Insects & Pests）；其他期刊看標題或摘要有沒有相關字。
- 第二排是學科：Ecology / Evolutionary Biology / Molecular Biology / Physiology / Behaviour / Reviews。Reviews 包含綜述期刊（分類「綜述」：Annual Review of Entomology、Current Opinion in Insect Science、Trends in Ecology & Evolution）的所有文章，以及標題明確是綜述的文章（例如「…: a review」、systematic review、meta-analysis）。綜述期刊也仍會出現在對應的主題（例如 Current Opinion in Insect Science 也在 Insects & Pests）。生態類期刊的文章一定在 Ecology；其他判斷方式是「標題提到」或「摘要中出現至少兩個不同的相關字」，避免只是順帶提一下就被歸類。
- 詞彙在 `docs/index.html` 的 `TOPICS`（類群）和 `THEMES`（學科）。

**★ Saved 分頁**：按文章右上角的 ☆ 收藏，收藏的文章都在這個分頁，不受時間範圍限制。

**每日摘要列**：每個日期標題下方會列出當天各期刊的新文章數，例如 `Nature (1) · GCB (3)`，點期刊名稱就只看那本期刊。縮寫對照在 `docs/index.html` 的 `ABBR`，沒有縮寫的期刊會顯示全名。

**介面語言**：網站介面為英文；期刊分類在 `journals.json` 裡仍用中文名稱，畫面上自動顯示英文（對照表在 `CAT_LABEL`）。

**搜尋方式**：搜尋框和關鍵字都是「整個字」比對，`ant` 只會找到 ant / ants，不會找到 dominant、plant、antibiotic。字尾加 `*` 可以找所有以它開頭的字，例如 `microb*` 會找到 microbe、microbial、microbiome。多個字會當成片語，例如 `biological control`（也會找到 biological-control）。

**追蹤關鍵字與提醒**（每個人各自存在自己的瀏覽器，不會同步、別人也看不到）：
- **追蹤關鍵字**（關鍵字欄，用逗號分隔）：會在標題和摘要中以黃色標示；按「Matches only」只看含有這些字的文章；每次回到網站時，上方的 🔔 提醒會列出「上次來訪之後」新出現、提到這些字的文章，點詞就只看那些新文章。欄位旁的 ⓘ 有給使用者看的說明。
- **最近搜尋**（Recent searches）：在搜尋框按 Enter 或停止打字約 2.5 秒會自動記下，最多 15 筆，只用來快速重新搜尋，**不會**提醒。按 ＋ 可以把它加進追蹤關鍵字，已追蹤的會顯示 ✓。
- 離開網站超過 30 分鐘再回來，才算新的一次來訪。
- 限制：只有打開網站時才會提醒，沒有手機推播或 email。

**備份到 LINE（⤓ Back up）**：每個人的設定只存在自己的瀏覽器，可能因為清除瀏覽資料、Safari 約 7 天沒開網站等原因消失。按右上角「⤓ Back up」可以把追蹤關鍵字、收藏的文章、自己加的期刊、隱藏的期刊、最近搜尋打包成一個連結：
- 「Send to LINE」會打開 LINE 的分享畫面，建議傳到自己的 Keep 筆記；「Copy link」則是複製連結，自己貼到任何地方。
- 之後在任何裝置點這個連結，網站會詢問是否還原；還原是「合併」，不會刪掉現有的資料。
- 資料直接壓縮在連結裡（`#restore=` 後面那段只留在瀏覽器，不會傳到 GitHub 或任何伺服器）。GitHub 權杖不會被放進備份。
- 設定有變動、而且超過 7 天沒備份時，「Back up」按鈕旁會出現紅點提醒。
- 收藏很多文章時，為了符合 LINE 訊息 5000 字的上限，會自動縮短文章標題。

**Daily / Weekly**：在 All 的期刊總覽畫面，右側可以切換「Daily」（每天各期刊的新文章數）和「Weekly」（每週一到週日的統整）。

**NEW 標記**：上次來訪之後才出現的文章會標 NEW（第一次來訪時，標示最近 24 小時內的文章）。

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
