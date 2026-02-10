// API 基本網址
const API_BASE_URL = 'https://5000-i9n0y5uhclebhmwv1aiqb-196fb222.sg1.manus.computer';

// 小雞蜥蜴動畫
function createJumpingLizards() {
    const container = document.getElementById('lizardContainer');
    const chickyImages = ['chicky1.png', 'chicky2.png', 'chicky1.png'];
    
    chickyImages.forEach((imageSrc, index) => {
        const lizard = document.createElement('img');
        lizard.src = imageSrc;
        lizard.className = 'jumping-lizard';
        lizard.style.left = `${15 + index * 35}%`;
        lizard.style.top = `${30 + index * 15}%`;
        lizard.style.animationDelay = `${index * 0.4}s`;
        container.appendChild(lizard);
    });
}

// 點擊搜尋時讓蜥蜴跳一下
function makeLizardsJump() {
    const lizards = document.querySelectorAll('.jumping-lizard');
    lizards.forEach(lizard => {
        lizard.classList.add('jump-once');
        setTimeout(() => {
            lizard.classList.remove('jump-once');
        }, 600);
    });
}

// 初始化蜥蜴
createJumpingLizards();

// DOM 元素
const searchBtn = document.getElementById('searchBtn');
const keywordInput = document.getElementById('keyword');
const resultsSection = document.getElementById('resultsSection');
const resultsDiv = document.getElementById('results');

// 搜尋按鈕點擊事件
searchBtn.addEventListener('click', async () => {
    // 讓蜥蜴跳一下
    makeLizardsJump();
    const folder = document.querySelector('input[name="folder"]:checked').value;
    const searchType = document.querySelector('input[name="searchType"]:checked').value;
    const keyword = keywordInput.value.trim();
    
    // 驗證輸入
    if (searchType === 'keyword' && !keyword) {
        alert('請輸入關鍵字！');
        return;
    }
    
    if (searchType === 'read' && !keyword) {
        alert('請輸入檔案名稱！');
        return;
    }
    
    // 顯示載入中
    resultsSection.style.display = 'block';
    resultsDiv.innerHTML = '<div class="loading">🔍 搜尋中...</div>';
    
    try {
        let data;
        
        if (searchType === 'keyword') {
            // 關鍵字搜尋
            data = await searchKeyword(keyword, folder);
            displaySearchResults(data);
        } else if (searchType === 'list') {
            // 列出所有檔案
            data = await listFiles(folder);
            displayFileList(data);
        } else if (searchType === 'read') {
            // 讀取特定檔案
            data = await readFile(keyword, folder);
            displayFileContent(data);
        }
    } catch (error) {
        resultsDiv.innerHTML = `<div class="error">❌ 錯誤：${error.message}</div>`;
    }
});

// 搜尋關鍵字
async function searchKeyword(keyword, folder) {
    const url = `${API_BASE_URL}/search?keyword=${encodeURIComponent(keyword)}${folder ? '&folder=' + encodeURIComponent(folder) : ''}`;
    const response = await fetch(url);
    if (!response.ok) throw new Error('搜尋失敗');
    return await response.json();
}

// 列出檔案
async function listFiles(folder) {
    const url = `${API_BASE_URL}/list${folder ? '?folder=' + encodeURIComponent(folder) : ''}`;
    const response = await fetch(url);
    if (!response.ok) throw new Error('列出檔案失敗');
    return await response.json();
}

// 讀取檔案
async function readFile(filename, folder) {
    const url = `${API_BASE_URL}/read?filename=${encodeURIComponent(filename)}${folder ? '&folder=' + encodeURIComponent(folder) : ''}`;
    const response = await fetch(url);
    if (!response.ok) throw new Error('讀取檔案失敗');
    return await response.json();
}

