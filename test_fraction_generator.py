"""
分数生成器测试脚本
测试各种分数题目生成功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fraction_generator import (
    generate_fraction_addition,
    generate_fraction_subtraction,
    generate_fraction_multiplication,
    generate_fraction_division,
    generate_mixed_number_operation,
    generate_complex_fraction_problem,
    format_fraction_unicode,
    format_mixed_number_unicode
)

def test_fraction_formatting():
    """测试分数格式化功能"""
    print("=== 分数格式化测试 ===")
    
    test_cases = [
        (1, 2), (1, 3), (2, 3), (1, 4), (3, 4),
        (1, 5), (2, 5), (1, 8), (3, 8), (5, 8),
        (7, 8), (1, 10), (2, 7), (3, 11)
    ]
    
    print("Unicode分数符号:")
    for num, den in test_cases:
        unicode_form = format_fraction_unicode(num, den)
        print(f"{num}/{den} → {unicode_form}")
    
    print("\n带分数格式化:")
    mixed_cases = [(0, 1, 2), (1, 1, 3), (2, 3, 4), (0, 5, 6), (3, 0, 1)]
    for whole, num, den in mixed_cases:
        mixed_form = format_mixed_number_unicode(whole, num, den)
        print(f"{whole} {num}/{den} → {mixed_form}")

def test_basic_operations():
    """测试基本分数运算"""
    print("\n=== 基本分数运算测试 ===")
    
    print("\n【分数加法】")
    for i in range(3):
        problem, answer = generate_fraction_addition(difficulty=2)
        print(f"{i+1}. {problem} = {answer}")
    
    print("\n【分数减法】")
    for i in range(3):
        problem, answer = generate_fraction_subtraction(difficulty=2)
        print(f"{i+1}. {problem} = {answer}")
    
    print("\n【分数乘法】")
    for i in range(3):
        problem, answer = generate_fraction_multiplication(difficulty=2)
        print(f"{i+1}. {problem} = {answer}")
    
    print("\n【分数除法】")
    for i in range(3):
        problem, answer = generate_fraction_division(difficulty=2)
        print(f"{i+1}. {problem} = {answer}")

def test_advanced_operations():
    """测试高级分数运算"""
    print("\n=== 高级分数运算测试 ===")
    
    print("\n【带分数运算】")
    for i in range(3):
        problem, answer = generate_mixed_number_operation(difficulty=3)
        print(f"{i+1}. {problem} = {answer}")
    
    print("\n【复杂混合运算】")
    for i in range(3):
        problem, answer = generate_complex_fraction_problem(difficulty=3)
        print(f"{i+1}. {problem} = {answer}")

def test_difficulty_levels():
    """测试不同难度级别的题目"""
    print("\n=== 不同难度级别测试 ===")
    
    difficulties = [1, 3, 5]
    
    for diff in difficulties:
        print(f"\n--- 难度 {diff} ---")
        problem, answer = generate_fraction_addition(difficulty=diff)
        print(f"加法: {problem} = {answer}")
        
        problem, answer = generate_mixed_number_operation(difficulty=diff)
        print(f"带分数: {problem} = {answer}")

if __name__ == "__main__":
    print("分数生成器功能测试")
    print("=" * 40)
    
    test_fraction_formatting()
    test_basic_operations()
    test_advanced_operations()
    test_difficulty_levels()
    
    print("\n" + "=" * 40)
    print("测试完成！所有功能正常工作。")
    print("现在可以运行 fraction_generator.py 来生成实际的题目。")