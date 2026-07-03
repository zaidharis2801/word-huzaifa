import os
import subprocess
import shutil
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_LINE_SPACING
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

# Constants
REPORTS_DIR = r"c:\Users\pc\Downloads\random\huzaifa_assignment\library-security-lab\docs\reports"
OUTPUT_DIR = r"c:\Users\pc\Downloads\random\huzaifa_assignment\output_docx"

# Styles Setup
FONT_NAME = "Times New Roman"
NORMAL_SIZE = Pt(12)
H1_SIZE = Pt(16)
H2_SIZE = Pt(14)
H3_SIZE = Pt(12)
CODE_FONT = "Consolas"
CODE_SIZE = Pt(10)

def set_cell_background(cell, color_hex):
    """Sets background color of a cell."""
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

def set_cell_margins(cell, top=120, bottom=120, left=180, right=180):
    """Sets padding for a cell in dxa (twentieths of a point)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_table_borders(table):
    """Applies a clean, modern border style to the table."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="CCCCCC"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="CCCCCC"/>'
        f'  <w:left w:val="single" w:sz="6" w:space="0" w:color="CCCCCC"/>'
        f'  <w:right w:val="single" w:sz="6" w:space="0" w:color="CCCCCC"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def format_document(file_path):
    """Loads a .docx file and formats margins, paragraph styles, and tables."""
    print(f"Applying academic styling to: {os.path.basename(file_path)}")
    doc = Document(file_path)
    
    # 1. Page Margins (1 inch all around)
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # 2. Modify Styles
    styles = doc.styles
    
    # Normal paragraph style
    if "Normal" in styles:
        style = styles["Normal"]
        style.font.name = FONT_NAME
        style.font.size = NORMAL_SIZE
        style.paragraph_format.line_spacing = 1.5
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.space_before = Pt(0)
    
    # Heading 1
    if "Heading 1" in styles:
        h1 = styles["Heading 1"]
        h1.font.name = FONT_NAME
        h1.font.size = H1_SIZE
        h1.font.bold = True
        h1.font.color.rgb = None  # Use default text color (black)
        h1.paragraph_format.space_before = Pt(12)
        h1.paragraph_format.space_after = Pt(6)
        h1.paragraph_format.keep_with_next = True
        
    # Heading 2
    if "Heading 2" in styles:
        h2 = styles["Heading 2"]
        h2.font.name = FONT_NAME
        h2.font.size = H2_SIZE
        h2.font.bold = True
        h2.font.color.rgb = None
        h2.paragraph_format.space_before = Pt(12)
        h2.paragraph_format.space_after = Pt(4)
        h2.paragraph_format.keep_with_next = True

    # Heading 3
    if "Heading 3" in styles:
        h3 = styles["Heading 3"]
        h3.font.name = FONT_NAME
        h3.font.size = H3_SIZE
        h3.font.bold = True
        h3.font.color.rgb = None
        h3.paragraph_format.space_before = Pt(6)
        h3.paragraph_format.space_after = Pt(2)
        h3.paragraph_format.keep_with_next = True

    # Bullet / numbered list styles
    for style_name in ["List Bullet", "List Number", "List 2", "List 3", "Compact"]:
        if style_name in styles:
            style = styles[style_name]
            style.font.name = FONT_NAME
            style.font.size = NORMAL_SIZE
            style.paragraph_format.line_spacing = 1.5
            style.paragraph_format.space_after = Pt(4)

    # Source code / Verbatim blocks
    if "Source Code" in styles:
        sc = styles["Source Code"]
        sc.font.name = CODE_FONT
        sc.font.size = CODE_SIZE
        sc.paragraph_format.line_spacing = 1.0
        sc.paragraph_format.space_before = Pt(4)
        sc.paragraph_format.space_after = Pt(4)
    
    # 3. Format Tables
    for table in doc.tables:
        set_table_borders(table)
        
        # Center the table in document
        table.alignment = 1 # 1 represents WD_TABLE_ALIGNMENT.CENTER
        
        for i, row in enumerate(table.rows):
            is_header = (i == 0)
            for cell in row.cells:
                # Add padding
                set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
                
                # Apply shading colors
                if is_header:
                    set_cell_background(cell, "D5E8F0")  # Nice premium light blue
                else:
                    if i % 2 == 1:
                        set_cell_background(cell, "F9FBFD")  # Alternate row tint
                    else:
                        set_cell_background(cell, "FFFFFF")  # Plain white
                
                # Force font on runs in tables (pandoc sometimes ignores styles in tables)
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.space_before = Pt(2)
                    paragraph.paragraph_format.space_after = Pt(2)
                    paragraph.paragraph_format.line_spacing = 1.15
                    for run in paragraph.runs:
                        run.font.name = FONT_NAME
                        run.font.size = NORMAL_SIZE
                        if is_header:
                            run.font.bold = True
                            
    # 4. Apply explicit font on all runs that might default to Calibri
    for paragraph in doc.paragraphs:
        # Check if the paragraph has runs and ensure they use Times New Roman
        for run in paragraph.runs:
            # Let code blocks keep Consolas
            if paragraph.style.name == "Source Code":
                run.font.name = CODE_FONT
                run.font.size = CODE_SIZE
            else:
                run.font.name = FONT_NAME

    doc.save(file_path)
    print(f"Successfully stylized: {os.path.basename(file_path)}\n")

