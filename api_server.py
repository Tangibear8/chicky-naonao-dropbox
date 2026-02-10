#!/usr/bin/env python3
"""
Claude + Dropbox API 伺服器
提供 REST API 讓 Claude 可以存取 Dropbox 檔案
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from claude_dropbox_assistant import ClaudeDropboxAssistant

app = Flask(__name__)
CORS(app)  # 允許跨域請求

# 初始化助手
assistant = ClaudeDropboxAssistant("config.json")

@app.route('/', methods=['GET'])
def index():
    """
    API 首頁
    """
    return jsonify({
        "name": "Claude + Dropbox API",
        "version": "1.0.0",
        "description": "讓 Claude 可以存取 Dropbox 檔案的 API",
        "endpoints": {
            "/folders": "列出所有可用的資料夾",
            "/list": "列出指定資料夾的檔案",
            "/search": "搜尋包含關鍵字的檔案",
            "/read": "讀取指定檔案的內容"
        }
    })

@app.route('/folders', methods=['GET'])
def list_folders():
    """
    列出所有可用的資料夾
    
    Returns:
        JSON: 資料夾列表
    """
    try:
        folders = list(assistant.folders.keys())
        return jsonify({
            "success": True,
            "folders": folders
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/list', methods=['GET'])
def list_files():
    """
    列出指定資料夾的檔案
    
    Query Parameters:
        folder (str, optional): 資料夾名稱，如果不指定則列出所有資料夾
    
    Returns:
        JSON: 檔案列表
    """
    try:
        folder_name = request.args.get('folder')
        
        files_dict = assistant.list_files(folder_name)
        
        return jsonify({
            "success": True,
            "files": files_dict
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/search', methods=['GET'])
def search_files():
    """
    搜尋包含關鍵字的檔案
    
    Query Parameters:
        keyword (str, required): 搜尋關鍵字
        folder (str, optional): 資料夾名稱，如果不指定則搜尋所有資料夾
    
    Returns:
        JSON: 符合的檔案列表
    """
    try:
        keyword = request.args.get('keyword')
        if not keyword:
            return jsonify({
                "success": False,
                "error": "缺少 keyword 參數"
            }), 400
        
        folder_name = request.args.get('folder')
        
        results = assistant.search_files_by_keyword(keyword, folder_name)
        
        return jsonify({
            "success": True,
            "keyword": keyword,
            "folder": folder_name or "所有資料夾",
            "count": len(results),
            "results": results
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/read', methods=['GET'])
def read_file():
    """
    讀取指定檔案的內容
    
    Query Parameters:
        filename (str, required): 檔案名稱
        folder (str, optional): 資料夾名稱，如果不指定則搜尋所有資料夾
    
    Returns:
        JSON: 檔案內容
    """
    try:
        filename = request.args.get('filename')
        if not filename:
            return jsonify({
                "success": False,
                "error": "缺少 filename 參數"
            }), 400
        
        folder_name = request.args.get('folder')
        
        content = assistant.read_file(filename, folder_name)
        
        if content is None:
            return jsonify({
                "success": False,
                "error": f"找不到檔案：{filename}"
            }), 404
        
        return jsonify({
            "success": True,
            "filename": filename,
            "folder": folder_name or "自動搜尋",
            "content": content
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == '__main__':
    print("=" * 60)
    print("Claude + Dropbox API 伺服器")
    print("=" * 60)
    print()
    print("API 端點：")
    print("  GET /folders - 列出所有資料夾")
    print("  GET /list?folder=<資料夾名稱> - 列出檔案")
    print("  GET /search?keyword=<關鍵字>&folder=<資料夾名稱> - 搜尋檔案")
    print("  GET /read?filename=<檔案名稱>&folder=<資料夾名稱> - 讀取檔案")
    print()
    print("啟動伺服器...")
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=False)
