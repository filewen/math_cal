# from .core import generate_complex_problems, Difficulty
from core import generate_complex_problems, Difficulty
from document import save_to_word
import os


def print_problems(problems):
    """控制台打印题目"""
    # ... (与之前相同的打印逻辑)


def main():
    print("数学题目生成器")
    print(f"难度分级：1-简单 2-中等 3-较难 4-困难 5-极难")

    difficulty = int(input("请选择难度级别(1-5): "))
    terms = int(input("请输入题目的项数: "))
    count = int(input("请输入题目的数量: "))

    use_decimal = input("是否使用小数运算？(y/n): ").lower().startswith('y')
    decimal_places = 2
    if use_decimal:
        decimal_places = int(input("请输入小数位数(默认2): ") or "2")

    problems = generate_complex_problems(
        count=count,
        terms=terms,
        difficulty=difficulty,
        use_decimal=use_decimal,
        decimal_places=decimal_places
    )

    print_problems(problems)
    save_to_word(problems)


if __name__ == "__main__":
    main()