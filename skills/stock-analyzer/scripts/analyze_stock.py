#!/usr/bin/env python3
"""
股票分析自动化脚本
功能：触发股票分析、等待结果、删除分析记录
"""
import sys
import json
import time
import argparse
import subprocess

def trigger_analysis(stock_code, stock_name, api_base="http://192.168.31.159:23800"):
    """触发股票分析"""
    url = f"{api_base}/api/v1/analysis/analyze"
    data = json.dumps({
        "stock_code": stock_code,
        "stock_name": stock_name,
        "report_type": "detailed"
    })
    
    cmd = [
        "curl", "-s", "-X", "POST", url,
        "-H", "Content-Type: application/json",
        "-d", data,
        "--max-time", "120"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(result.stdout)
    except:
        return {"error": "Failed to parse response", "raw": result.stdout}

def check_task_status(stock_code, api_base="http://192.168.31.159:23800"):
    """检查任务状态"""
    url = f"{api_base}/api/v1/analysis/tasks"
    result = subprocess.run(["curl", "-s", url, "--max-time", "10"], 
                          capture_output=True, text=True)
    try:
        data = json.loads(result.stdout)
        for task in data.get("tasks", []):
            if stock_code in task["stock_code"]:
                return task
        return None
    except:
        return None

def delete_history_record(query_id, api_base="http://192.168.31.159:23800"):
    """删除历史记录"""
    url = f"{api_base}/api/v1/history/{query_id}"
    result = subprocess.run(["curl", "-s", "-X", "DELETE", url, "--max-time", "10"],
                          capture_output=True, text=True)
    return result.returncode == 0

def main():
    parser = argparse.ArgumentParser(description="股票分析工具")
    parser.add_argument("stock_code", help="股票代码，如 601318")
    parser.add_argument("stock_name", help="股票名称，如 中国平安")
    parser.add_argument("--api-base", default="http://192.168.31.159:23800", 
                       help="API基础地址")
    
    args = parser.parse_args()
    
    print(f"正在分析 {args.stock_name} ({args.stock_code})...")
    
    # 触发分析
    response = trigger_analysis(args.stock_code, args.stock_name, args.api_base)
    
    if "error" in response:
        print(f"❌ 分析失败: {response['error']}")
        sys.exit(1)
    
    query_id = response.get("query_id")
    if not query_id:
        print("❌ 未能获取查询ID")
        sys.exit(1)
    
    print(f"✅ 任务已创建，ID: {query_id[:16]}...")
    
    # 等待分析完成（最多120秒）
    print("等待分析完成...")
    for i in range(60):
        time.sleep(2)
        task = check_task_status(args.stock_code, args.api_base)
        if task:
            status = task.get("status")
            if status == "completed":
                print(f"✅ 分析完成")
                break
            elif status == "failed":
                print(f"❌ 分析失败: {task.get('error', '未知错误')}")
                sys.exit(1)
    else:
        print("⚠️ 等待超时，但分析可能仍在进行")
    
    # 删除历史记录
    if query_id:
        print("正在删除分析记录...")
        if delete_history_record(query_id, args.api_base):
            print("✅ 记录已删除")
        else:
            print("⚠️ 删除记录失败")
    
    print("\n📊 分析完成")

if __name__ == "__main__":
    main()
