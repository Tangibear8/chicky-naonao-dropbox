# Claude + Dropbox API 使用說明

## 概述

這個 API 讓你可以存取鬧鬧的 Dropbox 檔案，包含 1541 個對話檔案和其他檔案。

**重要：** 你只需要「讀取」檔案內容，不需要「下載」。讀取後的內容會被「內化」到你的上下文中，這樣你就可以回答鬧鬧的問題了。

---

## API 基本資訊

**API 網址：** `https://5000-i9n0y5uhclebhmwv1aiqb-196fb222.sg1.manus.computer`

**可用的資料夾：**
- `對話資料夾`：1541 個 ChatGPT 對話 MD 檔案
- `鬧鬧資料夾`：其他檔案（目前是空的）

---

## API 端點

### 1. 列出所有資料夾

**端點：** `GET /folders`

**範例：**
```
GET https://5000-i9n0y5uhclebhmwv1aiqb-196fb222.sg1.manus.computer/folders
```

**回應：**
```json
{
  "success": true,
  "folders": ["對話資料夾", "鬧鬧資料夾"]
}
```

---

### 2. 列出資料夾中的檔案

**端點：** `GET /list?folder=<資料夾名稱>`

**參數：**
- `folder` (可選)：資料夾名稱。如果不指定，會列出所有資料夾的檔案。

**範例：**
```
GET https://5000-i9n0y5uhclebhmwv1aiqb-196fb222.sg1.manus.computer/list?folder=對話資料夾
```

**回應：**
```json
{
  "success": true,
  "files": {
    "對話資料夾": [
      "1_鍵盤打招呼.md",
      "2_另一個對話.md",
      ...
    ]
  }
}
```

---

### 3. 搜尋包含關鍵字的檔案

**端點：** `GET /search?keyword=<關鍵字>&folder=<資料夾名稱>`

**參數：**
- `keyword` (必填)：搜尋關鍵字
- `folder` (可選)：資料夾名稱。如果不指定，會搜尋所有資料夾。

**範例：**
```
GET https://5000-i9n0y5uhclebhmwv1aiqb-196fb222.sg1.manus.computer/search?keyword=佛牌&folder=對話資料夾
```

**回應：**
```json
{
  "success": true,
  "keyword": "佛牌",
  "folder": "對話資料夾",
  "count": 15,
  "results": [
    {
      "folder": "對話資料夾",
      "filename": "123_佛牌介紹.md",
      "preview": "...這是關於佛牌的對話..."
    },
    ...
  ]
}
```

---

### 4. 讀取指定檔案的內容

**端點：** `GET /read?filename=<檔案名稱>&folder=<資料夾名稱>`

**參數：**
- `filename` (必填)：檔案名稱
- `folder` (可選)：資料夾名稱。如果不指定，會自動搜尋所有資料夾。

**範例：**
```
GET https://5000-i9n0y5uhclebhmwv1aiqb-196fb222.sg1.manus.computer/read?filename=1345_告白小壞壞.md&folder=對話資料夾
```

**回應：**
```json
{
  "success": true,
  "filename": "1345_告白小壞壞.md",
  "folder": "對話資料夾",
  "content": "# 告白小壞壞\n\n這是對話內容..."
}
```

---

## 使用範例

### 範例 1：鬧鬧問「搜尋有佛牌關鍵字的檔案」

**你的步驟：**

1. **呼叫搜尋 API：**
   ```
   GET /search?keyword=佛牌&folder=對話資料夾
   ```

2. **取得搜尋結果：**
   ```json
   {
     "success": true,
     "count": 15,
     "results": [...]
   }
   ```

3. **讀取前幾個檔案的內容：**
   ```
   GET /read?filename=123_佛牌介紹.md&folder=對話資料夾
   ```

4. **內化內容並回答鬧鬧：**
   「我找到了 15 個提到佛牌的對話，主要討論...」

---

### 範例 2：鬧鬧問「讀取 1345_告白小壞壞.md 這個檔案」

**你的步驟：**

1. **呼叫讀取 API：**
   ```
   GET /read?filename=1345_告白小壞壞.md&folder=對話資料夾
   ```

2. **取得檔案內容：**
   ```json
   {
     "success": true,
     "content": "# 告白小壞壞\n\n..."
   }
   ```

3. **內化內容並回答鬧鬧：**
   「這個對話是關於...」

---

## 注意事項

1. **不要下載檔案：** 你只需要讀取內容，不需要下載到本地。

2. **內化內容：** 讀取後的內容應該被「內化」到你的上下文中，這樣你就可以回答問題了。

3. **資料夾名稱：** 
   - `對話資料夾`：包含 1541 個對話
   - `鬧鬧資料夾`：其他檔案（目前是空的）

4. **檔案格式：** 大部分檔案是 Markdown (.md) 格式。

5. **搜尋關鍵字：** 搜尋是不區分大小寫的。

---

## 常見問題

### Q: 我可以修改檔案嗎？
A: 目前只支援讀取，不支援寫入。

### Q: 檔案會佔用我的儲存空間嗎？
A: 不會。檔案都在 Dropbox 上，你只是讀取內容到上下文中。

### Q: 如果找不到檔案怎麼辦？
A: API 會回傳 404 錯誤，你可以告訴鬧鬧找不到該檔案。

### Q: 我可以同時讀取多個檔案嗎？
A: 可以。你可以多次呼叫 `/read` API。

---

## 技術支援

如果有任何問題，請告訴鬧鬧，她會聯絡魔術蜥（晨曦）來修復！🦎🎩
