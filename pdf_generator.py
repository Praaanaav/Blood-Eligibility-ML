from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from io import BytesIO
from datetime import datetime

def generate_eligibility_certificate(donor_info, prediction_id=None):
    """Generate a PDF certificate for eligible donors."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=HexColor('#C41E3A'),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=HexColor('#333333'),
        alignment=TA_CENTER,
        spaceAfter=30
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=12,
        textColor=HexColor('#333333'),
        alignment=TA_CENTER,
        spaceAfter=10
    )
    
    left_body_style = ParagraphStyle(
        'LeftBody',
        parent=styles['Normal'],
        fontSize=11,
        textColor=HexColor('#333333'),
        alignment=TA_LEFT,
        spaceAfter=6
    )
    
    story = []
    
    story.append(Paragraph("Blood Donation Eligibility Certificate", title_style))
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("ELIGIBLE TO DONATE BLOOD", subtitle_style))
    story.append(Spacer(1, 30))
    
    current_date = datetime.now().strftime("%B %d, %Y")
    story.append(Paragraph(f"Date: {current_date}", body_style))
    if prediction_id:
        story.append(Paragraph(f"Certificate ID: BD-{prediction_id:06d}", body_style))
    story.append(Spacer(1, 30))
    
    story.append(Paragraph("Health Assessment Summary", ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading3'],
        fontSize=14,
        textColor=HexColor('#C41E3A'),
        alignment=TA_LEFT,
        spaceAfter=15
    )))
    
    table_data = [
        ["Metric", "Value", "Status"],
        ["Age", f"{donor_info['age']} years", "PASS"],
        ["Weight", f"{donor_info['weight']:.1f} kg", "PASS"],
        ["Hemoglobin", f"{donor_info['hemoglobin']:.1f} g/dL", "PASS"],
        ["Systolic BP", f"{donor_info['systolic_bp']} mmHg", "PASS"],
        ["Diastolic BP", f"{donor_info['diastolic_bp']} mmHg", "PASS"],
        ["Pulse Rate", f"{donor_info['pulse']} bpm", "PASS"],
        ["Temperature", f"{donor_info['temperature']:.1f}°F", "PASS"],
        ["Last Donation", f"{donor_info['last_donation']} months ago", "PASS"]
    ]
    
    table = Table(table_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#C41E3A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#FFFFFF')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), HexColor('#F8F8F8')),
        ('TEXTCOLOR', (0, 1), (-1, -1), HexColor('#333333')),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, HexColor('#CCCCCC')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#FFFFFF'), HexColor('#F8F8F8')]),
        ('TEXTCOLOR', (2, 1), (2, -1), HexColor('#28a745')),
        ('FONTNAME', (2, 1), (2, -1), 'Helvetica-Bold'),
    ]))
    
    story.append(table)
    story.append(Spacer(1, 40))
    
    confidence = donor_info.get('confidence', 0.95) * 100
    story.append(Paragraph(f"Eligibility Confidence: {confidence:.1f}%", body_style))
    story.append(Spacer(1, 30))
    
    story.append(Paragraph("Important Notes", ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading3'],
        fontSize=14,
        textColor=HexColor('#C41E3A'),
        alignment=TA_LEFT,
        spaceAfter=15
    )))
    
    notes = [
        "This certificate is based on a preliminary health assessment.",
        "Final eligibility is determined by medical professionals at the donation center.",
        "Please bring this certificate when you visit the donation center.",
        "Eat a healthy meal and stay hydrated before donation.",
        "Avoid strenuous physical activity for 24 hours after donation."
    ]
    
    for note in notes:
        story.append(Paragraph(f"• {note}", left_body_style))
    
    story.append(Spacer(1, 40))
    
    story.append(Paragraph(
        "Thank you for your willingness to donate blood and save lives!",
        ParagraphStyle(
            'ThankYou',
            parent=styles['Normal'],
            fontSize=14,
            textColor=HexColor('#C41E3A'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
    ))
    
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Blood Donation Eligibility Predictor | Generated by ML-Powered Assessment System",
        ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=9,
            textColor=HexColor('#666666'),
            alignment=TA_CENTER
        )
    ))
    
    doc.build(story)
    buffer.seek(0)
    
    return buffer.getvalue()
