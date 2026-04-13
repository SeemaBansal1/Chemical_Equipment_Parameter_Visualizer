"""
PDF Report Generator using ReportLab with Charts.
"""

from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, Image, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics import renderPDF


def create_bar_chart(stats):
    """Create a bar chart for parameter averages."""
    drawing = Drawing(400, 200)
    
    # Add background
    drawing.add(Rect(0, 0, 400, 200, fillColor=colors.HexColor('#f8fafc'), strokeColor=None))
    
    chart = VerticalBarChart()
    chart.x = 60
    chart.y = 40
    chart.height = 130
    chart.width = 300
    
    chart.data = [[stats['avg_flowrate'], stats['avg_pressure'], stats['avg_temperature']]]
    chart.categoryAxis.categoryNames = ['Flowrate', 'Pressure', 'Temperature']
    
    # Styling
    chart.bars[0].fillColor = colors.HexColor('#3b82f6')
    chart.bars.strokeColor = None
    chart.barWidth = 40
    chart.groupSpacing = 20
    
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(stats.values()) * 1.2
    chart.valueAxis.valueStep = max(stats.values()) / 5
    chart.valueAxis.labels.fontName = 'Helvetica'
    chart.valueAxis.labels.fontSize = 9
    chart.valueAxis.strokeColor = colors.HexColor('#94a3b8')
    chart.valueAxis.gridStrokeColor = colors.HexColor('#e2e8f0')
    
    chart.categoryAxis.labels.fontName = 'Helvetica-Bold'
    chart.categoryAxis.labels.fontSize = 10
    chart.categoryAxis.strokeColor = colors.HexColor('#94a3b8')
    
    # Add value labels on bars
    for i, val in enumerate([stats['avg_flowrate'], stats['avg_pressure'], stats['avg_temperature']]):
        x_pos = chart.x + 20 + i * (chart.barWidth + chart.groupSpacing + 25)
        y_pos = chart.y + chart.height * (val / chart.valueAxis.valueMax) + 5
        drawing.add(String(x_pos, y_pos, f'{val:.1f}', 
                          fontName='Helvetica-Bold', fontSize=9, 
                          fillColor=colors.HexColor('#1e293b')))
    
    drawing.add(chart)
    
    # Title
    drawing.add(String(200, 185, 'Parameter Averages', 
                      fontName='Helvetica-Bold', fontSize=12, 
                      fillColor=colors.HexColor('#1e293b'), textAnchor='middle'))
    
    return drawing


def create_pie_chart(type_distribution):
    """Create a pie chart for type distribution."""
    drawing = Drawing(400, 200)
    
    # Add background
    drawing.add(Rect(0, 0, 400, 200, fillColor=colors.HexColor('#f8fafc'), strokeColor=None))
    
    pie = Pie()
    pie.x = 100
    pie.y = 30
    pie.width = 140
    pie.height = 140
    
    pie.data = list(type_distribution.values())
    pie.labels = list(type_distribution.keys())
    
    # Colors
    chart_colors = [
        colors.HexColor('#6366f1'),
        colors.HexColor('#ec4899'),
        colors.HexColor('#22d3ee'),
        colors.HexColor('#fb923c'),
        colors.HexColor('#a3e635'),
        colors.HexColor('#e879f9'),
        colors.HexColor('#4ade80'),
        colors.HexColor('#f87171'),
    ]
    
    for i in range(len(pie.data)):
        pie.slices[i].fillColor = chart_colors[i % len(chart_colors)]
        pie.slices[i].strokeColor = colors.white
        pie.slices[i].strokeWidth = 2
    
    pie.slices.fontName = 'Helvetica'
    pie.slices.fontSize = 8
    pie.slices.labelRadius = 1.3
    
    drawing.add(pie)
    
    # Legend
    legend_x = 280
    legend_y = 160
    for i, (label, value) in enumerate(type_distribution.items()):
        y = legend_y - i * 18
        drawing.add(Rect(legend_x, y - 4, 12, 12, 
                        fillColor=chart_colors[i % len(chart_colors)], strokeColor=None))
        drawing.add(String(legend_x + 18, y, f'{label}: {value}', 
                          fontName='Helvetica', fontSize=9, 
                          fillColor=colors.HexColor('#475569')))
    
    # Title
    drawing.add(String(200, 185, 'Equipment Type Distribution', 
                      fontName='Helvetica-Bold', fontSize=12, 
                      fillColor=colors.HexColor('#1e293b'), textAnchor='middle'))
    
    return drawing


