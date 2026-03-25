"""
预览Excel文件结构
"""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

def preview_file(path, name):
    print(f"\n{'='*60}")
    print(f"文件: {name}")
    print(f"路径: {path}")
    print('='*60)
    
    if not os.path.exists(path):
        print(f"❌ 文件不存在: {path}")
        return
    
    try:
        df = pd.read_excel(path)
        print(f"✓ 总行数: {len(df)}")
        print(f"✓ 列名: {list(df.columns)}")
        print(f"\n前2行数据:")
        
        # 只显示关键列
        for idx, row in df.head(2).iterrows():
            print(f"\n--- 第 {idx+1} 行 ---")
            for col in df.columns:
                value = row.get(col, '')
                if pd.notna(value) and str(value).strip():
                    # 截断长文本
                    text = str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
                    print(f"  {col}: {text}")
                    
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    files = [
        ('docs/question_javaback.xlsx', 'Java后端题库'),
        ('docs/knowledge_javaback.xlsx', 'Java后端知识库'),
        ('docs/question_webfront.xlsx', 'Web前端题库'),
        ('docs/knowledge_webfront.xlsx', 'Web前端知识库')
    ]
    
    print("="*60)
    print("Excel 文件预览")
    print("="*60)
    
    for path, name in files:
        preview_file(path, name)
    
    print("\n" + "="*60)
    print("预览完成")
    print("="*60)
