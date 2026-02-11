import os
import re
import time
import random
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
import decimal
from decimal import Decimal, getcontext
import math
import requests
from openai import OpenAI

# 假设这是你的API密钥
API_KEY = 'd2285aba-24d3-4cdf-acf6-54fdc99789e9'  # 火山引擎API密钥
# API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"  # 火山引擎API URL
API_URL = "https://ark.cn-beijing.volces.com/api/v3"  # 火山引擎API URL
MODEL_ID = "deepseek-r1-250528"  # 使用的模型ID


def generate_fraction_problem(difficulty=3, max_denominator=20):
    """
    生成分数计算题目
    支持：分数加减法、分数乘除法、分数与整数运算
    """
    # 分数运算类型
    fraction_operations = ['+', '-', '*', '/']
    
    if difficulty == 1:
        operations = ['+', '-']  # 简单加减法
        max_denominator = 10
    elif difficulty == 2:
        operations = ['+', '-', '*']  # 加减乘法
        max_denominator = 15
    else:
        operations = fraction_operations  # 全部运算
        max_denominator = 20
    
    operation = random.choice(operations)
    
    # 生成两个随机分数
    def generate_random_fraction():
        numerator = random.randint(1, max_denominator - 1)
        denominator = random.randint(2, max_denominator)
        # 确保分数是最简形式
        gcd = math.gcd(numerator, denominator)
        return numerator // gcd, denominator // gcd
    
    num1, den1 = generate_random_fraction()
    num2, den2 = generate_random_fraction()
    
    # 特殊处理除法运算
    if operation == '/':
        # 确保除数不为0且结果为有限小数或简单分数
        while num2 == 0:
            num2, den2 = generate_random_fraction()
    
    # 构造题目字符串
    frac1_str = f"{num1}/{den1}" if den1 != 1 else str(num1)
    frac2_str = f"{num2}/{den2}" if den2 != 1 else str(num2)
    
    problem = f"{frac1_str} {operation} {frac2_str}"
    
    # 计算答案
    try:
        if operation == '+':
            # 通分相加
            lcm = (den1 * den2) // math.gcd(den1, den2)
            n1 = num1 * (lcm // den1)
            n2 = num2 * (lcm // den2)
            result_num = n1 + n2
            result_den = lcm
        elif operation == '-':
            # 通分相减
            lcm = (den1 * den2) // math.gcd(den1, den2)
            n1 = num1 * (lcm // den1)
            n2 = num2 * (lcm // den2)
            result_num = n1 - n2
            result_den = lcm
        elif operation == '*':
            # 分数相乘
            result_num = num1 * num2
            result_den = den1 * den2
        elif operation == '/':
            # 分数相除（乘以倒数）
            if num2 == 0:
                return generate_fraction_problem(difficulty, max_denominator)
            result_num = num1 * den2
            result_den = den1 * num2
        
        # 化简结果
        if result_den != 0:
            gcd_result = math.gcd(abs(result_num), abs(result_den))
            result_num //= gcd_result
            result_den //= gcd_result
            
            # 处理负数情况
            if result_den < 0:
                result_num = -result_num
                result_den = -result_den
            
            # 格式化答案
            if result_den == 1:
                answer = result_num
            elif result_num == 0:
                answer = 0
            else:
                answer = f"{result_num}/{result_den}"
            
            return problem, answer
        else:
            return generate_fraction_problem(difficulty, max_denominator)
            
    except (ZeroDivisionError, ValueError):
        return generate_fraction_problem(difficulty, max_denominator)


def generate_mixed_number_problem(difficulty=3):
    """
    生成带分数计算题目
    """
    # 生成整数部分和分数部分
    whole1 = random.randint(0, 10)
    whole2 = random.randint(0, 10)
    
    # 生成分数部分
    num1 = random.randint(1, 9)
    den1 = random.randint(num1 + 1, 12)
    num2 = random.randint(1, 9)
    den2 = random.randint(num2 + 1, 12)
    
    # 化简分数
    gcd1 = math.gcd(num1, den1)
    gcd2 = math.gcd(num2, den2)
    num1 //= gcd1
    den1 //= gcd1
    num2 //= gcd2
    den2 //= gcd2
    
    # 随机选择运算符
    if difficulty <= 2:
        operation = random.choice(['+', '-'])
    else:
        operation = random.choice(['+', '-', '*', '/'])
    
    # 构造题目
    mixed1 = f"{whole1} {num1}/{den1}" if num1 > 0 else str(whole1)
    mixed2 = f"{whole2} {num2}/{den2}" if num2 > 0 else str(whole2)
    
    problem = f"{mixed1} {operation} {mixed2}"
    
    # 计算答案（转换为假分数计算）
    improper1 = whole1 * den1 + num1
    improper2 = whole2 * den2 + num2
    
    try:
        if operation == '+':
            lcm = (den1 * den2) // math.gcd(den1, den2)
            n1 = improper1 * (lcm // den1)
            n2 = improper2 * (lcm // den2)
            result_num = n1 + n2
            result_den = lcm
        elif operation == '-':
            lcm = (den1 * den2) // math.gcd(den1, den2)
            n1 = improper1 * (lcm // den1)
            n2 = improper2 * (lcm // den2)
            result_num = n1 - n2
            result_den = lcm
        elif operation == '*':
            result_num = improper1 * improper2
            result_den = den1 * den2
        elif operation == '/':
            if improper2 == 0:
                return generate_mixed_number_problem(difficulty)
            result_num = improper1 * den2
            result_den = den1 * improper2
        
        # 化简结果
        if result_den != 0:
            gcd_result = math.gcd(abs(result_num), abs(result_den))
            result_num //= gcd_result
            result_den //= gcd_result
            
            if result_den < 0:
                result_num = -result_num
                result_den = -result_den
            
            # 转换回带分数
            if result_den == 1:
                answer = result_num
            elif abs(result_num) < result_den:
                answer = f"{result_num}/{result_den}"
            else:
                whole_part = result_num // result_den
                remainder = abs(result_num) % result_den
                if remainder == 0:
                    answer = whole_part
                else:
                    answer = f"{whole_part} {remainder}/{result_den}"
            
            return problem, answer
        else:
            return generate_mixed_number_problem(difficulty)
            
    except (ZeroDivisionError, ValueError):
        return generate_mixed_number_problem(difficulty)


def generate_fraction_decimal_conversion(difficulty=2):
    """
    生成分数与小数转换题目
    """
    # 决定转换方向
    if random.choice([True, False]):
        # 分数转小数
        denominators = [2, 4, 5, 8, 10, 20, 25, 50, 100] if difficulty >= 3 else [2, 4, 5, 10]
        denominator = random.choice(denominators)
        numerator = random.randint(1, denominator - 1)
        
        # 化简分数
        gcd = math.gcd(numerator, denominator)
        numerator //= gcd
        denominator //= gcd
        
        # 分数转小数
        decimal_value = round(numerator / denominator, 3)
        problem = f"{numerator}/{denominator} = "
        answer = decimal_value
    else:
        # 小数转分数
        # 生成一个可以转换为简单分数的小数
        decimal_choices = [0.1, 0.2, 0.25, 0.4, 0.5, 0.6, 0.75, 0.8]
        decimal_value = random.choice(decimal_choices)
        # 转换回分数
        if decimal_value == 0.1:
            frac_str = "1/10"
        elif decimal_value == 0.2:
            frac_str = "1/5"
        elif decimal_value == 0.25:
            frac_str = "1/4"
        elif decimal_value == 0.4:
            frac_str = "2/5"
        elif decimal_value == 0.5:
            frac_str = "1/2"
        elif decimal_value == 0.6:
            frac_str = "3/5"
        elif decimal_value == 0.75:
            frac_str = "3/4"
        elif decimal_value == 0.8:
            frac_str = "4/5"
        else:
            frac_str = "1/1"  # fallback
        
        problem = f"{decimal_value} = "
        answer = frac_str
    
    return problem, answer


def generate_percentage_problem(difficulty=2):
    """
    生成百分比计算题目
    """
    if difficulty == 1:
        # 简单百分比（整数百分比）
        percentage = random.choice([10, 20, 25, 50, 75])
        base_number = random.randint(10, 100)
        problem = f"{percentage}% of {base_number} = "
        answer = int(base_number * percentage / 100)
    elif difficulty == 2:
        # 一般百分比
        percentage = random.randint(1, 100)
        base_number = random.randint(10, 200)
        problem = f"{percentage}% of {base_number} = "
        answer = round(base_number * percentage / 100, 2)
    else:
        # 复杂百分比（包括增长率、折扣等）
        problem_types = [
            "increase", "decrease", "discount", "tax"
        ]
        prob_type = random.choice(problem_types)
        
        if prob_type == "increase":
            base_value = random.randint(50, 500)
            rate = random.randint(5, 50)
            problem = f"Increase {base_value} by {rate}% = "
            answer = round(base_value * (1 + rate / 100), 2)
        elif prob_type == "decrease":
            base_value = random.randint(50, 500)
            rate = random.randint(5, 50)
            problem = f"Decrease {base_value} by {rate}% = "
            answer = round(base_value * (1 - rate / 100), 2)
        elif prob_type == "discount":
            price = random.randint(100, 1000)
            discount = random.randint(5, 50)
            problem = f"${price} with {discount}% discount = $"
            answer = round(price * (1 - discount / 100), 2)
        else:  # tax
            amount = random.randint(50, 300)
            tax_rate = random.randint(5, 15)
            problem = f"${amount} plus {tax_rate}% tax = $"
            answer = round(amount * (1 + tax_rate / 100), 2)
    
    return problem, answer


def generate_divisible_decimal(decimal_places=2, max_quotient=100, max_divisor=10):
    """
    生成可除尽的小数除法题目，确保商为有限小数
    返回：(被除数, 除数, 结果) 都是 decimal.Decimal 类型
    """

    # 生成随机的商
    scale_quotient = 10 ** random.randint(-1, decimal_places)
    result = format((Decimal(random.randint(1, max_quotient)) / Decimal(str(scale_quotient))).normalize(), "f")

    # 生成随机的除数
    scale_divisor = 10 ** random.randint(-1, decimal_places)
    # divisor = (Decimal(random.randint(1, max_divisor)) / Decimal(str(scale_divisor))).normalize()
    divisor = format((Decimal(random.randint(1, max_divisor)) / Decimal(str(scale_divisor))).normalize(), "f")

    # 根据商和除数，生成被除数
    # dividend = (Decimal(str(divisor)) * Decimal(str(result))).normalize()
    dividend = format((Decimal(str(divisor)) * Decimal(str(result))).normalize(), "f")

    return dividend, divisor, result


def generate_complex_math_problem(max_result=10000, max_terms=2, difficulty=3, use_decimal=False, decimal_places=2):
    """生成一个复杂的四则混合运算题目，支持难度分级和小数运算。
    结果和运算过程中不会出现负数。
    max_terms: 表达式中数字项的最大数量。
    difficulty: 难度级别(1-5)。
    use_decimal: 是否启用小数运算。
    decimal_places: 小数位数。"""

    # 设置精度上下文
    getcontext().prec = 20  # 设置足够高的精度

    # 根据难度调整运算符集
    if difficulty == 1:  # 仅加减法
        operators = ['+', '-']
    elif difficulty == 2:  # 少量乘除法
        operators = ['+', '-', '*', '/']
        weights = [3, 3, 2, 2]  # 加减法概率更高
    else:  # 完整运算符集
        operators = ['+', '-', '*', '/']
        weights = [2, 2, 3, 3]  # 默认权重

    def generate_term():
        """生成一个随机数，根据难度和是否使用小数调整范围。"""
        if difficulty == 1:
            max_num = 100
        elif difficulty == 2:
            max_num = 500
        elif difficulty == 3:
            max_num = 1000
        elif difficulty == 4:
            max_num = 5000
        else:  # 难度5
            max_num = 10000

        # 生成整数或小数
        if use_decimal:
            num = random.randint(1, max_num * (10 ** decimal_places))
            return Decimal(num) / (10 ** decimal_places)
        else:
            return random.randint(1, max_num)

    def get_operator_priority(operator):
        """返回运算符的优先级。"""
        if operator in ['+', '-']:
            return 1
        elif operator in ['*', '/']:
            return 2
        return 0

    def count_terms(expression):
        """计算表达式中数字项的数量。"""
        # 通过统计运算符的数量来估算项数
        return (expression.count('+') + expression.count('-') +
                expression.count('×') + expression.count('÷') + 1)

    def count_significant_digits(num):
        """计算一个数（含小数）的有效位数（去掉末尾0后）"""
        # 处理整数或浮点数
        s = str(float(num))
        if '.' in s:
            integer_part, decimal_part = s.split('.')
            # 去掉小数部分末尾的0
            decimal_part = decimal_part.rstrip('0')
            # 如果小数部分全是0，直接返回整数部分长度
            if not decimal_part:
                return len(integer_part)
            else:
                return len(integer_part) + len(decimal_part)
        else:
            # 处理整数的情况
            return len(s.rstrip('0'))

    def generate_expression(max_terms, operator=None):
        """生成表达式，允许嵌套括号，并确保数字项不超过 max_terms。"""
        if max_terms <= 1:  # 如果 max_terms <= 1，则生成一个随机数字项
            return str(generate_term())

        if operator is None:
            # 根据难度调整运算符权重
            if difficulty == 1:
                operator = random.choice(['+', '-'])
            else:
                operator = random.choices(operators, weights=weights)[0]

        # 强制分配项数，确保左右两侧的项数总和为 max_terms
        left_max_terms = random.randint(1, max_terms - 1)
        right_max_terms = max_terms - left_max_terms

        left = generate_expression(left_max_terms)
        right = generate_expression(right_max_terms)

        reasonable = False  # 用于判断是否需要复杂处理
        while not reasonable and difficulty >= 2 and operator == '*':
            left_value = eval(left)
            right_value = eval(right)
            if (left_value == 1 or right_value == 1
                    or (count_significant_digits(left_value) + count_significant_digits(right_value) > 5)):
                left = generate_expression(left_max_terms)
                right = generate_expression(right_max_terms)
            else:
                reasonable = True

        # 处理除法运算
        if operator == '/':
            if use_decimal:
                # 生成可除尽的小数除法
                dividend, divisor, _ = generate_divisible_decimal(
                    decimal_places=decimal_places,
                    max_quotient=100 if difficulty < 3 else 1000,
                    max_divisor=10 if difficulty < 3 else 100
                )
                # 确保生成的小数除法被正确使用
                return f"{dividend}/{divisor}"  # 使用 ASCII 斜杠
            else:
                # 整数除法确保整除
                right_value = int(right) if right.isdigit() else eval(right)
                if right_value == 0:
                    right = str(generate_term())
                else:
                    left_value = int(left) if left.isdigit() else eval(left)
                    if left_value % right_value != 0:
                        left = str(right_value * random.randint(1, 10))

        # 避免过于简单的乘除法运算（根据难度调整）
        if difficulty >= 2 and operator in ['*', '/']:
            left_value = eval(left)
            right_value = eval(right)
            # if (left_value < 10 and right_value < 10) or left_value == 1 or right_value == 1:
            if left_value == 1 or right_value == 1:
                return generate_expression(max_terms)
            if (count_significant_digits(left_value) + count_significant_digits(right_value) > 5) and operator == '*':
                return generate_expression(max_terms, operator)
            if operator == '/' and left_value == right_value:  # 避免相同数的除法
                return generate_expression(max_terms)

        # 避免减法结果为负数
        if operator == '-':
            left_value = eval(left)
            right_value = eval(right)
            if left_value < right_value:
                left, right = right, left

        # 改进的括号生成策略
        def need_parentheses(sub_expression, current_operator):
            """判断子表达式是否需要括号。"""
            # 括号规则：
            # 1. 子表达式包含更低优先级的运算符时需要括号（如 (3+4)*5）
            # 2. 难度3及以上时，同级运算符也可能添加括号（如 (3*4)+5）
            # 3. 难度4-5增加括号使用频率

            if '(' in sub_expression or ')' in sub_expression:
                return False  # 如果子表达式已经包含括号，则不需要再添加

            sub_operator = next((op for op in operators if op in sub_expression), None)
            if sub_operator is None:
                return False  # 如果子表达式没有运算符，则不需要括号

            current_priority = get_operator_priority(current_operator)
            sub_priority = get_operator_priority(sub_operator)

            # 基础规则：子表达式优先级低于当前运算符时需要括号
            if sub_priority < current_priority:
                return True

            # # 难度3及以上，同级运算符有一定概率添加括号
            # if difficulty >= 3 and sub_priority == current_priority:
            #     return random.random() < 0.3  # 30%概率添加括号
            #
            # # 难度4-5增加括号使用频率
            # if difficulty >= 4:
            #     return random.random() < 0.5  # 50%概率添加括号

            return False

        left_parentheses = need_parentheses(left, operator)
        right_parentheses = need_parentheses(right, operator)

        left_expr = f"({left})" if left_parentheses else left
        right_expr = f"({right})" if right_parentheses else right

        # 检查中间结果是否过大
        try:
            current_result = eval(f"{left_expr} {operator} {right_expr}")
            if current_result > max_result:  # 如果中间结果过大，则重新生成
                return generate_expression(max_terms)
        except (ZeroDivisionError, ValueError):
            return generate_expression(max_terms)

        # 使用 ASCII 运算符进行计算
        return f"{left_expr}{operator}{right_expr}"

    while True:
        # 生成一个完整的表达式（使用 ASCII 运算符）
        problem = generate_expression(max_terms)

        # 替换运算符符号用于显示
        problem_display = problem.replace('*', '×').replace('/', '÷')

        # 检查项数是否等于 max_terms
        if count_terms(problem_display) != max_terms:
            continue  # 如果项数不符合要求，重新生成

        try:
            # 使用 Decimal 计算以保证精度
            # 改进的正则表达式：匹配完整的数字（被运算符、括号或空格包围）
            expr = problem
            # 正则表达式：匹配被运算符、括号或字符串开头/结尾包围的数字
            pattern = r'(?<![a-zA-Z0-9_.])(\d+\.\d+|\d+)(?![a-zA-Z0-9_.])'

            # 替换每个匹配到的数字
            expr = re.sub(pattern, lambda m: f"Decimal('{m.group(1)}')", expr)

            # 安全计算表达式
            answer = eval(expr, {"__builtins__": None}, {"Decimal": Decimal})

            # 处理小数位数
            if use_decimal:
                # 确保结果是 Decimal 类型并限制小数位数
                answer = Decimal(str(answer)).quantize(Decimal(f'1e-{decimal_places}'))
                # 确保结果在合理范围内
                if answer < 0 or answer > max_result:
                    continue
                return problem_display, answer
            else:
                # 确保结果为整数
                if answer % 1 != 0:
                    continue
                if answer < 0 or answer > max_result:
                    continue
                return problem_display, int(answer)
        except (ZeroDivisionError, ValueError, decimal.InvalidOperation):
            continue  # 如果不符合要求，重新生成


def generate_application_problem(difficulty, use_decimal, decimal_places):
    """调用大模型生成应用题"""
    prompt = f"生成一个难度为{difficulty}的数学应用题。"
    if use_decimal:
        prompt += f"题目应包含小数运算，小数位数为{decimal_places}。"

    client = OpenAI(
        api_key=API_KEY,
        # base_url="https://ark.cn-beijing.volces.com/api/v3",
        base_url=API_URL,
    )
    # headers = {
    #     'Content-Type': 'application/json',
    #     'Authorization': f'Bearer {API_KEY}'
    # }

    # data = {
    #     'prompt': prompt,
    #     'max_tokens': 150,
    #     'temperature': 0.7,
    #     'stop': ['###']
    # }

    # data = {
    #     "model": MODEL_ID,
    #     "messages": [{"role": "user", "content": prompt}],
    #     "stream": True  # 可选：开启流式输出
    # }

    completion = client.chat.completions.create(
        model=MODEL_ID,  # your model endpoint ID
        messages=[
            # {"role": "system", "content": "你是人工智能助手"},
            {"role": "user", "content": prompt},
        ],
    )
    return completion.choices[0].message.content

    # response = requests.post(API_URL, headers=headers, json=data)
    #
    # if response.status_code == 200:
    #     result = response.json()
    #     problem = result['choices'][0]['text'].strip()
    #     return problem
    # else:
    #     print(f"API调用失败: {response.status_code} - {response.text}")
    #     return None


def generate_complex_problems(count=10, terms=3, difficulty=3, use_decimal=False, decimal_places=1,
                              include_application_problems=False, include_fractions=False, fraction_only=False):
    """生成指定数量的复杂四则运算题目，支持难度分级和小数运算。"""
    problems = []
    
    if fraction_only:
        # 只生成分数题目
        fraction_types = ['basic_fraction', 'mixed_number', 'conversion', 'percentage']
        problems_per_type = max(1, count // len(fraction_types))
        remaining_count = count - (problems_per_type * len(fraction_types))
        
        # 生成各类分数题目
        for _ in range(problems_per_type):
            # 基础分数运算
            frac_problem, frac_answer = generate_fraction_problem(difficulty)
            problems.append((frac_problem, frac_answer))
            
            # 带分数运算
            mixed_problem, mixed_answer = generate_mixed_number_problem(difficulty)
            problems.append((mixed_problem, mixed_answer))
            
            # 分数小数转换
            conv_problem, conv_answer = generate_fraction_decimal_conversion(difficulty)
            problems.append((conv_problem, conv_answer))
            
            # 百分比运算
            perc_problem, perc_answer = generate_percentage_problem(difficulty)
            problems.append((perc_problem, perc_answer))
        
        # 补充剩余题目（随机选择分数类型）
        fraction_functions = [
            generate_fraction_problem,
            generate_mixed_number_problem,
            generate_fraction_decimal_conversion,
            generate_percentage_problem
        ]
        
        for _ in range(remaining_count):
            func = random.choice(fraction_functions)
            problem, answer = func(difficulty)
            problems.append((problem, answer))
            
    elif include_fractions:
        # 混合模式：既有常规题目也有分数题目
        # 计算各类题目的数量分配
        fraction_count = max(1, count // 3)  # 分配约1/3给分数题目
        regular_count = count - fraction_count
        
        # 生成常规题目
        for _ in range(regular_count):
            problem, answer = generate_complex_math_problem(
                max_terms=terms,
                max_result=100000 if difficulty < 5 else 1000000,
                difficulty=difficulty,
                use_decimal=use_decimal,
                decimal_places=decimal_places
            )
            problems.append((problem, answer))

            if include_application_problems:
                application_problem = generate_application_problem(difficulty, use_decimal, decimal_places)
                if application_problem:
                    problems.append((application_problem, None))
        
        # 生成分数相关题目
        fraction_types = ['basic_fraction', 'mixed_number', 'conversion', 'percentage']
        problems_per_type = max(1, fraction_count // len(fraction_types))
        
        for _ in range(problems_per_type):
            # 基础分数运算
            frac_problem, frac_answer = generate_fraction_problem(difficulty)
            problems.append((frac_problem, frac_answer))
            
            # 带分数运算
            mixed_problem, mixed_answer = generate_mixed_number_problem(difficulty)
            problems.append((mixed_problem, mixed_answer))
            
            # 分数小数转换
            conv_problem, conv_answer = generate_fraction_decimal_conversion(difficulty)
            problems.append((conv_problem, conv_answer))
            
            # 百分比运算
            perc_problem, perc_answer = generate_percentage_problem(difficulty)
            problems.append((perc_problem, perc_answer))
    
    else:
        # 只生成常规题目
        for _ in range(count):
            problem, answer = generate_complex_math_problem(
                max_terms=terms,
                max_result=100000 if difficulty < 5 else 1000000,
                difficulty=difficulty,
                use_decimal=use_decimal,
                decimal_places=decimal_places
            )
            problems.append((problem, answer))

            if include_application_problems:
                application_problem = generate_application_problem(difficulty, use_decimal, decimal_places)
                if application_problem:
                    problems.append((application_problem, None))
    
    # 打乱题目顺序（除非是纯分数模式）
    if not fraction_only:
        random.shuffle(problems)
    
    return problems


def print_problems(problems, fraction_only=False):
    """输出题目，表格格式，优化长短题目对齐问题
    - 2项题目：每行输出4个式子，后面加等号
    - 大于2项题目：每行输出3个式子
    - 使用固定列宽和全角字符宽度补偿，确保中文对齐
    """
    print("\n\n[题目]")

    if fraction_only:
        # 纯分数题目模式
        print("\n【分数计算题目】")
        columns = 3
        column_width = 22
        
        # 分栏输出
        for i in range(0, len(problems), columns):
            line_problems = problems[i:i + columns]
            line_output = []

            for problem, answer in line_problems:
                # 计算字符串的显示宽度
                display_width = sum(2 if '\u4e00' <= char <= '\u9fff' else 1 for char in problem)

                # 添加等号并调整宽度
                if '=' not in problem:
                    padded_problem = f"{problem} =".ljust(column_width - (display_width - len(problem)))
                else:
                    padded_problem = problem.ljust(column_width - (display_width - len(problem)))

                line_output.append(padded_problem)

            print("\t".join(line_output))
    else:
        # 混合题目模式
        # 将题目按项数分组
        problems_by_terms = {}
        for problem, answer in problems:
            # 对于分数题目，统一标记为"分数类"
            if any(op in problem for op in ['/', '%']) and not problem.endswith('='):
                terms_key = "分数类"
            else:
                terms = problem.count('+') + problem.count('-') + problem.count('×') + problem.count('÷') + 1
                terms_key = terms
            
            if terms_key not in problems_by_terms:
                problems_by_terms[terms_key] = []
            problems_by_terms[terms_key].append((problem, answer))

        # 输出分组后的题目
        for terms_key, term_problems in problems_by_terms.items():
            if terms_key == "分数类":
                print(f"\n【分数类题目】")
            else:
                print(f"\n【{terms_key}项题目】")

            # 根据项数确定列数和列宽
            if terms_key == "分数类" or terms_key == 2:
                columns = 3
                column_width = 20  # 分数题目需要更宽的列
            else:
                columns = 3
                column_width = 24  # 多项题目列宽

            # 分栏输出，处理中英文混合宽度
            for i in range(0, len(term_problems), columns):
                line_problems = term_problems[i:i + columns]
                line_output = []

                for problem, answer in line_problems:
                    # 计算字符串的显示宽度（中文占2个英文字符宽度）
                    display_width = sum(2 if '\u4e00' <= char <= '\u9fff' else 1 for char in problem)

                    # 添加等号并调整宽度
                    if '=' not in problem:
                        padded_problem = f"{problem} =".ljust(column_width - (display_width - len(problem)))
                    else:
                        padded_problem = problem.ljust(column_width - (display_width - len(problem)))

                    line_output.append(padded_problem)

                print("\t".join(line_output))


def save_to_word(problems, use_decimal=False, filename='math_problems.docx', fraction_only=False):
    """将题目保存为Word文档，按项数分组并分页排版"""
    max_attempts = 3  # 最大尝试次数
    attempt = 1

    while attempt <= max_attempts:
        try:
            doc = Document()

            # 设置窄页边距
            for section in doc.sections:
                section.top_margin = Inches(0.2)
                section.bottom_margin = Inches(0)
                section.left_margin = Inches(0.4)
                section.right_margin = Inches(0.4)

            # 设置字体
            style = doc.styles['Normal']
            font = style.font
            font.name = 'Lucida Console'  # 西文等宽字体

            # 兼容不同版本的字体设置方式
            try:
                style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
            except AttributeError:
                font._element.rFonts.set(qn('w:eastAsia'), '宋体')

            font.size = Pt(12)

            if fraction_only:
                # 纯分数题目模式
                term_groups = {"分数类": problems}
            else:
                # 混合题目模式
                # 按项数分组（3项和4项使用相同排版）
                term_groups = {}
                for problem, answer in problems:
                    # 分离分数类题目
                    if any(op in problem for op in ['/', '%']) and not problem.endswith('='):
                        group_key = "分数类"
                    else:
                        terms = problem.count('+') + problem.count('-') + problem.count('×') + problem.count('÷') + 1
                        group_key = terms if terms <= 2 else "3+"  # 3项和4项合并分组
                    
                    if group_key not in term_groups:
                        term_groups[group_key] = []
                    term_groups[group_key].append((problem, answer))

            # 处理2项题目（每页80道，20行×4列）
            if 2 in term_groups and not use_decimal:
                items = term_groups[2]
                rows_per_page = 25
                cols = 4
                total_pages = (len(items) + rows_per_page * cols - 1) // (rows_per_page * cols)

                for page in range(total_pages):
                    table = doc.add_table(rows=rows_per_page, cols=cols)
                    table.autofit = False
                    table.allow_autofit = False  # 禁止自动调整

                    # 设置固定列宽
                    for row in table.rows:
                        row.height = Inches(0.425)
                        for cell in row.cells:
                            cell.width = Inches(1.9)
                            # 清除段落间距
                            cell.paragraphs[0].paragraph_format.space_after = Pt(0)
                            cell.paragraphs[0].paragraph_format.space_before = Pt(0)

                    # 填充题目
                    start_idx = page * rows_per_page * cols
                    end_idx = min(start_idx + rows_per_page * cols, len(items))
                    for i in range(start_idx, end_idx):
                        row = (i - start_idx) // cols
                        col = (i - start_idx) % cols
                        table.cell(row, col).text = items[i][0] + " ="

            if 2 in term_groups and use_decimal:
                items = term_groups[2]
                rows_per_page = 25
                cols = 3
                total_pages = (len(items) + rows_per_page * cols - 1) // (rows_per_page * cols)

                for page in range(total_pages):
                    table = doc.add_table(rows=rows_per_page, cols=cols)
                    table.autofit = False
                    table.allow_autofit = False  # 禁止自动调整

                    # 设置固定列宽
                    for row in table.rows:
                        row.height = Inches(0.425)
                        for cell in row.cells:
                            cell.width = Inches(2.6)
                            # 清除段落间距
                            cell.paragraphs[0].paragraph_format.space_after = Pt(0)
                            cell.paragraphs[0].paragraph_format.space_before = Pt(0)

                    # 填充题目
                    start_idx = page * rows_per_page * cols
                    end_idx = min(start_idx + rows_per_page * cols, len(items))
                    for i in range(start_idx, end_idx):
                        row = (i - start_idx) // cols
                        col = (i - start_idx) % cols
                        table.cell(row, col).text = items[i][0] + " ="

            # 处理分数类题目
            if "分数类" in term_groups:
                items = term_groups["分数类"]
                rows_per_page = 20
                cols = 3
                total_pages = (len(items) + rows_per_page * cols - 1) // (rows_per_page * cols)

                for page in range(total_pages):
                    table = doc.add_table(rows=rows_per_page, cols=cols)
                    table.autofit = False
                    table.allow_autofit = False

                    # 设置更宽的列宽适应分数
                    for row in table.rows:
                        row.height = Inches(0.6)
                        for cell in row.cells:
                            cell.width = Inches(2.5)
                            cell.paragraphs[0].paragraph_format.space_after = Pt(0)
                            cell.paragraphs[0].paragraph_format.space_before = Pt(0)

                    # 填充题目
                    start_idx = page * rows_per_page * cols
                    end_idx = min(start_idx + rows_per_page * cols, len(items))
                    for i in range(start_idx, end_idx):
                        row = (i - start_idx) // cols
                        col = (i - start_idx) % cols
                        table.cell(row, col).text = items[i][0] + (" =" if "=" not in items[i][0] else "")

            # 处理3项及以上题目（每页24道，8行×3列）
            if "3+" in term_groups and not use_decimal:
                items = term_groups["3+"]
                rows_per_page = 10  # 减少行数给长表达式留空间
                cols = 4
                total_pages = (len(items) + rows_per_page * cols - 1) // (rows_per_page * cols)

                for page in range(total_pages):
                    table = doc.add_table(rows=rows_per_page, cols=cols)
                    table.autofit = False
                    table.allow_autofit = False

                    # 设置更宽的列宽（总宽度7.5英寸，3列每列2.5英寸）
                    for row in table.rows:
                        row.height = Inches(1.063)  # 增加行高
                        for cell in row.cells:
                            cell.width = Inches(2)
                            cell.paragraphs[0].paragraph_format.space_after = Pt(0)
                            cell.paragraphs[0].paragraph_format.space_before = Pt(0)

                    # 填充题目
                    start_idx = page * rows_per_page * cols
                    end_idx = min(start_idx + rows_per_page * cols, len(items))
                    for i in range(start_idx, end_idx):
                        row = (i - start_idx) // cols
                        col = (i - start_idx) % cols
                        table.cell(row, col).text = items[i][0]

                    # 添加分页符（最后一页除外）
                    # if page < total_pages - 1:
                    #     doc.add_page_break()

            if "3+" in term_groups and use_decimal:
                items = term_groups["3+"]
                rows_per_page = 10  # 减少行数给长表达式留空间
                cols = 3
                total_pages = (len(items) + rows_per_page * cols - 1) // (rows_per_page * cols)

                for page in range(total_pages):
                    table = doc.add_table(rows=rows_per_page, cols=cols)
                    table.autofit = False
                    table.allow_autofit = False

                    # 设置更宽的列宽（总宽度7.5英寸，3列每列2.5英寸）
                    for row in table.rows:
                        row.height = Inches(1.063)  # 增加行高
                        for cell in row.cells:
                            cell.width = Inches(2.6)
                            cell.paragraphs[0].paragraph_format.space_after = Pt(0)
                            cell.paragraphs[0].paragraph_format.space_before = Pt(0)

                    # 填充题目
                    start_idx = page * rows_per_page * cols
                    end_idx = min(start_idx + rows_per_page * cols, len(items))
                    for i in range(start_idx, end_idx):
                        row = (i - start_idx) // cols
                        col = (i - start_idx) % cols
                        table.cell(row, col).text = items[i][0]

                    # 添加分页符（最后一页除外）
                    # if page < total_pages - 1:
                    #     doc.add_page_break()

            # 保存文档
            doc.save(filename)
            print(f"已成功保存文档：{filename}")
            return True

        except Exception as e:
            print(f"\n保存文件失败 (尝试 {attempt}/{max_attempts}): {str(e)}")

            # 检查文件是否被占用
            if os.path.exists(filename):
                try:
                    # 尝试重命名文件测试是否被占用
                    temp_name = f"{filename}.temp"
                    os.rename(filename, temp_name)
                    os.rename(temp_name, filename)
                except OSError:
                    print("提示：文件可能已被打开，请关闭后再试。")

            # 询问用户是否重试
            choice = input("\n按 Y 重试，按 N 取消: ").strip().lower()
            if choice != 'y':
                print("操作已取消。")
                return False

            attempt += 1
            print("正在重试...")
            time.sleep(1)  # 等待1秒再重试

    print(f"\n已达到最大尝试次数 ({max_attempts})，保存文件失败。")
    return False


def main():
    print("数学题目生成器（增强版 - 含分数计算）")
    print("难度分级：")
    print("1-简单（加减法，小数字）")
    print("2-中等（包含少量乘除法）")
    print("3-较难（完整四则运算，有括号）")
    print("4-困难（更大数字，更多括号）")
    print("5-极难（复杂嵌套，大数运算）")

    difficulty = int(input(f"请选择难度级别(1-5): "))
    terms = int(input(f"请输入题目的项数: "))
    count = int(input(f"请输入题目的数量: "))

    use_decimal = (input("是否使用小数运算？(默认y): ").lower() or "y").startswith('y')
    decimal_places = 2
    if use_decimal:
        decimal_places = int(input("请输入小数位数(默认1): ") or "1")

    include_application_problems = (input("是否包含应用题？(默认n): ").lower() or "n").startswith('y')
    fraction_mode = input("分数题目模式 (1-混合生成 2-单独生成 3-不生成) [默认1]: ").strip() or "1"
    
    if fraction_mode == "2":
        # 单独生成分数题目
        fraction_only = True
        include_fractions = True
        print("\n注意：将单独生成分数计算题目")
    elif fraction_mode == "3":
        # 不生成分数题目
        fraction_only = False
        include_fractions = False
    else:
        # 混合生成（默认）
        fraction_only = False
        include_fractions = (input("是否包含分数计算题目？(默认y): ").lower() or "y").startswith('y')

    all_problems = generate_complex_problems(
        terms=terms,
        count=count,
        difficulty=difficulty,
        use_decimal=use_decimal,
        decimal_places=decimal_places,
        include_application_problems=include_application_problems,
        include_fractions=include_fractions,
        fraction_only=fraction_only
    )

    # 输出题目和答案
    print_problems(all_problems, fraction_only=fraction_only)

    # 保存为Word文档
    save_to_word(all_problems, use_decimal, filename='math_problems.docx', fraction_only=fraction_only)
    print("\n已生成可打印的Word文档：math_problems.docx")


if __name__ == "__main__":
    main()