"""
재정집행일정 PPT 자동화 템플릿
- 원본 PPT의 디자인 서식을 추출하여 자동 생성
- 규정: 둘째·넷째 화요일 예산지급 (2026년 6월부터 토요일)
- 결재일: 지급 전주 금요일/토요일
- 운영위원회의: 마지막주 전주 일요일
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import nsdecls
from pptx.oxml import parse_xml
import argparse
import calendar
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path

class BudgetCalendarTemplate:
    """예산집행 캘린더 PPT 템플릿"""
    
    # 색상 팔레트 (튜플로 저장, 사용 시 RGBColor로 변환)
    _COLOR_BLUE_RGB = (0, 97, 255)      # #0061FF - 집행일, 월 숫자
    _COLOR_PINK_RGB = (253, 121, 168)   # #FD79A8 - 결재일
    _COLOR_SUNDAY_RGB = (253, 121, 168) # 일요일 색상
    _COLOR_SATURDAY_RGB = (68, 114, 196) # #4472C4 - 토요일 파란색
    _COLOR_WHITE_RGB = (255, 255, 255)
    _COLOR_BLACK_RGB = (0, 0, 0)
    _COLOR_BG_RGB = (244, 248, 251)     # #F4F8FB - 배경색
    _COLOR_PREV_MONTH_RGB = (192, 211, 222) # #C0D3DE - 지난달 날짜
    _COLOR_GOLD_RGB = (255, 215, 0)     # 황금색 - 운영위원회

    # RGBColor 객체
    COLOR_BLUE = RGBColor(*_COLOR_BLUE_RGB)
    COLOR_PINK = RGBColor(*_COLOR_PINK_RGB)
    COLOR_SUNDAY = RGBColor(*_COLOR_SUNDAY_RGB)
    COLOR_SATURDAY = RGBColor(*_COLOR_SATURDAY_RGB)
    COLOR_WHITE = RGBColor(*_COLOR_WHITE_RGB)
    COLOR_BLACK = RGBColor(*_COLOR_BLACK_RGB)
    COLOR_BG = RGBColor(*_COLOR_BG_RGB)
    COLOR_PREV_MONTH = RGBColor(*_COLOR_PREV_MONTH_RGB)
    COLOR_GOLD = RGBColor(*_COLOR_GOLD_RGB)
    
    # 레이아웃 설정
    SLIDE_WIDTH = Inches(10)
    SLIDE_HEIGHT = Inches(7.5)
    
    # 표 설정
    TABLE_LEFT = Inches(0.65)
    TABLE_TOP = Inches(1.59)
    TABLE_WIDTH = Inches(8.71)
    TABLE_HEIGHT = Inches(5.43)
    
    # 폰트 설정
    FONT_TITLE = "NanumSquare Bold"
    FONT_BODY = "NanumSquare Bold"
    
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = self.SLIDE_WIDTH
        self.prs.slide_height = self.SLIDE_HEIGHT
    
    @staticmethod
    def uses_saturday_rule(year, month):
        """2026년 6월부터 시범적으로 집행일을 토요일로 적용 (그 이전은 화요일)"""
        return year > 2026 or (year == 2026 and month >= 6)

    @staticmethod
    def calculate_schedule(year, month):
        """
        규정에 따른 일정 자동 계산

        - 2026년 6월 이전: 둘째주/넷째주 화요일 집행, 결재일 전주 금/토
        - 2026년 6월부터: 둘째주/넷째주 토요일 집행, 결재일 전주 금요일/토요일

        Returns:
            dict: {
                'execution_days': [둘째주 집행일, 넷째주 집행일],
                'approval_days': [결재일],
                'committee_day': 마지막주 전주 일요일
            }
        """
        cal = calendar.Calendar(firstweekday=calendar.MONDAY).monthdayscalendar(year, month)
        saturday_rule = BudgetCalendarTemplate.uses_saturday_rule(year, month)

        # 1. 예산지급일(집행일): 둘째주/넷째주 (토요일 또는 화요일)
        exec_col = 5 if saturday_rule else 1  # 토요일=5, 화요일=1 (Monday=0 기준)
        exec_weeks = [week[exec_col] for week in cal if week[exec_col] != 0]

        execution_days = []
        if len(exec_weeks) >= 2:
            execution_days.append(exec_weeks[1])  # 둘째주
        if len(exec_weeks) >= 4:
            execution_days.append(exec_weeks[3])  # 넷째주

        # 2. 결재일: 집행일 전주 금요일/토요일
        #    - 화요일 집행: 4일 전(금), 3일 전(토)
        #    - 토요일 집행: 8일 전(금), 7일 전(토) → 전주(1주차/3주차) 금·토
        friday_offset = 8 if saturday_rule else 4
        saturday_offset = 7 if saturday_rule else 3
        approval_days = []
        for exec_day in execution_days:
            friday_date = datetime(year, month, exec_day) - timedelta(days=friday_offset)
            if friday_date.month == month:
                approval_days.append(friday_date.day)
            saturday_date = datetime(year, month, exec_day) - timedelta(days=saturday_offset)
            if saturday_date.month == month:
                approval_days.append(saturday_date.day)
        
        # 전역 주 시작 설정에 영향받지 않도록 실제 일요일 날짜로 계산한다.
        sundays = [day for day in range(1, calendar.monthrange(year, month)[1] + 1)
                   if calendar.weekday(year, month, day) == calendar.SUNDAY]
        committee_day = sundays[-1] if year == 2026 and month in (3, 4) else sundays[-2]
        
        return {
            'execution_days': execution_days,
            'approval_days': approval_days,
            'committee_day': committee_day
        }
        
    def create_calendar_slide(self, year, month, 
                             approval_days=None, 
                             execution_days=None,
                             committee_day=None,
                             auto_calculate=True):
        """
        캘린더 슬라이드 생성
        
        Args:
            year: 연도
            month: 월 (1-12)
            approval_days: 결재일 리스트 (None이면 자동 계산)
            execution_days: 집행일 리스트 (None이면 자동 계산)
            committee_day: 운영위원회의 날짜 (None이면 자동 계산)
            auto_calculate: True이면 규정에 따라 자동 계산
        """
        # 자동 계산
        if auto_calculate and (approval_days is None or execution_days is None):
            schedule = self.calculate_schedule(year, month)
            if approval_days is None:
                approval_days = schedule['approval_days']
            if execution_days is None:
                execution_days = schedule['execution_days']
            if committee_day is None:
                committee_day = schedule['committee_day']
        
        # 빈 슬라이드 추가
        blank_layout = self.prs.slide_layouts[6]  # 빈 레이아웃
        slide = self.prs.slides.add_slide(blank_layout)
        
        # 배경색 설정 (#F4F8FB)
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = self.COLOR_BG
        
        # 1. 월 표시 (왼쪽 상단 큰 숫자)
        self._add_month_number(slide, month)
        
        # 2. 헤더 박스 (예산집행캘린더)
        self._add_header_box(slide, year, month)
        
        # 3. 캘린더 표 생성
        execution_positions, approval_positions = self._add_calendar_table(slide, year, month, approval_days, execution_days, committee_day)

        # 4. 범례 추가 (집행일, 결재일 날짜 밑에 배치)
        self._add_legend(slide, year, month, approval_days, execution_positions, approval_positions)
        
        return slide
    
    def _add_month_number(self, slide, month):
        """월 숫자 추가 (왼쪽 상단)"""
        left = Inches(0.59)
        top = Inches(0.32)
        width = Inches(1.82)
        height = Inches(1.31)
        
        textbox = slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.text = str(month)
        
        paragraph = text_frame.paragraphs[0]
        paragraph.alignment = PP_ALIGN.LEFT
        run = paragraph.runs[0]
        run.font.name = self.FONT_TITLE
        run.font.size = Pt(72)
        run.font.color.rgb = self.COLOR_BLUE  # 파란색
    
    def _add_header_box(self, slide, year, month):
        """헤더 박스 추가 (예산집행캘린더)"""
        # 파란색 세로 라인
        left_bar = slide.shapes.add_shape(
            1,  # 직사각형
            Inches(7.21), Inches(0.28),
            Inches(0.17), Inches(0.61)
        )
        left_bar.fill.solid()
        left_bar.fill.fore_color.rgb = self.COLOR_BLUE
        left_bar.line.fill.background()
        
        # 헤더 박스
        header_box = slide.shapes.add_shape(
            1,  # 직사각형
            Inches(7.27), Inches(0.28),
            Inches(2.73), Inches(0.61)
        )
        header_box.fill.solid()
        header_box.fill.fore_color.rgb = self.COLOR_WHITE
        header_box.line.fill.background()
        
        # 텍스트
        textbox = slide.shapes.add_textbox(
            Inches(7.49), header_box.top,
            Inches(2.51), header_box.height  # 슬라이드 오른쪽 끝(10in)을 넘지 않는 너비
        )
        text_frame = textbox.text_frame
        # 16pt 두 줄은 기본 상하 여백까지 두면 흰 상자보다 높아지므로 여백 없이 가운데에 둔다.
        text_frame.margin_top = text_frame.margin_bottom = 0
        text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        text_frame.text = f"예산집행캘린더\n{str(year)[-2:]}.{month:02d}"
        
        for paragraph in text_frame.paragraphs:
            paragraph.alignment = PP_ALIGN.LEFT
            for run in paragraph.runs:
                run.font.name = self.FONT_BODY
                run.font.size = Pt(16)
    
    def _add_calendar_table(self, slide, year, month, approval_days, execution_days, committee_day):
        """캘린더 표 생성"""
        # 월 캘린더 정보 가져오기
        # 표시 요일(Sun~Sat)과 날짜 열을 일치시킨다.
        cal = calendar.Calendar(firstweekday=calendar.SUNDAY).monthdayscalendar(year, month)
        rows = len(cal) + 1  # 헤더 포함
        cols = 7

        # 이전 달 마지막 날 계산
        if month == 1:
            prev_month = 12
            prev_year = year - 1
        else:
            prev_month = month - 1
            prev_year = year
        prev_month_last_day = calendar.monthrange(prev_year, prev_month)[1]

        # 표 추가
        table_shape = slide.shapes.add_table(
            rows, cols,
            self.TABLE_LEFT, self.TABLE_TOP,
            self.TABLE_WIDTH, self.TABLE_HEIGHT
        )
        table = table_shape.table

        # 표 스타일 비활성화 (기본 테두리가 적용되지 않도록)
        table.first_row = False
        table.first_col = False
        table.last_row = False
        table.last_col = False
        table.horz_banding = False
        table.vert_banding = False

        # 집행일, 결재일 위치 저장용
        execution_positions = []
        approval_positions = []

        # 행 높이 설정 (원본과 동일하게)
        table.rows[0].height = Inches(0.508)  # 헤더 행
        for row_idx in range(1, len(table.rows)):
            table.rows[row_idx].height = Inches(0.821)  # 날짜 행
        
        # 헤더 행 (요일)
        weekdays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
        for col_idx, day_name in enumerate(weekdays):
            cell = table.rows[0].cells[col_idx]
            cell.text = day_name
            cell.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
            cell.vertical_anchor = 1  # 중앙 정렬

            # 폰트 설정
            run = cell.text_frame.paragraphs[0].runs[0]
            run.font.name = self.FONT_BODY
            run.font.size = Pt(16)
            run.font.bold = True

            # 요일별 색상
            if col_idx == 0:  # 일요일
                run.font.color.rgb = self.COLOR_SUNDAY
            else:  # 평일 및 토요일
                run.font.color.rgb = self.COLOR_BLACK

            # 셀 배경 및 파란 테두리
            self._set_cell_background(cell, self.COLOR_WHITE)
            self._set_cell_border(cell, color_rgb=self._COLOR_BLUE_RGB, width=19050)  # 1.5pt
        
        # 날짜 행
        for row_idx, week in enumerate(cal, start=1):
            # 첫 번째 주에서 1일의 위치 찾기 (이전 달 날짜 계산용)
            if row_idx == 1:
                first_day_col = -1
                for i, d in enumerate(week):
                    if d == 1:
                        first_day_col = i
                        break

            for col_idx, day in enumerate(week):
                cell = table.rows[row_idx].cells[col_idx]

                # 지난달 날짜 계산
                if day == 0:
                    # 첫 번째 주에서 0인 경우 이전 달 날짜 표시
                    if row_idx == 1 and first_day_col > 0:
                        # 이전 달의 날짜를 역순으로 계산
                        prev_day = prev_month_last_day - (first_day_col - col_idx - 1)
                        cell.text = str(prev_day)
                        is_prev_month = True
                    else:
                        cell.text = ""
                        is_prev_month = False
                else:
                    cell.text = str(day)
                    is_prev_month = False

                # 셀 정렬
                if cell.text:
                    cell.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
                    cell.vertical_anchor = 1  # 중앙 정렬

                    # 폰트
                    run = cell.text_frame.paragraphs[0].runs[0]
                    run.font.name = self.FONT_BODY
                    run.font.size = Pt(20)

                    # 지난달 날짜
                    if is_prev_month:
                        run.font.color.rgb = self.COLOR_PREV_MONTH
                    # 집행일 표시
                    elif execution_days and day in execution_days:
                        run.font.color.rgb = self.COLOR_BLUE
                        run.font.bold = True
                        # 집행일 위치 저장 (row, col, day)
                        execution_positions.append((row_idx, col_idx, day))
                    else:
                        # 결재일 위치 저장 (토요일만 저장하여 금토 2칸 박스 표시)
                        # 일요일 시작 표에서 토요일은 마지막 열이다.
                        if approval_days and day in approval_days and col_idx == 6:  # 토요일
                            approval_positions.append((row_idx, col_idx, day))

                        # 요일별 색상
                        if col_idx == 0:  # 일요일
                            run.font.color.rgb = self.COLOR_SUNDAY
                        elif col_idx == 6:  # 토요일
                            run.font.color.rgb = self.COLOR_SATURDAY
                        else:  # 평일
                            run.font.color.rgb = self.COLOR_BLACK

                    # 운영위원회의 표시
                    if committee_day and day == committee_day and not is_prev_month:
                        cell.text = f"{day}\n운영위원회"
                        # 첫 줄 (날짜)
                        para1 = cell.text_frame.paragraphs[0]
                        para1.alignment = PP_ALIGN.CENTER
                        for run in para1.runs:
                            run.font.name = self.FONT_BODY
                            run.font.size = Pt(20)
                            if col_idx == 0:
                                run.font.color.rgb = self.COLOR_SUNDAY

                        # 두 번째 줄 (운영위원회) - 검정 글자, 황금색 강조(배경), 14pt
                        if len(cell.text_frame.paragraphs) > 1:
                            para2 = cell.text_frame.paragraphs[1]
                            para2.alignment = PP_ALIGN.CENTER
                            for run in para2.runs:
                                run.font.name = self.FONT_BODY
                                run.font.size = Pt(14)
                                run.font.color.rgb = self.COLOR_BLACK
                                self._set_run_highlight(run, self._COLOR_GOLD_RGB)
                
                # 배경색 및 파란 테두리
                self._set_cell_background(cell, self.COLOR_WHITE)
                self._set_cell_border(cell, color_rgb=self._COLOR_BLUE_RGB, width=19050)  # 1.5pt

        return execution_positions, approval_positions

    def _set_cell_border(self, cell, color_rgb=(0, 0, 0), width=19050):
        """셀 테두리 설정 (width는 EMU 단위, 12700 = 1pt)"""
        from pptx.oxml.xmlchemy import OxmlElement

        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()

        # RGB 튜플을 16진수로 변환
        r, g, b = color_rgb
        hex_color = f"{r:02X}{g:02X}{b:02X}"

        # 테두리 설정 함수
        def add_border(position, border_name):
            # 기존 테두리 제거
            for child in list(tcPr):
                if child.tag.endswith(border_name):
                    tcPr.remove(child)

            # 새 테두리 추가
            ln = OxmlElement(f'a:{border_name}')
            ln.set('w', str(width))
            ln.set('cap', 'flat')
            ln.set('cmpd', 'sng')
            ln.set('algn', 'ctr')

            solidFill = OxmlElement('a:solidFill')
            srgbClr = OxmlElement('a:srgbClr')
            srgbClr.set('val', hex_color)
            solidFill.append(srgbClr)
            ln.append(solidFill)

            prstDash = OxmlElement('a:prstDash')
            prstDash.set('val', 'solid')
            ln.append(prstDash)

            # 테두리는 배경 채우기보다 앞에 있어야 한다. 뒤에 붙이면 PowerPoint가 무시한다.
            tcPr.insert(position, ln)

        # 모든 방향 테두리 추가 (규격 순서: 왼쪽, 오른쪽, 위, 아래)
        for position, border_name in enumerate(('lnL', 'lnR', 'lnT', 'lnB')):
            add_border(position, border_name)

    def _set_run_highlight(self, run, color_rgb):
        """글자 강조색 설정 (python-pptx에 해당 속성이 없어 XML을 직접 쓴다)"""
        highlight = OxmlElement('a:highlight')
        color = OxmlElement('a:srgbClr')
        color.set('val', str(RGBColor(*color_rgb)))
        highlight.append(color)
        # 글꼴 요소보다 앞에 넣어야 PowerPoint가 인식한다.
        run._r.get_or_add_rPr().insert_element_before(
            highlight, 'a:uLnTx', 'a:uLn', 'a:uFillTx', 'a:uFill', 'a:latin', 'a:ea',
            'a:cs', 'a:sym', 'a:hlinkClick', 'a:hlinkMouseOver', 'a:rtl', 'a:extLst')
    
    def _add_legend(self, slide, year, month, approval_days, execution_positions, approval_positions):
        """범례 추가 - 집행일, 결재일 날짜 밑에 배치"""

        col_width = self.TABLE_WIDTH / 7  # 7개 열

        # 각 집행일 아래에 "예산집행일" 박스 추가
        if execution_positions:
            for row_idx, col_idx, day in execution_positions:
                # 셀의 X 위치 계산
                cell_left = self.TABLE_LEFT + (col_width * col_idx)
                cell_center_x = cell_left + (col_width / 2)

                # 셀의 Y 위치 계산 (표 시작 + 헤더 높이 + 날짜 행들 높이)
                # row_idx는 1부터 시작하므로 row_idx-1을 곱함
                cell_top = self.TABLE_TOP + Inches(0.508) + (Inches(0.821) * (row_idx - 1))
                cell_bottom = cell_top + Inches(0.821)

                # 박스 크기
                box_width = Inches(1.17)
                box_height = Inches(0.35)

                # 박스를 셀 아래에 배치 (살짝 내림)
                box_left = cell_center_x - (box_width / 2)
                box_top = cell_bottom - Inches(0.40)  # 살짝 내림

                # 예산집행일 박스 (둥근 모서리) - 텍스트 포함
                box = slide.shapes.add_shape(
                    5,  # 둥근 모서리 사각형
                    box_left, box_top,
                    box_width, box_height
                )
                # 모서리를 더 둥글게 설정 (0.0 ~ 0.5, 클수록 더 둥글음)
                box.adjustments[0] = 0.3
                box.fill.solid()
                box.fill.fore_color.rgb = self.COLOR_BLUE
                box.line.fill.background()

                # 도형 내부에 텍스트 추가
                text_frame = box.text_frame
                text_frame.clear()
                p = text_frame.paragraphs[0]
                p.text = "예산집행일"
                p.alignment = PP_ALIGN.CENTER

                # 텍스트 수직 중앙 정렬
                text_frame.vertical_anchor = 1  # MSO_ANCHOR.MIDDLE

                # 폰트 설정
                run = p.runs[0]
                run.font.name = self.FONT_BODY
                run.font.size = Pt(12)
                run.font.color.rgb = self.COLOR_WHITE
                run.font.bold = True

                # 예산집행일 옆에 설명 텍스트 추가
                # 목요일 이후 칸(토요일 집행)은 오른쪽에 두면 슬라이드를 벗어나므로 웹처럼 왼쪽에 둔다.
                note_on_left = col_idx > 2
                desc_width = Inches(4.0)
                if note_on_left:
                    desc_left = box_left - Inches(0.05) - desc_width
                else:
                    desc_left = box_left + box_width + Inches(0.05)
                desc_top = box_top
                desc_height = box_height

                desc_textbox = slide.shapes.add_textbox(
                    desc_left, desc_top,
                    desc_width, desc_height
                )
                desc_frame = desc_textbox.text_frame
                note = "전 주 토요일 자정까지 결재 난 건에 한해"
                desc_frame.text = f"{note}->" if note_on_left else f"<-{note}"
                desc_frame.vertical_anchor = 1  # 중앙 정렬

                desc_para = desc_frame.paragraphs[0]
                desc_para.alignment = PP_ALIGN.RIGHT if note_on_left else PP_ALIGN.LEFT
                desc_run = desc_para.runs[0]
                desc_run.font.name = self.FONT_BODY
                desc_run.font.size = Pt(14)  # 운영위원회와 같은 크기
                desc_run.font.color.rgb = self.COLOR_BLACK
                desc_run.font.bold = True
                # 여러 칸에 걸친 문구를 표 테두리가 가로지르지 않도록 원본·웹처럼 노란 강조를 깐다.
                self._set_run_highlight(desc_run, (255, 235, 59))

        # 각 결재일 아래에 "결재일" 박스 추가 (금토 2칸에 걸침)
        if approval_positions:
            for row_idx, col_idx, day in approval_positions:
                # col_idx는 토요일 칸이다. 금요일도 결재일이면 두 칸,
                # 1일이 토요일이라 금요일이 지난달이면 토요일 한 칸만 쓴다.
                span = 2 if day - 1 in approval_days else 1

                # 셀의 Y 위치 계산
                cell_top = self.TABLE_TOP + Inches(0.508) + (Inches(0.821) * (row_idx - 1))
                cell_bottom = cell_top + Inches(0.821)

                # 박스 크기
                box_width = col_width * span
                box_height = Inches(0.35)

                # 토요일 칸에서 끝나도록 배치
                box_left = self.TABLE_LEFT + col_width * (col_idx - span + 1)
                box_top = cell_bottom - Inches(0.40)  # 살짝 내림

                # 결재일 박스 (둥근 모서리) - 텍스트 포함
                box = slide.shapes.add_shape(
                    5,  # 둥근 모서리 사각형
                    box_left, box_top,
                    box_width, box_height
                )
                # 모서리를 더 둥글게 설정 (0.0 ~ 0.5, 클수록 더 둥글음)
                box.adjustments[0] = 0.3
                box.fill.solid()
                box.fill.fore_color.rgb = self.COLOR_PINK
                box.line.fill.background()

                # 도형 내부에 텍스트 추가
                text_frame = box.text_frame
                text_frame.clear()
                p = text_frame.paragraphs[0]
                p.text = "결재일"
                p.alignment = PP_ALIGN.CENTER

                # 텍스트 수직 중앙 정렬
                text_frame.vertical_anchor = 1  # MSO_ANCHOR.MIDDLE

                # 폰트 설정
                run = p.runs[0]
                run.font.name = self.FONT_BODY
                run.font.size = Pt(12)
                run.font.color.rgb = self.COLOR_WHITE
                run.font.bold = True
        
        # 하단 주석: 웹과 같은 월별 문구. 6주짜리 달의 날짜를 가리지 않게 표 바로 아래에 둔다.
        weeks = len(calendar.Calendar(firstweekday=calendar.SUNDAY).monthdayscalendar(year, month))
        footer = slide.shapes.add_textbox(
            Inches(0.64), self.TABLE_TOP + Inches(0.508) + Inches(0.821) * weeks,
            Inches(8.0), Inches(0.45)
        )
        weekday = '토요일' if self.uses_saturday_rule(year, month) else '화요일'
        committee_rule = '이번 달 마지막 일요일' if year == 2026 and month in (3, 4) else '마지막 일요일의 7일 전'
        footer.text_frame.text = (f"* 예산집행일: 둘째·넷째 {weekday} (전 주 토요일 24:00까지 결재 완료)\n"
                                  f"* 운영위원회의: {committee_rule}")
        for paragraph in footer.text_frame.paragraphs:
            run = paragraph.runs[0]
            run.font.name = self.FONT_BODY
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(100, 100, 100)
    
    def _format_legend_text(self, textbox, color):
        """범례 텍스트 포맷"""
        paragraph = textbox.text_frame.paragraphs[0]
        paragraph.alignment = PP_ALIGN.CENTER
        run = paragraph.runs[0]
        run.font.name = self.FONT_BODY
        run.font.size = Pt(14)
        run.font.color.rgb = color
    
    def _set_cell_background(self, cell, color):
        """셀 배경색 설정"""
        cell.fill.solid()
        cell.fill.fore_color.rgb = color
    
    def save(self, filename):
        """PPT 저장"""
        self.prs.save(filename)


def main(argv=None, output_dir=Path(__file__).resolve().parent / "outputs" / "generated"):
    """지정한 연도(생략하면 올해)의 12개월 PPT를 만든다."""
    # 실행 PC의 시간대와 관계없이 한국 시각으로 올해와 파일명을 정한다.
    now = datetime.now(timezone(timedelta(hours=9)))
    parser = argparse.ArgumentParser(description="재정집행일정 PPT 생성")
    parser.add_argument("year", nargs="?", type=int, default=now.year, help="생성할 연도 (생략하면 올해)")
    year = parser.parse_args(argv).year
    if not 1900 <= year <= 9999:  # 웹과 같은 허용 범위
        parser.error("연도는 1900~9999 사이여야 합니다.")

    # 템플릿 생성
    template = BudgetCalendarTemplate()

    # 방법 1: 자동 계산 (규정에 따라 자동으로 날짜 계산)
    print("=" * 60)
    print(f"자동 계산 모드 - {year}년 일정 생성")
    print("=" * 60)

    for month in range(1, 13):
        schedule = BudgetCalendarTemplate.calculate_schedule(year, month)
        weekday = "토요일" if BudgetCalendarTemplate.uses_saturday_rule(year, month) else "화요일"
        print(f"\n{month}월:")
        print(f"  예산집행일 (둘째/넷째 {weekday}): {schedule['execution_days']}")
        print(f"  결재일 (전주 금요일/토요일): {schedule['approval_days']}")
        print(f"  운영위원회의: {schedule['committee_day']}")

        template.create_calendar_slide(
            year=year,
            month=month,
            auto_calculate=True  # 자동 계산
        )

    # 방법 2: 수동 지정 (특정 날짜를 직접 지정하고 싶을 때)
    # template.create_calendar_slide(
    #     year=year,
    #     month=1,
    #     approval_days=[16, 17],
    #     execution_days=[20],
    #     committee_day=18,
    #     auto_calculate=False
    # )

    # 저장
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{year}_Budget_Calendar_{now:%Y%m%d_%H%M%S}.pptx"
    template.save(output_file)

    print(f"\n{'=' * 60}")
    print(f"PPT 생성 완료: {output_file}")
    print(f"슬라이드 수: {len(template.prs.slides)}")
    print(f"저장 위치: {os.path.abspath(output_file)}")
    print(f"{'=' * 60}")


# ============================================
# 사용 예시
# ============================================

if __name__ == "__main__":
    main()
