#!/usr/bin/env python3
"""
比较实际标题和预期标题的差异
"""

def compare_titles():
    # 预期标题
    expected_4 = "Supabase hit $5B by turning down million-dollar contracts. Here’s why...."
    expected_5 = "Supabase CEO on the “painful” decisions that built a $5B company..."
    
    # 实际标题
    actual_4 = "Supabase hit $5B by turning down million-dollar contracts. Here’s why."
    actual_5 = "Supabase CEO on the “painful” decisions that built a $5B company"
    
    print("=== 标题对比 ===")
    print()
    
    print("标题4对比:")
    print(f"预期: {repr(expected_4)}")
    print(f"实际: {repr(actual_4)}")
    print(f"长度差异: 预期{len(expected_4)} vs 实际{len(actual_4)}")
    print()
    
    print("标题5对比:")
    print(f"预期: {repr(expected_5)}")
    print(f"实际: {repr(actual_5)}")
    print(f"长度差异: 预期{len(expected_5)} vs 实际{len(actual_5)}")
    print()
    
    # 检查差异
    print("=== 差异分析 ===")
    
    # 标题4差异
    if expected_4 != actual_4:
        print("标题4差异:")
        for i, (e, a) in enumerate(zip(expected_4, actual_4)):
            if e != a:
                print(f"位置 {i}: 预期 '{e}' vs 实际 '{a}'")
                break
        if len(expected_4) != len(actual_4):
            if len(expected_4) > len(actual_4):
                print(f"实际标题缺少结尾: '{expected_4[len(actual_4):]}'")
            else:
                print(f"实际标题多出结尾: '{actual_4[len(expected_4):]}'")
    
    # 标题5差异
    if expected_5 != actual_5:
        print("标题5差异:")
        for i, (e, a) in enumerate(zip(expected_5, actual_5)):
            if e != a:
                print(f"位置 {i}: 预期 '{e}' vs 实际 '{a}'")
                break
        if len(expected_5) != len(actual_5):
            if len(expected_5) > len(actual_5):
                print(f"实际标题缺少结尾: '{expected_5[len(actual_5):]}'")
            else:
                print(f"实际标题多出结尾: '{actual_5[len(expected_5):]}'")

if __name__ == "__main__":
    compare_titles()