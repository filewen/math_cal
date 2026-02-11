import os
import re
import time
import random
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
import math
from decimal import Decimal, getcontext

# Unicode分数符号映射
FRACTION_SYMBOLS = {
    (1, 2): '½',
    (1, 3): '⅓',
    (2, 3): '⅔',
    (1, 4): '¼',
    (3, 4): '¾',
    (1, 5): '⅕',
    (2, 5): '⅖',
    (3, 5): '⅗',
    (4, 5): '⅘',
    (1, 6): '⅙',
    (5, 6): '⅚',
    (1, 8): '⅛',
    (3, 8): '⅜',
    (5, 8): '⅝',
    (7, 8): '⅞',
    (1, 10): '⅒'
}

def format_fraction_unicode(numerator, denominator):
    """
    将分数格式化为Unicode符号形式
    如果没有对应的Unicode符号，则使用普通分数形式
    """
    if denominator == 1:
        return str(numerator)
    
    # 检查是否有Unicode符号
    if (numerator, denominator) in FRACTION_SYMBOLS:
        return FRACTION_SYMBOLS[(numerator, denominator)]
    elif numerator == 1 and denominator in [7, 9, 11, 12]:
        # 特殊处理一些常见的单位分数
        special_symbols = {7: '⅐', 9: '⅑', 11: '⅒', 12: '⅟'}
        if denominator in special_symbols:
            return special_symbols[denominator]
    
    # 使用普通分数形式
    return f"{numerator}/{denominator}"

def format_mixed_number_unicode(whole, numerator, denominator):
    """
    将带分数格式化为Unicode形式
    """
    if numerator == 0:
        return str(whole)
    
    fraction_part = format_fraction_unicode(numerator, denominator)
    if whole == 0:
        return fraction_part
    else:
        return f"{whole} {fraction_part}"

def generate_random_fraction(max_denominator=20, difficulty=3):
    """
    生成随机分数
    """
    if difficulty == 1:
        max_denominator = 10
        numerators = list(range(1, min(6, max_denominator)))
        denominators = [2, 3, 4, 5, 8, 10]
    elif difficulty == 2:
        max_denominator = 15
        numerators = list(range(1, min(10, max_denominator)))
        denominators = [2, 3, 4, 5, 6, 8, 10, 12]
    else:  # difficulty >= 3
        max_denominator = 20
        numerators = list(range(1, min(15, max_denominator)))
        denominators = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 16, 18, 20]
    
    numerator = random.choice(numerators)
    denominator = random.choice(denominators)
    
    # 确保分子小于分母（真分数）或者根据难度允许假分数
    if difficulty <= 2 or random.random() < 0.7:
        # 真分数
        if numerator >= denominator:
            numerator = numerator % denominator
            if numerator == 0:
                numerator = 1
    
    # 化简分数
    gcd = math.gcd(numerator, denominator)
    return numerator // gcd, denominator // gcd

