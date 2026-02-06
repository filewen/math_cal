import random
import re
import decimal
from decimal import Decimal, getcontext
from typing import List, Tuple, Optional, Dict
import ast
import math


class Difficulty:
    """难度级别枚举"""
    EASY = 1
    MEDIUM = 2
    HARD = 3
    VERY_HARD = 4
    EXTREME = 5


# 难度配置常量
DIFFICULTY_SETTINGS: Dict[int, Dict] = {
    Difficulty.EASY: {
        "max_num": 100,
        "operators": ['+', '-'],
        "weights": [1, 1],
        "parentheses_prob": 0.1
    },
    Difficulty.MEDIUM: {
        "max_num": 500,
        "operators": ['+', '-', '*', '/'],
        "weights": [4, 4, 1, 1],
        "parentheses_prob": 0.2
    },
    Difficulty.HARD: {
        "max_num": 1000,
        "operators": ['+', '-', '*', '/'],
        "weights": [2, 2, 3, 3],
        "parentheses_prob": 0.4
    },
    Difficulty.VERY_HARD: {
        "max_num": 5000,
        "operators": ['+', '-', '*', '/'],
        "weights": [2, 2, 3, 3],
        "parentheses_prob": 0.6
    },
    Difficulty.EXTREME: {
        "max_num": 10000,
        "operators": ['+', '-', '*', '/'],
        "weights": [2, 2, 3, 3],
        "parentheses_prob": 0.8
    },
}


def generate_divisible_decimal(
        decimal_places: int = 2,
        max_dividend: int = 100,
        max_divisor: int = 10
) -> Tuple[Decimal, Decimal, Decimal]:
    """
    生成可除尽的小数除法题目
    Args:
        decimal_places: 小数位数
        max_dividend: 最大被除数
        max_divisor: 最大除数因子
    Returns:
        (被除数, 除数, 结果) 的Decimal三元组
    """
    getcontext().prec = decimal_places + 2

    # 生成仅含2/5因子的分母
    denominator = 1
    for _ in range(random.randint(1, decimal_places)):
        denominator *= random.choice([2, 5])

    # 生成分子和除数因子
    max_numerator = max_dividend * denominator
    numerator = random.randint(1, max_numerator)
    divisor_factor = random.randint(1, min(max_divisor, denominator))

    # 计算并量化结果
    scale = Decimal(10 ** decimal_places)
    dividend = Decimal(numerator) / scale
    divisor = Decimal(denominator) / (divisor_factor * scale)
    result = (dividend / divisor).quantize(Decimal(f'1e-{decimal_places}'))

    return dividend, divisor, result


def safe_eval(expr: str, use_decimal: bool = False) -> Decimal:
    """
    安全评估数学表达式
    Args:
        expr: 数学表达式字符串
        use_decimal: 是否使用Decimal计算
    Returns:
        计算结果（Decimal类型）
    Raises:
        ValueError: 当表达式不安全或计算失败时
    """
    try:
        # 替换数字为Decimal（如果需要）
        if use_decimal:
            expr = re.sub(
                r'(?<![a-zA-Z0-9_.])(\d+\.?\d*)(?![a-zA-Z0-9_.])',
                r'Decimal("\1")',
                expr
            )

        # 构建安全评估环境
        allowed_names = {'Decimal': Decimal} if use_decimal else {}

        # AST解析验证
        node = ast.parse(expr, mode='eval')
        for n in ast.walk(node):
            if not isinstance(n, (ast.Expression, ast.Num, ast.BinOp, ast.UnaryOp,
                                  ast.Constant, ast.Name, ast.Load)):
                raise ValueError(f"不安全的AST节点: {type(n).__name__}")

        # 执行评估
        return eval(compile(node, '<string>', 'eval'),
                    {"__builtins__": None},
                    allowed_names)
    except (SyntaxError, ValueError, TypeError,
            decimal.InvalidOperation, ZeroDivisionError) as e:
        raise ValueError(f"表达式评估失败: {str(e)}") from e


def get_operator_priority(op: str) -> int:
    """获取运算符优先级"""
    return 2 if op in ['*', '/'] else 1


def count_terms(expr: str) -> int:
    """计算表达式中的项数"""
    return sum(expr.count(op) for op in ['+', '-', '*', '/']) + 1


