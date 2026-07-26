import os
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font


class ExamRecord:
    """错题记录 Excel 管理器。

    数据结构：
    - Sheet 名 = 一级考点（截断到 31 字符，Excel 限制）
    - 列：编号 | 二级知识点 | 做题次数 | 第1次 | 第2次 | ...
    - 错题标红字体
    """

    RED_FONT = Font(color="FF0000")
    HEADERS = ["编号", "二级知识点", "做题次数"]

    def __init__(self, xlsx_path: str):
        self.xlsx_path = xlsx_path

    def _sanitize_sheet_name(self, name: str) -> str:
        """截断并去除 Excel sheet 名不允许的字符。"""
        forbidden = "[]:*?/\\"
        for ch in forbidden:
            name = name.replace(ch, "")
        return name[:31]

    def save_answer(
        self,
        qid: str,
        category_l1: str,
        category_l2: str,
        user_answers: list[str],
        correct_answers: list[str],
        is_correct: bool,
    ) -> None:
        """保存一次答题记录，立即写入磁盘。"""
        sheet_name = self._sanitize_sheet_name(category_l1 or "未分类")

        if os.path.exists(self.xlsx_path):
            wb = load_workbook(self.xlsx_path)
        else:
            wb = Workbook()
            wb.active.title = sheet_name
            wb.active.append(self.HEADERS)

        if sheet_name not in wb.sheetnames:
            ws = wb.create_sheet(title=sheet_name)
            ws.append(self.HEADERS)
        else:
            ws = wb[sheet_name]

        # 移除新建工作簿时自带的空 sheet
        default_names = ["Sheet", "sheet", "工作表"]
        for dn in default_names:
            if dn in wb.sheetnames and dn != sheet_name:
                del wb[dn]

        # 查找或创建行
        row_idx = None
        for row in ws.iter_rows(min_row=2, max_col=1, values_only=False):
            if row[0].value == qid:
                row_idx = row[0].row
                break

        if row_idx is None:
            row_idx = ws.max_row + 1
            ws.cell(row=row_idx, column=1, value=qid)
            ws.cell(row=row_idx, column=2, value=category_l2 or "")

        # 递增做题次数
        count_cell = ws.cell(row=row_idx, column=3)
        count = (count_cell.value or 0) + 1
        count_cell.value = count

        # 写入第 N 次答案
        col = 3 + count  # 第 count 次 → 列号 = 3 + count
        header_cell = ws.cell(row=1, column=col)
        header_cell.value = f"第{count}次"

        user_str = ",".join(user_answers)
        if is_correct:
            ws.cell(row=row_idx, column=col, value=user_str)
        else:
            correct_str = ",".join(correct_answers)
            cell = ws.cell(row=row_idx, column=col, value=f"{user_str} (正解: {correct_str})")
            cell.font = self.RED_FONT

        wb.save(self.xlsx_path)
        wb.close()

    def close(self):
        pass  # 每次 save_answer 已即时保存，无需额外操作

    def clear_question(self, qid: str, category_l1: str) -> bool:
        """删除某道题的所有记录（整行）。返回是否成功。"""
        sheet_name = self._sanitize_sheet_name(category_l1 or "未分类")

        if not os.path.exists(self.xlsx_path):
            return False

        wb = load_workbook(self.xlsx_path)

        if sheet_name not in wb.sheetnames:
            wb.close()
            return False

        ws = wb[sheet_name]
        for row in ws.iter_rows(min_row=2, max_col=1, values_only=False):
            if row[0].value == qid:
                ws.delete_rows(row[0].row)
                wb.save(self.xlsx_path)
                wb.close()
                return True

        wb.close()
        return False
