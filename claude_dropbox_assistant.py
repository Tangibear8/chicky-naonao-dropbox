#!/usr/bin/env python3
"""
Claude + Dropbox 助手（多資料夾版本）
讓 Claude 可以直接從多個 Dropbox 資料夾讀取檔案
支援關鍵字搜尋和指定檔案讀取
"""

import os
import json
import requests
import anthropic
from typing import List, Dict, Optional
import re

class ClaudeDropboxAssistant:
    def __init__(self, config_path: str = "config.json"):
        """
        初始化助手
        
        Args:
            config_path: 設定檔路徑
        """
        # 載入設定檔
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        self.claude_client = anthropic.Anthropic(api_key=config['claude_api_key'])
        self.folders = config['folders']  # 資料夾名稱 -> Dropbox 連結
        self.file_cache = {}  # 資料夾名稱 -> {檔案名稱 -> 檔案內容}
        
        print(f"已載入 {len(self.folders)} 個資料夾：")
        for folder_name in self.folders.keys():
            print(f"  - {folder_name}")
        
    def _get_dropbox_direct_link(self, share_url: str) -> str:
        """
        將 Dropbox 分享連結轉換為直接下載連結
        
        Args:
            share_url: Dropbox 分享連結
            
        Returns:
            直接下載連結
        """
        if 'dl=0' in share_url:
            return share_url.replace('dl=0', 'dl=1')
        elif 'dl=1' not in share_url:
            separator = '&' if '?' in share_url else '?'
            return f"{share_url}{separator}dl=1"
        return share_url
    
    def download_folder_as_zip(self, folder_url: str) -> bytes:
        """
        下載整個 Dropbox 資料夾為 ZIP
        
        Args:
            folder_url: Dropbox 資料夾連結
            
        Returns:
            ZIP 檔案內容（bytes）
        """
        direct_link = self._get_dropbox_direct_link(folder_url)
        print(f"正在從 Dropbox 下載資料夾...")
        
        response = requests.get(direct_link, stream=True)
        response.raise_for_status()
        
        print(f"下載完成！檔案大小：{len(response.content) / 1024 / 1024:.2f} MB")
        return response.content
    
    def extract_zip_to_memory(self, zip_content: bytes) -> Dict[str, str]:
        """
        將 ZIP 內容解壓縮到記憶體
        
        Args:
            zip_content: ZIP 檔案內容
            
        Returns:
            檔案名稱 -> 檔案內容的字典
        """
        import zipfile
        import io
        
        files = {}
        
        print("正在解壓縮檔案...")
        with zipfile.ZipFile(io.BytesIO(zip_content)) as zip_file:
            for file_info in zip_file.filelist:
                # 處理所有文字檔案（.md, .txt, .json 等）
                if not file_info.is_dir():
                    try:
                        content = zip_file.read(file_info.filename).decode('utf-8', errors='ignore')
                        # 只保留檔案名稱，不要路徑
                        filename = os.path.basename(file_info.filename)
                        if filename:  # 排除空檔名
                            files[filename] = content
                    except Exception as e:
                        print(f"無法讀取檔案 {file_info.filename}: {e}")
        
        print(f"解壓縮完成！共 {len(files)} 個檔案")
        return files
    
    def load_folder(self, folder_name: str):
        """
        載入指定資料夾的所有檔案到記憶體
        
        Args:
            folder_name: 資料夾名稱
        """
        if folder_name not in self.file_cache:
            if folder_name not in self.folders:
                print(f"找不到資料夾：{folder_name}")
                print(f"可用的資料夾：{', '.join(self.folders.keys())}")
                return
            
            print(f"\n正在載入資料夾：{folder_name}")
            folder_url = self.folders[folder_name]
            zip_content = self.download_folder_as_zip(folder_url)
            self.file_cache[folder_name] = self.extract_zip_to_memory(zip_content)
    
    def load_all_folders(self):
        """
        載入所有資料夾
        """
        for folder_name in self.folders.keys():
            self.load_folder(folder_name)
    
    def search_files_by_keyword(self, keyword: str, folder_name: Optional[str] = None) -> List[Dict[str, str]]:
        """
        搜尋包含關鍵字的檔案
        
        Args:
            keyword: 搜尋關鍵字
            folder_name: 資料夾名稱（如果為 None 則搜尋所有資料夾）
            
        Returns:
            符合的檔案列表，每個元素包含 folder, filename 和 preview
        """
        results = []
        keyword_lower = keyword.lower()
        
        # 決定要搜尋哪些資料夾
        if folder_name:
            if folder_name not in self.folders:
                print(f"找不到資料夾：{folder_name}")
                return results
            folders_to_search = [folder_name]
        else:
            folders_to_search = list(self.folders.keys())
        
        print(f"正在搜尋包含「{keyword}」的檔案...")
        
        for fname in folders_to_search:
            self.load_folder(fname)
            
            if fname not in self.file_cache:
                continue
            
            for filename, content in self.file_cache[fname].items():
                if keyword_lower in content.lower():
                    # 找到關鍵字所在的位置，提取上下文
                    match = re.search(f'.{{0,100}}{re.escape(keyword)}.{{0,100}}', content, re.IGNORECASE)
                    preview = match.group(0) if match else content[:200]
                    
                    results.append({
                        'folder': fname,
                        'filename': filename,
                        'preview': preview.strip()
                    })
        
        print(f"找到 {len(results)} 個符合的檔案")
        return results
    
    def read_file(self, filename: str, folder_name: Optional[str] = None) -> Optional[str]:
        """
        讀取指定檔案的內容
        
        Args:
            filename: 檔案名稱
            folder_name: 資料夾名稱（如果為 None 則搜尋所有資料夾）
            
        Returns:
            檔案內容，如果檔案不存在則返回 None
        """
        # 決定要搜尋哪些資料夾
        if folder_name:
            if folder_name not in self.folders:
                print(f"找不到資料夾：{folder_name}")
                return None
            folders_to_search = [folder_name]
        else:
            folders_to_search = list(self.folders.keys())
        
        for fname in folders_to_search:
            self.load_folder(fname)
            
            if fname in self.file_cache and filename in self.file_cache[fname]:
                print(f"在資料夾「{fname}」找到檔案：{filename}")
                return self.file_cache[fname][filename]
        
        print(f"找不到檔案：{filename}")
        return None
    
    def list_files(self, folder_name: Optional[str] = None) -> Dict[str, List[str]]:
        """
        列出檔案
        
        Args:
            folder_name: 資料夾名稱（如果為 None 則列出所有資料夾）
            
        Returns:
            資料夾名稱 -> 檔案列表的字典
        """
        result = {}
        
        if folder_name:
            if folder_name not in self.folders:
                print(f"找不到資料夾：{folder_name}")
                return result
            folders_to_list = [folder_name]
        else:
            folders_to_list = list(self.folders.keys())
        
        for fname in folders_to_list:
            self.load_folder(fname)
            if fname in self.file_cache:
                result[fname] = sorted(self.file_cache[fname].keys())
        
        return result
    
    def ask_claude(self, prompt: str, context: str = "") -> str:
        """
        詢問 Claude
        
        Args:
            prompt: 使用者的問題
            context: 上下文（檔案內容等）
            
        Returns:
            Claude 的回應
        """
        full_prompt = prompt
        if context:
            full_prompt = f"以下是檔案內容：\n\n{context}\n\n{prompt}"
        
        print("正在詢問 Claude...")
        
        message = self.claude_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            messages=[
                {"role": "user", "content": full_prompt}
            ]
        )
        
        return message.content[0].text
    
    def search_and_ask(self, keyword: str, question: str, folder_name: Optional[str] = None) -> str:
        """
        搜尋關鍵字並詢問 Claude
        
        Args:
            keyword: 搜尋關鍵字
            question: 要問 Claude 的問題
            folder_name: 資料夾名稱（如果為 None 則搜尋所有資料夾）
            
        Returns:
            Claude 的回應
        """
        results = self.search_files_by_keyword(keyword, folder_name)
        
        if not results:
            folder_str = f"資料夾「{folder_name}」" if folder_name else "所有資料夾"
            return f"在{folder_str}找不到包含「{keyword}」的檔案。"
        
        # 將所有符合的檔案內容合併
        context_parts = []
        for r in results[:5]:  # 最多取前 5 個檔案
            content = self.read_file(r['filename'], r['folder'])
            if content:
                context_parts.append(f"資料夾：{r['folder']}\n檔案：{r['filename']}\n\n{content}")
        
        context = "\n\n---\n\n".join(context_parts)
        
        return self.ask_claude(question, context)
    
    def read_and_ask(self, filename: str, question: str, folder_name: Optional[str] = None) -> str:
        """
        讀取指定檔案並詢問 Claude
        
        Args:
            filename: 檔案名稱
            question: 要問 Claude 的問題
            folder_name: 資料夾名稱（如果為 None 則搜尋所有資料夾）
            
        Returns:
            Claude 的回應
        """
        content = self.read_file(filename, folder_name)
        
        if not content:
            return f"找不到檔案：{filename}"
        
        return self.ask_claude(question, content)


