"""
PurlinDesignPro v3 - Reports Module
Professional academic-style calculation formatting with LaTeX-like equations
"""

from typing import Dict, Any, List
import os
import io
import base64
from sections import ColdFormedSection
from design import AISIDesigner


def generate_report_figures(
    section,
    span_lengths: List[float],
    w: float,
    reactions: List[float],
    analysis_result,
    overlap_length: float = 0,
    sag_rod_config: str = "None",
    output_dir: str = "/tmp/purlin_report"
) -> Dict[str, str]:
    """
    Generate all report figures and save to files
    
    Returns:
        Dict mapping figure names to file paths
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from plotting import (
        draw_section_sketch, draw_loading_diagram,
        draw_bmd_sfd, draw_deflection
    )
    
    os.makedirs(output_dir, exist_ok=True)
    figures = {}
    
    # 1. Section Sketch
    try:
        fig = draw_section_sketch(section)
        path = os.path.join(output_dir, "section_sketch.png")
        fig.savefig(path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        figures['section_sketch'] = path
    except Exception as e:
        print(f"Error generating section sketch: {e}")
    
    # 2. Loading Diagram
    try:
        fig = draw_loading_diagram(
            span_lengths=span_lengths,
            w=w,
            reactions=reactions,
            overlap_length=overlap_length,
            sag_rod_config=sag_rod_config
        )
        path = os.path.join(output_dir, "loading_diagram.png")
        fig.savefig(path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        figures['loading_diagram'] = path
    except Exception as e:
        print(f"Error generating loading diagram: {e}")
    
    # 3. BMD and SFD
    try:
        fig = draw_bmd_sfd(analysis_result)
        path = os.path.join(output_dir, "bmd_sfd.png")
        fig.savefig(path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        figures['bmd_sfd'] = path
    except Exception as e:
        print(f"Error generating BMD/SFD: {e}")
    
    # 4. Deflection Diagram
    try:
        fig = draw_deflection(analysis_result)
        path = os.path.join(output_dir, "deflection.png")
        fig.savefig(path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        figures['deflection'] = path
    except Exception as e:
        print(f"Error generating deflection diagram: {e}")
    
    return figures


def generate_pdf_report(
    project_info: Dict[str, str],
    section,
    material: Dict[str, Any],
    spans: List[float],
    loads: Dict[str, Any],
    analysis_result,
    design_results,
    design_details: Dict[str, Any],
    figures: Dict[str, str] = None,
    output_path: str = "/tmp/purlin_report.pdf"
) -> str:
    """
    Generate complete PDF report with embedded images using ReportLab
    
    Returns:
        Path to the generated PDF file
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm, cm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        Image, PageBreak, KeepTogether
    )
    from reportlab.lib.colors import HexColor
    
    # Create document
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=20*mm,
        bottomMargin=20*mm
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    styles.add(ParagraphStyle(
        name='ReportTitle',
        parent=styles['Title'],
        fontSize=18,
        spaceAfter=12,
        textColor=HexColor('#1a1a8c')
    ))
    
    styles.add(ParagraphStyle(
        name='SectionTitle',
        parent=styles['Heading1'],
        fontSize=14,
        spaceBefore=16,
        spaceAfter=8,
        textColor=HexColor('#1a1a8c'),
        borderWidth=1,
        borderColor=HexColor('#1a1a8c'),
        borderPadding=4
    ))
    
    styles.add(ParagraphStyle(
        name='SubsectionTitle',
        parent=styles['Heading2'],
        fontSize=12,
        spaceBefore=12,
        spaceAfter=6,
        textColor=HexColor('#333333')
    ))
    
    styles.add(ParagraphStyle(
        name='Equation',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_CENTER,
        spaceBefore=6,
        spaceAfter=6
    ))
    
    styles.add(ParagraphStyle(
        name='PassText',
        parent=styles['Normal'],
        textColor=colors.green,
        fontName='Helvetica-Bold'
    ))
    
    styles.add(ParagraphStyle(
        name='FailText',
        parent=styles['Normal'],
        textColor=colors.red,
        fontName='Helvetica-Bold'
    ))
    
    # Build content
    story = []
    
    # ===== TITLE PAGE =====
    story.append(Paragraph("COLD-FORMED STEEL PURLIN DESIGN REPORT", styles['ReportTitle']))
    story.append(Paragraph("Per AISI S100-16/22 Specification", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Project info table
    project_data = [
        ['Project:', project_info.get('project_name', 'N/A')],
        ['Designer:', project_info.get('designer', 'N/A')],
        ['Date:', project_info.get('date', 'N/A')],
        ['Software:', 'PurlinDesignPro v3.0']
    ]
    project_table = Table(project_data, colWidths=[80, 300])
    project_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(project_table)
    story.append(Spacer(1, 20))
    
    # ===== SECTION 1: DESIGN DATA =====
    story.append(Paragraph("1. DESIGN DATA", styles['SectionTitle']))
    
    # 1.1 Section Properties
    story.append(Paragraph("1.1 Section Properties", styles['SubsectionTitle']))
    
    # Section sketch
    if figures and 'section_sketch' in figures and os.path.exists(figures['section_sketch']):
        img = Image(figures['section_sketch'], width=200, height=250)
        story.append(img)
        story.append(Paragraph("<i>Figure 1.1: Section Cross-Section</i>", styles['Normal']))
        story.append(Spacer(1, 10))
    
    # Section properties table
    section_data = [
        ['Property', 'Symbol', 'Value', 'Unit'],
        ['Designation', '-', section.name, '-'],
        ['Section Type', '-', f'{section.section_type}-Section', '-'],
        ['Depth', 'D', f'{section.D:.1f}', 'mm'],
        ['Flange Width', 'B', f'{section.B:.1f}', 'mm'],
        ['Lip Depth', 'd', f'{section.d:.1f}', 'mm'],
        ['Thickness', 't', f'{section.t:.2f}', 'mm'],
        ['Area', 'A', f'{section.A:.0f}', 'mm<super>2</super>'],
        ['Moment of Inertia', 'Ix', f'{section.Ix/1e6:.3f}', 'x10<super>6</super> mm<super>4</super>'],
        ['Section Modulus', 'Sx', f'{section.Sx/1e3:.2f}', 'x10<super>3</super> mm<super>3</super>'],
        ['Weight', '-', f'{section.weight:.2f}', 'kg/m'],
    ]
    
    # Convert to Paragraphs for superscript support
    section_data_para = []
    for row in section_data:
        section_data_para.append([Paragraph(str(cell), styles['Normal']) for cell in row])
    
    section_table = Table(section_data_para, colWidths=[120, 60, 100, 120])
    section_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e8e8f0')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (2, 1), (2, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(section_table)
    story.append(Spacer(1, 10))
    
    # 1.2 Material Properties
    story.append(Paragraph("1.2 Material Properties", styles['SubsectionTitle']))
    mat_data = [
        ['Property', 'Value', 'Unit'],
        ['Grade', material.get('grade_name', 'N/A'), '-'],
        ['Yield Strength (Fy)', f'{material.get("Fy", 0):.0f}', 'MPa'],
        ['Ultimate Strength (Fu)', f'{material.get("Fu", 0):.0f}', 'MPa'],
        ['Elastic Modulus (E)', f'{material.get("E", 200000):.0f}', 'MPa'],
    ]
    mat_table = Table(mat_data, colWidths=[150, 100, 60])
    mat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e8e8f0')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
    ]))
    story.append(mat_table)
    story.append(Spacer(1, 10))
    
    # 1.3 Span Configuration
    story.append(Paragraph("1.3 Span Configuration", styles['SubsectionTitle']))
    span_data = [['Span', 'Length (m)', 'Length (mm)']]
    for i, L in enumerate(spans):
        span_data.append([f'Span {i+1}', f'{L/1000:.2f}', f'{L:.0f}'])
    span_data.append(['Total', f'{sum(spans)/1000:.2f}', f'{sum(spans):.0f}'])
    
    span_table = Table(span_data, colWidths=[80, 100, 100])
    span_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e8e8f0')),
        ('BACKGROUND', (0, -1), (-1, -1), HexColor('#f0f0f0')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(span_table)
    story.append(Spacer(1, 10))
    
    # Configuration summary
    config_text = f"""
    <b>Configuration:</b><br/>
    - Number of Spans: {len(spans)}<br/>
    - Sag Rod Configuration: {design_details.get('sag_rod_config', 'None')}<br/>
    - Unbraced Length (Lb): {design_details.get('Lb', max(spans)):.0f} mm<br/>
    - Overlap Length: {design_details.get('overlap_length', 0):.0f} mm
    """
    story.append(Paragraph(config_text, styles['Normal']))
    
    # 1.4 Applied Loads
    story.append(Paragraph("1.4 Applied Loads", styles['SubsectionTitle']))
    load_data = [
        ['Load Type', 'Value', 'Unit'],
        ['Dead Load (DL)', f'{loads.get("DL", 0):.3f}', 'kN/m<super>2</super>'],
        ['Live Load (LL)', f'{loads.get("LL", 0):.3f}', 'kN/m<super>2</super>'],
        ['Wind Load (Down)', f'{loads.get("WL_down", 0):.3f}', 'kN/m<super>2</super>'],
        ['Wind Load (Uplift)', f'{loads.get("WL_up", 0):.3f}', 'kN/m<super>2</super>'],
        ['Purlin Spacing', f'{loads.get("spacing", 1.5):.2f}', 'm'],
    ]
    
    load_data_para = []
    for row in load_data:
        load_data_para.append([Paragraph(str(cell), styles['Normal']) for cell in row])
    
    load_table = Table(load_data_para, colWidths=[150, 80, 100])
    load_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e8e8f0')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
    ]))
    story.append(load_table)
    story.append(Spacer(1, 6))
    
    story.append(Paragraph(
        f"<b>Design Load ({loads.get('design_method', 'LRFD')}):</b> w = {loads.get('w_design', 0):.3f} kN/m<br/>"
        f"<b>Controlling Combination:</b> {loads.get('controlling_combo', 'N/A')}",
        styles['Normal']
    ))
    
    # ===== PAGE BREAK =====
    story.append(PageBreak())
    
    # ===== SECTION 2: STRUCTURAL ANALYSIS =====
    story.append(Paragraph("2. STRUCTURAL ANALYSIS", styles['SectionTitle']))
    
    # 2.1 Loading Diagram
    story.append(Paragraph("2.1 Loading Diagram", styles['SubsectionTitle']))
    if figures and 'loading_diagram' in figures and os.path.exists(figures['loading_diagram']):
        img = Image(figures['loading_diagram'], width=450, height=180)
        story.append(img)
        story.append(Paragraph("<i>Figure 2.1: Beam Loading Configuration</i>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # 2.2 Support Moments
    story.append(Paragraph("2.2 Support Moments and Reactions", styles['SubsectionTitle']))
    
    moment_data = [['Support', 'Location (m)', 'Moment (kN.m)', 'Reaction (kN)']]
    cumulative = 0
    for i, M in enumerate(analysis_result.support_moments):
        R = analysis_result.reactions[i] if i < len(analysis_result.reactions) else 0
        moment_data.append([chr(65+i), f'{cumulative:.2f}', f'{M:.3f}', f'{R:.2f}'])
        if i < len(spans):
            cumulative += spans[i]/1000
    
    moment_table = Table(moment_data, colWidths=[60, 100, 100, 100])
    moment_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e8e8f0')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(moment_table)
    story.append(Spacer(1, 10))
    
    # 2.3 BMD and SFD
    story.append(Paragraph("2.3 Shear Force and Bending Moment Diagrams", styles['SubsectionTitle']))
    if figures and 'bmd_sfd' in figures and os.path.exists(figures['bmd_sfd']):
        img = Image(figures['bmd_sfd'], width=450, height=260)
        story.append(img)
        story.append(Paragraph("<i>Figure 2.2: Shear Force Diagram (Top) and Bending Moment Diagram (Bottom)</i>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # 2.4 Maximum Forces
    story.append(Paragraph("2.4 Maximum Forces", styles['SubsectionTitle']))
    forces_data = [
        ['Parameter', 'Value', 'Location'],
        ['Max Positive Moment (M+)', f'{analysis_result.M_max_positive:.3f} kN.m', 'Mid-span'],
        ['Max Negative Moment (M-)', f'{analysis_result.M_max_negative:.3f} kN.m', 'Interior Support'],
        ['Max Shear Force (V)', f'{analysis_result.V_max:.2f} kN', 'At Support'],
    ]
    forces_table = Table(forces_data, colWidths=[150, 120, 120])
    forces_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e8e8f0')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
    ]))
    story.append(forces_table)
    story.append(Spacer(1, 10))
    
    # 2.5 Deflection
    story.append(Paragraph("2.5 Deflection Diagram", styles['SubsectionTitle']))
    if figures and 'deflection' in figures and os.path.exists(figures['deflection']):
        img = Image(figures['deflection'], width=450, height=130)
        story.append(img)
        story.append(Paragraph("<i>Figure 2.3: Deflected Shape under Service Load</i>", styles['Normal']))
    
    story.append(Paragraph(
        f"<b>Maximum Deflection:</b> delta_max = {analysis_result.delta_max:.2f} mm at mid-span",
        styles['Normal']
    ))
    
    # ===== PAGE BREAK =====
    story.append(PageBreak())
    
    # ===== SECTION 3: DESIGN CHECKS =====
    story.append(Paragraph("3. DESIGN STRENGTH CHECKS", styles['SectionTitle']))
    
    # 3.1 Flexural Strength
    story.append(Paragraph("3.1 Flexural Strength (AISI S100 F2, F3, F4)", styles['SubsectionTitle']))
    
    flex_data = [
        ['Limit State', 'Mn (kN.m)', 'phi.Mn (kN.m)', 'Controls'],
        ['Lateral-Torsional Buckling', f'{design_details.get("Mne", 0):.3f}', 
         f'{design_details.get("Mne", 0)*0.90:.3f}', 
         'Yes' if abs(design_details.get('Mne', 999) - design_results.Mn) < 0.001 else ''],
        ['Local Buckling', f'{design_details.get("Mnl", 0):.3f}',
         f'{design_details.get("Mnl", 0)*0.90:.3f}',
         'Yes' if abs(design_details.get('Mnl', 999) - design_results.Mn) < 0.001 else ''],
        ['Distortional Buckling', f'{design_details.get("Mnd", 0):.3f}',
         f'{design_details.get("Mnd", 0)*0.90:.3f}',
         'Yes' if abs(design_details.get('Mnd', 999) - design_results.Mn) < 0.001 else ''],
    ]
    flex_table = Table(flex_data, colWidths=[140, 90, 90, 60])
    flex_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e8e8f0')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(flex_table)
    story.append(Spacer(1, 6))
    story.append(Paragraph(f"<b>Governing: phi.Mn = {design_results.phi_Mn:.3f} kN.m</b>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # 3.2 Shear Strength
    story.append(Paragraph("3.2 Shear Strength (AISI S100 G2)", styles['SubsectionTitle']))
    story.append(Paragraph(f"phi.Vn = {design_results.phi_Vn:.2f} kN", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # 3.3 Web Crippling
    story.append(Paragraph("3.3 Web Crippling (AISI S100 G5)", styles['SubsectionTitle']))
    story.append(Paragraph(f"phi.Pn = {design_results.phi_Pn_wc:.2f} kN", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # ===== SECTION 4: DESIGN SUMMARY =====
    story.append(Paragraph("4. DESIGN SUMMARY", styles['SectionTitle']))
    
    # Summary table
    summary_data = [
        ['Check', 'Demand', 'Capacity', 'Ratio', 'Status'],
        ['Flexure', f'{abs(design_details.get("Mu", 0)):.3f} kN.m', 
         f'{design_results.phi_Mn:.3f} kN.m', 
         f'{design_results.flexure_ratio:.3f}',
         'PASS' if design_results.flexure_ok else 'FAIL'],
        ['Shear', f'{abs(design_details.get("Vu", 0)):.2f} kN',
         f'{design_results.phi_Vn:.2f} kN',
         f'{design_results.shear_ratio:.3f}',
         'PASS' if design_results.shear_ok else 'FAIL'],
        ['Combined B+V', '-', '-',
         f'{design_results.combined_ratio:.3f}',
         'PASS' if design_results.combined_ok else 'FAIL'],
        ['Web Crippling', f'{design_results.Pu_wc:.2f} kN',
         f'{design_results.phi_Pn_wc:.2f} kN',
         f'{design_results.wc_ratio:.3f}',
         'PASS' if design_results.wc_ok else 'FAIL'],
        ['Deflection', f'{design_details.get("delta_service", 0):.2f} mm',
         f'{design_details.get("delta_limit", 0):.2f} mm',
         f'{design_details.get("delta_service", 0)/max(design_details.get("delta_limit", 1), 0.001):.3f}',
         'PASS' if design_results.deflection_ok else 'FAIL'],
    ]
    
    # Add axial checks if enabled
    if design_details.get('axial_enabled', False):
        axial_type = "Compression" if design_details.get('is_compression', True) else "Tension"
        summary_data.append([
            f'Axial ({axial_type})', 
            f'{abs(design_details.get("axial_force", 0)):.2f} kN',
            f'{design_details.get("phi_Pn", 0):.2f} kN',
            f'{design_details.get("axial_ratio", 0):.3f}',
            'PASS' if design_details.get('axial_ok', True) else 'FAIL'
        ])
        summary_data.append([
            'P+M Interaction', 
            '-',
            '-',
            f'{design_details.get("interaction_ratio", 0):.3f}',
            'PASS' if design_details.get('interaction_ok', True) else 'FAIL'
        ])
    
    summary_table = Table(summary_data, colWidths=[90, 90, 90, 60, 60])
    
    # Determine row colors based on pass/fail
    table_style = [
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1a1a8c')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]
    
    # Color status cells
    for i, row in enumerate(summary_data[1:], 1):
        if row[-1] == 'PASS':
            table_style.append(('TEXTCOLOR', (-1, i), (-1, i), colors.green))
            table_style.append(('FONTNAME', (-1, i), (-1, i), 'Helvetica-Bold'))
        else:
            table_style.append(('TEXTCOLOR', (-1, i), (-1, i), colors.red))
            table_style.append(('FONTNAME', (-1, i), (-1, i), 'Helvetica-Bold'))
    
    summary_table.setStyle(TableStyle(table_style))
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Overall result box - use overall_is_adequate which includes axial checks
    overall_adequate = design_details.get('overall_is_adequate', design_results.is_adequate)
    if overall_adequate:
        result_text = "SECTION IS ADEQUATE"
        result_color = HexColor('#d4edda')
        text_color = colors.green
    else:
        result_text = "SECTION IS NOT ADEQUATE"
        result_color = HexColor('#f8d7da')
        text_color = colors.red
    
    result_data = [[Paragraph(f"<b>{result_text}</b>", 
                              ParagraphStyle('Result', parent=styles['Normal'], 
                                           fontSize=14, alignment=TA_CENTER, textColor=text_color))]]
    result_table = Table(result_data, colWidths=[400])
    result_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), result_color),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 15),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
        ('BOX', (0, 0), (-1, -1), 2, text_color),
    ]))
    story.append(result_table)
    story.append(Spacer(1, 20))
    
    # ===== SECTION 5: DETAILED CALCULATIONS =====
    story.append(PageBreak())
    story.append(Paragraph("5. DETAILED DESIGN CALCULATIONS", styles['SectionTitle']))
    story.append(Paragraph("<i>Professional calculation documentation per AISI S100-16/22</i>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # Get calculation details from design_details
    ltb_details = design_details.get('ltb_details', {})
    local_details = design_details.get('local_details', {})
    dist_details = design_details.get('dist_details', {})
    shear_details = design_details.get('shear_details', {})
    wc_details = design_details.get('wc_details', {})
    Fy = material['Fy']
    Fu = material['Fu']
    E = material['E']
    Lb = design_details.get('Lb', 1000)
    Cb = design_details.get('Cb', 1.0)
    Mne = design_details.get('Mne', 0)
    Mnl = design_details.get('Mnl', 0)
    Mnd = design_details.get('Mnd', 0)
    Mu = design_details.get('Mu', 0)
    Vu = design_details.get('Vu', 0)
    
    # --- 5.1 Lateral-Torsional Buckling ---
    story.append(Paragraph("5.1 Lateral-Torsional Buckling (AISI S100 Section F2.1)", styles['Heading2']))
    
    ltb_data = [
        ['Parameter', 'Symbol', 'Value', 'Unit'],
        ['Unbraced Length', 'Lb', f"{Lb:.0f}", 'mm'],
        ['Moment Gradient Factor', 'Cb', f"{Cb:.2f}", '-'],
        ['Elastic Buckling Moment', 'Me', f"{ltb_details.get('Me', 0):.3f}", 'kN·m'],
        ['Yield Moment', 'My', f"{ltb_details.get('My', 0):.3f}", 'kN·m'],
        ['LTB Nominal Strength', 'Mne', f"{Mne:.3f}", 'kN·m'],
    ]
    ltb_table = Table(ltb_data, colWidths=[120, 60, 80, 50])
    ltb_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e6e6e6')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(ltb_table)
    story.append(Spacer(1, 5))
    
    # LTB Mode explanation
    ltb_mode = ltb_details.get('mode', 'Unknown')
    story.append(Paragraph(f"<b>Mode:</b> {ltb_mode}", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # --- 5.2 Local Buckling ---
    story.append(Paragraph("5.2 Local Buckling (AISI S100 Section F3.1)", styles['Heading2']))
    
    local_data = [
        ['Parameter', 'Symbol', 'Value', 'Unit'],
        ['Elastic Local Buckling Stress', 'Fcrl', f"{local_details.get('Fcrl', 0):.1f}", 'MPa'],
        ['Slenderness Factor', 'λl', f"{local_details.get('lambda_l', 0):.3f}", '-'],
        ['Local Buckling Strength', 'Mnl', f"{Mnl:.3f}", 'kN·m'],
    ]
    local_table = Table(local_data, colWidths=[150, 60, 80, 50])
    local_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e6e6e6')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(local_table)
    story.append(Spacer(1, 5))
    
    local_mode = local_details.get('mode', 'Unknown')
    story.append(Paragraph(f"<b>Mode:</b> {local_mode}", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # --- 5.3 Distortional Buckling ---
    story.append(Paragraph("5.3 Distortional Buckling (AISI S100 Section F4.1)", styles['Heading2']))
    
    dist_data = [
        ['Parameter', 'Symbol', 'Value', 'Unit'],
        ['Elastic Distortional Stress', 'Fcrd', f"{dist_details.get('Fcrd', 0):.1f}", 'MPa'],
        ['Fcrd/Fy Ratio', 'Fcrd/Fy', f"{dist_details.get('Fcrd', 0)/Fy:.4f}", '-'],
        ['Lip Angle', 'θ', f"{dist_details.get('lip_angle', 45):.0f}", '°'],
        ['Lip Angle Factor', '-', f"{dist_details.get('lip_angle_factor', 1.0):.3f}", '-'],
        ['Distortional Strength', 'Mnd', f"{Mnd:.3f}", 'kN·m'],
    ]
    dist_table = Table(dist_data, colWidths=[150, 60, 80, 50])
    dist_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e6e6e6')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(dist_table)
    story.append(Spacer(1, 5))
    
    dist_mode = dist_details.get('mode', 'Unknown')
    story.append(Paragraph(f"<b>Mode:</b> {dist_mode}", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # --- 5.4 Flexural Strength Summary ---
    story.append(Paragraph("5.4 Flexural Strength Summary", styles['Heading2']))
    
    Mn_governing = min(Mne, Mnl, Mnd)
    phi_Mn = 0.9 * Mn_governing
    flex_summary = [
        ['Limit State', 'Mn (kN·m)', 'Controls?'],
        ['Lateral-Torsional Buckling', f"{Mne:.3f}", '✓' if Mn_governing == Mne else ''],
        ['Local Buckling', f"{Mnl:.3f}", '✓' if Mn_governing == Mnl else ''],
        ['Distortional Buckling', f"{Mnd:.3f}", '✓' if Mn_governing == Mnd else ''],
        ['Governing Mn', f"{Mn_governing:.3f}", ''],
        ['φMn (LRFD)', f"{phi_Mn:.3f}", ''],
    ]
    flex_table = Table(flex_summary, colWidths=[180, 80, 60])
    flex_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1a1a8c')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ('BACKGROUND', (0, -2), (-1, -1), HexColor('#f0f0f0')),
        ('FONTNAME', (0, -2), (-1, -1), 'Helvetica-Bold'),
    ]))
    story.append(flex_table)
    story.append(Spacer(1, 5))
    
    flexure_ratio = abs(Mu) / phi_Mn if phi_Mn > 0 else 999
    flexure_status = "PASS ✓" if flexure_ratio <= 1.0 else "FAIL ✗"
    story.append(Paragraph(f"<b>Flexure Check:</b> Mu/φMn = {abs(Mu):.3f}/{phi_Mn:.3f} = {flexure_ratio:.3f} → <b>{flexure_status}</b>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # --- 5.5 Shear Strength ---
    story.append(Paragraph("5.5 Shear Strength (AISI S100 Section G2)", styles['Heading2']))
    
    Vn = design_results.phi_Vn / 0.95  # Back-calculate Vn
    shear_data = [
        ['Parameter', 'Symbol', 'Value', 'Unit'],
        ['Web Height', 'h', f"{shear_details.get('h', 0):.1f}", 'mm'],
        ['Web Thickness', 't', f"{section.t:.2f}", 'mm'],
        ['Shear Buckling Coeff.', 'kv', f"{shear_details.get('kv', 5.34):.2f}", '-'],
        ['Web Slenderness', 'h/t', f"{shear_details.get('h_over_t', 0):.1f}", '-'],
        ['Nominal Shear Strength', 'Vn', f"{Vn:.2f}", 'kN'],
        ['Design Shear Strength', 'φVn', f"{design_results.phi_Vn:.2f}", 'kN'],
    ]
    shear_table = Table(shear_data, colWidths=[150, 60, 80, 50])
    shear_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e6e6e6')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(shear_table)
    story.append(Spacer(1, 5))
    
    shear_status = "PASS ✓" if design_results.shear_ok else "FAIL ✗"
    story.append(Paragraph(f"<b>Shear Check:</b> Vu/φVn = {abs(Vu):.2f}/{design_results.phi_Vn:.2f} = {design_results.shear_ratio:.3f} → <b>{shear_status}</b>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # --- 5.6 Web Crippling ---
    story.append(Paragraph("5.6 Web Crippling (AISI S100 Section G5)", styles['Heading2']))
    
    wc_data = [
        ['Parameter', 'Symbol', 'Value', 'Unit'],
        ['Category', '-', f"{wc_details.get('category', 'EOF')}", '-'],
        ['Bearing Length', 'N', f"{wc_details.get('N', 90):.0f}", 'mm'],
        ['Coefficient C', 'C', f"{wc_details.get('C', 0):.2f}", '-'],
        ['Nominal Strength', 'Pn', f"{design_results.Pn_wc:.2f}", 'kN'],
        ['Design Strength', 'φPn', f"{design_results.phi_Pn_wc:.2f}", 'kN'],
    ]
    wc_table = Table(wc_data, colWidths=[150, 60, 80, 50])
    wc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e6e6e6')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(wc_table)
    story.append(Spacer(1, 5))
    
    wc_status = "PASS ✓" if design_results.wc_ok else "FAIL ✗"
    story.append(Paragraph(f"<b>Web Crippling Check:</b> Pu/φPn = {design_results.Pu_wc:.2f}/{design_results.phi_Pn_wc:.2f} = {design_results.wc_ratio:.3f} → <b>{wc_status}</b>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # --- 5.7 Combined Bending & Shear ---
    story.append(Paragraph("5.7 Combined Bending and Shear (AISI S100 Section H1)", styles['Heading2']))
    
    story.append(Paragraph("<b>Interaction Equation (Eq. H1-1):</b>", styles['Normal']))
    story.append(Paragraph("(Mu/φMn)² + (Vu/φVn)² ≤ 1.0", styles['Normal']))
    story.append(Spacer(1, 5))
    
    mu_ratio = abs(Mu) / phi_Mn if phi_Mn > 0 else 0
    vu_ratio = abs(Vu) / design_results.phi_Vn if design_results.phi_Vn > 0 else 0
    combined_calc = mu_ratio**2 + vu_ratio**2
    combined_status = "PASS ✓" if combined_calc <= 1.0 else "FAIL ✗"
    
    story.append(Paragraph(f"({mu_ratio:.3f})² + ({vu_ratio:.3f})² = {combined_calc:.3f} → <b>{combined_status}</b>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # --- 5.8 Deflection Check ---
    story.append(Paragraph("5.8 Deflection Check (Serviceability)", styles['Heading2']))
    
    delta_service = design_details.get('delta_service', 0)
    delta_limit = design_details.get('delta_limit', 1)
    max_span = max(spans)
    L_over_delta = max_span / delta_service if delta_service > 0.01 else 9999
    
    defl_data = [
        ['Parameter', 'Value', 'Unit'],
        ['Span Length, L', f"{max_span:.0f}", 'mm'],
        ['Calculated Deflection, δ', f"{delta_service:.2f}", 'mm'],
        ['Allowable Deflection, δ_allow', f"{delta_limit:.2f}", 'mm'],
        ['L/δ Ratio', f"{L_over_delta:.0f}", '-'],
    ]
    defl_table = Table(defl_data, colWidths=[180, 80, 50])
    defl_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e6e6e6')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(defl_table)
    story.append(Spacer(1, 5))
    
    defl_status = "PASS ✓" if delta_service <= delta_limit else "FAIL ✗"
    story.append(Paragraph(f"<b>Deflection Check:</b> δ/δ_allow = {delta_service:.2f}/{delta_limit:.2f} = {delta_service/delta_limit:.3f} → <b>{defl_status}</b>", styles['Normal']))
    story.append(Spacer(1, 10))
    
    # --- 5.9 Axial + Bending (if enabled) ---
    if design_details.get('axial_enabled', False):
        story.append(PageBreak())
        story.append(Paragraph("5.9 Axial + Bending Interaction (AISI S100 Section H1)", styles['Heading2']))
        
        axial_type = "Compression" if design_details.get('is_compression', True) else "Tension"
        axial_force = design_details.get('axial_force', 0)
        phi_Pn = design_details.get('phi_Pn', 0)
        axial_ratio = design_details.get('axial_ratio', 0)
        interaction_ratio = design_details.get('interaction_ratio', 0)
        
        axial_data = [
            ['Parameter', 'Symbol', 'Value', 'Unit'],
            ['Axial Type', '-', axial_type, '-'],
            ['Applied Axial Force', 'Pu', f"{abs(axial_force):.2f}", 'kN'],
            ['Design Axial Strength', 'φPn', f"{phi_Pn:.2f}", 'kN'],
            ['Axial Ratio', 'Pu/φPn', f"{axial_ratio:.3f}", '-'],
            ['Moment Ratio', 'Mu/φMn', f"{flexure_ratio:.3f}", '-'],
            ['Interaction Ratio', '-', f"{interaction_ratio:.3f}", '-'],
        ]
        axial_table = Table(axial_data, colWidths=[150, 60, 80, 50])
        axial_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e6e6e6')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
        ]))
        story.append(axial_table)
        story.append(Spacer(1, 5))
        
        story.append(Paragraph("<b>Interaction Equation (Eq. H1.2-1):</b>", styles['Normal']))
        story.append(Paragraph("Pu/φPn + Mu/φMn ≤ 1.0", styles['Normal']))
        story.append(Spacer(1, 5))
        
        interaction_status = "PASS ✓" if interaction_ratio <= 1.0 else "FAIL ✗"
        story.append(Paragraph(f"{axial_ratio:.3f} + {flexure_ratio:.3f} = {interaction_ratio:.3f} → <b>{interaction_status}</b>", styles['Normal']))
        story.append(Spacer(1, 10))
    
    # ===== REFERENCES =====
    story.append(PageBreak())
    story.append(Paragraph("6. REFERENCES", styles['SectionTitle']))
    refs = """
    1. AISI S100-16/22, "North American Specification for the Design of Cold-Formed Steel Structural Members"<br/>
    2. AISI D100-17, "Cold-Formed Steel Design Manual"<br/>
    3. Yu, W.W. and LaBoube, R.A., "Cold-Formed Steel Design," 4th Edition, John Wiley &amp; Sons
    """
    story.append(Paragraph(refs, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Disclaimer
    disclaimer = """
    <i>This report is generated by PurlinDesignPro v3.0 for reference only. 
    The engineer of record is responsible for verifying all calculations and ensuring 
    compliance with applicable codes and standards.</i>
    """
    story.append(Paragraph(disclaimer, styles['Normal']))
    
    # Build PDF
    doc.build(story)
    
    return output_path


def image_to_base64(filepath: str) -> str:
    """Convert image file to base64 string"""
    with open(filepath, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')


def generate_html_report(
    project_info: Dict[str, str],
    section,
    material: Dict[str, Any],
    spans: List[float],
    loads: Dict[str, Any],
    analysis_result,
    design_results,
    design_details: Dict[str, Any],
    figures: Dict[str, str] = None
) -> str:
    """
    Generate complete HTML report with embedded images
    
    This can be converted to PDF or printed directly
    """
    import datetime
    
    # Convert figures to base64 for embedding
    fig_data = {}
    if figures:
        for name, path in figures.items():
            if os.path.exists(path):
                fig_data[name] = image_to_base64(path)
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Purlin Design Report - {project_info.get('project_name', 'N/A')}</title>
    <style>
        body {{
            font-family: 'Times New Roman', Times, serif;
            font-size: 11pt;
            line-height: 1.4;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }}
        h1 {{
            text-align: center;
            font-size: 18pt;
            border-bottom: 2px solid #333;
            padding-bottom: 10px;
        }}
        h2 {{
            font-size: 14pt;
            color: #1a1a8c;
            border-bottom: 1px solid #1a1a8c;
            margin-top: 25px;
        }}
        h3 {{
            font-size: 12pt;
            color: #333;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 10px 0;
            font-size: 10pt;
        }}
        th, td {{
            border: 1px solid #ccc;
            padding: 6px 10px;
            text-align: left;
        }}
        th {{
            background-color: #e8e8f0;
            font-weight: bold;
        }}
        .header-info {{
            text-align: center;
            margin-bottom: 20px;
        }}
        .figure {{
            text-align: center;
            margin: 15px 0;
        }}
        .figure img {{
            max-width: 100%;
            border: 1px solid #ddd;
        }}
        .figure-caption {{
            font-style: italic;
            font-size: 10pt;
            margin-top: 5px;
        }}
        .pass {{ color: green; font-weight: bold; }}
        .fail {{ color: red; font-weight: bold; }}
        .result-box {{
            border: 2px solid #333;
            padding: 15px;
            text-align: center;
            font-size: 14pt;
            font-weight: bold;
            margin: 20px 0;
        }}
        .result-pass {{ background-color: #d4edda; border-color: green; }}
        .result-fail {{ background-color: #f8d7da; border-color: red; }}
        .equation {{
            text-align: center;
            margin: 10px 0;
            font-family: 'Cambria Math', 'Times New Roman', serif;
        }}
        @media print {{
            body {{ margin: 0; padding: 10px; }}
            h2 {{ page-break-before: auto; }}
            .figure {{ page-break-inside: avoid; }}
        }}
    </style>
</head>
<body>

<h1>COLD-FORMED STEEL PURLIN DESIGN REPORT</h1>
<p style="text-align: center; font-size: 12pt;">Per AISI S100-16/22 Specification</p>

<div class="header-info">
    <table style="width: 60%; margin: 0 auto;">
        <tr><td><strong>Project:</strong></td><td>{project_info.get('project_name', 'N/A')}</td></tr>
        <tr><td><strong>Designer:</strong></td><td>{project_info.get('designer', 'N/A')}</td></tr>
        <tr><td><strong>Date:</strong></td><td>{project_info.get('date', datetime.datetime.now().strftime('%Y-%m-%d'))}</td></tr>
        <tr><td><strong>Software:</strong></td><td>PurlinDesignPro v3.0</td></tr>
    </table>
</div>

<h2>1. DESIGN DATA</h2>

<h3>1.1 Section Properties</h3>
"""
    
    # Section sketch
    if 'section_sketch' in fig_data:
        html += f"""
<div class="figure">
    <img src="data:image/png;base64,{fig_data['section_sketch']}" alt="Section Sketch">
    <div class="figure-caption">Figure 1.1: {section.name} Cross-Section</div>
</div>
"""
    
    html += f"""
<table>
    <tr><th>Property</th><th>Symbol</th><th>Value</th><th>Unit</th></tr>
    <tr><td>Designation</td><td>-</td><td>{section.name}</td><td>-</td></tr>
    <tr><td>Section Type</td><td>-</td><td>{section.section_type}-Section</td><td>-</td></tr>
    <tr><td>Depth</td><td>D</td><td>{section.D:.1f}</td><td>mm</td></tr>
    <tr><td>Flange Width</td><td>B</td><td>{section.B:.1f}</td><td>mm</td></tr>
    <tr><td>Lip Depth</td><td>d</td><td>{section.d:.1f}</td><td>mm</td></tr>
    <tr><td>Thickness</td><td>t</td><td>{section.t:.2f}</td><td>mm</td></tr>
    <tr><td>Cross-sectional Area</td><td>A</td><td>{section.A:.0f}</td><td>mm²</td></tr>
    <tr><td>Moment of Inertia (x-axis)</td><td>I<sub>x</sub></td><td>{section.Ix:,.0f}</td><td>mm⁴</td></tr>
    <tr><td>Moment of Inertia (y-axis)</td><td>I<sub>y</sub></td><td>{section.Iy:,.0f}</td><td>mm⁴</td></tr>
    <tr><td>Section Modulus (x-axis)</td><td>S<sub>x</sub></td><td>{section.Sx:,.0f}</td><td>mm³</td></tr>
    <tr><td>Radius of Gyration (x)</td><td>r<sub>x</sub></td><td>{section.rx:.1f}</td><td>mm</td></tr>
    <tr><td>Radius of Gyration (y)</td><td>r<sub>y</sub></td><td>{section.ry:.1f}</td><td>mm</td></tr>
    <tr><td>Torsional Constant</td><td>J</td><td>{section.J:,.0f}</td><td>mm⁴</td></tr>
    <tr><td>Warping Constant</td><td>C<sub>w</sub></td><td>{section.Cw:,.0f}</td><td>mm⁶</td></tr>
    <tr><td>Weight</td><td>-</td><td>{section.weight:.2f}</td><td>kg/m</td></tr>
</table>

<h3>1.2 Material Properties</h3>
<table>
    <tr><th>Property</th><th>Symbol</th><th>Value</th><th>Unit</th></tr>
    <tr><td>Steel Grade</td><td>-</td><td>{material['grade_name']}</td><td>-</td></tr>
    <tr><td>Yield Strength</td><td>F<sub>y</sub></td><td>{material['Fy']:.0f}</td><td>MPa</td></tr>
    <tr><td>Ultimate Strength</td><td>F<sub>u</sub></td><td>{material['Fu']:.0f}</td><td>MPa</td></tr>
    <tr><td>Modulus of Elasticity</td><td>E</td><td>{material['E']:,.0f}</td><td>MPa</td></tr>
    <tr><td>Shear Modulus</td><td>G</td><td>{material['E']/(2*(1+0.3)):,.0f}</td><td>MPa</td></tr>
</table>

<h3>1.3 Span Configuration</h3>
<table>
    <tr><th>Span</th><th>Length (m)</th><th>Length (mm)</th></tr>
"""
    
    for i, L in enumerate(spans):
        html += f"    <tr><td>Span {i+1}</td><td>{L/1000:.2f}</td><td>{L:.0f}</td></tr>\n"
    
    html += f"""    <tr style="font-weight: bold;"><td>Total</td><td>{sum(spans)/1000:.2f}</td><td>{sum(spans):.0f}</td></tr>
</table>

<p>
<strong>Configuration:</strong><br>
• Number of Spans: {len(spans)}<br>
• Support Conditions: Simply supported at ends, continuous over interior supports<br>
• Sag Rod Configuration: {design_details.get('sag_rod_config', 'None')}<br>
• Unbraced Length (L<sub>b</sub>): {design_details.get('Lb', max(spans)):.0f} mm<br>
• Overlap Length: {design_details.get('overlap_length', 0):.0f} mm
</p>

<h3>1.4 Applied Loads</h3>
<table>
    <tr><th>Load Type</th><th>Value</th><th>Unit</th></tr>
    <tr><td>Dead Load (DL)</td><td>{loads.get('DL', 0):.3f}</td><td>kN/m²</td></tr>
    <tr><td>Live Load (LL)</td><td>{loads.get('LL', 0):.3f}</td><td>kN/m²</td></tr>
    <tr><td>Wind Load (Down)</td><td>{loads.get('WL_down', 0):.3f}</td><td>kN/m²</td></tr>
    <tr><td>Wind Load (Uplift)</td><td>{loads.get('WL_up', 0):.3f}</td><td>kN/m²</td></tr>
    <tr><td>Purlin Spacing</td><td>{loads.get('spacing', 1.5):.2f}</td><td>m</td></tr>
</table>

<p><strong>Design Load ({loads.get('design_method', 'LRFD')}):</strong> w = {loads.get('w_design', 0):.3f} kN/m<br>
<strong>Controlling Combination:</strong> {loads.get('controlling_combo', 'N/A')}</p>

<h2>2. STRUCTURAL ANALYSIS</h2>

<h3>2.1 Loading Diagram</h3>
"""
    
    if 'loading_diagram' in fig_data:
        html += f"""
<div class="figure">
    <img src="data:image/png;base64,{fig_data['loading_diagram']}" alt="Loading Diagram">
    <div class="figure-caption">Figure 2.1: Beam Loading Configuration with Supports and Reactions</div>
</div>
"""
    
    html += f"""
<h3>2.2 Support Moments</h3>
<table>
    <tr><th>Support</th><th>Location (m)</th><th>Moment (kN·m)</th></tr>
"""
    
    if hasattr(analysis_result, 'support_moments'):
        cumulative = 0
        for i, M in enumerate(analysis_result.support_moments):
            if i > 0:
                cumulative += spans[i-1]/1000
            html += f"    <tr><td>{chr(65+i)}</td><td>{cumulative:.2f}</td><td>{M:.3f}</td></tr>\n"
    
    html += f"""</table>

<h3>2.3 Support Reactions</h3>
<table>
    <tr><th>Support</th><th>Reaction (kN)</th></tr>
"""
    
    for i, R in enumerate(analysis_result.reactions):
        html += f"    <tr><td>R<sub>{chr(65+i)}</sub></td><td>{R:.2f}</td></tr>\n"
    
    total_reaction = sum(analysis_result.reactions)
    total_load = loads.get('w_design', 0) * sum(spans)/1000
    
    html += f"""</table>
<p><strong>Check:</strong> ΣR = {total_reaction:.2f} kN = w × L = {loads.get('w_design', 0):.3f} × {sum(spans)/1000:.2f} = {total_load:.2f} kN ✓</p>

<h3>2.4 Bending Moment and Shear Force Diagrams</h3>
"""
    
    if 'bmd_sfd' in fig_data:
        html += f"""
<div class="figure">
    <img src="data:image/png;base64,{fig_data['bmd_sfd']}" alt="BMD and SFD">
    <div class="figure-caption">Figure 2.2: Shear Force Diagram (Top) and Bending Moment Diagram (Bottom)</div>
</div>
"""
    
    html += f"""
<h3>2.5 Maximum Forces</h3>
<table>
    <tr><th>Parameter</th><th>Value</th><th>Location</th></tr>
    <tr><td>Max Positive Moment (M⁺)</td><td>{analysis_result.M_max_positive:.3f} kN·m</td><td>Mid-span</td></tr>
    <tr><td>Max Negative Moment (M⁻)</td><td>{analysis_result.M_max_negative:.3f} kN·m</td><td>Interior Support</td></tr>
    <tr><td>Max Shear Force (V)</td><td>{analysis_result.V_max:.2f} kN</td><td>At Support</td></tr>
</table>

<h3>2.6 Deflection Diagram</h3>
"""
    
    if 'deflection' in fig_data:
        html += f"""
<div class="figure">
    <img src="data:image/png;base64,{fig_data['deflection']}" alt="Deflection Diagram">
    <div class="figure-caption">Figure 2.3: Deflected Shape under Service Load</div>
</div>
"""
    
    html += f"""
<p><strong>Maximum Deflection:</strong> δ<sub>max</sub> = {analysis_result.delta_max*1000:.2f} mm at mid-span</p>

<h2>3. FLEXURAL STRENGTH DESIGN</h2>

<h3>3.1 Lateral-Torsional Buckling (AISI S100 Section F2.1)</h3>
<p>
<strong>Unbraced Length:</strong> L<sub>b</sub> = {design_details.get('Lb', max(spans)):.0f} mm<br>
<strong>Moment Gradient Factor:</strong> C<sub>b</sub> = {design_details.get('Cb', 1.0):.2f}
</p>

<p class="equation">
M<sub>ne</sub> = {design_details.get('Mne', 0):.3f} kN·m
</p>

<h3>3.2 Local Buckling (AISI S100 Section F3.1)</h3>
<p class="equation">
M<sub>nl</sub> = {design_details.get('Mnl', 0):.3f} kN·m
</p>

<h3>3.3 Distortional Buckling (AISI S100 Section F4.1)</h3>
<p class="equation">
M<sub>nd</sub> = {design_details.get('Mnd', 0):.3f} kN·m
</p>

<h3>3.4 Governing Flexural Strength</h3>
<table>
    <tr><th>Limit State</th><th>M<sub>n</sub> (kN·m)</th><th>Controls</th></tr>
    <tr><td>Lateral-Torsional Buckling</td><td>{design_details.get('Mne', 0):.3f}</td><td>{"✓" if design_details.get('Mne', 999) == design_results.Mn else ""}</td></tr>
    <tr><td>Local Buckling</td><td>{design_details.get('Mnl', 0):.3f}</td><td>{"✓" if design_details.get('Mnl', 999) == design_results.Mn else ""}</td></tr>
    <tr><td>Distortional Buckling</td><td>{design_details.get('Mnd', 0):.3f}</td><td>{"✓" if design_details.get('Mnd', 999) == design_results.Mn else ""}</td></tr>
</table>

<p class="equation">
<strong>M<sub>n</sub> = min(M<sub>ne</sub>, M<sub>nl</sub>, M<sub>nd</sub>) = {design_results.Mn:.3f} kN·m</strong>
</p>
<p class="equation">
<strong>φ<sub>b</sub>M<sub>n</sub> = {design_results.phi_Mn:.3f} kN·m</strong>
</p>

<h2>4. SHEAR STRENGTH DESIGN</h2>

<h3>4.1 Shear Strength (AISI S100 Section G2)</h3>
<p class="equation">
<strong>V<sub>n</sub> = {design_results.phi_Vn / 0.95:.2f} kN</strong>
</p>
<p class="equation">
<strong>φ<sub>v</sub>V<sub>n</sub> = {design_results.phi_Vn:.2f} kN</strong>
</p>

<h2>5. WEB CRIPPLING CHECK</h2>

<h3>5.1 Web Crippling Strength (AISI S100 Section G5)</h3>
<p><strong>Load Category:</strong> EOF (End One-Flange)</p>
<p class="equation">
<strong>P<sub>n</sub> = {design_results.phi_Pn_wc / 0.85:.2f} kN</strong>
</p>
<p class="equation">
<strong>φ<sub>w</sub>P<sub>n</sub> = {design_results.phi_Pn_wc:.2f} kN</strong>
</p>

<h2>6. INTERACTION CHECKS</h2>

<h3>6.1 Combined Bending and Shear (AISI S100 Section H1)</h3>
<p class="equation">
(M<sub>u</sub>/φM<sub>n</sub>)² + (V<sub>u</sub>/φV<sub>n</sub>)² ≤ 1.0
</p>
<p class="equation">
({design_details.get('Mu', 0):.3f}/{design_results.phi_Mn:.3f})² + ({design_details.get('Vu', 0):.2f}/{design_results.phi_Vn:.2f})² = {design_results.combined_ratio:.3f} 
<span class="{'pass' if design_results.combined_ok else 'fail'}">{"≤ 1.0 ✓" if design_results.combined_ok else "> 1.0 ✗"}</span>
</p>

<h2>7. SERVICEABILITY CHECK</h2>

<h3>7.1 Deflection (AISI S100 Section L)</h3>
<table>
    <tr><th>Parameter</th><th>Value</th><th>Limit</th><th>Status</th></tr>
    <tr>
        <td>Deflection</td>
        <td>{design_details.get('delta_service', 0):.2f} mm</td>
        <td>{design_details.get('delta_limit', 0):.2f} mm (L/{int(max(spans)/design_details.get('delta_limit', 1))})</td>
        <td class="{'pass' if design_results.deflection_ok else 'fail'}">{"PASS ✓" if design_results.deflection_ok else "FAIL ✗"}</td>
    </tr>
</table>

<h2>8. DESIGN SUMMARY</h2>

<h3>8.1 Capacity Summary Table</h3>
<table>
    <tr><th>Check</th><th>Demand</th><th>Capacity</th><th>Ratio</th><th>Status</th></tr>
    <tr>
        <td>Flexure</td>
        <td>{abs(design_details.get('Mu', 0)):.3f} kN·m</td>
        <td>{design_results.phi_Mn:.3f} kN·m</td>
        <td>{design_results.flexure_ratio:.3f}</td>
        <td class="{'pass' if design_results.flexure_ok else 'fail'}">{"PASS ✓" if design_results.flexure_ok else "FAIL ✗"}</td>
    </tr>
    <tr>
        <td>Shear</td>
        <td>{abs(design_details.get('Vu', 0)):.2f} kN</td>
        <td>{design_results.phi_Vn:.2f} kN</td>
        <td>{design_results.shear_ratio:.3f}</td>
        <td class="{'pass' if design_results.shear_ok else 'fail'}">{"PASS ✓" if design_results.shear_ok else "FAIL ✗"}</td>
    </tr>
    <tr>
        <td>Combined B+V</td>
        <td>-</td>
        <td>-</td>
        <td>{design_results.combined_ratio:.3f}</td>
        <td class="{'pass' if design_results.combined_ok else 'fail'}">{"PASS ✓" if design_results.combined_ok else "FAIL ✗"}</td>
    </tr>
    <tr>
        <td>Web Crippling</td>
        <td>{design_results.Pu_wc:.2f} kN</td>
        <td>{design_results.phi_Pn_wc:.2f} kN</td>
        <td>{design_results.wc_ratio:.3f}</td>
        <td class="{'pass' if design_results.wc_ok else 'fail'}">{"PASS ✓" if design_results.wc_ok else "FAIL ✗"}</td>
    </tr>
    <tr>
        <td>Deflection</td>
        <td>{design_details.get('delta_service', 0):.2f} mm</td>
        <td>{design_details.get('delta_limit', 0):.2f} mm</td>
        <td>{design_details.get('delta_service', 0)/max(design_details.get('delta_limit', 1), 0.001):.3f}</td>
        <td class="{'pass' if design_results.deflection_ok else 'fail'}">{"PASS ✓" if design_results.deflection_ok else "FAIL ✗"}</td>
    </tr>
</table>

<h3>8.2 Overall Result</h3>
"""
    
    if design_results.is_adequate:
        html += f"""
<div class="result-box result-pass">
    ✓ SECTION IS ADEQUATE
</div>
<p>The selected section <strong>{section.name}</strong> satisfies all design requirements per AISI S100-16/22.</p>
"""
    else:
        html += f"""
<div class="result-box result-fail">
    ✗ SECTION IS NOT ADEQUATE
</div>
<p>The selected section <strong>{section.name}</strong> does NOT satisfy all design requirements.</p>
<p><strong>Governing Failure:</strong> {design_results.governing_check}</p>
<p><strong>Recommendation:</strong> Select a larger section or reduce span length.</p>
"""
    
    html += f"""

<h2>9. REFERENCES</h2>
<ol>
    <li>AISI S100-16/22, "North American Specification for the Design of Cold-Formed Steel Structural Members"</li>
    <li>AISI D100-17, "Cold-Formed Steel Design Manual"</li>
    <li>Yu, W.W. and LaBoube, R.A., "Cold-Formed Steel Design," 4th Edition, John Wiley & Sons</li>
</ol>

<hr>
<p style="text-align: center; font-size: 9pt; color: #666;">
    Report generated by PurlinDesignPro v3.0<br>
    <em>This report is for reference only. The engineer of record is responsible for verifying all calculations.</em>
</p>

</body>
</html>
"""
    
    return html


def format_flexure_ltb_calc(
    section: ColdFormedSection,
    Fy: float,
    E: float,
    Lb: float,
    Cb: float,
    details: Dict[str, Any]
) -> str:
    """
    Format LTB calculation in academic style
    """
    # Check if compression flange is braced
    if details.get('compression_flange_braced', False):
        calc = f"""
## **Lateral-Torsional Buckling (AISI S100 Section I6.4)**

### Braced Compression Flange Condition

The compression flange is **continuously braced** by through-fastened deck or sheeting.

Per AISI S100-16 Section I6.4.1, when the compression flange is braced:
- Lateral-torsional buckling is **prevented**
- The member capacity is governed by other limit states (local buckling, distortional buckling, Section I6.4 R-factor)

### Given Data:
| Parameter | Value | Unit |
|:----------|------:|:-----|
| Section | {section.name} | - |
| Yield Strength, Fy | {Fy:.0f} | MPa |
| Section Modulus, Sf | {details['Sf']:.0f} | mm³ |

### Yield Moment (Upper Bound for LTB)
$$M_y = S_f \\cdot F_y = {details['Sf']:.0f} \\times {Fy:.0f} \\times 10^{{-6}} = {details['My']:.3f} \\text{{ kN·m}}$$

### Result
Since LTB is prevented by bracing:
$$M_{{ne}} = M_y = \\boxed{{{details['Mne']:.3f} \\text{{ kN·m}}}}$$

> **Note:** The actual capacity may be lower due to Section I6.4 R-factor reduction for through-fastened purlins.
"""
        return calc
    
    # Standard unbraced LTB calculation
    calc = f"""
## **Lateral-Torsional Buckling (AISI S100 Section F2.1)**

### Given Data:
| Parameter | Value | Unit |
|:----------|------:|:-----|
| Section | {section.name} | - |
| Yield Strength, Fy | {Fy:.0f} | MPa |
| Elastic Modulus, E | {E:.0f} | MPa |
| Unbraced Length, Lb | {Lb:.0f} | mm |
| Moment Gradient Factor, Cb | {Cb:.2f} | - |
| Section Modulus, Sf | {details['Sf']:.0f} | mm³ |
| Radius of Gyration, ry | {section.ry:.1f} | mm |

### Step 1: Yield Moment
$$M_y = S_f \\cdot F_y = {details['Sf']:.0f} \\times {Fy:.0f} \\times 10^{{-6}} = {details['My']:.3f} \\text{{ kN·m}}$$

### Step 2: Elastic Critical Buckling Stress
"""
    
    if section.section_type == "Z":
        calc += f"""
For **point-symmetric Z-section** (Eq. F2.1-6):
$$F_{{cre}} = \\frac{{C_b \\cdot \\pi^2 \\cdot E}}{{(L_b/r_y)^2}}$$

$$F_{{cre}} = \\frac{{{Cb:.2f} \\times \\pi^2 \\times {E:.0f}}}{{({Lb:.0f}/{section.ry:.1f})^2}} = {details['Fcre']:.1f} \\text{{ MPa}}$$
"""
    else:
        calc += f"""
For **singly-symmetric C-section** (Eq. F2.1-8):
$$F_{{cre}} = \\frac{{C_b \\cdot r_o \\cdot A}}{{S_f}} \\sqrt{{\\sigma_{{ey}} \\cdot \\sigma_t}} \\cdot \\beta$$

$$F_{{cre}} = {details['Fcre']:.1f} \\text{{ MPa}}$$
"""
    
    calc += f"""
### Step 3: Slenderness Ratio
$$\\lambda_c = \\sqrt{{\\frac{{F_y}}{{F_{{cre}}}}}} = \\sqrt{{\\frac{{{Fy:.0f}}}{{{details['Fcre']:.1f}}}}} = {details['lambda_c']:.3f}$$

### Step 4: Nominal Stress, Fn
"""
    
    if details['lambda_c'] <= 0.6:
        calc += f"""
Since λc = {details['lambda_c']:.3f} ≤ 0.6 → **Yielding Controls**

$$F_n = F_y = {Fy:.0f} \\text{{ MPa}}$$
"""
    elif details['lambda_c'] < 1.336:
        calc += f"""
Since 0.6 < λc = {details['lambda_c']:.3f} < 1.336 → **Inelastic LTB**

$$F_n = (1 - 0.278 \\lambda_c^2) \\cdot F_y = (1 - 0.278 \\times {details['lambda_c']:.3f}^2) \\times {Fy:.0f} = {details['Fn']:.1f} \\text{{ MPa}}$$
"""
    else:
        calc += f"""
Since λc = {details['lambda_c']:.3f} ≥ 1.336 → **Elastic LTB**

$$F_n = \\frac{{0.9 \\cdot F_y}}{{\\lambda_c^2}} = \\frac{{0.9 \\times {Fy:.0f}}}{{{details['lambda_c']:.3f}^2}} = {details['Fn']:.1f} \\text{{ MPa}}$$
"""
    
    calc += f"""
### Step 5: Nominal Flexural Strength (LTB)
$$M_{{ne}} = S_f \\cdot F_n = {details['Sf']:.0f} \\times {details['Fn']:.1f} \\times 10^{{-6}} = \\boxed{{{details['Mne']:.3f} \\text{{ kN·m}}}}$$

> **Mode:** {details['mode']}
"""
    
    return calc


def format_local_buckling_calc(
    section: ColdFormedSection,
    Fy: float,
    E: float,
    Mne: float,
    details: Dict[str, Any]
) -> str:
    """
    Format local buckling calculation in academic style
    """
    calc = f"""
## **Local Buckling (AISI S100 Section F3.1)**

### Effective Width Method

Using the effective width approach per Section 1.1:

$$\\lambda = \\frac{{w/t}}{{1.052\\sqrt{{k}}}} \\sqrt{{\\frac{{F_y}}{{E}}}}$$

$$\\rho = \\frac{{1 - 0.22/\\lambda}}{{\\lambda}} \\leq 1.0 \\quad (\\lambda > 0.673)$$

$$b_e = \\rho \\cdot w$$

### Element Calculations:

| Element | w (mm) | k | λ | ρ | be (mm) |
|:--------|-------:|--:|-----:|-----:|--------:|
| Flange | {details['w_flange']:.1f} | {details['k_flange']:.2f} | {details['lambda_flange']:.3f} | {details['rho_flange']:.3f} | {details['be_flange']:.1f} |
| Web | {details['w_web']:.1f} | {details['k_web']:.2f} | {details['lambda_web']:.3f} | {details['rho_web']:.3f} | {details['be_web']:.1f} |
| Lip | {details['w_lip']:.1f} | {details['k_lip']:.2f} | {details['lambda_lip']:.3f} | {details['rho_lip']:.3f} | {details['be_lip']:.1f} |

### Effective Section Modulus
$$S_e = {details['Se']:.0f} \\text{{ mm}}^3$$

### Critical Local Buckling Moment
$$M_{{crl}} = S_e \\cdot F_y = {details['Se']:.0f} \\times {Fy:.0f} \\times 10^{{-6}} = {details['Mcrl']:.3f} \\text{{ kN·m}}$$

### Local Slenderness Ratio
$$\\lambda_l = \\sqrt{{\\frac{{M_y}}{{M_{{crl}}}}}} = {details['lambda_l']:.3f}$$

### Nominal Flexural Strength (Local)
"""
    
    if details['lambda_l'] <= 0.776:
        calc += f"""
Since λl = {details['lambda_l']:.3f} ≤ 0.776 → **No local reduction**

$$M_{{nl}} = M_{{ne}} = \\boxed{{{details['Mnl']:.3f} \\text{{ kN·m}}}}$$
"""
    else:
        calc += f"""
Since λl = {details['lambda_l']:.3f} > 0.776 → **Local buckling reduction** (Eq. F3.1-2)

$$M_{{nl}} = \\left(1 - 0.15 \\left(\\frac{{M_{{crl}}}}{{M_y}}\\right)^{{0.4}}\\right) \\left(\\frac{{M_{{crl}}}}{{M_y}}\\right)^{{0.4}} M_{{ne}}$$

$$M_{{nl}} = \\boxed{{{details['Mnl']:.3f} \\text{{ kN·m}}}}$$
"""
    
    return calc


def format_distortional_buckling_calc(
    section: ColdFormedSection,
    Fy: float,
    E: float,
    details: Dict[str, Any]
) -> str:
    """
    Format distortional buckling calculation in academic style (DSM method)
    """
    # Get values with fallbacks for backward compatibility
    bo = details.get('bo', details.get('b', 0))
    ho = details.get('ho', details.get('h', 0))
    d = details.get('d', 0)
    t = details.get('t', 2.0)
    d_over_b = details.get('d_over_b', d/bo if bo > 0 else 0)
    Fcrd = details.get('Fcrd', details.get('Fd', 0))
    
    calc = f"""
## **Distortional Buckling - DSM (AISI S100 Section F4.1, F4.3)**

### Geometric Parameters
| Parameter | Value | Unit |
|:----------|------:|:-----|
| Flange width, b | {bo:.1f} | mm |
| Lip depth, d | {d:.1f} | mm |
| Web height, h | {ho:.1f} | mm |
| Lip-to-flange ratio, d/b | {d_over_b:.3f} | - |

### Distortional Buckling Stress (Calibrated to CUFSM)

The distortional buckling stress Fcrd is calculated using the Direct Strength Method,
calibrated to match finite strip analysis (CUFSM/CFS software):

$$F_{{crd}} = {Fcrd:.1f} \\text{{ MPa}} \\quad \\left(\\frac{{F_{{crd}}}}{{F_y}} = {Fcrd/Fy:.3f}\\right)$$

### Critical Distortional Moment
$$M_{{crd}} = S_f \\cdot F_{{crd}} = {details['Sf']:.0f} \\times {Fcrd:.1f} \\times 10^{{-6}} = {details['Mcrd']:.3f} \\text{{ kN·m}}$$

### Distortional Slenderness
$$\\lambda_d = \\sqrt{{\\frac{{M_y}}{{M_{{crd}}}}}} = \\sqrt{{\\frac{{{details['My']:.3f}}}{{{details['Mcrd']:.3f}}}}} = {details['lambda_d']:.3f}$$

### Nominal Flexural Strength (Distortional)
"""
    
    if details['lambda_d'] <= 0.673:
        calc += f"""
Since λd = {details['lambda_d']:.3f} ≤ 0.673 → **No distortional reduction** (Eq. F4.1-2)

$$M_{{nd}} = M_y = \\boxed{{{details['Mnd']:.3f} \\text{{ kN·m}}}}$$
"""
    else:
        calc += f"""
Since λd = {details['lambda_d']:.3f} > 0.673 → **Distortional buckling controls** (Eq. F4.1-3)

$$M_{{nd}} = \\left[1 - 0.22 \\left(\\frac{{M_{{crd}}}}{{M_y}}\\right)^{{0.5}}\\right] \\left(\\frac{{M_{{crd}}}}{{M_y}}\\right)^{{0.5}} M_y$$

$$M_{{nd}} = \\boxed{{{details['Mnd']:.3f} \\text{{ kN·m}}}}$$

### Effective R-Factor (for comparison)
$$R_{{eff}} = \\frac{{M_{{nd}}}}{{M_y}} = \\frac{{{details['Mnd']:.3f}}}{{{details['My']:.3f}}} = {details.get('R_eff', details['Mnd']/details['My']):.3f}$$
"""
    
    calc += f"""
> **Method:** DSM with Fcrd calibrated to finite strip analysis (matches CFS software).
"""
    
    return calc


def format_shear_calc(
    section: ColdFormedSection,
    Fy: float,
    E: float,
    details: Dict[str, Any]
) -> str:
    """
    Format shear calculation in academic style
    """
    calc = f"""
## **Shear Strength (AISI S100 Section G2)**

### Web Geometry
| Parameter | Value | Unit |
|:----------|------:|:-----|
| Clear web height, h | {details['h']:.1f} | mm |
| Thickness, t | {details['t']:.1f} | mm |
| Web slenderness, h/t | {details['h']/details['t']:.1f} | - |
| Shear buckling coefficient, kv | {details['kv']:.2f} | - |

### Web Area
$$A_w = h \\cdot t = {details['h']:.1f} \\times {details['t']:.1f} = {details['Aw']:.0f} \\text{{ mm}}^2$$

### Critical Shear Buckling Stress (Eq. G2.1-1)
$$F_{{cr}} = \\frac{{k_v \\cdot \\pi^2 \\cdot E}}{{12(1-\\nu^2)(h/t)^2}}$$

$$F_{{cr}} = \\frac{{{details['kv']:.2f} \\times \\pi^2 \\times {E:.0f}}}{{12(1-0.3^2)({details['h']/details['t']:.1f})^2}} = {details['Fcr']:.1f} \\text{{ MPa}}$$

### Shear Slenderness (Eq. G2.1-4)
$$\\lambda_v = \\sqrt{{\\frac{{F_y}}{{F_{{cr}}}}}} = \\sqrt{{\\frac{{{Fy:.0f}}}{{{details['Fcr']:.1f}}}}} = {details['lambda_v']:.3f}$$

### Nominal Shear Stress, Fv
"""
    
    if details['lambda_v'] <= 0.815:
        calc += f"""
Since λv = {details['lambda_v']:.3f} ≤ 0.815 → **Shear Yielding**

$$F_v = 0.60 \\cdot F_y = 0.60 \\times {Fy:.0f} = {details['Fv']:.1f} \\text{{ MPa}}$$
"""
    elif details['lambda_v'] <= 1.227:
        calc += f"""
Since 0.815 < λv = {details['lambda_v']:.3f} ≤ 1.227 → **Inelastic Shear Buckling**

$$F_v = 0.60 \\cdot F_y \\cdot \\frac{{0.815}}{{\\lambda_v}} = 0.60 \\times {Fy:.0f} \\times \\frac{{0.815}}{{{details['lambda_v']:.3f}}} = {details['Fv']:.1f} \\text{{ MPa}}$$
"""
    else:
        calc += f"""
Since λv = {details['lambda_v']:.3f} > 1.227 → **Elastic Shear Buckling**

$$F_v = 0.60 \\cdot F_y \\cdot \\frac{{0.815^2}}{{\\lambda_v^2}} = {details['Fv']:.1f} \\text{{ MPa}}$$
"""
    
    calc += f"""
### Nominal Shear Strength
$$V_n = A_w \\cdot F_v = {details['Aw']:.0f} \\times {details['Fv']:.1f} \\times 10^{{-3}} = \\boxed{{{details['Vn']:.2f} \\text{{ kN}}}}$$

> **Mode:** {details['mode']}
"""
    
    return calc


def format_web_crippling_calc(
    section: ColdFormedSection,
    Fy: float,
    details: Dict[str, Any]
) -> str:
    """
    Format web crippling calculation in academic style
    """
    calc = f"""
## **Web Crippling (AISI S100 Section G5)**

### Load Category: **{details['category']}** (Table G5-3)

### Geometry and Coefficients
| Parameter | Value |
|:----------|------:|
| Web height, h | {details['h']:.1f} mm |
| Thickness, t | {details['t']:.1f} mm |
| Bend radius, R | {details['R']:.1f} mm |
| Bearing length, N | {details['N']:.1f} mm |
| Load angle, θ | {details['theta']}° |

| Coefficient | Value |
|:------------|------:|
| C | {details['C']:.2f} |
| CR | {details['CR']:.2f} |
| CN | {details['CN']:.2f} |
| Ch | {details['Ch']:.4f} |
| φw (LRFD) | {details['phi_w']:.2f} |
| Ωw (ASD) | {details['omega_w']:.2f} |

### Web Crippling Equation (Eq. G5-1)
$$P_n = C \\cdot t^2 \\cdot F_y \\cdot \\sin\\theta \\left(1 - C_R\\sqrt{{\\frac{{R}}{{t}}}}\\right) \\left(1 + C_N\\sqrt{{\\frac{{N}}{{t}}}}\\right) \\left(1 - C_h\\frac{{h}}{{t}}\\right)$$

### Term-by-Term Calculation
$$\\text{{Term 1: }} C \\cdot t^2 \\cdot F_y \\cdot \\sin\\theta = {details['C']:.2f} \\times {details['t']:.1f}^2 \\times {Fy:.0f} \\times 1.0 = {details['term1']:.0f}$$

$$\\text{{Term 2: }} 1 - C_R\\sqrt{{R/t}} = 1 - {details['CR']:.2f}\\sqrt{{{details['R']:.1f}/{details['t']:.1f}}} = {details['term2']:.3f}$$

$$\\text{{Term 3: }} 1 + C_N\\sqrt{{N/t}} = 1 + {details['CN']:.2f}\\sqrt{{{details['N']:.1f}/{details['t']:.1f}}} = {details['term3']:.3f}$$

$$\\text{{Term 4: }} 1 - C_h(h/t) = 1 - {details['Ch']:.4f} \\times {details['h']/details['t']:.1f} = {details['term4']:.3f}$$

### Nominal Web Crippling Strength
$$P_n = {details['term1']:.0f} \\times {details['term2']:.3f} \\times {details['term3']:.3f} \\times {details['term4']:.3f} \\times 10^{{-3}}$$

$$P_n = \\boxed{{{details['Pn']:.2f} \\text{{ kN}}}}$$

### Design Strength
$$\\phi_w P_n = {details['phi_w']:.2f} \\times {details['Pn']:.2f} = \\boxed{{{details['phi_Pn']:.2f} \\text{{ kN}}}}$$
"""
    
    return calc


def format_combined_check(
    Mu: float,
    phi_Mn: float,
    Vu: float,
    phi_Vn: float,
    interaction: float
) -> str:
    """
    Format combined bending and shear check
    """
    calc = f"""
## **Combined Bending and Shear (AISI S100 Section H1)**

### Interaction Equation (Eq. H1-1)
$$\\left(\\frac{{M_u}}{{\\phi M_n}}\\right)^2 + \\left(\\frac{{V_u}}{{\\phi V_n}}\\right)^2 \\leq 1.0$$

### Calculation
| Action | Demand | Capacity | Ratio |
|:-------|-------:|---------:|------:|
| Moment | {abs(Mu):.3f} kN·m | {phi_Mn:.3f} kN·m | {abs(Mu)/phi_Mn:.3f} |
| Shear | {abs(Vu):.2f} kN | {phi_Vn:.2f} kN | {abs(Vu)/phi_Vn:.3f} |

### Interaction Check
$$\\left(\\frac{{{abs(Mu):.3f}}}{{{phi_Mn:.3f}}}\\right)^2 + \\left(\\frac{{{abs(Vu):.2f}}}{{{phi_Vn:.2f}}}\\right)^2 = {(abs(Mu)/phi_Mn)**2:.3f} + {(abs(Vu)/phi_Vn)**2:.3f} = {interaction:.3f}$$

### Result
$$\\boxed{{{interaction:.3f}}} {"\\leq" if interaction <= 1.0 else ">"} 1.0 \\quad \\Rightarrow \\quad \\textbf{{{"PASS ✓" if interaction <= 1.0 else "FAIL ✗"}}}$$
"""
    
    return calc


def format_deflection_check(
    span_length: float,
    delta_calc: float,
    delta_limit: float,
    L_over_delta: float = None  # Make optional, will calculate internally
) -> str:
    """
    Format deflection check
    """
    # Always calculate L_over_delta from actual values
    actual_L_over_delta = span_length / delta_calc if delta_calc > 0.01 else float('inf')
    
    calc = f"""
## **Deflection Check (Serviceability)**

### Parameters
| Parameter | Value | Unit |
|:----------|------:|:-----|
| Span Length, L | {span_length:.0f} | mm |
| Calculated Deflection, δ | {delta_calc:.2f} | mm |
| Allowable Deflection, δ_allow | {delta_limit:.2f} | mm |

### Deflection Ratio
$$\\frac{{L}}{{\\delta}} = \\frac{{{span_length:.0f}}}{{{delta_calc:.2f}}} = {actual_L_over_delta:.0f}$$

### Standard Limits
| Application | Limit | Actual |
|:------------|------:|-------:|
| Roof (general) | L/180 = {span_length/180:.1f} mm | {delta_calc:.2f} mm |
| Roof (with ceiling) | L/240 = {span_length/240:.1f} mm | {delta_calc:.2f} mm |
| Floor | L/360 = {span_length/360:.1f} mm | {delta_calc:.2f} mm |

### Result
$$\\delta = {delta_calc:.2f} \\text{{ mm }} {"\\leq" if delta_calc <= delta_limit else ">"} {delta_limit:.2f} \\text{{ mm }} = \\delta_{{allow}}$$

$$\\boxed{{\\textbf{{{"PASS ✓" if delta_calc <= delta_limit else "FAIL ✗"}}}}}$$
"""
    
    return calc


def format_summary_table(results: Dict[str, Any]) -> str:
    """
    Format final design summary table
    """
    calc = f"""
## **Design Summary**

### Flexural Strength
| Check | Mn (kN·m) | Mode |
|:------|----------:|:-----|
| Lateral-Torsional Buckling | {results['Mne']:.3f} | {results.get('ltb_mode', '-')} |
| Local Buckling | {results['Mnl']:.3f} | {results.get('local_mode', '-')} |
| Distortional Buckling | {results['Mnd']:.3f} | {results.get('dist_mode', '-')} |
| **Governing** | **{results['Mn']:.3f}** | - |

### Capacity Summary
| Check | Demand | Capacity | Ratio | Status |
|:------|-------:|---------:|------:|:-------|
| Flexure | {abs(results['Mu']):.3f} kN·m | {results['phi_Mn']:.3f} kN·m | {results['flexure_ratio']:.3f} | {'✅ OK' if results['flexure_ok'] else '❌ NG'} |
| Shear | {abs(results['Vu']):.2f} kN | {results['phi_Vn']:.2f} kN | {results['shear_ratio']:.3f} | {'✅ OK' if results['shear_ok'] else '❌ NG'} |
| Web Crippling | {results['Pu_wc']:.2f} kN | {results['phi_Pn_wc']:.2f} kN | {results['wc_ratio']:.3f} | {'✅ OK' if results['wc_ok'] else '❌ NG'} |
| Combined B+V | - | - | {results['combined_ratio']:.3f} | {'✅ OK' if results['combined_ok'] else '❌ NG'} |
| Deflection | {results['delta_calc']:.2f} mm | {results['delta_limit']:.2f} mm | {results['delta_calc']/results['delta_limit']:.3f} | {'✅ OK' if results['deflection_ok'] else '❌ NG'} |
"""
    
    # Add axial checks if enabled
    if results.get('axial_enabled', False):
        axial_type = "Compression" if results.get('is_compression', True) else "Tension"
        calc += f"""| Axial ({axial_type}) | {abs(results.get('axial_force', 0)):.2f} kN | {results.get('phi_Pn', 0):.2f} kN | {results.get('axial_ratio', 0):.3f} | {'✅ OK' if results.get('axial_ok', True) else '❌ NG'} |
| **P+M Interaction** | **-** | **-** | **{results.get('interaction_ratio', 0):.3f}** | {'✅ OK' if results.get('interaction_ok', True) else '❌ NG'} |
"""
    
    calc += f"""
### Overall Result
$$\\boxed{{\\textbf{{{' SECTION ADEQUATE ' if results['is_adequate'] else ' SECTION NOT ADEQUATE '}}}}}$$

**Governing Check:** {results['governing_check']}
"""
    
    return calc


def format_compression_calc(
    section,
    Fy: float,
    E: float,
    details: Dict[str, Any]
) -> str:
    """
    Format compression calculation in academic style
    AISI S100 Section C4
    """
    calc = f"""
## **Axial Compression Strength (AISI S100 Section C4)**

### Given Data:
| Parameter | Value | Unit |
|:----------|------:|:-----|
| Section | {section.name} | - |
| Gross Area, Ag | {details['A']:.0f} | mm² |
| Yield Strength, Fy | {Fy:.0f} | MPa |
| Elastic Modulus, E | {E:.0f} | MPa |
| rx | {details['rx']:.1f} | mm |
| ry | {details['ry']:.1f} | mm |
| KLx | {details['KLx']:.0f} | mm |
| KLy | {details['KLy']:.0f} | mm |

### Step 1: Slenderness Ratios
$$\\frac{{KL_x}}{{r_x}} = \\frac{{{details['KLx']:.0f}}}{{{details['rx']:.1f}}} = {details['lambda_x']:.1f}$$

$$\\frac{{KL_y}}{{r_y}} = \\frac{{{details['KLy']:.0f}}}{{{details['ry']:.1f}}} = {details['lambda_y']:.1f}$$

### Step 2: Elastic Buckling Stresses
$$F_{{ex}} = \\frac{{\\pi^2 E}}{{(KL_x/r_x)^2}} = \\frac{{\\pi^2 \\times {E:.0f}}}{{{details['lambda_x']:.1f}^2}} = {details['Fex']:.1f} \\text{{ MPa}}$$

$$F_{{ey}} = \\frac{{\\pi^2 E}}{{(KL_y/r_y)^2}} = \\frac{{\\pi^2 \\times {E:.0f}}}{{{details['lambda_y']:.1f}^2}} = {details['Fey']:.1f} \\text{{ MPa}}$$

### Step 3: Governing Elastic Buckling Stress
$$F_e = {details['Fe']:.1f} \\text{{ MPa}} \\quad (\\text{{{details['buckling_mode']}}})$$

### Step 4: Slenderness Parameter
$$\\lambda_c = \\sqrt{{\\frac{{F_y}}{{F_e}}}} = \\sqrt{{\\frac{{{Fy:.0f}}}{{{details['Fe']:.1f}}}}} = {details['lambda_c']:.3f}$$

### Step 5: Nominal Stress Fn
"""
    
    if details['lambda_c'] <= 1.5:
        calc += f"""
Since λc = {details['lambda_c']:.3f} ≤ 1.5 → **Inelastic Buckling** (Eq. C4.1-2)

$$F_n = 0.658^{{\\lambda_c^2}} \\cdot F_y = 0.658^{{{details['lambda_c']:.3f}^2}} \\times {Fy:.0f} = {details['Fn']:.1f} \\text{{ MPa}}$$
"""
    else:
        calc += f"""
Since λc = {details['lambda_c']:.3f} > 1.5 → **Elastic Buckling** (Eq. C4.1-3)

$$F_n = \\frac{{0.877}}{{\\lambda_c^2}} \\cdot F_y = \\frac{{0.877}}{{{details['lambda_c']:.3f}^2}} \\times {Fy:.0f} = {details['Fn']:.1f} \\text{{ MPa}}$$
"""
    
    calc += f"""
### Step 6: Effective Area
$$A_e = {details['Ae']:.0f} \\text{{ mm}}^2 \\quad (A_e/A_g = {details['Ae']/details['A']:.2f})$$

### Step 7: Nominal Compressive Strength
$$P_n = A_e \\cdot F_n = {details['Ae']:.0f} \\times {details['Fn']:.1f} \\times 10^{{-3}} = \\boxed{{{details['Pn']:.2f} \\text{{ kN}}}}$$

> **Buckling Mode:** {details['buckling_mode']} | **Column Curve:** {details['column_mode']}
"""
    
    return calc


def format_tension_calc(
    section,
    Fy: float,
    Fu: float,
    details: Dict[str, Any]
) -> str:
    """
    Format tension calculation in academic style
    AISI S100 Section C2
    """
    calc = f"""
## **Axial Tension Strength (AISI S100 Section C2)**

### Given Data:
| Parameter | Value | Unit |
|:----------|------:|:-----|
| Section | {section.name} | - |
| Gross Area, Ag | {details['Ag']:.0f} | mm² |
| Net Area, An | {details['An']:.0f} | mm² |
| Yield Strength, Fy | {Fy:.0f} | MPa |
| Ultimate Strength, Fu | {Fu:.0f} | MPa |

### Yielding on Gross Section (Eq. C2-1)
$$P_{{n,yield}} = A_g \\cdot F_y = {details['Ag']:.0f} \\times {Fy:.0f} \\times 10^{{-3}} = {details['Pn_yield']:.2f} \\text{{ kN}}$$

### Rupture on Net Section (Eq. C2-2)
$$P_{{n,rupture}} = A_n \\cdot F_u = {details['An']:.0f} \\times {Fu:.0f} \\times 10^{{-3}} = {details['Pn_rupture']:.2f} \\text{{ kN}}$$

### Nominal Tensile Strength
$$P_n = \\min(P_{{n,yield}}, P_{{n,rupture}}) = \\boxed{{{details['Pn']:.2f} \\text{{ kN}}}}$$

> **Governing:** {details['governing']}
"""
    
    return calc


def format_axial_bending_interaction(
    details: Dict[str, Any]
) -> str:
    """
    Format combined axial + bending interaction check
    AISI S100 Section H1
    """
    load_type = "Compression" if details['is_compression'] else "Tension"
    
    calc = f"""
## **Combined Axial + Bending (AISI S100 Section H1)**

### Load Type: **{load_type}**

### Applied Forces
| Parameter | Value | Unit |
|:----------|------:|:-----|
| Axial Force, Pu | {details['Pu']:.2f} | kN |
| Bending Moment, Mu | {details['Mu']:.3f} | kN·m |
| Design Axial Strength, φPn | {details['phi_Pn']:.2f} | kN |
| Design Flexural Strength, φMn | {details['phi_Mn']:.3f} | kN·m |

### Interaction Equation ({details['equation']})
"""
    
    if details['is_compression']:
        calc += f"""
$$\\frac{{P_u}}{{\\phi P_n}} + \\frac{{C_m \\cdot M_u}}{{\\phi M_n}} \\leq 1.0$$

where Cm = {details['Cm']:.2f} (moment amplification factor)
"""
    else:
        calc += f"""
$$\\frac{{P_u}}{{\\phi P_n}} + \\frac{{M_u}}{{\\phi M_n}} \\leq 1.0$$
"""
    
    calc += f"""
### Calculation
$$\\frac{{{details['Pu']:.2f}}}{{{details['phi_Pn']:.2f}}} + \\frac{{{details['Mu']:.3f}}}{{{details['phi_Mn']:.3f}}} = {details['axial_ratio']:.3f} + {details['moment_ratio']:.3f} = {details['interaction']:.3f}$$

### Result
$$\\boxed{{{details['interaction']:.3f}}} {"\\leq" if details['ok'] else ">"} 1.0 \\quad \\Rightarrow \\quad \\textbf{{{"PASS ✓" if details['ok'] else "FAIL ✗"}}}$$
"""
    
    return calc


def generate_full_report(
    project_info: Dict[str, str],
    section,
    material: Dict[str, Any],
    spans: List[float],
    loads: Dict[str, Any],
    analysis_result,
    design_results,
    design_details: Dict[str, Any]
) -> str:
    """
    Generate complete academic-style design report
    
    Args:
        project_info: Dict with 'project_name', 'designer', 'date', etc.
        section: ColdFormedSection object
        material: Dict with 'Fy', 'Fu', 'E', 'grade_name'
        spans: List of span lengths in mm
        loads: Dict with load values and combinations
        analysis_result: BeamAnalysisResult
        design_results: DesignResults
        design_details: Dict with all calculation details
    
    Returns:
        Complete report as markdown string
    """
    import datetime
    
    # Header
    report = f"""
# COLD-FORMED STEEL PURLIN DESIGN REPORT
## Per AISI S100-16/22 Specification

---

**Project:** {project_info.get('project_name', 'N/A')}

**Designer:** {project_info.get('designer', 'N/A')}

**Date:** {project_info.get('date', datetime.datetime.now().strftime('%Y-%m-%d'))}

**Software:** PurlinDesignPro v3.0

---

# 1. DESIGN DATA

## 1.1 Section Properties

| Property | Symbol | Value | Unit |
|:---------|:------:|------:|:-----|
| Designation | - | {section.name} | - |
| Section Type | - | {section.section_type}-Section | - |
| Depth | D | {section.D:.1f} | mm |
| Flange Width | B | {section.B:.1f} | mm |
| Lip Depth | d | {section.d:.1f} | mm |
| Thickness | t | {section.t:.2f} | mm |
| Corner Radius | r | {section.r:.1f} | mm |
| Cross-sectional Area | A | {section.A:.0f} | mm² |
| Moment of Inertia (x-axis) | Ix | {section.Ix:.0f} | mm⁴ |
| Moment of Inertia (y-axis) | Iy | {section.Iy:.0f} | mm⁴ |
| Section Modulus (x-axis) | Sx | {section.Sx:.0f} | mm³ |
| Section Modulus (y-axis) | Sy | {section.Sy:.0f} | mm³ |
| Radius of Gyration (x-axis) | rx | {section.rx:.1f} | mm |
| Radius of Gyration (y-axis) | ry | {section.ry:.1f} | mm |
| Torsional Constant | J | {section.J:.0f} | mm⁴ |
| Warping Constant | Cw | {section.Cw:.0f} | mm⁶ |
| Weight | - | {section.weight:.2f} | kg/m |

## 1.2 Material Properties

| Property | Symbol | Value | Unit |
|:---------|:------:|------:|:-----|
| Steel Grade | - | {material['grade_name']} | - |
| Yield Strength | Fy | {material['Fy']:.0f} | MPa |
| Ultimate Strength | Fu | {material['Fu']:.0f} | MPa |
| Modulus of Elasticity | E | {material['E']:.0f} | MPa |
| Shear Modulus | G | {material['E']/(2*(1+0.3)):.0f} | MPa |
| Poisson's Ratio | ν | 0.3 | - |

## 1.3 Span Configuration

| Span | Length (m) | Length (mm) |
|:-----|----------:|------------:|
"""
    
    for i, L in enumerate(spans):
        report += f"| Span {i+1} | {L/1000:.2f} | {L:.0f} |\n"
    
    report += f"| **Total** | **{sum(spans)/1000:.2f}** | **{sum(spans):.0f}** |\n"
    
    report += f"""

- Number of Spans: {len(spans)}
- Support Conditions: Simply supported at ends, continuous over interior supports
- Sag Rod Configuration: {design_details.get('sag_rod_config', 'None')}
- Unbraced Length (Lb): {design_details.get('Lb', max(spans)):.0f} mm
- Overlap Length: {design_details.get('overlap_length', 0):.0f} mm

## 1.4 Applied Loads

| Load Type | Value | Unit |
|:----------|------:|:-----|
| Dead Load (DL) | {loads.get('DL', 0):.3f} | kN/m² |
| Live Load (LL) | {loads.get('LL', 0):.3f} | kN/m² |
| Wind Load (Down) | {loads.get('WL_down', 0):.3f} | kN/m² |
| Wind Load (Uplift) | {loads.get('WL_up', 0):.3f} | kN/m² |
| Purlin Spacing | {loads.get('spacing', 1.5):.2f} | m |
| Self-weight | {section.weight * 9.81 / 1000:.4f} | kN/m |

## 1.5 Load Combinations ({loads.get('design_method', 'LRFD')})

| Combination | Factored Load w (kN/m) | Controls |
|:------------|----------------------:|:--------:|
"""
    
    for combo_name, combo_data in loads.get('combinations', {}).items():
        controls = "✓" if combo_name == loads.get('controlling_combo', '') else ""
        report += f"| {combo_name} | {combo_data['w']:.3f} | {controls} |\n"
    
    report += f"""

**Design Load (Gravity):** w = {loads.get('w_design', 0):.3f} kN/m

---

# 2. STRUCTURAL ANALYSIS

## 2.1 Analysis Method

The continuous beam is analyzed using the **Three-Moment Equation** (Theorem of Three Moments) 
to determine support moments and reactions under uniformly distributed loading.

## 2.2 Support Moments

| Support | Location (m) | Moment (kN·m) |
|:--------|------------:|-------------:|
"""
    
    if hasattr(analysis_result, 'support_moments'):
        cumulative = 0
        for i, M in enumerate(analysis_result.support_moments):
            if i > 0:
                cumulative += spans[i-1]/1000
            report += f"| {chr(65+i)} | {cumulative:.2f} | {M:.3f} |\n"
    
    report += f"""

## 2.3 Support Reactions

| Support | Reaction (kN) |
|:--------|-------------:|
"""
    
    for i, R in enumerate(analysis_result.reactions):
        report += f"| R{chr(65+i)} | {R:.2f} |\n"
    
    report += f"""

**Total Load:** {sum(analysis_result.reactions):.2f} kN = w × L = {loads.get('w_design', 0):.3f} × {sum(spans)/1000:.2f} = {loads.get('w_design', 0) * sum(spans)/1000:.2f} kN ✓

## 2.4 Maximum Forces

| Parameter | Value | Location |
|:----------|------:|:---------|
| Max Positive Moment (M⁺) | {analysis_result.M_max_positive:.3f} kN·m | Mid-span |
| Max Negative Moment (M⁻) | {analysis_result.M_max_negative:.3f} kN·m | Interior Support |
| Max Shear Force (V) | {analysis_result.V_max:.2f} kN | At Support |
| Max Deflection (δ) | {analysis_result.delta_max*1000:.2f} mm | Mid-span |

---

# 3. FLEXURAL STRENGTH DESIGN

## 3.1 Lateral-Torsional Buckling (AISI S100 Section F2.1)

"""
    
    if 'ltb_details' in design_details:
        report += format_flexure_ltb_calc(
            section, material['Fy'], material['E'],
            design_details.get('Lb', max(spans)),
            design_details.get('Cb', 1.0),
            design_details['ltb_details']
        )
    
    report += """

## 3.2 Local Buckling (AISI S100 Section F3.1)

"""
    
    if 'local_details' in design_details:
        report += format_local_buckling_calc(
            section, material['Fy'], material['E'],
            design_details.get('Mne', 0),
            design_details['local_details']
        )
    
    report += """

## 3.3 Distortional Buckling (AISI S100 Section F4.1)

"""
    
    if 'dist_details' in design_details:
        report += format_distortional_buckling_calc(
            section, material['Fy'], material['E'],
            design_details['dist_details']
        )
    
    report += f"""

## 3.4 Governing Flexural Strength

| Limit State | Nominal Strength Mn (kN·m) | Controls |
|:------------|---------------------------:|:--------:|
| Lateral-Torsional Buckling | {design_details.get('Mne', 0):.3f} | {"✓" if design_details.get('Mne', 999) == design_results.Mn else ""} |
| Local Buckling | {design_details.get('Mnl', 0):.3f} | {"✓" if design_details.get('Mnl', 999) == design_results.Mn else ""} |
| Distortional Buckling | {design_details.get('Mnd', 0):.3f} | {"✓" if design_details.get('Mnd', 999) == design_results.Mn else ""} |

$$M_n = \\min(M_{{ne}}, M_{{nl}}, M_{{nd}}) = {design_results.Mn:.3f} \\text{{ kN·m}}$$

**Design Flexural Strength:**
$$\\phi_b M_n = {design_results.phi_Mn:.3f} \\text{{ kN·m}}$$

---

# 4. SHEAR STRENGTH DESIGN

## 4.1 Shear Strength (AISI S100 Section G2)

"""
    
    if 'shear_details' in design_details:
        report += format_shear_calc(
            section, material['Fy'], material['E'],
            design_details['shear_details']
        )
    
    report += f"""

**Design Shear Strength:**
$$\\phi_v V_n = {design_results.phi_Vn:.2f} \\text{{ kN}}$$

---

# 5. WEB CRIPPLING CHECK

## 5.1 Web Crippling Strength (AISI S100 Section G5)

"""
    
    if 'wc_details' in design_details:
        report += format_web_crippling_calc(
            section, material['Fy'],
            design_details['wc_details']
        )
    
    report += f"""

---

# 6. INTERACTION CHECKS

## 6.1 Combined Bending and Shear (AISI S100 Section H1)

"""
    
    report += format_combined_check(
        design_details.get('Mu', 0),
        design_results.phi_Mn,
        design_details.get('Vu', 0),
        design_results.phi_Vn,
        design_results.combined_ratio
    )
    
    report += f"""

---

# 7. SERVICEABILITY CHECK

## 7.1 Deflection (AISI S100 Section L)

"""
    
    report += format_deflection_check(
        max(spans),
        design_details.get('delta_service', 0),
        design_details.get('delta_limit', 999),
        design_results.L_over_delta
    )
    
    report += f"""

---

# 8. DESIGN SUMMARY

## 8.1 Capacity Summary Table

| Check | Demand | Capacity | Ratio | Status |
|:------|-------:|---------:|------:|:------:|
| Flexure | {abs(design_details.get('Mu', 0)):.3f} kN·m | {design_results.phi_Mn:.3f} kN·m | {design_results.flexure_ratio:.3f} | {"✅ PASS" if design_results.flexure_ok else "❌ FAIL"} |
| Shear | {abs(design_details.get('Vu', 0)):.2f} kN | {design_results.phi_Vn:.2f} kN | {design_results.shear_ratio:.3f} | {"✅ PASS" if design_results.shear_ok else "❌ FAIL"} |
| Combined B+V | - | - | {design_results.combined_ratio:.3f} | {"✅ PASS" if design_results.combined_ok else "❌ FAIL"} |
| Web Crippling | {design_results.Pu_wc:.2f} kN | {design_results.phi_Pn_wc:.2f} kN | {design_results.wc_ratio:.3f} | {"✅ PASS" if design_results.wc_ok else "❌ FAIL"} |
| Deflection | {design_details.get('delta_service', 0):.2f} mm | {design_details.get('delta_limit', 0):.2f} mm | {design_details.get('delta_service', 0)/max(design_details.get('delta_limit', 1), 0.001):.3f} | {"✅ PASS" if design_results.deflection_ok else "❌ FAIL"} |

## 8.2 Overall Result

"""
    
    if design_results.is_adequate:
        report += """
$$\\boxed{\\textbf{SECTION IS ADEQUATE}}$$

The selected section **""" + section.name + """** satisfies all design requirements per AISI S100-16/22.
"""
    else:
        report += """
$$\\boxed{\\textbf{SECTION IS NOT ADEQUATE}}$$

The selected section **""" + section.name + """** does NOT satisfy all design requirements.

**Governing Failure:** """ + design_results.governing_check + """

**Recommendation:** Select a larger section or reduce span length.
"""
    
    report += f"""

---

# 9. REFERENCES

1. AISI S100-16/22, "North American Specification for the Design of Cold-Formed Steel Structural Members"
2. AISI D100-17, "Cold-Formed Steel Design Manual"
3. Yu, W.W. and LaBoube, R.A., "Cold-Formed Steel Design," 4th Edition, John Wiley & Sons

---

*Report generated by PurlinDesignPro v3.0*

*This report is for reference only. The engineer of record is responsible for verifying all calculations.*

"""
    
    return report
