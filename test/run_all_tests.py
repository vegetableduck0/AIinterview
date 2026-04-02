"""
测试入口脚本
运行所有测试模块
"""
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# 导入各测试模块
from test_dialogue_manager import run_all_tests as run_dialogue_tests
from test_content_analyzer import run_all_tests as run_content_tests
from test_scoring_engine import run_all_tests as run_scoring_tests
from test_report_generator import run_all_tests as run_report_tests
from test_full_interview_flow import run_all_tests as run_flow_tests
from test_rag_engine import run_all_tests as run_rag_tests


def print_separator(title=""):
    """打印分隔线"""
    print("\n" + "="*70)
    if title:
        print(f"  {title}")
        print("="*70)


def run_all_tests():
    """运行所有测试"""
    print_separator("面试系统 - 完整测试套件")
    
    results = {
        "对话管理模块": False,
        "内容分析模块": False,
        "评分模块": False,
        "报告生成模块": False,
        "完整流程测试": False,
        "RAG检索模块": False
    }
    
    try:
        # 1. 对话管理模块测试
        print_separator("1. 对话管理模块测试")
        results["对话管理模块"] = run_dialogue_tests()
    except Exception as e:
        print(f"❌ 对话管理模块测试出错: {e}")
    
    try:
        # 2. 内容分析模块测试
        print_separator("2. 内容分析模块测试")
        results["内容分析模块"] = run_content_tests()
    except Exception as e:
        print(f"❌ 内容分析模块测试出错: {e}")
    
    try:
        # 3. 评分模块测试
        print_separator("3. 评分模块测试")
        results["评分模块"] = run_scoring_tests()
    except Exception as e:
        print(f"❌ 评分模块测试出错: {e}")
    
    try:
        # 4. 报告生成模块测试
        print_separator("4. 报告生成模块测试")
        results["报告生成模块"] = run_report_tests()
    except Exception as e:
        print(f"❌ 报告生成模块测试出错: {e}")
    
    try:
        # 5. 完整流程测试
        print_separator("5. 完整面试流程测试")
        results["完整流程测试"] = run_flow_tests()
    except Exception as e:
        print(f"❌ 完整流程测试出错: {e}")
    
    try:
        # 6. RAG检索模块测试
        print_separator("6. RAG检索模块测试")
        results["RAG检索模块"] = run_rag_tests()
    except Exception as e:
        print(f"❌ RAG检索模块测试出错: {e}")
    
    # 打印测试总结
    print_separator("测试总结")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for module, success in results.items():
        status = "✅ 通过" if success else "❌ 失败"
        print(f"  {status} - {module}")
    
    print(f"\n总计: {passed}/{total} 个测试模块通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！系统运行正常。")
        return 0
    else:
        print(f"\n⚠️ 有 {total - passed} 个模块测试失败，请检查。")
        return 1


def run_single_test(module_name):
    """运行单个测试模块"""
    test_modules = {
        'dialogue': ('对话管理模块', run_dialogue_tests),
        'content': ('内容分析模块', run_content_tests),
        'scoring': ('评分模块', run_scoring_tests),
        'report': ('报告生成模块', run_report_tests),
        'flow': ('完整流程测试', run_flow_tests),
        'rag': ('RAG检索模块', run_rag_tests),
    }
    
    if module_name in test_modules:
        name, test_func = test_modules[module_name]
        print_separator(f"运行: {name}")
        success = test_func()
        return 0 if success else 1
    else:
        print(f"未知的测试模块: {module_name}")
        print(f"可用模块: {', '.join(test_modules.keys())}")
        return 1


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='面试系统测试套件')
    parser.add_argument(
        'module',
        nargs='?',
        choices=['dialogue', 'content', 'scoring', 'report', 'flow', 'rag', 'all'],
        default='all',
        help='要运行的测试模块 (默认: all)'
    )
    
    args = parser.parse_args()
    
    if args.module == 'all':
        exit_code = run_all_tests()
    else:
        exit_code = run_single_test(args.module)
    
    sys.exit(exit_code)
