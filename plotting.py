"""
PurlinDesignPro v3 - Plotting Module
Professional section sketches and structural diagrams
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch, Arc, Polygon
import numpy as np
from typing import List, Tuple, Optional
from sections import ColdFormedSection
from analysis import BeamAnalysisResult


def draw_z_section(
    section: ColdFormedSection,
    figsize: Tuple[float, float] = (8, 10),
    lip_angle: float = 90.0
) -> plt.Figure:
    """
    Draw Z-section sketch matching CFS report style
    Shows both geometric (x-y) and principal (u-v) axes with angle theta
    
    Args:
        section: Section properties
        figsize: Figure size
        lip_angle: Lip stiffener angle in degrees (45° = CFS standard, 90° = perpendicular)
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    D = section.D  # Total depth
    B = section.B  # Flange width
    d = section.d  # Lip depth (along lip direction)
    t = section.t  # Thickness
    r = section.r  # Bend radius
    theta = section.theta if section.theta else 15.0  # Principal axis angle
    
    hw = t/2  # Half thickness
    
    # Lip angle calculations
    lip_rad = np.radians(lip_angle)
    cos_lip = np.cos(lip_rad)
    sin_lip = np.sin(lip_rad)
    
    # Edge adjustment for perpendicular tip
    edge_adjust = hw * sin_lip
    outer_len = d - edge_adjust
    inner_len = d + edge_adjust
    
    # CORRECTED Lip direction vectors - INWARD toward web
    # Top lip: at right end of top flange, goes DOWN and RIGHT (inward)
    tl_dir = (cos_lip, -sin_lip)
    # Bottom lip: at left end of bottom flange, goes UP and LEFT (inward)
    bl_dir = (-cos_lip, sin_lip)
    
    # =========================================================================
    # TOP LIP - base at flange end (x = B), lip goes DOWN toward web
    # =========================================================================
    tl_base_outer = (B, D/2 + hw)
    tl_base_inner = (B, D/2 - hw)
    tl_tip_outer = (tl_base_outer[0] + outer_len * tl_dir[0],
                    tl_base_outer[1] + outer_len * tl_dir[1])
    tl_tip_inner = (tl_base_inner[0] + inner_len * tl_dir[0],
                    tl_base_inner[1] + inner_len * tl_dir[1])
    
    # =========================================================================
    # BOTTOM LIP - base at flange end (x = -B), lip goes UP toward web
    # =========================================================================
    bl_base_outer = (-B, -D/2 - hw)
    bl_base_inner = (-B, -D/2 + hw)
    bl_tip_outer = (bl_base_outer[0] + outer_len * bl_dir[0],
                    bl_base_outer[1] + outer_len * bl_dir[1])
    bl_tip_inner = (bl_base_inner[0] + inner_len * bl_dir[0],
                    bl_base_inner[1] + inner_len * bl_dir[1])
    
    # =========================================================================
    # BUILD POLYGON (counter-clockwise from bottom lip outer tip)
    # =========================================================================
    section_pts = []
    
    # Bottom lip
    section_pts.append(bl_tip_outer)
    section_pts.append(bl_base_outer)
    # Bottom flange outer (left to right)
    section_pts.append((hw, -D/2 - hw))
    # Web outer (right side, bottom to top)
    section_pts.append((hw, D/2 + hw))
    # Top flange outer (left to right)
    section_pts.append(tl_base_outer)
    # Top lip
    section_pts.append(tl_tip_outer)
    section_pts.append(tl_tip_inner)
    section_pts.append(tl_base_inner)
    # Top flange inner (right to left)
    section_pts.append((-hw, D/2 - hw))
    # Web inner (left side, top to bottom)
    section_pts.append((-hw, -D/2 + hw))
    # Bottom flange inner (right to left)
    section_pts.append(bl_base_inner)
    # Bottom lip inner
    section_pts.append(bl_tip_inner)
    
    poly = Polygon(section_pts, closed=True, fill=True, 
                   facecolor='lightsteelblue', edgecolor='navy', linewidth=2)
    ax.add_patch(poly)
    
    # Centroid marker
    ax.plot(0, 0, 'ko', markersize=6)
    ax.annotate('C.G.', (0, 0), xytext=(10, 10), fontsize=10,
                textcoords='offset points')
    
    # Geometric axes (x-y) - dashed
    ax_len = max(D, B) * 0.9
    ax.annotate('', xy=(ax_len, 0), xytext=(-ax_len*0.3, 0),
                arrowprops=dict(arrowstyle='->', color='magenta', lw=1.5, ls='--'))
    ax.annotate('', xy=(0, ax_len), xytext=(0, -ax_len*0.3),
                arrowprops=dict(arrowstyle='->', color='magenta', lw=1.5, ls='--'))
    ax.text(ax_len + 5, 0, 'y', fontsize=12, color='magenta', fontweight='bold')
    ax.text(0, ax_len + 5, 'z', fontsize=12, color='magenta', fontweight='bold')
    
    # Principal axes (u-v) - solid, rotated by theta
    theta_rad = np.radians(theta)
    u_end = (ax_len * np.cos(theta_rad), ax_len * np.sin(theta_rad))
    v_end = (-ax_len * np.sin(theta_rad), ax_len * np.cos(theta_rad))
    
    ax.annotate('', xy=u_end, xytext=(0, 0),
                arrowprops=dict(arrowstyle='->', color='red', lw=2))
    ax.annotate('', xy=v_end, xytext=(0, 0),
                arrowprops=dict(arrowstyle='->', color='red', lw=2))
    ax.text(u_end[0] + 5, u_end[1] + 5, 'u', fontsize=12, color='red', fontweight='bold')
    ax.text(v_end[0] - 15, v_end[1] + 5, 'v', fontsize=12, color='red', fontweight='bold')
    
    # Show angle alpha between y and u axes
    arc = Arc((0, 0), ax_len*0.4, ax_len*0.4, angle=0, theta1=0, theta2=theta,
              color='red', lw=1.5, linestyle='--')
    ax.add_patch(arc)
    ax.text(ax_len*0.25, ax_len*0.1, f'α={theta:.1f}°', fontsize=10, color='red')
    
    # Dimensions
    dim_offset = 15
    
    # Total depth D (right side)
    ax.annotate('', xy=(B + dim_offset*3, D/2), xytext=(B + dim_offset*3, -D/2),
                arrowprops=dict(arrowstyle='<->', color='darkred', lw=1.5))
    ax.text(B + dim_offset*3.5, 0, f'{D:.1f}', fontsize=11, color='darkred',
            rotation=90, va='center')
    
    # Top flange width B (top)
    ax.annotate('', xy=(B, D/2 + dim_offset*2), xytext=(0, D/2 + dim_offset*2),
                arrowprops=dict(arrowstyle='<->', color='darkblue', lw=1.5))
    ax.text(B/2, D/2 + dim_offset*2.5, f'{B:.1f}', fontsize=11, color='darkblue', ha='center')
    
    # Top lip d
    ax.annotate('', xy=(B + dim_offset, D/2), xytext=(B + dim_offset, D/2 - d),
                arrowprops=dict(arrowstyle='<->', color='darkgreen', lw=1.5))
    ax.text(B + dim_offset*1.5, D/2 - d/2, f'{d:.1f}', fontsize=11, color='darkgreen', va='center')
    
    # Thickness t (shown on web)
    ax.annotate('', xy=(t/2, 0), xytext=(-t/2, 0),
                arrowprops=dict(arrowstyle='<->', color='purple', lw=1))
    ax.text(0, -15, f't={t:.1f}', fontsize=10, color='purple', ha='center')
    
    # Centroid distance annotation
    if hasattr(section, 'xo') and section.xo:
        ax.text(B + dim_offset*3.5, -D/4, f'xo={section.xo:.1f}', fontsize=9, color='gray')
    
    # Title and properties
    title = f'Z-Section: {section.name}'
    ax.set_title(title, fontsize=14, fontweight='bold')
    
    # Properties text box
    props_text = (
        f'A = {section.A:.0f} mm²\n'
        f'Ix = {section.Ix/1e6:.3f}×10⁶ mm⁴\n'
        f'Iy = {section.Iy/1e6:.3f}×10⁶ mm⁴\n'
        f'Sx = {section.Sx/1e3:.2f}×10³ mm³\n'
        f'rx = {section.rx:.1f} mm\n'
        f'ry = {section.ry:.1f} mm\n'
        f'J = {section.J:.0f} mm⁴\n'
        f'Weight = {section.weight:.2f} kg/m'
    )
    if section.theta:
        props_text += f'\nθ = {section.theta:.1f}°'
    
    ax.text(0.02, 0.98, props_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    ax.set_aspect('equal')
    ax.set_xlim(-B*1.8, B*2)
    ax.set_ylim(-D*0.8, D*0.9)
    ax.axis('off')
    
    plt.tight_layout()
    return fig


def draw_c_section(
    section: ColdFormedSection,
    figsize: Tuple[float, float] = (8, 10),
    lip_angle: float = 90.0
) -> plt.Figure:
    """
    Draw C-section sketch matching the user's reference image
    Shows geometric axes and shear center
    
    Args:
        section: Section properties
        figsize: Figure size
        lip_angle: Lip stiffener angle in degrees (45° = CFS standard, 90° = perpendicular)
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    D = section.D  # Total depth
    B = section.B  # Flange width  
    d = section.d  # Lip depth (along lip direction)
    t = section.t  # Thickness
    r = section.r  # Bend radius
    xo = section.xo if section.xo else B * 0.6  # Shear center
    
    hw = t/2  # Half thickness
    
    # For C-section sketch, always draw lips at 90° (perpendicular to flange)
    # The lip_angle parameter is used for DSM calculations, not the sketch
    
    # =========================================================================
    # TOP LIP - at right end of top flange, goes straight DOWN (90°)
    # =========================================================================
    tl_base_outer = (B, D/2 + hw)
    tl_base_inner = (B, D/2 - hw)
    tl_tip_outer = (B, D/2 + hw - d)      # Straight down
    tl_tip_inner = (B, D/2 - hw - d)      # Straight down
    
    # =========================================================================
    # BOTTOM LIP - at right end of bottom flange, goes straight UP (90°)
    # =========================================================================
    bl_base_outer = (B, -D/2 - hw)
    bl_base_inner = (B, -D/2 + hw)
    bl_tip_outer = (B, -D/2 - hw + d)     # Straight up
    bl_tip_inner = (B, -D/2 + hw + d)     # Straight up
    
    # =========================================================================
    # BUILD POLYGON (counter-clockwise from bottom-left web corner)
    # =========================================================================
    section_pts = []
    
    # Web bottom-left corner (outer)
    section_pts.append((-hw, -D/2 - hw))
    # Bottom flange outer
    section_pts.append(bl_base_outer)
    # Bottom lip
    section_pts.append(bl_tip_outer)
    section_pts.append(bl_tip_inner)
    section_pts.append(bl_base_inner)
    # Web inner (bottom to top)
    section_pts.append((hw, -D/2 + hw))
    section_pts.append((hw, D/2 - hw))
    # Top flange inner
    section_pts.append(tl_base_inner)
    # Top lip
    section_pts.append(tl_tip_inner)
    section_pts.append(tl_tip_outer)
    section_pts.append(tl_base_outer)
    # Web top outer
    section_pts.append((-hw, D/2 + hw))
    
    poly = Polygon(section_pts, closed=True, fill=True,
                   facecolor='lightsteelblue', edgecolor='navy', linewidth=2)
    ax.add_patch(poly)
    
    # Centroid marker
    ax.plot(xo/2, 0, 'ko', markersize=6)
    ax.annotate('C.G.', (xo/2, 0), xytext=(10, 10), fontsize=10,
                textcoords='offset points')
    
    # Shear center marker
    ax.plot(-xo + xo/2, 0, 'r+', markersize=10, mew=2)
    ax.annotate('S.C.', (-xo + xo/2, 0), xytext=(-30, 10), fontsize=10,
                textcoords='offset points', color='red')
    
    # Geometric axes
    ax_len = max(D, B) * 0.7
    
    # x-axis (horizontal through centroid)
    ax.annotate('', xy=(ax_len + B/2, 0), xytext=(-ax_len/2, 0),
                arrowprops=dict(arrowstyle='->', color='magenta', lw=1.5, ls='--'))
    ax.text(ax_len + B/2 + 5, 0, 'y', fontsize=12, color='magenta', fontweight='bold')
    
    # z-axis (vertical)
    ax.annotate('', xy=(xo/2, ax_len), xytext=(xo/2, -ax_len/2),
                arrowprops=dict(arrowstyle='->', color='magenta', lw=1.5, ls='--'))
    ax.text(xo/2, ax_len + 10, 'z', fontsize=12, color='magenta', fontweight='bold')
    
    # Dimensions
    dim_offset = 15
    
    # Total depth D (left side)
    ax.annotate('', xy=(-dim_offset*2, D/2), xytext=(-dim_offset*2, -D/2),
                arrowprops=dict(arrowstyle='<->', color='darkred', lw=1.5))
    ax.text(-dim_offset*3, 0, f'{D:.1f}', fontsize=11, color='darkred',
            rotation=90, va='center')
    
    # Flange width B (top)
    ax.annotate('', xy=(B, D/2 + dim_offset*2), xytext=(0, D/2 + dim_offset*2),
                arrowprops=dict(arrowstyle='<->', color='darkblue', lw=1.5))
    ax.text(B/2, D/2 + dim_offset*2.5, f'{B:.1f}', fontsize=11, color='darkblue', ha='center')
    
    # Lip depth d (right side)
    ax.annotate('', xy=(B + dim_offset*1.5, D/2), xytext=(B + dim_offset*1.5, D/2 - d),
                arrowprops=dict(arrowstyle='<->', color='darkgreen', lw=1.5))
    ax.text(B + dim_offset*2, D/2 - d/2, f'{d:.1f}', fontsize=11, color='darkgreen', va='center')
    
    # Thickness
    ax.text(B/2, -D/2 - dim_offset*1.5, f't = {t:.1f}', fontsize=10, color='purple', ha='center')
    
    # Title
    title = f'C-Section: {section.name}'
    ax.set_title(title, fontsize=14, fontweight='bold')
    
    # Properties text box
    props_text = (
        f'A = {section.A:.0f} mm²\n'
        f'Ix = {section.Ix/1e6:.3f}×10⁶ mm⁴\n'
        f'Iy = {section.Iy/1e6:.3f}×10⁶ mm⁴\n'
        f'Sx = {section.Sx/1e3:.2f}×10³ mm³\n'
        f'rx = {section.rx:.1f} mm\n'
        f'ry = {section.ry:.1f} mm\n'
        f'xo = {xo:.1f} mm\n'
        f'J = {section.J:.0f} mm⁴\n'
        f'Weight = {section.weight:.2f} kg/m'
    )
    
    ax.text(0.02, 0.98, props_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    ax.set_aspect('equal')
    ax.set_xlim(-B*0.8, B*1.8)
    ax.set_ylim(-D*0.75, D*0.85)
    ax.axis('off')
    
    plt.tight_layout()
    return fig


def draw_section_sketch(
    section: ColdFormedSection, 
    figsize: Tuple[float, float] = (8, 10),
    lip_angle: float = 90.0
) -> plt.Figure:
    """Draw appropriate section sketch based on type"""
    if section.section_type == "Z":
        return draw_z_section(section, figsize, lip_angle)
    else:
        return draw_c_section(section, figsize, lip_angle)


def draw_loading_diagram(
    span_lengths: List[float],
    w: float,
    reactions: List[float],
    overlap_length: float = 0.0,
    sag_rod_config: str = "None",
    figsize: Tuple[float, float] = (14, 6)
) -> plt.Figure:
    """
    Draw clear beam loading diagram with supports, reactions, and annotations
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    total_length = sum(span_lengths)
    n_spans = len(span_lengths)
    
    # Convert to meters for display
    total_m = total_length / 1000
    
    # Y-axis layout (fixed positions, not scaled to length)
    y_beam = 0
    y_load_arrows = 1.5
    y_load_top = 2.5
    y_load_label = 3.2
    y_support_base = -0.3
    y_support_label = -1.2
    y_reaction_arrow = -2.0
    y_reaction_label = -2.8
    y_dim_spans = -3.8
    y_dim_total = -4.8
    
    # Calculate support positions (in meters)
    support_x = [0.0]
    cumulative = 0.0
    for L in span_lengths:
        cumulative += L / 1000
        support_x.append(cumulative)
    
    # === BEAM LINE ===
    ax.plot([0, total_m], [y_beam, y_beam], 'b-', lw=8, solid_capstyle='butt', zorder=5)
    ax.plot([0, total_m], [y_beam, y_beam], color='lightsteelblue', lw=6, solid_capstyle='butt', zorder=6)
    
    # === OVERLAP REGIONS ===
    if overlap_length > 0 and n_spans > 1:
        olap_m = overlap_length / 1000
        for i, x in enumerate(support_x[1:-1], 1):
            # Draw overlap as colored region
            ax.fill([x - olap_m/2, x + olap_m/2, x + olap_m/2, x - olap_m/2],
                   [y_beam - 0.15, y_beam - 0.15, y_beam + 0.15, y_beam + 0.15],
                   color='orange', alpha=0.7, edgecolor='darkorange', lw=2, 
                   hatch='///', zorder=7)
            # Label
            ax.text(x, y_beam + 0.4, f'Lap={overlap_length:.0f}mm', 
                   fontsize=9, ha='center', va='bottom', color='darkorange', fontweight='bold')
    
    # === SAG RODS ===
    sag_rod_x = []
    cumulative = 0.0
    for i, L in enumerate(span_lengths):
        L_m = L / 1000
        if sag_rod_config == "1 at midspan":
            sag_rod_x.append(cumulative + L_m/2)
        elif sag_rod_config == "2 at third points":
            sag_rod_x.append(cumulative + L_m/3)
            sag_rod_x.append(cumulative + 2*L_m/3)
        cumulative += L_m
    
    for x in sag_rod_x:
        ax.plot([x, x], [y_beam - 0.3, y_load_arrows], 'purple', lw=2.5, zorder=8)
        ax.plot(x, y_beam, 'o', color='purple', markersize=10, 
               markerfacecolor='white', markeredgewidth=2.5, zorder=9)
    
    if sag_rod_x:
        # Show Lb dimension
        L_first = span_lengths[0] / 1000
        if sag_rod_config == "1 at midspan":
            Lb = L_first / 2
        else:
            Lb = L_first / 3
        ax.annotate('', xy=(0, y_load_label + 0.3), xytext=(Lb, y_load_label + 0.3),
                   arrowprops=dict(arrowstyle='<->', color='purple', lw=1.5))
        ax.text(Lb/2, y_load_label + 0.6, f'Lb = {Lb:.2f} m', 
               fontsize=9, ha='center', color='purple', fontweight='bold')
    
    # === DISTRIBUTED LOAD ===
    n_arrows = min(25, max(10, int(total_m * 3)))
    arrow_x = np.linspace(0, total_m, n_arrows)
    
    for x in arrow_x:
        ax.annotate('', xy=(x, y_beam + 0.1), xytext=(x, y_load_arrows),
                   arrowprops=dict(arrowstyle='->', color='green', lw=1.5))
    
    # Load line on top
    ax.plot([0, total_m], [y_load_top, y_load_top], 'g-', lw=2)
    ax.plot([0, 0], [y_load_arrows, y_load_top], 'g-', lw=2)
    ax.plot([total_m, total_m], [y_load_arrows, y_load_top], 'g-', lw=2)
    
    # Load label
    ax.text(total_m/2, y_load_label, f'w = {w:.3f} kN/m', fontsize=12, 
           ha='center', va='bottom', color='darkgreen', fontweight='bold',
           bbox=dict(boxstyle='round,pad=0.3', facecolor='lightgreen', 
                    edgecolor='green', alpha=0.9))
    
    # === SUPPORTS ===
    support_size = 0.25
    
    for i, x in enumerate(support_x):
        label = chr(65 + i)  # A, B, C...
        
        # Draw support symbol
        if i == 0 or i < len(support_x) - 1:
            # Pin support (triangle)
            triangle_x = [x, x - support_size*0.6, x + support_size*0.6]
            triangle_y = [y_support_base, y_support_base - support_size, y_support_base - support_size]
            ax.fill(triangle_x, triangle_y, color='gray', edgecolor='black', lw=1.5, zorder=4)
        
        if i == len(support_x) - 1:
            # Roller support
            triangle_x = [x, x - support_size*0.6, x + support_size*0.6]
            triangle_y = [y_support_base, y_support_base - support_size*0.7, y_support_base - support_size*0.7]
            ax.fill(triangle_x, triangle_y, color='gray', edgecolor='black', lw=1.5, zorder=4)
            # Roller circle
            circle = plt.Circle((x, y_support_base - support_size*0.9), support_size*0.15,
                               color='white', ec='black', lw=1.5, zorder=5)
            ax.add_patch(circle)
        
        # Ground line
        ax.plot([x - support_size*0.8, x + support_size*0.8], 
               [y_support_base - support_size*1.1, y_support_base - support_size*1.1], 
               'k-', lw=2)
        
        # Support label
        ax.text(x, y_support_label, label, fontsize=12, ha='center', va='center',
               fontweight='bold', color='white',
               bbox=dict(boxstyle='circle,pad=0.3', facecolor='royalblue', edgecolor='navy'))
        
        # Reaction arrow and value
        if i < len(reactions):
            R = reactions[i]
            ax.annotate('', xy=(x, y_support_label - 0.3), xytext=(x, y_reaction_arrow),
                       arrowprops=dict(arrowstyle='->', color='red', lw=2.5))
            ax.text(x, y_reaction_label, f'R{label} = {R:.2f} kN', 
                   fontsize=10, ha='center', va='top', color='red', fontweight='bold')
    
    # === SPAN DIMENSIONS ===
    cumulative = 0.0
    for i, L in enumerate(span_lengths):
        L_m = L / 1000
        x_start = cumulative
        x_end = cumulative + L_m
        x_mid = cumulative + L_m/2
        
        # Dimension line
        ax.plot([x_start, x_end], [y_dim_spans, y_dim_spans], 'k-', lw=1.2)
        ax.plot([x_start, x_start], [y_dim_spans - 0.15, y_dim_spans + 0.15], 'k-', lw=1.2)
        ax.plot([x_end, x_end], [y_dim_spans - 0.15, y_dim_spans + 0.15], 'k-', lw=1.2)
        
        # Span label
        ax.text(x_mid, y_dim_spans - 0.3, f'L{i+1} = {L_m:.2f} m', 
               fontsize=11, ha='center', va='top', fontweight='bold', color='navy')
        
        cumulative += L_m
    
    # Total length
    ax.annotate('', xy=(0, y_dim_total), xytext=(total_m, y_dim_total),
               arrowprops=dict(arrowstyle='<->', color='darkgreen', lw=1.5))
    ax.text(total_m/2, y_dim_total - 0.3, f'Total = {total_m:.2f} m', 
           fontsize=10, ha='center', va='top', color='darkgreen', fontweight='bold')
    
    # === TITLE ===
    title = f"Loading Diagram: {n_spans}-Span Continuous Beam"
    if overlap_length > 0:
        title += f" with {overlap_length:.0f}mm Lap"
    ax.set_title(title, fontsize=14, fontweight='bold', pad=10)
    
    # === LEGEND ===
    legend_items = []
    legend_items.append(plt.Line2D([0], [0], color='lightsteelblue', lw=6, label='Purlin'))
    legend_items.append(plt.Line2D([0], [0], color='green', lw=2, marker='v', markersize=8,
                                   label=f'UDL (w = {w:.3f} kN/m)'))
    if overlap_length > 0:
        legend_items.append(patches.Patch(facecolor='orange', edgecolor='darkorange',
                                         hatch='///', alpha=0.7, label=f'Overlap ({overlap_length:.0f}mm)'))
    if sag_rod_x:
        legend_items.append(plt.Line2D([0], [0], color='purple', lw=2, marker='o',
                                       markersize=8, markerfacecolor='white',
                                       label=f'Sag Rods ({sag_rod_config})'))
    
    ax.legend(handles=legend_items, loc='upper right', fontsize=9, framealpha=0.95)
    
    # === AXIS SETTINGS ===
    ax.set_xlim(-total_m * 0.1, total_m * 1.1)
    ax.set_ylim(y_dim_total - 1, y_load_label + 1.5)
    ax.set_xlabel('Position (m)', fontsize=10)
    ax.axis('off')
    
    plt.tight_layout()
    return fig


def _draw_pin_support_clear(ax, x: float, y: float, size: float):
    """Draw a clear pin support - NOT USED ANYMORE"""
    pass


def _draw_roller_support_clear(ax, x: float, y: float, size: float):
    """Draw a clear roller support - NOT USED ANYMORE"""
    pass


def _draw_pin_support(ax, x, y, size=15):
    """Draw pinned support symbol"""
    triangle = Polygon(
        [(x, y), (x - size/2, y - size), (x + size/2, y - size)],
        closed=True, fill=False, edgecolor='black', linewidth=2
    )
    ax.add_patch(triangle)
    # Ground line
    ax.plot([x - size*0.7, x + size*0.7], [y - size - 2, y - size - 2], 'k-', lw=2)
    # Hatching
    for i in range(5):
        hx = x - size*0.6 + i * size*0.3
        ax.plot([hx, hx - 4], [y - size - 2, y - size - 8], 'k-', lw=1)


def _draw_roller_support(ax, x, y, size=15):
    """Draw roller support symbol"""
    triangle = Polygon(
        [(x, y), (x - size/2, y - size*0.7), (x + size/2, y - size*0.7)],
        closed=True, fill=False, edgecolor='black', linewidth=2
    )
    ax.add_patch(triangle)
    # Rollers (circles)
    circle1 = plt.Circle((x - size/4, y - size*0.85), size/8, fill=False, edgecolor='black', lw=1.5)
    circle2 = plt.Circle((x + size/4, y - size*0.85), size/8, fill=False, edgecolor='black', lw=1.5)
    ax.add_patch(circle1)
    ax.add_patch(circle2)
    # Ground line
    ax.plot([x - size*0.7, x + size*0.7], [y - size - 2, y - size - 2], 'k-', lw=2)


def draw_bmd_sfd(
    result: BeamAnalysisResult,
    figsize: Tuple[float, float] = (14, 8)
) -> plt.Figure:
    """
    Draw Bending Moment and Shear Force Diagrams
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=figsize, sharex=True)
    
    # x is already in meters from analysis
    x_m = result.M_envelope[0]
    M = result.M_envelope[1]
    V = result.V_envelope[1]
    
    # Shear Force Diagram
    ax1.fill_between(x_m, 0, V, where=(V >= 0), color='green', alpha=0.4, label='Positive')
    ax1.fill_between(x_m, 0, V, where=(V < 0), color='red', alpha=0.4, label='Negative')
    ax1.plot(x_m, V, 'k-', lw=1.5)
    ax1.axhline(y=0, color='k', lw=1)
    
    # Mark max values
    V_max_idx = np.argmax(np.abs(V))
    ax1.annotate(f'V_max = {V[V_max_idx]:.2f} kN',
                xy=(x_m[V_max_idx], V[V_max_idx]),
                xytext=(10, 10), textcoords='offset points',
                fontsize=10, color='darkgreen',
                arrowprops=dict(arrowstyle='->', color='darkgreen'))
    
    ax1.set_ylabel('Shear Force (kN)', fontsize=11)
    ax1.set_title('Shear Force Diagram (SFD)', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc='upper right')
    
    # Draw support lines (span_lengths are in mm)
    support_x = [0.0]
    cumulative = 0.0
    for L in result.span_lengths:
        cumulative += L / 1000  # Convert to meters
        support_x.append(cumulative)
    
    for sx in support_x:
        ax1.axvline(x=sx, color='gray', lw=1, ls='--', alpha=0.5)
        ax2.axvline(x=sx, color='gray', lw=1, ls='--', alpha=0.5)
    
    # Bending Moment Diagram
    ax2.fill_between(x_m, 0, M, where=(M >= 0), color='blue', alpha=0.4, label='Positive (Sagging)')
    ax2.fill_between(x_m, 0, M, where=(M < 0), color='orange', alpha=0.4, label='Negative (Hogging)')
    ax2.plot(x_m, M, 'k-', lw=1.5)
    ax2.axhline(y=0, color='k', lw=1)
    
    # Mark max positive moment
    M_max_pos_idx = np.argmax(M)
    if M[M_max_pos_idx] > 0:
        ax2.annotate(f'M⁺_max = {M[M_max_pos_idx]:.2f} kN·m',
                    xy=(x_m[M_max_pos_idx], M[M_max_pos_idx]),
                    xytext=(10, 10), textcoords='offset points',
                    fontsize=10, color='darkblue',
                    arrowprops=dict(arrowstyle='->', color='darkblue'))
    
    # Mark max negative moment
    M_min_idx = np.argmin(M)
    if M[M_min_idx] < 0:
        ax2.annotate(f'M⁻_max = {M[M_min_idx]:.2f} kN·m',
                    xy=(x_m[M_min_idx], M[M_min_idx]),
                    xytext=(10, -20), textcoords='offset points',
                    fontsize=10, color='darkorange',
                    arrowprops=dict(arrowstyle='->', color='darkorange'))
    
    ax2.set_xlabel('Position (m)', fontsize=11)
    ax2.set_ylabel('Bending Moment (kN·m)', fontsize=11)
    ax2.set_title('Bending Moment Diagram (BMD)', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc='upper right')
    
    # Invert y-axis for BMD (convention: positive moment drawn below)
    ax2.invert_yaxis()
    
    plt.tight_layout()
    return fig


def draw_deflection(
    result: BeamAnalysisResult,
    scale_factor: float = 100,
    figsize: Tuple[float, float] = (14, 4)
) -> plt.Figure:
    """
    Draw deflection diagram with exaggerated scale
    Engineering convention: Positive deflection = downward, shown below baseline
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    # x is already in meters from analysis
    x_m = result.delta_envelope[0]
    delta = result.delta_envelope[1]  # Negative values from analysis = downward
    
    # Convert to positive values (engineering convention: positive = downward)
    delta_positive = np.abs(delta)
    delta_scaled = delta_positive * scale_factor
    
    # Undeformed shape (baseline at top)
    ax.plot(x_m, [0]*len(x_m), 'k-', lw=2, label='Undeformed')
    
    # Deformed shape - plot positive values, then invert axis to show downward
    ax.fill_between(x_m, 0, delta_scaled, color='purple', alpha=0.3)
    ax.plot(x_m, delta_scaled, 'purple', lw=2, label=f'Deformed (×{scale_factor})')
    
    # Mark maximum deflection
    delta_max_idx = np.argmax(delta_positive)
    delta_max = delta_positive[delta_max_idx]
    L_over_delta = result.total_length / delta_max if delta_max > 0.001 else 9999
    
    ax.annotate(f'δ_max = {delta_max:.2f} mm\nL/δ = {L_over_delta:.0f}',
                xy=(x_m[delta_max_idx], delta_scaled[delta_max_idx]),
                xytext=(20, 20), textcoords='offset points',
                fontsize=10, color='purple',
                arrowprops=dict(arrowstyle='->', color='purple'))
    
    # Support positions (span_lengths are in mm)
    support_x = [0.0]
    cumulative = 0.0
    for L in result.span_lengths:
        cumulative += L / 1000  # Convert to meters
        support_x.append(cumulative)
    
    # Draw supports as triangles on the baseline
    for sx in support_x:
        ax.axvline(x=sx, color='gray', lw=1, ls=':', alpha=0.5)
        # Triangle pointing UP (supporting the beam from below)
        ax.plot(sx, 0, 'k^', markersize=12, markerfacecolor='black')
    
    ax.set_xlabel('Position (m)', fontsize=11)
    ax.set_ylabel(f'Deflection (mm × {scale_factor})', fontsize=11)
    ax.set_title('Deflection Diagram', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right')
    
    # INVERT Y-AXIS: This makes positive values appear BELOW the baseline
    # So the beam visually sags downward as expected
    ax.invert_yaxis()
    
    plt.tight_layout()
    return fig
