"""기존 python-pptx 의존성이 있는 환경에서 실제 생성 표를 확인한다."""
import calendar
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest

from pptx import Presentation
from pptx.util import Inches

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ppt_template_generator import BudgetCalendarTemplate, main


class CalendarTableTests(unittest.TestCase):
    def test_generated_dates_match_weekday_headers(self):
        template = BudgetCalendarTemplate()
        for month in range(1, 13):
            template.create_calendar_slide(2026, month)
            slide = template.prs.slides[-1]
            table = next(shape.table for shape in slide.shapes if shape.has_table)
            expected_weeks = calendar.Calendar(calendar.SUNDAY).monthdayscalendar(2026, month)
            self.assertEqual([cell.text for cell in table.rows[0].cells],
                             ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'])
            for row_index, week in enumerate(expected_weeks, start=1):
                for column_index, day in enumerate(week):
                    if day:
                        self.assertEqual(table.cell(row_index, column_index).text.splitlines()[0], str(day))
            committee_day = template.calculate_schedule(2026, month)['committee_day']
            committee_cells = [cell.text for row in table.rows for cell in row.cells if '운영위원회' in cell.text]
            self.assertEqual(committee_cells, [f'{committee_day}\n운영위원회'])
        self.assertEqual(len(template.prs.slides), 12)

    def test_shapes_stay_inside_slide_and_boxes_match_cells(self):
        template = BudgetCalendarTemplate()
        left, width = template.TABLE_LEFT, template.TABLE_WIDTH / 7
        # 2027-05, 2028-01 등 1일이 토요일인 달과 화요일 규칙 달을 모두 포함한다.
        for year in (2026, 2027, 2028):
            for month in range(1, 13):
                slide = template.create_calendar_slide(year, month)
                for shape in slide.shapes:
                    self.assertTrue(shape.left >= 0 and shape.left + shape.width <= template.SLIDE_WIDTH
                                    and shape.top >= 0 and shape.top + shape.height <= template.SLIDE_HEIGHT,
                                    f'{year}-{month} {shape.name}')

                schedule = template.calculate_schedule(year, month)
                saturdays = [day for day in schedule['approval_days'] if calendar.weekday(year, month, day) == 5]
                boxes = [s for s in slide.shapes if s.has_text_frame and s.text_frame.text == '결재일']
                self.assertEqual(len(boxes), len(saturdays), f'{year}-{month}')
                for box, day in zip(boxes, saturdays):
                    first_column = 6 if day == 1 else 5  # 1일이 토요일이면 한 칸만
                    self.assertAlmostEqual(box.left, left + width * first_column, delta=2)
                    self.assertAlmostEqual(box.left + box.width, left + width * 7, delta=3)

                executions = [s for s in slide.shapes if s.has_text_frame and s.text_frame.text == '예산집행일']
                notes = [s for s in slide.shapes if s.has_text_frame and '결재 난 건' in s.text_frame.text]
                self.assertEqual((len(executions), len(notes)), (2, 2))
                for box, note in zip(executions, notes):
                    if template.uses_saturday_rule(year, month):
                        self.assertLess(note.left + note.width, box.left)
                        self.assertTrue(note.text_frame.text.endswith('->'))
                    else:
                        self.assertGreater(note.left, box.left + box.width)

    def test_formatting_is_readable_by_powerpoint(self):
        # PowerPoint는 XML 요소 순서가 틀린 서식을 조용히 무시하므로 순서까지 확인한다.
        slide = BudgetCalendarTemplate().create_calendar_slide(2027, 5)
        table = next(shape.table for shape in slide.shapes if shape.has_table)
        for row in table.rows:
            for cell in row.cells:
                tags = [child.tag.split('}')[1] for child in cell._tc.tcPr]
                self.assertEqual(tags, ['lnL', 'lnR', 'lnT', 'lnB', 'solidFill'])

        run = table.cell(5, 0).text_frame.paragraphs[1].runs[0]  # 2027-05-23 운영위원회
        self.assertEqual([child.tag.split('}')[1] for child in run._r.rPr],
                         ['solidFill', 'highlight', 'latin'])
        self.assertEqual(run._r.rPr[1][0].get('val'), 'FFD700')

        note = next(s for s in slide.shapes if s.has_text_frame and '결재 난 건' in s.text_frame.text)
        self.assertEqual(note.text_frame.paragraphs[0].runs[0]._r.rPr[1].tag.split('}')[1], 'highlight')

        header = next(s for s in slide.shapes
                      if s.has_text_frame and s.text_frame.text.startswith('예산집행캘린더'))
        self.assertEqual((header.top, header.height), (Inches(0.28), Inches(0.61)))
        self.assertEqual((header.text_frame.margin_top, header.text_frame.margin_bottom), (0, 0))

    def test_footer_follows_monthly_rule(self):
        template = BudgetCalendarTemplate()
        for month, weekday, committee in ((1, '화요일', '마지막 일요일의 7일 전'),
                                          (3, '화요일', '이번 달 마지막 일요일'),
                                          (6, '토요일', '마지막 일요일의 7일 전')):
            slide = template.create_calendar_slide(2026, month)
            footer = next(s.text_frame.text for s in slide.shapes
                          if s.has_text_frame and s.text_frame.text.startswith('*'))
            self.assertEqual(footer, f'* 예산집행일: 둘째·넷째 {weekday} (전 주 토요일 24:00까지 결재 완료)\n'
                                     f'* 운영위원회의: {committee}')

    def test_year_argument(self):
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            main(['2027'], output_dir=Path(directory))
            output = next(Path(directory).glob('2027_Budget_Calendar_*.pptx'))
            slides = Presentation(output).slides
            self.assertEqual(len(slides), 12)
            self.assertTrue(any(s.has_text_frame and '27.01' in s.text_frame.text for s in slides[0].shapes))


if __name__ == '__main__':
    unittest.main()