// 顯示搜尋結果
function displaySearchResults(data) {
    if (!data.success) {
        resultsDiv.innerHTML = `<div class="error">❌ ${data.error}</div>`;
        return;
    }
    
    if (data.count === 0) {
        resultsDiv.innerHTML = '<div class="loading">😢 找不到符合的檔案</div>';
        return;
    }
    
    let html = `<h3>找到 ${data.count} 個符合的檔案：</h3>`;
    
    data.results.forEach((result, index) => {
        html += `
            <div class="result-item">
                <h3>${index + 1}. ${result.filename}</h3>
                <span class="folder-tag">${result.folder}</span>
                <div class="preview">${result.preview}</div>
                <button class="btn-read" data-filename="${result.filename}" data-folder="${result.folder}">📖 讀取完整內容</button>
            </div>
        `;
    });
    
    resultsDiv.innerHTML = html;
    
    // 為讀取按鈕添加事件監聽器
    document.querySelectorAll('.btn-read').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            const filename = e.target.dataset.filename;
            const folder = e.target.dataset.folder;
            
            resultsDiv.innerHTML = '<div class="loading">📖 讀取中...</div>';
            
            try {
                const data = await readFile(filename, folder);
                displayFileContent(data);
            } catch (error) {
                resultsDiv.innerHTML = `<div class="error">❌ 錯誤：${error.message}</div>`;
            }
        });
    });
}

// 顯示檔案列表
function displayFileList(data) {
    if (!data.success) {
        resultsDiv.innerHTML = `<div class="error">❌ ${data.error}</div>`;
        return;
    }
    
    let html = '';
    let totalCount = 0;
    
    for (const [folderName, files] of Object.entries(data.files)) {
        totalCount += files.length;
        html += `<h3>📁 ${folderName} (${files.length} 個檔案)</h3>`;
        html += '<div class="file-list">';
        
        files.forEach((filename, index) => {
            html += `
                <div class="result-item">
                    <h3>${index + 1}. ${filename}</h3>
                    <span class="folder-tag">${folderName}</span>
                    <button class="btn-read" data-filename="${filename}" data-folder="${folderName}">📖 讀取內容</button>
                </div>
            `;
        });
        
        html += '</div>';
    }
    
    resultsDiv.innerHTML = `<h3>共 ${totalCount} 個檔案：</h3>` + html;
    
    // 為讀取按鈕添加事件監聽器
    document.querySelectorAll('.btn-read').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            const filename = e.target.dataset.filename;
            const folder = e.target.dataset.folder;
            
            resultsDiv.innerHTML = '<div class="loading">📖 讀取中...</div>';
            
            try {
                const data = await readFile(filename, folder);
                displayFileContent(data);
            } catch (error) {
                resultsDiv.innerHTML = `<div class="error">❌ 錯誤：${error.message}</div>`;
            }
        });
    });
}

// 顯示檔案內容
function displayFileContent(data) {
    if (!data.success) {
        resultsDiv.innerHTML = `<div class="error">❌ ${data.error}</div>`;
        return;
    }
    
    const html = `
        <div class="result-item">
            <h3>📄 ${data.filename}</h3>
            <span class="folder-tag">${data.folder}</span>
            <div class="preview">${data.content}</div>
            <button class="btn-back">⬅️ 返回</button>
        </div>
    `;
    
    resultsDiv.innerHTML = html;
    
    // 返回按鈕
    document.querySelector('.btn-back').addEventListener('click', () => {
        resultsSection.style.display = 'none';
    });
}

// 搜尋類型改變時的處理
document.querySelectorAll('input[name="searchType"]').forEach(radio => {
    radio.addEventListener('change', (e) => {
        const searchType = e.target.value;
        const keywordSection = document.getElementById('keywordSection');
        const keywordInput = document.getElementById('keyword');
        
        if (searchType === 'list') {
            keywordSection.style.display = 'none';
        } else {
            keywordSection.style.display = 'block';
            if (searchType === 'keyword') {
                keywordInput.placeholder = '例如：佛牌、吃蟑螂';
            } else if (searchType === 'read') {
                keywordInput.placeholder = '例如：1345_告白小壞壞.md';
            }
        }
    });
});

// 添加按鈕樣式
const style = document.createElement('style');
style.textContent = `
    .btn-read, .btn-back {
        margin-top: 10px;
        padding: 10px 20px;
        background: #667eea;
        color: white;
        border: none;
        border-radius: 5px;
        cursor: pointer;
        font-size: 1em;
        transition: all 0.3s;
    }
    
    .btn-read:hover, .btn-back:hover {
        background: #764ba2;
        transform: translateY(-2px);
    }
    
    .file-list {
        margin-bottom: 20px;
    }
`;
document.head.appendChild(style);
