from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
import os
import time
from typing import List, Tuple
from contextlib import contextmanager


@contextmanager
def safe_docx_context(filename: str):
    """安全处理Word文档的上下文管理器"""
    doc = Document()
    try:
        yield doc
        doc.save(filename)
    except Exception as e:
        print(f"文档保存失败: {str(e)}")
        raise


def configure_document(doc: Document) -> None:
    """配置文档基本样式"""
    for section in doc.sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)

    style = doc.styles['Normal']
    font = style.font
    font.name = 'Consolas'
    font.size = Pt(12)
    try:
        style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    except AttributeError:
        pass


def save_to_word(problems: List[Tuple[str, float]], filename: str = 'math_problems.docx') -> bool:
    """保存题目到Word文档"""
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        try:
            with safe_docx_context(filename) as doc:
                configure_document(doc)
                # 分组逻辑和表格生成（与之前相同但更模块化）
                # ...
            return True
        except Exception as e:
            print(f"尝试 {attempt}/{max_attempts} 失败: {str(e)}")
            if attempt < max_attempts:
                time.sleep(1)
    return False