def generate_complex_math_problem(
        max_result: int = 10000,
        max_terms: int = 2,
        difficulty: int = 3,
        use_decimal: bool = False,
        decimal_places: int = 2,
        max_attempts: int = 100
) -> Tuple[str, Decimal]:
    """
    生成复杂数学题目
    Args:
        max_result: 最大结果值
        max_terms: 最大项数
        difficulty: 难度级别(1-5)
        use_decimal: 是否使用小数
        decimal_places: 小数位数
        max_attempts: 最大尝试次数
    Returns:
        (题目字符串, 结果Decimal)
    Raises:
        ValueError: 当无法生成有效题目时
    """
    settings = DIFFICULTY_SETTINGS.get(difficulty, DIFFICULTY_SETTINGS[Difficulty.HARD])

    def generate_term() -> str:
        """生成随机数项"""
        max_num = settings["max_num"]
        if use_decimal:
            num = random.randint(1, max_num * (10 ** decimal_places))
            term = str(Decimal(num) / Decimal(10 ** decimal_places))
        else:
            term = str(random.randint(1, max_num))
        return term

    def need_parentheses(sub_expr: str, current_op: str) -> bool:
        """判断是否需要添加括号"""
        if '(' in sub_expr or ')' in sub_expr:
            return False
        sub_ops = [op for op in settings["operators"] if op in sub_expr]
        if not sub_ops:
            return False
        sub_op = sub_ops[0]
        return (get_operator_priority(sub_op) < get_operator_priority(current_op) or
                random.random() < settings["parentheses_prob"])

    def generate_expression(terms_left: int) -> str:
        """递归生成表达式"""
        if terms_left <= 1:
            return generate_term()

        op = random.choices(
            settings["operators"],
            weights=settings.get("weights", None)
        )[0]

        left_terms = random.randint(1, terms_left - 1)
        right_terms = terms_left - left_terms

        left = generate_expression(left_terms)
        right = generate_expression(right_terms)

        # 处理除法特殊情况
        if op == '/':
            if use_decimal:
                _, divisor, _ = generate_divisible_decimal(
                    decimal_places,
                    settings["max_num"],
                    settings["max_num"] // 10
                )
                right = str(divisor)
            else:
                right_val = int(right) if right.isdigit() else safe_eval(right)
                if right_val == 0:
                    right = generate_term()
                else:
                    left_val = int(left) if left.isdigit() else safe_eval(left)
                    if left_val % right_val != 0:
                        left = str(right_val * random.randint(1, 10))

        # 处理减法负结果
        if op == '-':
            left_val = safe_eval(left, use_decimal)
            right_val = safe_eval(right, use_decimal)
            if left_val < right_val:
                left, right = right, left

        # 添加括号
        if need_parentheses(left, op):
            left = f"({left})"
        if need_parentheses(right, op):
            right = f"({right})"

        return f"{left}{op}{right}"

    for _ in range(max_attempts):
        try:
            # 生成原始表达式
            raw_expr = generate_expression(max_terms)

            # 转换为显示格式
            display_expr = raw_expr.replace('*', '×').replace('/', '÷')

            # 验证项数
            if count_terms(display_expr) != max_terms:
                continue

            # 安全计算
            result = safe_eval(raw_expr, use_decimal)

            # 验证结果范围
            if result < 0 or result > max_result:
                continue

            # 处理小数精度
            if use_decimal:
                result = result.quantize(Decimal(f'1e-{decimal_places}'))
            elif not result == int(result):
                continue

            return display_expr, result

        except (ValueError, decimal.InvalidOperation):
            continue

    raise ValueError(f"在 {max_attempts} 次尝试后未能生成有效题目")


def generate_complex_problems(
        count: int = 10,
        terms: int = 3,
        difficulty: int = 3,
        use_decimal: bool = False,
        decimal_places: int = 2
) -> List[Tuple[str, Decimal]]:
    """
    批量生成数学题目
    Args:
        count: 题目数量
        terms: 每题的项数
        difficulty: 难度级别
        use_decimal: 是否使用小数
        decimal_places: 小数位数
    Returns:
        题目列表，每个元素为(题目, 答案)
    """
    max_result = {
        1: 100, 2: 500, 3: 1000, 4: 5000, 5: 10000
    }.get(difficulty, 10000)

    problems = []
    for _ in range(count):
        try:
            problem = generate_complex_math_problem(
                max_result=max_result,
                max_terms=terms,
                difficulty=difficulty,
                use_decimal=use_decimal,
                decimal_places=decimal_places
            )
            problems.append(problem)
        except ValueError as e:
            print(f"生成题目时出错: {str(e)}")
            continue

    return problems