def split_css_individual_report():
    """Splits the combined CSS individual report into Part A and Part B."""
    combined_path = os.path.join(REPORTS_DIR, "04_CSS_Individual_Report_and_Implementation.md")
    
    part_a_lines = []
    part_b_lines = []
    
    with open(combined_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    # We split at the header: "# PART B — INDIVIDUAL IMPLEMENTATION" (around line 270)
    in_part_b = False
    for line in lines:
        if "# PART B — INDIVIDUAL IMPLEMENTATION" in line:
            in_part_b = True
        
        if in_part_b:
            part_b_lines.append(line)
        else:
            # Skip the trailing horizontal rule separator lines at the end of Part A
            part_a_lines.append(line)
            
    # Clean up part A end lines (remove trailing dashed lines)
    while part_a_lines and (part_a_lines[-1].strip() == "---" or part_a_lines[-1].strip() == ""):
        part_a_lines.pop()

    part_a_path = os.path.join(REPORTS_DIR, "04_CSS_Individual_Part_A_Report.md")
    part_b_path = os.path.join(REPORTS_DIR, "05_CSS_Individual_Part_B_Implementation.md")
    
    with open(part_a_path, "w", encoding="utf-8") as f:
        f.writelines(part_a_lines)
        
    with open(part_b_path, "w", encoding="utf-8") as f:
        f.writelines(part_b_lines)
        
    print("CSS Individual report split into Part A and Part B markdown drafts.")
    return part_a_path, part_b_path

def compile_all():
    # Make sure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 1. Split combined report
    part_a_md, part_b_md = split_css_individual_report()
    
    # Define files to compile
    compilation_tasks = [
        ("01_CSS_Group_Web_Security.md", "CSS_Group_Application_Security.docx"),
        ("02_PNT_Group_Web_Application_PT.md", "PNT_Group_Web_App_PT_Plan.docx"),
        ("03_PNT_Individual_Report.md", "PNT_Individual_Report.docx"),
        ("04_CSS_Individual_Part_A_Report.md", "CSS_Individual_Part_A_Report.docx"),
        ("05_CSS_Individual_Part_B_Implementation.md", "CSS_Individual_Part_B_Implementation.docx"),
    ]
    
    for md_filename, docx_filename in compilation_tasks:
        md_path = os.path.join(REPORTS_DIR, md_filename)
        docx_path = os.path.join(OUTPUT_DIR, docx_filename)
        
        # Run pandoc
        print(f"Running pandoc on {md_filename}...")
        try:
            subprocess.run(["pandoc", md_path, "-o", docx_path], check=True)
            # Post-process formatting with python-docx
            format_document(docx_path)
        except Exception as e:
            print(f"Failed to process {md_filename}: {e}")

    # Cleanup temporary split markdown files
    if os.path.exists(part_a_md):
        os.remove(part_a_md)
    if os.path.exists(part_b_md):
        os.remove(part_b_md)
        
    print(f"All reports successfully compiled to .docx and stylized in: {OUTPUT_DIR}")

if __name__ == "__main__":
    compile_all()
