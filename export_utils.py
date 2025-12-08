import io
import pandas as pd
from fpdf import FPDF
import os

def transliterate(text):
    if not isinstance(text, str): return str(text)
    mapping = {
        'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'yo',
        'ж':'zh','з':'z','и':'i','й':'j','к':'k','л':'l','м':'m',
        'н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u',
        'ф':'f','х':'kh','ц':'ts','ч':'ch','ш':'sh','щ':'sch','ъ':'',
        'ы':'y','ь':'','э':'e','ю':'yu','я':'ya',
        'А':'A','Б':'B','В':'V','Г':'G','Д':'D','Е':'E','Ё':'Yo',
        'Ж':'Zh','З':'Z','И':'I','Й':'J','К':'K','Л':'L','М':'M',
        'Н':'N','О':'O','П':'P','Р':'R','С':'S','Т':'T','У':'U',
        'Ф':'F','Х':'Kh','Ц':'Ts','Ч':'Ch','Ш':'Sh','Щ':'Sch','Ъ':'',
        'Ы':'Y','Ь':'','Э':'E','Ю':'Yu','Я':'Ya',
        'і':'i','ї':'yi','є':'ye','ґ':'g'
    }
    res = []
    for char in text:
        res.append(mapping.get(char, char) if 32 <= ord(char) <= 126 or char in mapping else '?')
    return "".join(res)

def export_excel_bytes(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Data")
    return buf.getvalue()

def export_pdf_summary(df: pd.DataFrame, file_info: list, title: str = "Report") -> bytes:
    pdf = FPDF()
    pdf.add_page()
    
    font_path = "DejaVuSans.ttf" 
    has_unicode = False
    
    if os.path.exists(font_path):
        try:
            pdf.add_font('DejaVu', '', font_path, uni=True)
            pdf.set_font('DejaVu', '', 12)
            has_unicode = True
        except: has_unicode = False
    
    if not has_unicode: pdf.set_font("Arial", size=12)
    def safe_txt(t): return t if has_unicode else transliterate(t)

    pdf.cell(0, 8, safe_txt(title), ln=True)
    pdf.ln(3)
    
    pdf.set_font("Arial" if not has_unicode else "DejaVu", size=10)
    pdf.cell(0, 6, "Loaded files:", ln=True)
    for f in file_info[:15]:
        pdf.cell(0, 6, f"- {safe_txt(f['name'])} ({f['size']})", ln=True)
    pdf.ln(4)
    
    # KPI - ВИПРАВЛЕНО ФОРМАТУВАННЯ
    try:
        act = df[df["Suffix"] == 2]["Value"].sum()
        peak = df["Value"].max()
    except: act = peak = 0
    
    # Використовуємо .replace(",", " ") для заміни коми на пробіл
    act_str = f"{act:,.0f}".replace(",", " ")
    peak_str = f"{peak:,.0f}".replace(",", " ")
    
    pdf.cell(0, 6, f"Total P: {act_str}", ln=True)
    pdf.cell(0, 6, f"Peak: {peak_str}", ln=True)
    pdf.ln(4)
    
    if not has_unicode: pdf.set_font("Courier", size=8)
    sample_text = df.head(15).to_string(index=False)
    if not has_unicode: sample_text = transliterate(sample_text)
        
    for line in sample_text.splitlines():
        pdf.multi_cell(0, 4, txt=line)
        
    return pdf.output(dest="S").encode("latin-1", errors="ignore")