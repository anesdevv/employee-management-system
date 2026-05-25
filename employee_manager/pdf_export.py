import os
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime
from i18n import i18n

# ReportLab imports
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Custom Canvas that calculates total page count dynamically
    to display a professional 'Page X / Y' footer.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_footer(num_pages)
            super().showPage()
        super().save()

    def draw_footer(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(HexColor("#888888"))
        
        # Build footer text
        footer_text = f"{i18n.t('pdf_page')} {self._pageNumber} / {page_count}"
        
        # Bottom margin is 54, draw footer at Y=36
        self.drawRightString(self._pagesize[0] - 54, 36, footer_text)
        
        # Add a light decorative divider line at bottom
        self.setStrokeColor(HexColor("#E0E0E0"))
        self.setLineWidth(0.5)
        self.line(54, 50, self._pagesize[0] - 54, 50)
        
        self.restoreState()


def export_employee_pdf(parent, employee_list) -> bool:
    """
    Exports the provided list of employees to a PDF.
    Prompts the user for a save location and formats the PDF elegantly in the active language.
    """
    # 1. Prompt Save Location
    default_filename = f"employee_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    
    file_path = filedialog.asksaveasfilename(
        parent=parent,
        title=i18n.t("emp_export_pdf"),
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        initialfile=default_filename
    )
    
    if not file_path:
        return False  # User cancelled

    try:
        # Create PDF documenttemplate
        # Letter is 612 x 792 points. Margin is 0.75 in (54 pt)
        doc = SimpleDocTemplate(
            file_path,
            pagesize=letter,
            rightMargin=54,
            leftMargin=54,
            topMargin=54,
            bottomMargin=54
        )
        
        story = []
        styles = getSampleStyleSheet()

        # Define custom styles
        primary_color = HexColor("#1E90FF")
        text_dark = HexColor("#1F1F2E")
        text_light = HexColor("#777777")
        
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=28,
            textColor=primary_color,
            spaceAfter=6
        )
        
        meta_style = ParagraphStyle(
            "DocMeta",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=text_light,
            spaceAfter=15
        )

        summary_style = ParagraphStyle(
            "DocSummary",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=text_dark,
            spaceAfter=15
        )

        table_header_style = ParagraphStyle(
            "TableHeader",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=12,
            textColor=colors.white
        )

        table_cell_style = ParagraphStyle(
            "TableCell",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=11,
            textColor=text_dark
        )

        # 2. Add Logo and Header Row
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(base_dir, "assets", "logo.png")
        
        header_data = []
        logo_img = None
        if os.path.exists(logo_path):
            try:
                logo_img = Image(logo_path, width=42, height=42)
            except Exception as e:
                print(f"Error loading logo in PDF export: {e}")

        # Construct title paragraph
        title_p = Paragraph(i18n.t("pdf_header_title"), title_style)
        
        if logo_img:
            header_table = Table([[logo_img, title_p]], colWidths=[50, 454])
            header_table.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (0, 0), "LEFT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            story.append(header_table)
        else:
            story.append(title_p)
            
        story.append(Spacer(1, 10))

        # 3. Add Generated Metadata (Date & Language indicator)
        gen_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        meta_p = Paragraph(f"{i18n.t('pdf_generated_on')}: {gen_date}", meta_style)
        story.append(meta_p)

        # 4. Add Summary Metrics Count Card
        total_count = len(employee_list)
        summary_p = Paragraph(f"{i18n.t('pdf_total')}: <b>{total_count}</b>", summary_style)
        story.append(summary_p)
        story.append(Spacer(1, 10))

        # 5. Add Employees Table
        # Columns: ID, Name, Department, Position, Salary, Hire Date
        headers = [
            i18n.t("emp_col_id"),
            i18n.t("emp_col_name"),
            i18n.t("emp_col_department"),
            i18n.t("emp_col_position"),
            i18n.t("emp_col_salary"),
            i18n.t("emp_col_hire_date")
        ]

        # Table width fits in 504 points (612 - 108 margin)
        # Ratio: ID(44), Name(110), Dept(95), Pos(95), Salary(80), Date(80)
        col_widths = [44, 110, 95, 95, 80, 80]
        
        table_data = []
        
        # Add Header row wrapped in Paragraph
        header_row = [Paragraph(h, table_header_style) for h in headers]
        table_data.append(header_row)

        # Add Employee Data rows
        for emp in employee_list:
            name = f"{emp['first_name']} {emp['last_name']}"
            sal = f"{emp['salary']:,.2f} DZD"
            
            row = [
                Paragraph(f"#{emp['id']}", table_cell_style),
                Paragraph(name, table_cell_style),
                Paragraph(emp["department_name"], table_cell_style),
                Paragraph(emp["position"], table_cell_style),
                Paragraph(sal, table_cell_style),
                Paragraph(emp["hire_date"], table_cell_style),
            ]
            table_data.append(row)

        # Draw report table
        emp_table = Table(table_data, colWidths=col_widths, repeatRows=1)
        
        # Build sleek alternate table styles
        t_style = TableStyle([
            # Header Row Style
            ("BACKGROUND", (0, 0), (-1, 0), primary_color),
            ("ALIGN", (0, 0), (-1, 0), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("TOPPADDING", (0, 0), (-1, 0), 8),
            
            # Row Grid Dividers
            ("LINEBELOW", (0, 0), (-1, 0), 1.5, HexColor("#1E70DF")),
            ("LINEBELOW", (0, 1), (-1, -1), 0.5, HexColor("#E0E0E0")),
            
            # Cell paddings
            ("TOPPADDING", (0, 1), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ])

        # Apply Alternating Row Colors
        for idx in range(1, len(table_data)):
            if idx % 2 == 0:
                t_style.add("BACKGROUND", (0, idx), (-1, idx), HexColor("#F8F9FA"))
            else:
                t_style.add("BACKGROUND", (0, idx), (-1, idx), colors.white)

        emp_table.setStyle(t_style)
        story.append(emp_table)

        # 6. Build PDF document using our custom canvas class for footer calculations
        doc.build(story, canvasmaker=NumberedCanvas)
        
        # Show successful dialog confirmation
        messagebox.showinfo(
            parent=parent,
            title="Success / Succès",
            message=f"Report successfully saved! / Rapport enregistré avec succès !\n\nPath: {file_path}"
        )
        return True

    except Exception as e:
        print(f"Error creating PDF: {e}")
        messagebox.showerror(
            parent=parent,
            title="Error / Erreur",
            message=i18n.t("error_pdf")
        )
        return False