def main():
    """
    主程式 - CLI 介面
    """
    assistant = ClaudeDropboxAssistant("config.json")
    
    print("=" * 60)
    print("Claude + Dropbox 助手（多資料夾版本）")
    print("=" * 60)
    print()
    
    while True:
        print("\n請選擇功能：")
        print("1. 搜尋關鍵字")
        print("2. 讀取指定檔案")
        print("3. 搜尋關鍵字並詢問 Claude")
        print("4. 讀取檔案並詢問 Claude")
        print("5. 列出所有檔案")
        print("0. 離開")
        print()
        
        choice = input("請輸入選項 (0-5): ").strip()
        
        if choice == "0":
            print("再見！")
            break
        
        elif choice in ["1", "3"]:
            # 選擇資料夾
            print("\n可用的資料夾：")
            folder_list = list(assistant.folders.keys())
            for i, fname in enumerate(folder_list, 1):
                print(f"{i}. {fname}")
            print("0. 所有資料夾")
            
            folder_choice = input("\n請選擇資料夾 (0 = 所有): ").strip()
            folder_name = None
            if folder_choice.isdigit() and 1 <= int(folder_choice) <= len(folder_list):
                folder_name = folder_list[int(folder_choice) - 1]
            
            keyword = input("請輸入搜尋關鍵字: ").strip()
            
            if choice == "1":
                results = assistant.search_files_by_keyword(keyword, folder_name)
                
                if results:
                    print(f"\n找到 {len(results)} 個符合的檔案：")
                    for i, result in enumerate(results, 1):
                        print(f"\n{i}. [{result['folder']}] {result['filename']}")
                        print(f"   預覽：{result['preview'][:100]}...")
                else:
                    print("找不到符合的檔案。")
            
            else:  # choice == "3"
                question = input("請輸入要問 Claude 的問題: ").strip()
                response = assistant.search_and_ask(keyword, question, folder_name)
                print(f"\nClaude 的回應：\n")
                print(response)
        
        elif choice in ["2", "4"]:
            # 選擇資料夾
            print("\n可用的資料夾：")
            folder_list = list(assistant.folders.keys())
            for i, fname in enumerate(folder_list, 1):
                print(f"{i}. {fname}")
            print("0. 所有資料夾")
            
            folder_choice = input("\n請選擇資料夾 (0 = 所有): ").strip()
            folder_name = None
            if folder_choice.isdigit() and 1 <= int(folder_choice) <= len(folder_list):
                folder_name = folder_list[int(folder_choice) - 1]
            
            filename = input("請輸入檔案名稱: ").strip()
            
            if choice == "2":
                content = assistant.read_file(filename, folder_name)
                
                if content:
                    print(f"\n檔案內容：\n")
                    print(content[:1000])  # 只顯示前 1000 字
                    if len(content) > 1000:
                        print(f"\n... (還有 {len(content) - 1000} 個字)")
            
            else:  # choice == "4"
                question = input("請輸入要問 Claude 的問題: ").strip()
                response = assistant.read_and_ask(filename, question, folder_name)
                print(f"\nClaude 的回應：\n")
                print(response)
        
        elif choice == "5":
            # 選擇資料夾
            print("\n可用的資料夾：")
            folder_list = list(assistant.folders.keys())
            for i, fname in enumerate(folder_list, 1):
                print(f"{i}. {fname}")
            print("0. 所有資料夾")
            
            folder_choice = input("\n請選擇資料夾 (0 = 所有): ").strip()
            folder_name = None
            if folder_choice.isdigit() and 1 <= int(folder_choice) <= len(folder_list):
                folder_name = folder_list[int(folder_choice) - 1]
            
            files_dict = assistant.list_files(folder_name)
            
            for fname, files in files_dict.items():
                print(f"\n資料夾「{fname}」共有 {len(files)} 個檔案：")
                for i, filename in enumerate(files, 1):
                    print(f"{i}. {filename}")
        
        else:
            print("無效的選項，請重新輸入。")


if __name__ == "__main__":
    main()