def generate_report(upload_history) -> BytesIO:
    """
    Generate a PDF summary report for an upload with charts.
    
    Args:
        upload_history: UploadHistory model instance
        
    Returns:
        BytesIO buffer containing the PDF
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4, 
        topMargin=0.6*inch, 
        bottomMargin=0.6*inch,
        leftMargin=0.75*inch,
        rightMargin=0.75*inch
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#0f172a'),
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=30
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=20,
        spaceAfter=12,
        textColor=colors.HexColor('#1e40af'),
        fontName='Helvetica-Bold'
    )
    
    elements = []
    
    # ===== HEADER =====
    elements.append(Paragraph("Chemical Equipment Parameter Report", title_style))
    elements.append(Paragraph(
        f"Generated on {upload_history.uploaded_at.strftime('%B %d, %Y at %H:%M')}", 
        subtitle_style
    ))
    
    # ===== UPLOAD INFORMATION =====
    elements.append(Paragraph("📄 Upload Information", heading_style))
    
    # Get actual record count
    record_count = len(upload_history.raw_data) if upload_history.raw_data else upload_history.record_count
    
    meta_data = [
        ['Filename:', upload_history.filename],
        ['Upload Date:', upload_history.uploaded_at.strftime('%Y-%m-%d %H:%M:%S')],
        ['Total Records:', str(record_count)],
        ['Equipment Types:', str(len(upload_history.type_distribution))],
    ]
    
    meta_table = Table(meta_data, colWidths=[2*inch, 4*inch])
    meta_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#475569')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#0f172a')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
    ]))
    elements.append(meta_table)
    elements.append(Spacer(1, 20))
    
    # ===== STATISTICS SUMMARY =====
    elements.append(Paragraph("📊 Parameter Statistics", heading_style))
    
    stats_data = [
        ['Parameter', 'Average Value', 'Unit'],
        ['Flowrate', f"{upload_history.avg_flowrate:.2f}", 'm³/h'],
        ['Pressure', f"{upload_history.avg_pressure:.2f}", 'bar'],
        ['Temperature', f"{upload_history.avg_temperature:.2f}", '°C'],
    ]
    
    stats_table = Table(stats_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
    ]))
    elements.append(stats_table)
    elements.append(Spacer(1, 25))
    
    # ===== BAR CHART =====
    elements.append(Paragraph("📈 Parameter Visualization", heading_style))
    stats = {
        'avg_flowrate': upload_history.avg_flowrate,
        'avg_pressure': upload_history.avg_pressure,
        'avg_temperature': upload_history.avg_temperature
    }
    bar_chart = create_bar_chart(stats)
    elements.append(bar_chart)
    elements.append(Spacer(1, 25))
    
    # ===== TYPE DISTRIBUTION =====
    elements.append(Paragraph("🔧 Equipment Type Distribution", heading_style))
    
    type_data = [['Equipment Type', 'Count', 'Percentage']]
    total = sum(upload_history.type_distribution.values())
    for eq_type, count in upload_history.type_distribution.items():
        percentage = (count / total * 100) if total > 0 else 0
        type_data.append([eq_type, str(count), f"{percentage:.1f}%"])
    
    type_table = Table(type_data, colWidths=[2.5*inch, 1.5*inch, 2*inch])
    type_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
    ]))
    elements.append(type_table)
    elements.append(Spacer(1, 20))
    
    # ===== PIE CHART =====
    if upload_history.type_distribution:
        pie_chart = create_pie_chart(upload_history.type_distribution)
        elements.append(pie_chart)
    
    # ===== PAGE BREAK FOR DATA =====
    elements.append(PageBreak())
    
    # ===== EQUIPMENT DATA TABLE =====
    elements.append(Paragraph(f"📋 Complete Equipment Data ({record_count} Records)", heading_style))
    
    data_rows = upload_history.raw_data or []
    if data_rows:
        # Header row
        table_data = [['#', 'Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temp']]
        
        # All data rows
        for idx, row in enumerate(data_rows, 1):
            table_data.append([
                str(idx),
                str(row.get('equipment_name', ''))[:25],
                str(row.get('type', ''))[:15],
                f"{row.get('flowrate', 0):.2f}",
                f"{row.get('pressure', 0):.2f}",
                f"{row.get('temperature', 0):.2f}",
            ])
        
        data_table = Table(table_data, colWidths=[0.4*inch, 1.8*inch, 1.2*inch, 0.9*inch, 0.9*inch, 0.8*inch])
        data_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366f1')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('ALIGN', (2, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
        ]))
        elements.append(data_table)
    
    # ===== FOOTER =====
    elements.append(Spacer(1, 30))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#94a3b8'),
    )
    elements.append(Paragraph(
        "Chemical Equipment Parameter Visualizer • Generated automatically", 
        footer_style
    ))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer
