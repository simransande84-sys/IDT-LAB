import io
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def generate_pdf_quotation(design, results):
    """
    Generates a PDF quotation using ReportLab.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []
    
    # Title
    elements.append(Paragraph(f"Quotation: {design.code}", styles['Title']))
    elements.append(Spacer(1, 12))
    
    # Specs
    elements.append(Paragraph(f"Typology: {design.get_typology_display()}", styles['Normal']))
    elements.append(Paragraph(f"Dimensions: {design.width}mm x {design.height}mm", styles['Normal']))
    elements.append(Paragraph(f"Finish: {design.get_finish_selection_display()}", styles['Normal']))
    elements.append(Paragraph(f"Quantity: {design.quantity}", styles['Normal']))
    elements.append(Spacer(1, 12))
    
    # Table data
    data = [['Item', 'Specification', 'Total Cost']]
    data.append(['Profiles', 'Frames, Sashes, Tracks', f"${results['total_profile_cost']}"])
    data.append(['Glass', f"{results['glass'].get('type', 'N/A')} ({results['glass']['area_sqm']} sqm)", f"${results['glass']['cost']}"])
    data.append(['Hardware', 'Handles, Hinges, Rollers', f"${results['total_hardware_cost']}"])
    data.append(['', 'Unit Cost', f"${results['unit_total_cost']}"])
    data.append(['', f'Grand Total (x{design.quantity})', f"${results['grand_total']}"])
    
    table = Table(data, colWidths=[150, 200, 100])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.beige),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('FONTNAME', (0,-2), (-1,-1), 'Helvetica-Bold'), # Bold totals
    ]))
    
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer

def generate_excel_boq(design, results):
    """
    Generates an Excel BOQ using Pandas.
    """
    # Flatten profiles
    profiles_list = []
    for p in results['profiles']:
        profiles_list.append({
            'Category': 'Profile',
            'Name': p['name'],
            'Quantity/Length': f"{p['total_length_m']} m",
            'Cost ($)': p['cost']
        })
        
    # Glass
    profiles_list.append({
        'Category': 'Glass',
        'Name': results['glass'].get('type', 'None'),
        'Quantity/Length': f"{results['glass']['area_sqm']} sqm",
        'Cost ($)': results['glass']['cost']
    })
    
    # Hardware
    for h in results['hardware']:
        profiles_list.append({
            'Category': 'Hardware',
            'Name': h['name'],
            'Quantity/Length': f"{h['quantity']} units",
            'Cost ($)': h['cost']
        })
        
    df = pd.DataFrame(profiles_list)
    buffer = io.BytesIO()
    
    # Write to excel
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='BOQ')
        
    buffer.seek(0)
    return buffer