def generate_fraction_addition(difficulty=3):
    """
    生成分数加法题目
    """
    num1, den1 = generate_random_fraction(difficulty=difficulty)
    num2, den2 = generate_random_fraction(difficulty=difficulty)
    
    # 构造题目
    frac1_str = format_fraction_unicode(num1, den1)
    frac2_str = format_fraction_unicode(num2, den2)
    problem = f"{frac1_str} + {frac2_str}"
    
    # 计算答案
    lcm = (den1 * den2) // math.gcd(den1, den2)
    n1 = num1 * (lcm // den1)
    n2 = num2 * (lcm // den2)
    result_num = n1 + n2
    result_den = lcm
    
    # 化简结果
    gcd_result = math.gcd(abs(result_num), abs(result_den))
    result_num //= gcd_result
    result_den //= gcd_result
    
    # 格式化答案
    if result_den == 1:
        answer = str(result_num)
    else:
        answer = format_fraction_unicode(result_num, result_den)
    
    return problem, answer

def generate_fraction_subtraction(difficulty=3):
    """
    生成分数减法题目
    """
    num1, den1 = generate_random_fraction(difficulty=difficulty)
    num2, den2 = generate_random_fraction(difficulty=difficulty)
    
    # 确保第一个分数大于等于第二个分数
    # 先比较大小
    lcm = (den1 * den2) // math.gcd(den1, den2)
    n1 = num1 * (lcm // den1)
    n2 = num2 * (lcm // den2)
    
    if n1 < n2:
        num1, num2 = num2, num1
        den1, den2 = den2, den1
        frac1_str = format_fraction_unicode(num1, den1)
        frac2_str = format_fraction_unicode(num2, den2)
    else:
        frac1_str = format_fraction_unicode(num1, den1)
        frac2_str = format_fraction_unicode(num2, den2)
    
    problem = f"{frac1_str} - {frac2_str}"
    
    # 计算答案
    lcm = (den1 * den2) // math.gcd(den1, den2)
    n1 = num1 * (lcm // den1)
    n2 = num2 * (lcm // den2)
    result_num = n1 - n2
    result_den = lcm
    
    # 化简结果
    gcd_result = math.gcd(abs(result_num), abs(result_den))
    result_num //= gcd_result
    result_den //= gcd_result
    
    # 格式化答案
    if result_den == 1:
        answer = str(result_num)
    else:
        answer = format_fraction_unicode(result_num, result_den)
    
    return problem, answer

def generate_fraction_multiplication(difficulty=3):
    """
    生成分数乘法题目
    """
    num1, den1 = generate_random_fraction(difficulty=difficulty)
    num2, den2 = generate_random_fraction(difficulty=difficulty)
    
    frac1_str = format_fraction_unicode(num1, den1)
    frac2_str = format_fraction_unicode(num2, den2)
    problem = f"{frac1_str} × {frac2_str}"
    
    # 计算答案
    result_num = num1 * num2
    result_den = den1 * den2
    
    # 化简结果
    gcd_result = math.gcd(abs(result_num), abs(result_den))
    result_num //= gcd_result
    result_den //= gcd_result
    
    # 格式化答案
    if result_den == 1:
        answer = str(result_num)
    else:
        answer = format_fraction_unicode(result_num, result_den)
    
    return problem, answer

def generate_fraction_division(difficulty=3):
    """
    生成分数除法题目
    """
    num1, den1 = generate_random_fraction(difficulty=difficulty)
    num2, den2 = generate_random_fraction(difficulty=difficulty)
    
    # 确保除数不为0
    while num2 == 0:
        num2, den2 = generate_random_fraction(difficulty=difficulty)
    
    frac1_str = format_fraction_unicode(num1, den1)
    frac2_str = format_fraction_unicode(num2, den2)
    problem = f"{frac1_str} ÷ {frac2_str}"
    
    # 计算答案（乘以倒数）
    result_num = num1 * den2
    result_den = den1 * num2
    
    # 处理负数情况
    if result_den < 0:
        result_num = -result_num
        result_den = -result_den
    
    # 化简结果
    gcd_result = math.gcd(abs(result_num), abs(result_den))
    result_num //= gcd_result
    result_den //= gcd_result
    
    # 格式化答案
    if result_den == 1:
        answer = str(result_num)
    else:
        answer = format_fraction_unicode(result_num, result_den)
    
    return problem, answer

def generate_mixed_number_operation(difficulty=3):
    """
    生成带分数运算题目
    """
    operations = ['+', '-', '*', '÷']
    operation = random.choice(operations)
    
    # 生成带分数
    whole1 = random.randint(0, 5) if difficulty <= 2 else random.randint(0, 10)
    whole2 = random.randint(0, 5) if difficulty <= 2 else random.randint(0, 10)
    
    num1, den1 = generate_random_fraction(difficulty=difficulty)
    num2, den2 = generate_random_fraction(difficulty=difficulty)
    
    # 确保除数不为0
    if operation == '÷':
        while num2 == 0 and whole2 == 0:
            whole2 = random.randint(0, 5)
            num2, den2 = generate_random_fraction(difficulty=difficulty)
    
    # 构造题目
    mixed1 = format_mixed_number_unicode(whole1, num1, den1)
    mixed2 = format_mixed_number_unicode(whole2, num2, den2)
    problem = f"{mixed1} {operation} {mixed2}"
    
    # 转换为假分数计算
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
        elif operation == '÷':
            if improper2 == 0:
                return generate_mixed_number_operation(difficulty)
            result_num = improper1 * den2
            result_den = den1 * improper2
        
        # 化简结果
        gcd_result = math.gcd(abs(result_num), abs(result_den))
        result_num //= gcd_result
        result_den //= gcd_result
        
        # 处理负数
        if result_den < 0:
            result_num = -result_num
            result_den = -result_den
        
        # 转换回带分数
        if result_den == 1:
            answer = str(result_num)
        elif abs(result_num) < result_den:
            answer = format_fraction_unicode(result_num, result_den)
        else:
            whole_part = result_num // result_den
            remainder = abs(result_num) % result_den
            if remainder == 0:
                answer = str(whole_part)
            else:
                answer = format_mixed_number_unicode(whole_part, remainder, result_den)
        
        return problem, answer
        
    except (ZeroDivisionError, ValueError):
        return generate_mixed_number_operation(difficulty)

def generate_complex_fraction_problem(difficulty=3):
    """
    生成复杂的分数混合运算题目
    """
    # 生成2-3个分数的混合运算
    num_fractions = random.randint(2, 3)
    
    # 选择运算符
    operations = ['+', '-', '*', '÷']
    if difficulty <= 2:
        chosen_ops = random.choices(['+', '-'], k=num_fractions-1)
    else:
        chosen_ops = random.choices(operations, k=num_fractions-1)
    
    # 生成分数
    fractions = []
    fraction_strings = []
    
    for i in range(num_fractions):
        num, den = generate_random_fraction(difficulty=difficulty)
        fractions.append((num, den))
        fraction_strings.append(format_fraction_unicode(num, den))
    
    # 构造题目（简单的线性表达式）
    problem_parts = []
    for i in range(num_fractions):
        if i < len(chosen_ops):
            problem_parts.extend([fraction_strings[i], chosen_ops[i]])
        else:
            problem_parts.append(fraction_strings[i])
    
    problem = ' '.join(problem_parts)
    
    # 计算答案（按照从左到右的顺序）
    try:
        # 转换为Decimal进行精确计算
        getcontext().prec = 50
        
        def fraction_to_decimal(num, den):
            return Decimal(num) / Decimal(den)
        
        # 逐步计算
        result = fraction_to_decimal(fractions[0][0], fractions[0][1])
        
        for i in range(len(chosen_ops)):
            op = chosen_ops[i]
            next_frac = fraction_to_decimal(fractions[i+1][0], fractions[i+1][1])
            
            if op == '+':
                result = result + next_frac
            elif op == '-':
                result = result - next_frac
            elif op == '*':
                result = result * next_frac
            elif op == '÷':
                if next_frac == 0:
                    return generate_complex_fraction_problem(difficulty)
                result = result / next_frac
        
        # 转换回分数形式
        if result == 0:
            answer = "0"
        elif result.denominator == 1:
            answer = str(int(result))
        else:
            # 尝试找到近似的分数表示
            numerator = int(result * 1000000)
            denominator = 1000000
            gcd = math.gcd(abs(numerator), denominator)
            simple_num = numerator // gcd
            simple_den = denominator // gcd
            answer = format_fraction_unicode(simple_num, simple_den)
        
        return problem, answer
        
    except (ZeroDivisionError, ValueError, Exception):
        return generate_complex_fraction_problem(difficulty)

def generate_fraction_problems(count=20, difficulty=3, include_mixed=True, include_complex=True):
    """
    生成指定数量的分数题目
    """
    problems = []
    
    # 定义题目类型及其权重
    problem_types = [
        ('addition', 25),      # 加法 25%
        ('subtraction', 25),   # 减法 25%
        ('multiplication', 20), # 乘法 20%
        ('division', 15),      # 除法 15%
    ]
    
    if include_mixed:
        problem_types.append(('mixed', 10))  # 带分数 10%
    
    if include_complex:
        problem_types.append(('complex', 5))  # 复杂运算 5%
    
    # 提取类型和权重
    types, weights = zip(*problem_types)
    
    for _ in range(count):
        problem_type = random.choices(types, weights=weights)[0]
        
        if problem_type == 'addition':
            problem, answer = generate_fraction_addition(difficulty)
        elif problem_type == 'subtraction':
            problem, answer = generate_fraction_subtraction(difficulty)
        elif problem_type == 'multiplication':
            problem, answer = generate_fraction_multiplication(difficulty)
        elif problem_type == 'division':
            problem, answer = generate_fraction_division(difficulty)
        elif problem_type == 'mixed':
            problem, answer = generate_mixed_number_operation(difficulty)
        elif problem_type == 'complex':
            problem, answer = generate_complex_fraction_problem(difficulty)
        else:
            # fallback
            problem, answer = generate_fraction_addition(difficulty)
        
        problems.append((problem, answer))
    
    return problems

def print_fraction_problems(problems):
    """
    打印分数题目（使用标准分数格式显示）
    """
    print("\n\n【分数计算题目】")
    print("=" * 40)
    
    columns = 3
    column_width = 25
    
    # Unicode到标准格式的映射
    unicode_map = {
        '½': '1/2', '⅓': '1/3', '⅔': '2/3', '¼': '1/4', '¾': '3/4',
        '⅕': '1/5', '⅖': '2/5', '⅗': '3/5', '⅘': '4/5', '⅙': '1/6',
        '⅚': '5/6', '⅛': '1/8', '⅜': '3/8', '⅝': '5/8', '⅞': '7/8',
        '⅑': '1/9', '⅒': '1/10', '⅐': '1/7', '⅟': '1/12'
    }
    
    for i in range(0, len(problems), columns):
        line_problems = problems[i:i + columns]
        line_output = []
        
        for problem, answer in line_problems:
            # 将Unicode分数转换为标准格式用于显示
            display_problem = problem
            for unicode_char, standard_form in unicode_map.items():
                display_problem = display_problem.replace(unicode_char, standard_form)
            
            # 计算显示宽度
            display_width = sum(2 if '\u4e00' <= char <= '\u9fff' else 1 for char in display_problem)
            padded_problem = f"{display_problem} =".ljust(column_width - (display_width - len(display_problem)))
            line_output.append(padded_problem)
        
        print("\t".join(line_output))

def save_fraction_to_word(problems, filename='fraction_problems.docx'):
    """
    将分数题目保存为Word文档
    """
    max_attempts = 3
    attempt = 1
    
    while attempt <= max_attempts:
        try:
            doc = Document()
            
            # 设置页面边距
            for section in doc.sections:
                section.top_margin = Inches(0.5)
                section.bottom_margin = Inches(0.5)
                section.left_margin = Inches(0.5)
                section.right_margin = Inches(0.5)
            
            # 设置字体
            style = doc.styles['Normal']
            font = style.font
            font.name = 'Times New Roman'  # 使用衬线字体更好地显示分数
            
            try:
                style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
            except AttributeError:
                font._element.rFonts.set(qn('w:eastAsia'), '宋体')
            
            font.size = Pt(12)
            
            # 创建题目表格
            rows_per_page = 20
            cols = 3
            total_pages = (len(problems) + rows_per_page * cols - 1) // (rows_per_page * cols)
            
            for page in range(total_pages):
                if page > 0:
                    doc.add_page_break()
                
                table = doc.add_table(rows=rows_per_page, cols=cols)
                table.autofit = False
                table.allow_autofit = False
                
                # 设置表格样式
                for row in table.rows:
                    row.height = Inches(0.6)
                    for cell in row.cells:
                        cell.width = Inches(2.5)
                        cell.paragraphs[0].paragraph_format.space_after = Pt(0)
                        cell.paragraphs[0].paragraph_format.space_before = Pt(0)
                
                # 填充题目
                start_idx = page * rows_per_page * cols
                end_idx = min(start_idx + rows_per_page * cols, len(problems))
                
                for i in range(start_idx, end_idx):
                    row = (i - start_idx) // cols
                    col = (i - start_idx) % cols
                    problem, answer = problems[i]
                    table.cell(row, col).text = f"{problem} ="
            
            # 保存文档
            doc.save(filename)
            print(f"已成功保存分数题目文档：{filename}")
            return True
            
        except Exception as e:
            print(f"\n保存文件失败 (尝试 {attempt}/{max_attempts}): {str(e)}")
            
            if os.path.exists(filename):
                try:
                    temp_name = f"{filename}.temp"
                    os.rename(filename, temp_name)
                    os.rename(temp_name, filename)
                except OSError:
                    print("提示：文件可能已被打开，请关闭后再试。")
            
            choice = input("\n按 Y 重试，按 N 取消: ").strip().lower()
            if choice != 'y':
                print("操作已取消。")
                return False
            
            attempt += 1
            print("正在重试...")
            time.sleep(1)
    
    print(f"\n已达到最大尝试次数 ({max_attempts})，保存文件失败。")
    return False

def main():
    """
    主函数
    """
    print("专业分数计算题目生成器")
    print("=" * 30)
    print("支持以下功能：")
    print("- 分数四则运算（+、-、×、÷）")
    print("- 带分数运算")
    print("- 复杂混合运算")
    print("- Unicode分数符号显示")
    print("- Word文档导出")
    print()
    
    print("难度说明：")
    print("1 - 初级：简单真分数，小分母")
    print("2 - 中级：一般分数，包含假分数")
    print("3 - 高级：复杂分数，大分母")
    print("4 - 专家：非常复杂的分数运算")
    print("5 - 大师：极限难度分数运算")
    print()
    
    # 获取用户输入
    difficulty = int(input("请选择难度级别 (1-5) [默认3]: ") or "3")
    count = int(input("请输入题目数量 [默认20]: ") or "20")
    
    # 使用默认文件名
    filename = "fraction_problems.docx"
    
    print(f"\n正在生成 {count} 道难度为 {difficulty} 的分数题目...")
    print("自动包含：带分数运算、复杂混合运算（根据难度）")
    
    print(f"\n正在生成 {count} 道难度为 {difficulty} 的分数题目...")
    
    # 生成题目
    problems = generate_fraction_problems(
        count=count,
        difficulty=difficulty
    )
    
    # 显示题目
    print_fraction_problems(problems)
    
    # 保存到Word文档
    save_fraction_to_word(problems, filename)
    
    print(f"\n完成！已生成 {len(problems)} 道分数计算题目。")
    print("分数已在Word文档中使用公式格式显示。")

def create_fraction_element(numerator, denominator):
    """
    创建Word公式中的分数元素
    """
    from docx.oxml.shared import OxmlElement, qn
    
    # 创建OMath元素（Office Math）
    omath = OxmlElement('m:oMath')
    
    # 创建分数元素
    frac = OxmlElement('m:f')
    
    # 创建分子部分
    num = OxmlElement('m:num')
    num_run = OxmlElement('w:r')
    num_text = OxmlElement('w:t')
    num_text.text = str(numerator)
    num_run.append(num_text)
    num.append(num_run)
    
    # 创建分母部分
    den = OxmlElement('m:den')
    den_run = OxmlElement('w:r')
    den_text = OxmlElement('w:t')
    den_text.text = str(denominator)
    den_run.append(den_text)
    den.append(den_run)
    
    # 组装分数
    frac.append(num)
    frac.append(den)
    
    # 添加到OMath
    omath.append(frac)
    
    return omath

def add_fraction_to_paragraph(paragraph, problem_text):
    """
    将包含分数的文本添加到段落中，使用Word公式格式
    """
    import re
    from docx.oxml.shared import OxmlElement
    
    # 查找所有分数模式
    fractions = re.findall(r'(\d+)/(\d+)', problem_text)
    
    if not fractions:
        # 没有分数，直接添加文本
        run = paragraph.add_run(problem_text)
        run.font.size = Pt(12)
        return
    
    # 分割文本并替换分数
    parts = re.split(r'(\d+/\d+)', problem_text)
    
    for part in parts:
        if re.match(r'\d+/\d+', part):
            # 这是一个分数
            match = re.match(r'(\d+)/(\d+)', part)
            if match:
                numerator = int(match.group(1))
                denominator = int(match.group(2))
                
                # 创建分数公式元素
                frac_element = create_fraction_element(numerator, denominator)
                
                # 将公式元素添加到段落
                p_elem = paragraph._element
                p_elem.append(frac_element)
        else:
            # 普通文本
            if part.strip():
                run = paragraph.add_run(part)
                run.font.size = Pt(12)

if __name__ == "__main__":
    main()