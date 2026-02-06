from decimal import Decimal, getcontext
import decimal

# 配置Decimal环境
getcontext().prec = 20
getcontext().traps[decimal.Inexact] = False
decimal.getcontext().capitals = 0  # 禁用科学计数法的大写E显示

# 执行计算
calculation = Decimal(560) / Decimal("0.1")

# 各种输出方式
print("原始结果:", calculation)            # 可能显示为5.6E+3
print("标准小数显示:", f"{calculation:f}")  # 5600.000000
print("清理后结果:", calculation.normalize())  # 5600

# 直接转换为字符串（不带科学计数法）
str_result = format(calculation, "f")
print("字符串格式:", str_result)  # "5600.000000"