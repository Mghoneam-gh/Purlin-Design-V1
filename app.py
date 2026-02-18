"""
PurlinDesignPro v3 - Main Application
Cold-Formed Steel Purlin Design per AISI S100-16/22
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import List, Dict
import importlib
import sys

# Force reload ALL local modules to ensure latest code is used
# Remove cached modules first
for mod_name in ['design', 'sections', 'analysis', 'config', 'plotting', 'reports']:
    if mod_name in sys.modules:
        del sys.modules[mod_name]

# Now import fresh
from config import (
    ALL_GRADES, EU_GRADES, US_GRADES, 
    LRFD_COMBINATIONS, ASD_COMBINATIONS,
    DEFLECTION_LIMITS, SAG_ROD_OPTIONS
)
from sections import (
    Z_SECTIONS, C_SECTIONS, ALL_SECTIONS,
    ColdFormedSection, calculate_custom_section,
    calculate_lapped_section, LappedSectionProperties
)
from analysis import ContinuousBeamAnalyzer, BeamAnalysisResult
from design import AISIDesigner, DesignResults
from plotting import (
    draw_section_sketch, draw_loading_diagram,
    draw_bmd_sfd, draw_deflection
)
from reports import (
    format_flexure_ltb_calc, format_local_buckling_calc,
    format_distortional_buckling_calc, format_shear_calc,
    format_web_crippling_calc, format_combined_check,
    format_deflection_check, format_summary_table,
    format_compression_calc, format_tension_calc,
    format_axial_bending_interaction, generate_full_report
)
import datetime

# =============================================================================
# PAGE CONFIG
# =============================================================================

st.set_page_config(
    page_title="PurlinDesignPro v3",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better equation rendering
st.markdown("""
<style>
    .stMarkdown h2 {
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 5px;
    }
    .stMarkdown table {
        font-size: 0.9em;
    }
    .calc-box {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 5px;
        border-left: 4px solid #1f77b4;
    }
    .result-pass {
        color: green;
        font-weight: bold;
    }
    .result-fail {
        color: red;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# SIDEBAR - INPUT PARAMETERS
# =============================================================================

st.sidebar.title("🏗️ PurlinDesignPro v3")
st.sidebar.markdown("**AISI S100-16/22 Design**")
st.sidebar.markdown("---")

# Design Method
design_method = st.sidebar.radio(
    "Design Method",
    ["LRFD", "ASD"],
    horizontal=True
)

# =============================================================================
# SECTION SELECTION
# =============================================================================

st.sidebar.subheader("📐 Section Selection")

section_type = st.sidebar.selectbox(
    "Section Type",
    ["Z-Section", "C-Section", "Custom"]
)

if section_type == "Z-Section":
    section_names = list(Z_SECTIONS.keys())
    selected_section_name = st.sidebar.selectbox("Select Section", section_names)
    section = Z_SECTIONS[selected_section_name]
elif section_type == "C-Section":
    section_names = list(C_SECTIONS.keys())
    selected_section_name = st.sidebar.selectbox("Select Section", section_names)
    section = C_SECTIONS[selected_section_name]
else:
    st.sidebar.markdown("**Custom Section Dimensions (mm)**")
    col1, col2 = st.sidebar.columns(2)
    with col1:
        custom_D = st.number_input("Depth D", value=200.0, min_value=50.0, max_value=500.0)
        custom_B = st.number_input("Flange B", value=65.0, min_value=30.0, max_value=150.0)
    with col2:
        custom_d = st.number_input("Lip d", value=20.0, min_value=10.0, max_value=50.0)
        custom_t = st.number_input("Thickness t", value=2.0, min_value=0.8, max_value=6.0, step=0.1)
    
    custom_type = st.sidebar.selectbox("Custom Section Type", ["Z", "C"])
    section = calculate_custom_section(custom_type, custom_D, custom_B, custom_d, custom_t)

# =============================================================================
# FIX: Correct wrong corner radius values from cached section data
# Standard convention: r = t (inside bend radius equals thickness)
# =============================================================================
from dataclasses import replace
if hasattr(section, 'r') and section.r != section.t:
    # Corner radius should equal thickness for standard cold-formed sections
    section = replace(section, r=section.t)

# =============================================================================
# LIP ANGLE INPUT
# =============================================================================
st.sidebar.markdown("**Lip Configuration**")
lip_angle = st.sidebar.selectbox(
    "Lip Angle",
    options=[45, 60, 75, 90],
    index=0,  # Default to 45° (CFS standard)
    format_func=lambda x: f"{x}° {'(CFS Standard)' if x == 45 else '(Perpendicular)' if x == 90 else ''}",
    help="Angle of the lip stiffener measured from the flange plane. "
         "45° is standard for most cold-formed purlins (matches CFS software). "
         "90° is perpendicular to flange (provides more restraint)."
)

# =============================================================================
# MATERIAL SELECTION
# =============================================================================

st.sidebar.subheader("🔧 Material Grade")

grade_region = st.sidebar.radio("Standard", ["European (EN)", "American (ASTM)"], horizontal=True)

if grade_region == "European (EN)":
    grade_names = list(EU_GRADES.keys())
else:
    grade_names = list(US_GRADES.keys())

selected_grade_name = st.sidebar.selectbox("Select Grade", grade_names)
material = ALL_GRADES[selected_grade_name]

Fy = material.Fy
Fu = material.Fu
E = material.E

st.sidebar.caption(f"Fy = {Fy} MPa, Fu = {Fu} MPa")

# =============================================================================
# SPAN CONFIGURATION
# =============================================================================

st.sidebar.subheader("📏 Span Configuration")

# Step 1: Number of spans
num_spans = st.sidebar.number_input(
    "Number of Spans", 
    min_value=1, 
    max_value=10, 
    value=2,
    help="Define any number of continuous spans (1-10)"
)

# Step 2: Individual span lengths
st.sidebar.markdown("**Span Lengths (m)**")
span_lengths = []
span_lengths_display = []

# Dynamic input for each span
for i in range(num_spans):
    default_length = 6.0 if i == 0 else span_lengths_display[-1] if span_lengths_display else 6.0
    L = st.sidebar.number_input(
        f"Span {i+1} (L{i+1})", 
        value=default_length, 
        min_value=1.0, 
        max_value=25.0,
        step=0.5,
        key=f"span_length_{i}", 
        format="%.2f"
    )
    span_lengths.append(L * 1000)  # Convert to mm
    span_lengths_display.append(L)

# Display total length
total_length_m = sum(span_lengths_display)
st.sidebar.info(f"**Total Length:** {total_length_m:.2f} m")

# Step 3: Overlap configuration for continuous purlins
if num_spans > 1:
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Overlap at Interior Supports**")
    
    overlap_enabled = st.sidebar.checkbox(
        "Enable Lapped/Sleeve Connection", 
        value=True,
        help="Overlapping purlins at supports for moment continuity"
    )
    
    if overlap_enabled:
        # Calculate recommended overlap
        max_span = max(span_lengths)  # mm
        section_depth = section.D  # mm
        
        # Recommended: max(2D, L/10)
        overlap_min = max(2 * section_depth, max_span / 10)
        overlap_recommended = max_span / 7  # ~15% of span
        
        st.sidebar.caption(f"📐 Recommended: {overlap_recommended:.0f} mm (L/7)")
        st.sidebar.caption(f"📐 Minimum: {overlap_min:.0f} mm (max of 2D, L/10)")
        
        overlap_length = st.sidebar.number_input(
            "Total Overlap Length (mm)", 
            value=float(round(overlap_recommended / 50) * 50),  # Round to nearest 50
            min_value=100.0, 
            max_value=2000.0, 
            step=50.0,
            help="Total length of purlin overlap at each interior support. "
                 "For example, if purlins extend 750mm past each support on both sides, "
                 "the total overlap is 1500mm. This is typically 1.5-2× the purlin depth."
        )
        
        # Overlap adequacy check
        if overlap_length < overlap_min:
            st.sidebar.warning(f"⚠️ Below minimum ({overlap_min:.0f} mm)")
        elif overlap_length >= overlap_recommended:
            st.sidebar.success(f"✓ Adequate overlap")
        else:
            st.sidebar.info(f"ℹ️ Acceptable (between min and recommended)")
        
        # Number of bolts recommendation
        n_bolts = max(2, int(overlap_length / 300))
        st.sidebar.caption(f"🔩 Suggested: {n_bolts} bolts per overlap")
    else:
        overlap_length = 0.0
        st.sidebar.caption("Simply supported at interior supports")
else:
    overlap_length = 0.0
    st.sidebar.caption("Single span - no overlap required")

# Sag Rod Configuration
st.sidebar.markdown("**Sag Rod Bracing**")
sag_rod_config = st.sidebar.selectbox(
    "Sag Rod Configuration",
    list(SAG_ROD_OPTIONS.keys())
)

# Braced Flange Option (AISI S100 Section I6.4)
st.sidebar.markdown("**Deck Bracing**")
compression_flange_braced = st.sidebar.checkbox(
    "Compression Flange Braced by Deck",
    value=False,
    help="Check if compression flange is continuously braced by through-fastened deck or sheeting (AISI S100-16 Section I6.4). "
         "This prevents lateral-torsional buckling. "
         "Applicable for roof purlins with deck attached to top flange."
)

# Capacity calculation method
custom_R_factor = None
use_table_R = False

if compression_flange_braced:
    capacity_method = st.sidebar.radio(
        "Capacity Method",
        options=["DSM (Recommended)", "AISI Table I6.4.1-1", "Custom R-Factor"],
        index=0,
        help="**DSM (Direct Strength Method)**: Uses calibrated distortional buckling analysis. "
             "Matches CFS software results.\n\n"
             "**AISI Table I6.4.1-1**: Simplified R-factor method (more conservative).\n\n"
             "**Custom R-Factor**: Enter your own R value."
    )
    
    if capacity_method == "AISI Table I6.4.1-1":
        use_table_R = True
    elif capacity_method == "Custom R-Factor":
        custom_R_factor = st.sidebar.number_input(
            "R-Factor",
            value=0.40,
            min_value=0.10,
            max_value=1.00,
            step=0.05,
            help="Enter R-factor from CFS software or other analysis.\n"
                 "Typical values: 0.35-0.45 for small lips, 0.50-0.70 for adequate lips."
        )

# =============================================================================
# LOADING
# =============================================================================

st.sidebar.subheader("📊 Loading (kN/m²)")

purlin_spacing = st.sidebar.number_input(
    "Purlin Spacing (m)", value=1.5, min_value=0.5, max_value=5.0, step=0.1
)

col1, col2 = st.sidebar.columns(2)
with col1:
    DL = st.number_input("Dead Load", value=0.20, min_value=0.0, step=0.05, help="Roofing, insulation, self-weight")
    LL = st.number_input("Live Load", value=0.25, min_value=0.0, step=0.05, help="Maintenance, equipment")
with col2:
    WL_down = st.number_input("Wind (↓ Down)", value=0.0, min_value=0.0, step=0.05, help="Wind pressure (positive down)")
    WL_up = st.number_input("Wind (↑ Uplift)", value=0.0, min_value=0.0, step=0.05, help="Wind suction (positive up)")

# Axial Force Input (Strut Action)
st.sidebar.markdown("**Axial Force (Strut Action)**")
axial_enabled = st.sidebar.checkbox("Include Axial Force", value=False, 
                                    help="Enable for purlins acting as bracing struts")

if axial_enabled:
    col1, col2 = st.sidebar.columns(2)
    with col1:
        axial_force = st.number_input(
            "Axial Force (kN)", 
            value=0.0, 
            step=1.0,
            help="Positive = Compression, Negative = Tension"
        )
    with col2:
        K_factor = st.number_input(
            "K (eff. length)", 
            value=1.0, 
            min_value=0.5, 
            max_value=2.0, 
            step=0.1,
            help="Effective length factor"
        )
    
    is_compression = axial_force >= 0
    st.sidebar.caption(f"{'Compression' if is_compression else 'Tension'}: {abs(axial_force):.1f} kN")
else:
    axial_force = 0.0
    K_factor = 1.0
    is_compression = True

# Deflection limit
deflection_limit_name = st.sidebar.selectbox(
    "Deflection Limit",
    list(DEFLECTION_LIMITS.keys())
)
deflection_limit_ratio = DEFLECTION_LIMITS[deflection_limit_name]

# =============================================================================
# CALCULATE LOADS
# =============================================================================

def calculate_loads(DL, LL, WL_down, WL_up, spacing, design_method, section_weight):
    """
    Calculate load combinations per ASCE 7-16 Section 2.3.1 (LRFD) and 2.4.1 (ASD)
    
    ASCE 7-16 LRFD Combinations (for roof purlins, L = Lr):
    1. 1.4D
    2. 1.2D + 1.6L + 0.5(Lr or S or R)  → 1.2D + 1.6Lr (Lr is roof live)
    3. 1.2D + 1.6Lr + (L or 0.5W)       → 1.2D + 1.6Lr + 0.5W
    4. 1.2D + 1.0W + L + 0.5Lr          → 1.2D + 1.0W + 0.5Lr
    6. 0.9D + 1.0W
    
    IMPORTANT: Wind factor is 1.0 or 0.5, NEVER 1.6!
    Wind can be pressure (down) or suction (up) - handled as SEPARATE cases!
    """
    # Add self-weight to dead load
    sw = section_weight * 9.81 / 1000  # kN/m per purlin
    dl_total = DL * spacing + sw  # kN/m
    
    ll = LL * spacing  # Roof live load (Lr)
    wl_down = WL_down * spacing  # Wind pressure (downward, positive)
    wl_up = WL_up * spacing  # Wind suction (uplift, positive value entered)
    
    combinations = {}
    
    if design_method == "LRFD":
        # =====================================================
        # BASIC COMBINATIONS (no wind)
        # =====================================================
        # Combo 1: 1.4D
        combinations["1.4D"] = {
            "calc": 1.4 * dl_total,
            "is_uplift": False
        }
        
        # Combo 2: 1.2D + 1.6Lr (for roof, L = Lr)
        combinations["1.2D+1.6L"] = {
            "calc": 1.2 * dl_total + 1.6 * ll,
            "is_uplift": False
        }
        
        # =====================================================
        # WIND PRESSURE (DOWN) - Adds to gravity
        # =====================================================
        if wl_down > 0:
            # Combo 3: 1.2D + 1.6Lr + 0.5W
            combinations["1.2D+1.6L+0.5W↓"] = {
                "calc": 1.2 * dl_total + 1.6 * ll + 0.5 * wl_down,
                "is_uplift": False
            }
            
            # Combo 4: 1.2D + 1.0W + 0.5Lr
            combinations["1.2D+1.0W↓+0.5L"] = {
                "calc": 1.2 * dl_total + 1.0 * wl_down + 0.5 * ll,
                "is_uplift": False
            }
        
        # =====================================================
        # WIND SUCTION (UP) - Opposes gravity (UPLIFT)
        # =====================================================
        if wl_up > 0:
            # Combo 4 with wind uplift: 1.2D + 1.0W(up) + 0.5Lr
            # Net could be positive or negative depending on magnitudes
            w_combo4_up = 1.2 * dl_total + 0.5 * ll - 1.0 * wl_up
            combinations["1.2D+0.5L-1.0W↑"] = {
                "calc": w_combo4_up,
                "is_uplift": w_combo4_up < 0
            }
            
            # Combo 6: 0.9D + 1.0W (critical for uplift)
            # 0.9D - 1.0W(up) = net uplift
            w_combo6 = 0.9 * dl_total - 1.0 * wl_up
            combinations["0.9D-1.0W↑"] = {
                "calc": w_combo6,
                "is_uplift": w_combo6 < 0
            }
            
    else:  # ASD - ASCE 7-16 Section 2.4.1
        # Basic ASD combinations
        combinations["D"] = {
            "calc": 1.0 * dl_total,
            "is_uplift": False
        }
        combinations["D+L"] = {
            "calc": 1.0 * dl_total + 1.0 * ll,
            "is_uplift": False
        }
        
        # Wind pressure (down) - ASD uses 0.6W
        if wl_down > 0:
            # D + 0.75(L + 0.6W)
            combinations["D+0.75L+0.45W↓"] = {
                "calc": 1.0 * dl_total + 0.75 * ll + 0.75 * 0.6 * wl_down,
                "is_uplift": False
            }
            # D + 0.6W
            combinations["D+0.6W↓"] = {
                "calc": 1.0 * dl_total + 0.6 * wl_down,
                "is_uplift": False
            }
        
        # Wind suction (up) - UPLIFT
        if wl_up > 0:
            # 0.6D + 0.6W (uplift)
            w_asd_up = 0.6 * dl_total - 0.6 * wl_up
            combinations["0.6D-0.6W↑"] = {
                "calc": w_asd_up,
                "is_uplift": w_asd_up < 0
            }
    
    # Build results dictionary with consistent format
    results = {}
    for name, data in combinations.items():
        results[name] = {
            "w": data["calc"],
            "factors": name,  # Store the combination name
            "D": dl_total, 
            "L": ll, 
            "W_down": wl_down, 
            "W_up": wl_up,
            "is_uplift": data["is_uplift"]
        }
    
    return results

load_combinations = calculate_loads(DL, LL, WL_down, WL_up, purlin_spacing, design_method, section.weight)

# Find controlling load combinations (gravity and uplift separately)
gravity_combos = {k: v for k, v in load_combinations.items() if v["w"] >= 0}
uplift_combos = {k: v for k, v in load_combinations.items() if v["w"] < 0}

# Controlling gravity (max positive w)
if gravity_combos:
    controlling_gravity = max(gravity_combos.items(), key=lambda x: x[1]["w"])
else:
    controlling_gravity = None

# Controlling uplift (max negative w - most severe uplift)
if uplift_combos:
    controlling_uplift = min(uplift_combos.items(), key=lambda x: x[1]["w"])
else:
    controlling_uplift = None

# Primary design load (gravity controls for typical design)
if controlling_gravity:
    w_design = controlling_gravity[1]["w"]
    controlling_combo = controlling_gravity
else:
    w_design = 0.0
    controlling_combo = ("No Load", {"w": 0})

# Uplift design load
if controlling_uplift:
    w_uplift = controlling_uplift[1]["w"]
else:
    w_uplift = 0.0

# =============================================================================
# RUN DESIGN BUTTON
# =============================================================================

st.sidebar.markdown("---")
st.sidebar.subheader("🚀 Run Analysis")

# Summary of inputs
st.sidebar.markdown(f"""
**Design Summary:**
- Section: `{section.name}`
- Spans: {num_spans} × {[f'{L/1000:.1f}m' for L in span_lengths]}
- w = {w_design:.3f} kN/m
""")

run_design = st.sidebar.button("🔄 RUN DESIGN", use_container_width=True, type="primary")

# Initialize session state
if 'design_run' not in st.session_state:
    st.session_state.design_run = False
    st.session_state.results = None

if run_design:
    st.session_state.design_run = True

# =============================================================================
# MAIN CONTENT AREA
# =============================================================================

st.title("🏗️ PurlinDesignPro v3")
st.markdown("**Cold-Formed Steel Purlin Design per AISI S100-16/22**")

if not st.session_state.design_run:
    st.info("👈 Configure design parameters in the sidebar and click **RUN DESIGN** to start.")
    
    # Show input summary
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Section", section.name)
    with col2:
        st.metric("Spans", f"{num_spans}")
    with col3:
        st.metric("Design Load", f"{w_design:.3f} kN/m")
    
    st.stop()

# =============================================================================
# STRUCTURAL ANALYSIS
# =============================================================================

# Calculate lapped section properties if overlap specified
if overlap_length > 0 and num_spans > 1:
    # Determine lap configuration based on section type
    if section.section_type == "Z":
        lap_config = "nested_Z"
    else:
        lap_config = "back_to_back_C"
    
    lapped_section = calculate_lapped_section(section, lap_config)
    I_lap = lapped_section.Ix_lap
    has_lap = True
else:
    lapped_section = None
    I_lap = section.Ix  # Same as single section
    has_lap = False

analyzer = ContinuousBeamAnalyzer(
    span_lengths=span_lengths,
    E=E,
    I=section.Ix,
    overlap_length=overlap_length,
    I_lap=I_lap
)

# Gravity analysis
analysis_result = analyzer.analyze_udl(abs(w_design))

# Uplift analysis (if applicable)
if w_uplift < 0:
    uplift_result = analyzer.analyze_udl(abs(w_uplift))
    has_uplift = True
else:
    uplift_result = None
    has_uplift = False

# Get unbraced length based on sag rod config
max_span = max(span_lengths)
Lb = analyzer.get_unbraced_length(max_span, sag_rod_config)

# Use appropriate Cb (minimum for conservative)
Cb = min(analysis_result.Cb_values) if analysis_result.Cb_values else 1.0

# =============================================================================
# DESIGN CHECKS
# =============================================================================

designer = AISIDesigner(
    section=section,
    Fy=Fy,
    Fu=Fu,
    E=E,
    design_method=design_method,
    compression_flange_braced=compression_flange_braced,
    lip_angle=lip_angle
)

# Determine span type for R-factor
span_type = "simple" if num_spans == 1 else "continuous"

# Maximum reaction for web crippling (use gravity case)
max_reaction = max(analysis_result.reactions) if analysis_result.reactions else analysis_result.V_max

# =============================================================================
# GRAVITY CASE: Top flange in compression (at supports) → BRACED by deck
# =============================================================================
Mu_gravity = max(abs(analysis_result.M_max_positive), abs(analysis_result.M_max_negative))
Vu_gravity = analysis_result.V_max

# Calculate deflection under service loads (unfactored)
service_w = load_combinations["D+L" if design_method == "ASD" else "1.2D+1.6L"]["w"]
service_analyzer = ContinuousBeamAnalyzer(
    span_lengths=span_lengths, E=E, I=section.Ix,
    overlap_length=overlap_length, I_lap=I_lap
)
service_result = service_analyzer.analyze_udl(abs(service_w) / (1.6 if design_method == "LRFD" else 1.0))
delta_service = service_result.delta_max
delta_limit = max_span / deflection_limit_ratio

# Run gravity design check (R-factor applies if braced)
design_results_gravity = designer.design_check(
    Mu=Mu_gravity,
    Vu=Vu_gravity,
    Lb=Lb,
    Cb=Cb,
    delta_calc=delta_service,
    delta_limit=delta_limit,
    span_length=max_span,
    reaction=max_reaction,
    wc_category="EOF",
    bearing_length=90.0,
    span_type=span_type,
    custom_R=custom_R_factor,
    is_uplift_case=False  # Gravity: top flange in compression, braced
)

# =============================================================================
# UPLIFT CASE: Bottom flange in compression (at mid-span) → NOT braced
# =============================================================================
design_results_uplift = None
if has_uplift and uplift_result is not None:
    # For UPLIFT (beam bends upward):
    # - At SUPPORTS: negative moment, bottom in compression, BUT laterally braced
    # - At MID-SPAN: positive moment, bottom in compression, UNBRACED (critical!)
    #
    # CFS checks at mid-span where the unbraced compression flange is critical.
    # We must use the POSITIVE moment (at mid-span) not the maximum at supports.
    
    Mu_uplift = abs(uplift_result.M_max_positive)  # Mid-span moment only!
    Vu_uplift = uplift_result.V_max
    
    # Run uplift design check (DSM applies, no R-factor benefit)
    design_results_uplift = designer.design_check(
        Mu=Mu_uplift,
        Vu=Vu_uplift,
        Lb=Lb,
        Cb=Cb,
        delta_calc=0.0,  # Deflection not critical for uplift
        delta_limit=delta_limit,
        span_length=max_span,
        reaction=max(uplift_result.reactions) if uplift_result.reactions else Vu_uplift,
        wc_category="EOF",
        bearing_length=90.0,
        span_type=span_type,
        custom_R=custom_R_factor,
        is_uplift_case=True  # Uplift: bottom flange in compression, NOT braced
    )

# =============================================================================
# DETERMINE CONTROLLING CASE
# =============================================================================
# Compare flexure ratios to find controlling case
if design_results_uplift is not None:
    if design_results_uplift.flexure_ratio > design_results_gravity.flexure_ratio:
        design_results = design_results_uplift
        controlling_case = "Uplift (0.9D+W)"
        Mu = Mu_uplift
        Vu = Vu_uplift
    else:
        design_results = design_results_gravity
        controlling_case = "Gravity"
        Mu = Mu_gravity
        Vu = Vu_gravity
else:
    design_results = design_results_gravity
    controlling_case = "Gravity"
    Mu = Mu_gravity
    Vu = Vu_gravity

# Get detailed calculation results
Mne, ltb_details = designer.calc_Mne(Lb, Cb)
Mnl, local_details = designer.calc_Mnl(Mne)
Mnd, dist_details = designer.calc_Mnd()
Mn_I64_val, i64_details = designer.calc_Mn_I64(span_type, custom_R_factor) if compression_flange_braced else (None, {})
Vn, shear_details = designer.calc_Vn()
Pn_wc, wc_details = designer.calc_web_crippling()

# DEBUG: Show DSM calibration values
st.sidebar.markdown("---")
st.sidebar.markdown("### 🔧 DSM Debug Info (v3.3)")
# Check sections version
try:
    from sections import SECTIONS_VERSION
    st.sidebar.write(f"**Sections Version:** {SECTIONS_VERSION}")
except ImportError:
    st.sidebar.write(f"**Sections Version:** OLD (missing)")
# Show if r was corrected
if section.r == section.t:
    st.sidebar.write(f"**r = t ✓** (correct)")
else:
    st.sidebar.write(f"**r ≠ t ⚠️** (needs fix)")
st.sidebar.write(f"**Lip Angle** = {lip_angle}°")
st.sidebar.write(f"**Section d_lip** = {section.d} mm")
st.sidebar.write(f"**Section t** = {section.t} mm")
st.sidebar.write(f"**Section r** = {section.r} mm")
st.sidebar.write(f"**Calc d** = {dist_details.get('d', 0):.2f} mm")
st.sidebar.markdown("---")
st.sidebar.write(f"**Fcrd** = {dist_details.get('Fcrd', 0):.2f} MPa")
st.sidebar.write(f"**Fcrd/Fy** = {dist_details.get('Fcrd', 0)/Fy:.4f}")
lip_factor = dist_details.get('lip_angle_factor', 1.0)
st.sidebar.write(f"**Lip Angle Factor** = {lip_factor:.3f}")
st.sidebar.write(f"**Mnd** = {Mnd:.3f} kN·m")
st.sidebar.write(f"**φMnd** = {0.9*Mnd:.3f} kN·m")
st.sidebar.write(f"**d/bo** = {dist_details.get('d', 0)/dist_details.get('bo', 1):.4f}")
st.sidebar.write(f"**ho/bo** = {dist_details.get('ho', 0)/dist_details.get('bo', 1):.4f}")

# =============================================================================
# MAIN DISPLAY AREA
# =============================================================================

st.title("🏗️ PurlinDesignPro v3")
st.markdown("### Cold-Formed Steel Purlin Design per AISI S100-16/22")

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📐 Section & Loads", 
    "📊 Diagrams", 
    "✅ Design Summary",
    "📝 Detailed Calculations"
])

# =============================================================================
# TAB 1: SECTION & LOADS
# =============================================================================

with tab1:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Section Properties")
        fig = draw_section_sketch(section, lip_angle=lip_angle)
        st.pyplot(fig)
    
    with col2:
        st.subheader("Section Data")
        props_df = pd.DataFrame({
            "Property": [
                "Designation", "Type", "Depth D", "Flange B", "Lip d", 
                "Thickness t", "Area A", "Ix", "Iy", "Sx", "Sy",
                "rx", "ry", "J", "Weight"
            ],
            "Value": [
                section.name, section.section_type,
                f"{section.D:.1f}", f"{section.B:.1f}", f"{section.d:.1f}",
                f"{section.t:.1f}", f"{section.A:.0f}",
                f"{section.Ix/1e6:.3f}", f"{section.Iy/1e6:.3f}",
                f"{section.Sx/1e3:.2f}", f"{section.Sy/1e3:.2f}",
                f"{section.rx:.1f}", f"{section.ry:.1f}",
                f"{section.J:.0f}", f"{section.weight:.2f}"
            ],
            "Unit": [
                "-", "-", "mm", "mm", "mm", "mm", "mm²",
                "×10⁶ mm⁴", "×10⁶ mm⁴", "×10³ mm³", "×10³ mm³",
                "mm", "mm", "mm⁴", "kg/m"
            ]
        })
        st.dataframe(props_df, hide_index=True, use_container_width=True)
        
        st.subheader("Material Properties")
        st.markdown(f"""
        - **Grade:** {selected_grade_name} ({material.standard})
        - **Fy:** {Fy} MPa
        - **Fu:** {Fu} MPa
        - **E:** {E} MPa
        """)
    
    # Span Configuration Summary
    st.subheader("Span Configuration")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Span table
        span_data = []
        for i, L in enumerate(span_lengths):
            span_data.append({
                "Span": f"Span {i+1}",
                "Length (m)": f"{L/1000:.2f}",
                "Length (mm)": f"{L:.0f}",
                "Support Left": chr(65 + i),
                "Support Right": chr(65 + i + 1)
            })
        
        span_df = pd.DataFrame(span_data)
        st.dataframe(span_df, hide_index=True, use_container_width=True)
    
    with col2:
        # Configuration summary
        st.markdown("**Configuration:**")
        st.markdown(f"- **Spans:** {num_spans}")
        st.markdown(f"- **Total Length:** {sum(span_lengths)/1000:.2f} m")
        st.markdown(f"- **Max Span:** {max(span_lengths)/1000:.2f} m")
        
        if overlap_length > 0:
            st.markdown(f"- **Overlap:** {overlap_length:.0f} mm")
            st.markdown(f"- **Type:** Lapped Continuous")
        else:
            if num_spans > 1:
                st.markdown(f"- **Type:** Simply Supported at Interior")
            else:
                st.markdown(f"- **Type:** Simply Supported")
        
        st.markdown(f"- **Sag Rods:** {sag_rod_config}")
    
    # Overlap recommendations (if multi-span)
    if num_spans > 1 and overlap_length > 0:
        st.info(f"""
        **Overlap Design Notes:**
        - Minimum recommended: {max(2*section.D, max(span_lengths)/10):.0f} mm (max of 2D, L/10)
        - Selected overlap: {overlap_length:.0f} mm
        - Overlap extends {overlap_length/2:.0f} mm each side of support
        - Ensure adequate bolt capacity in overlap zone
        """)
        
        # Show lapped section properties
        if has_lap and lapped_section:
            st.subheader("Lapped Section Properties (at Interior Supports)")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                **Configuration:** {lapped_section.config.replace('_', ' ').title()}
                
                | Property | Single | Lapped | Ratio |
                |:---------|-------:|-------:|------:|
                | Area A (mm²) | {section.A:.0f} | {lapped_section.A_lap:.0f} | {lapped_section.A_lap/section.A:.2f}× |
                | Ix (×10⁶ mm⁴) | {section.Ix/1e6:.3f} | {lapped_section.Ix_lap/1e6:.3f} | {lapped_section.I_ratio:.2f}× |
                | Sx (×10³ mm³) | {section.Sx/1e3:.2f} | {lapped_section.Sx_lap/1e3:.2f} | {lapped_section.Sx_lap/section.Sx:.2f}× |
                | Weight (kg/m) | {section.weight:.2f} | {lapped_section.weight_lap:.2f} | 2.00× |
                """)
            
            with col2:
                st.markdown(f"""
                **Variable Stiffness Analysis:**
                - Single section I: {section.Ix/1e6:.3f} ×10⁶ mm⁴
                - Lapped section I: {lapped_section.Ix_lap/1e6:.3f} ×10⁶ mm⁴
                - **I ratio: {lapped_section.I_ratio:.2f}×**
                
                **Benefit:**
                - Higher moment capacity at supports
                - Reduced stress at negative moment regions
                - Improved fatigue resistance
                """)
    
    st.subheader("Load Combinations")
    
    # Separate gravity and uplift
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Gravity Load Combinations**")
        gravity_data = []
        for name, data in load_combinations.items():
            if data["w"] >= 0:
                gravity_data.append({
                    "Combination": name,
                    "w (kN/m)": f"{data['w']:.3f}",
                    "Controlling": "✓" if controlling_gravity and name == controlling_gravity[0] else ""
                })
        if gravity_data:
            gravity_df = pd.DataFrame(gravity_data)
            st.dataframe(gravity_df, hide_index=True, use_container_width=True)
        else:
            st.caption("No gravity combinations")
    
    with col2:
        st.markdown("**Uplift Load Combinations**")
        uplift_data = []
        for name, data in load_combinations.items():
            if data["w"] < 0:
                uplift_data.append({
                    "Combination": name,
                    "w (kN/m)": f"{data['w']:.3f}",
                    "Controlling": "✓" if controlling_uplift and name == controlling_uplift[0] else ""
                })
        if uplift_data:
            uplift_df = pd.DataFrame(uplift_data)
            st.dataframe(uplift_df, hide_index=True, use_container_width=True)
        else:
            st.caption("No uplift (enter Wind Uplift value)")
    
    # Summary
    col1, col2 = st.columns(2)
    with col1:
        if controlling_gravity:
            st.success(f"**Gravity:** {controlling_gravity[0]} → w = {w_design:.3f} kN/m ↓")
    with col2:
        if controlling_uplift:
            st.warning(f"**Uplift:** {controlling_uplift[0]} → w = {w_uplift:.3f} kN/m ↑")

# =============================================================================
# TAB 2: DIAGRAMS
# =============================================================================

with tab2:
    # Load case selector
    if has_uplift:
        load_case = st.radio(
            "Select Load Case for Diagrams",
            ["Gravity (↓)", "Uplift (↑)"],
            horizontal=True
        )
        show_uplift = load_case == "Uplift (↑)"
    else:
        show_uplift = False
        st.info("**Showing Gravity Load Case** (Enter Wind Uplift to see uplift diagrams)")
    
    # Select which result to display
    if show_uplift and uplift_result:
        display_result = uplift_result
        display_w = abs(w_uplift)
        load_direction = "↑ UPLIFT"
    else:
        display_result = analysis_result
        display_w = abs(w_design)
        load_direction = "↓ Gravity"
    
    st.subheader(f"Loading Diagram ({load_direction})")
    fig_load = draw_loading_diagram(
        span_lengths=span_lengths,
        w=display_w,
        reactions=display_result.reactions,
        overlap_length=overlap_length,
        sag_rod_config=sag_rod_config
    )
    st.pyplot(fig_load)
    
    if show_uplift:
        st.warning("⚠️ **UPLIFT CASE:** Reactions shown are upward. Check connection capacity for uplift resistance.")
    
    # Show Lb effect on capacity
    st.subheader("Sag Rod Effect on Lateral-Torsional Buckling")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Calculate Mne for different Lb values
        Lb_none = max_span
        Lb_1_mid = max_span / 2
        Lb_2_third = max_span / 3
        
        Mne_none, _ = designer.calc_Mne(Lb_none, Cb)
        Mne_1_mid, _ = designer.calc_Mne(Lb_1_mid, Cb)
        Mne_2_third, _ = designer.calc_Mne(Lb_2_third, Cb)
        
        # Current selection
        current_Lb = Lb
        current_Mne = Mne
        
        lb_data = pd.DataFrame({
            "Configuration": ["No Sag Rod", "1 at Midspan", "2 at Third Points"],
            "Lb (mm)": [f"{Lb_none:.0f}", f"{Lb_1_mid:.0f}", f"{Lb_2_third:.0f}"],
            "Lb (m)": [f"{Lb_none/1000:.2f}", f"{Lb_1_mid/1000:.2f}", f"{Lb_2_third/1000:.2f}"],
            "Mne (kN·m)": [f"{Mne_none:.3f}", f"{Mne_1_mid:.3f}", f"{Mne_2_third:.3f}"],
            "Increase": ["—", f"+{(Mne_1_mid/Mne_none-1)*100:.1f}%", f"+{(Mne_2_third/Mne_none-1)*100:.1f}%"],
            "Selected": ["✓" if sag_rod_config == "None" else "",
                        "✓" if sag_rod_config == "1 at midspan" else "",
                        "✓" if sag_rod_config == "2 at third points" else ""]
        })
        st.dataframe(lb_data, hide_index=True, use_container_width=True)
    
    with col2:
        st.markdown(f"""
        **Current Selection: {sag_rod_config}**
        
        | Parameter | Value |
        |-----------|-------|
        | Unbraced Length, Lb | {Lb:.0f} mm ({Lb/1000:.2f} m) |
        | Cb Factor | {Cb:.2f} |
        | Mne (LTB Capacity) | {Mne:.3f} kN·m |
        
        **Note:** The BMD shape doesn't change with sag rods—they reduce 
        the unbraced length (Lb), which increases the LTB capacity (Mne).
        """)
    
    st.markdown("---")
    
    st.subheader(f"Shear Force & Bending Moment Diagrams ({load_direction})")
    fig_bmd_sfd = draw_bmd_sfd(display_result)
    st.pyplot(fig_bmd_sfd)
    
    if show_uplift:
        st.caption("Note: For uplift, positive moment occurs at supports (top flange in tension), negative moment in span.")
    
    st.subheader("Deflection Diagram")
    fig_defl = draw_deflection(service_result, scale_factor=100)
    st.pyplot(fig_defl)
    
    # Summary of analysis results
    st.subheader("Analysis Results Summary")
    
    if has_uplift:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Gravity Case (↓)**")
            st.metric("Max Positive Moment", f"{analysis_result.M_max_positive:.3f} kN·m")
            st.metric("Max Shear", f"{analysis_result.V_max:.2f} kN")
            st.metric("Max Reaction", f"{max(analysis_result.reactions):.2f} kN")
        with col2:
            st.markdown("**Uplift Case (↑)**")
            st.metric("Max Moment (reversed)", f"{uplift_result.M_max_positive:.3f} kN·m")
            st.metric("Max Shear", f"{uplift_result.V_max:.2f} kN")
            st.metric("Max Uplift Reaction", f"{max(uplift_result.reactions):.2f} kN ↑")
    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Max Positive Moment", f"{analysis_result.M_max_positive:.3f} kN·m")
            st.metric("Max Negative Moment", f"{analysis_result.M_max_negative:.3f} kN·m")
        with col2:
            st.metric("Max Shear", f"{analysis_result.V_max:.2f} kN")
            st.metric("Max Reaction", f"{max(analysis_result.reactions):.2f} kN")
        with col3:
            st.metric("Max Deflection", f"{delta_service:.2f} mm")
            st.metric("L/δ", f"{max_span/delta_service:.0f}" if delta_service > 0.01 else "∞")

# =============================================================================
# TAB 3: DESIGN SUMMARY
# =============================================================================

with tab3:
    st.subheader("Design Check Summary")
    
    # =============================================================================
    # CALCULATE ALL CHECK RESULTS FIRST
    # =============================================================================
    
    # Axial force checks (if enabled)
    axial_ok = True
    interaction_ok = True
    axial_ratio = 0.0
    interaction_ratio = 0.0
    phi_Pn = 0.0
    Pn_axial = 0.0
    axial_details = {}
    interaction_details = {}
    
    if axial_enabled and abs(axial_force) > 0:
        KLx = K_factor * max_span
        KLy = K_factor * Lb
        
        if is_compression:
            Pn_axial, axial_details = designer.calc_Pn_compression(KLx, KLy)
            axial_type = "Compression"
            phi_c = 0.85 if design_method == "LRFD" else 1/1.80
        else:
            Pn_axial, axial_details = designer.calc_Pn_tension()
            axial_type = "Tension"
            phi_c = 0.90 if design_method == "LRFD" else 1/1.67
        
        phi_Pn = phi_c * Pn_axial
        axial_ratio = abs(axial_force) / phi_Pn if phi_Pn > 0 else 999
        axial_ok = axial_ratio <= 1.0
        
        Cm = 0.85
        interaction_ratio, interaction_details = designer.calc_combined_axial_bending(
            Pu=abs(axial_force),
            Mu=Mu,
            phi_Pn=phi_Pn,
            phi_Mn=design_results.phi_Mn,
            Cm=Cm,
            is_compression=is_compression
        )
        interaction_ok = interaction_ratio <= 1.0
    
    # Uplift check results
    uplift_ok = True
    if has_uplift and design_results_uplift is not None:
        uplift_ok = design_results_uplift.flexure_ok
    
    # =============================================================================
    # OVERALL STATUS - NOW INCLUDES ALL CHECKS
    # =============================================================================
    all_checks_ok = (
        design_results.is_adequate and 
        uplift_ok and 
        axial_ok and 
        interaction_ok
    )
    
    # Determine governing check
    check_ratios = [
        ("Flexure (Gravity)", design_results.flexure_ratio),
        ("Shear", design_results.shear_ratio),
        ("Web Crippling", design_results.wc_ratio),
        ("Combined B+V", design_results.combined_ratio),
        ("Deflection", design_results.deflection_ratio),
    ]
    if has_uplift and design_results_uplift is not None:
        check_ratios.append(("Flexure (Uplift)", design_results_uplift.flexure_ratio))
    if axial_enabled and abs(axial_force) > 0:
        check_ratios.append(("Axial", axial_ratio))
        check_ratios.append(("P+M Interaction", interaction_ratio))
    
    governing_check = max(check_ratios, key=lambda x: x[1])
    
    if all_checks_ok:
        st.success("## ✅ SECTION ADEQUATE")
    else:
        st.error("## ❌ SECTION NOT ADEQUATE")
    
    st.markdown(f"**Governing Check:** {governing_check[0]} (Ratio = {governing_check[1]:.3f})")
    
    # Key parameters box
    st.info(f"""
    **Design Parameters:**
    - Section: {section.name} | Material: {selected_grade_name} (Fy = {Fy} MPa)
    - Sag Rods: {sag_rod_config} → **Lb = {Lb:.0f} mm** ({Lb/1000:.2f} m)
    - Spans: {num_spans} | Max Span: {max(span_lengths)/1000:.2f} m | Overlap: {overlap_length:.0f} mm
    """)
    
    # Summary metrics - GRAVITY
    st.markdown("### Gravity Load Case (↓)")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Flexure**")
        st.metric(
            "Mu / φMn",
            f"{design_results.flexure_ratio:.3f}",
            delta="OK" if design_results.flexure_ok else "NG",
            delta_color="normal" if design_results.flexure_ok else "inverse"
        )
        st.caption(f"Mu = {abs(Mu):.3f} kN·m")
        st.caption(f"φMn = {design_results.phi_Mn:.3f} kN·m")
        st.caption(f"Lb = {Lb:.0f} mm")
    
    with col2:
        st.markdown("**Shear**")
        st.metric(
            "Vu / φVn",
            f"{design_results.shear_ratio:.3f}",
            delta="OK" if design_results.shear_ok else "NG",
            delta_color="normal" if design_results.shear_ok else "inverse"
        )
        st.caption(f"Vu = {abs(Vu):.2f} kN")
        st.caption(f"φVn = {design_results.phi_Vn:.2f} kN")
    
    with col3:
        st.markdown("**Deflection**")
        st.metric(
            "δ / δ_allow",
            f"{delta_service/delta_limit:.3f}" if delta_limit > 0 else "N/A",
            delta="OK" if design_results.deflection_ok else "NG",
            delta_color="normal" if design_results.deflection_ok else "inverse"
        )
        st.caption(f"δ = {delta_service:.2f} mm")
        st.caption(f"δ_allow = {delta_limit:.2f} mm")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Combined B+V**")
        st.metric(
            "Interaction",
            f"{design_results.combined_ratio:.3f}",
            delta="OK" if design_results.combined_ok else "NG",
            delta_color="normal" if design_results.combined_ok else "inverse"
        )
    
    with col2:
        st.markdown("**Web Crippling**")
        st.metric(
            "Pu / φPn",
            f"{design_results.wc_ratio:.3f}",
            delta="OK" if design_results.wc_ok else "NG",
            delta_color="normal" if design_results.wc_ok else "inverse"
        )
        st.caption(f"Pu = {design_results.Pu_wc:.2f} kN")
        st.caption(f"φPn = {design_results.phi_Pn_wc:.2f} kN")
    
    # UPLIFT CHECK (if applicable)
    if has_uplift and design_results_uplift is not None:
        st.markdown("---")
        st.markdown("### Uplift Load Case (↑)")
        
        # Use the already-calculated uplift values (correct mid-span moment and Lb)
        Mu_uplift_display = abs(uplift_result.M_max_positive)  # Mid-span moment only!
        Vu_uplift_display = uplift_result.V_max
        R_uplift = max(uplift_result.reactions) if uplift_result.reactions else Vu_uplift_display
        
        # Use the design_results_uplift which was calculated with correct Lb
        phi_Mn_uplift_display = design_results_uplift.phi_Mn
        flexure_ratio_uplift = design_results_uplift.flexure_ratio
        flexure_ok_uplift = design_results_uplift.flexure_ok
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Flexure (Uplift)**")
            st.metric(
                "Mu / φMn",
                f"{flexure_ratio_uplift:.3f}",
                delta="OK" if flexure_ok_uplift else "NG",
                delta_color="normal" if flexure_ok_uplift else "inverse"
            )
            st.caption(f"Mu = {Mu_uplift_display:.3f} kN·m")
            st.caption(f"φMn = {phi_Mn_uplift_display:.3f} kN·m")
            st.caption(f"Lb = {Lb:.0f} mm")
        
        with col2:
            st.markdown("**Shear (Uplift)**")
            shear_ratio_uplift = Vu_uplift_display / design_results.phi_Vn if design_results.phi_Vn > 0 else 999
            st.metric(
                "Vu / φVn",
                f"{shear_ratio_uplift:.3f}",
                delta="OK" if shear_ratio_uplift <= 1.0 else "NG",
                delta_color="normal" if shear_ratio_uplift <= 1.0 else "inverse"
            )
            st.caption(f"Vu = {Vu_uplift_display:.2f} kN")
        
        with col3:
            st.markdown("**Uplift Reaction**")
            st.metric(
                "Max Uplift",
                f"{R_uplift:.2f} kN ↑"
            )
            st.caption("Check connection capacity!")
        
        st.info("""
        ℹ️ **Uplift Design Notes:**
        - Bottom flange in compression during uplift at mid-span
        - Checking mid-span moment (where bottom flange is unbraced)
        - Sag rods provide lateral bracing for LTB check
        """)
    
    # AXIAL FORCE CHECK (if applicable)
    if axial_enabled and abs(axial_force) > 0:
        st.markdown("---")
        st.markdown("### Axial + Bending Interaction (Strut Action)")
        
        # Values already calculated above for overall status
        KLx = K_factor * max_span
        KLy = K_factor * Lb
        axial_type_display = "Compression" if is_compression else "Tension"
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"**Axial ({axial_type_display})**")
            st.metric(
                "Pu / φPn",
                f"{axial_ratio:.3f}",
                delta="OK" if axial_ok else "NG",
                delta_color="normal" if axial_ok else "inverse"
            )
            st.caption(f"Pu = {abs(axial_force):.1f} kN")
            st.caption(f"φPn = {phi_Pn:.1f} kN")
            st.caption(f"Pn = {Pn_axial:.1f} kN")
        
        with col2:
            st.markdown("**Effective Lengths**")
            st.metric("KLx", f"{KLx:.0f} mm")
            st.caption(f"KLx/rx = {KLx/section.rx:.1f}")
            st.metric("KLy", f"{KLy:.0f} mm")
            st.caption(f"KLy/ry = {KLy/section.ry:.1f}")
        
        with col3:
            st.markdown("**P+M Interaction**")
            st.metric(
                "Interaction Ratio",
                f"{interaction_ratio:.3f}",
                delta="OK" if interaction_ok else "NG",
                delta_color="normal" if interaction_ok else "inverse"
            )
            if interaction_details:
                st.caption(f"Eq. {interaction_details.get('equation', 'H1.2')}")
                st.caption(f"Pu/φPn + Mu/φMn = {interaction_details.get('axial_ratio', axial_ratio):.3f} + {interaction_details.get('moment_ratio', 0):.3f}")
        
        # Buckling mode info for compression
        if is_compression and axial_details:
            st.info(f"""
            **Compression Design (AISI S100 Section C4):**
            - Buckling Mode: {axial_details.get('buckling_mode', 'N/A')}
            - Column Curve: {axial_details.get('column_mode', 'N/A')} (λc = {axial_details.get('lambda_c', 0):.2f})
            - Ae/Ag = {axial_details.get('Ae', 0)/axial_details.get('A', 1):.2f}
            """)
        elif not is_compression and axial_details:
            st.info(f"""
            **Tension Design (AISI S100 Section C2):**
            - Governing: {axial_details.get('governing', 'N/A')}
            - Pn (yield) = {axial_details.get('Pn_yield', 0):.1f} kN
            - Pn (rupture) = {axial_details.get('Pn_rupture', 0):.1f} kN
            """)
    
    # Flexural strength breakdown with Lb effect
    st.markdown("---")
    st.subheader("Flexural Strength Components")
    
    st.markdown(f"**Unbraced Length Effect** (Sag Rods: {sag_rod_config})")
    
    flex_df = pd.DataFrame({
        "Limit State": ["Lateral-Torsional Buckling (LTB)", "Local Buckling", "Distortional Buckling"],
        "Mn (kN·m)": [f"{Mne:.3f}", f"{Mnl:.3f}", f"{Mnd:.3f}"],
        "Depends on Lb?": ["✓ Yes (Lb={:.0f}mm)".format(Lb), "No", "No"],
        "Controls": ["✓" if min(Mne, Mnl, Mnd) == Mne else "",
                    "✓" if min(Mne, Mnl, Mnd) == Mnl else "",
                    "✓" if min(Mne, Mnl, Mnd) == Mnd else ""]
    })
    st.dataframe(flex_df, hide_index=True, use_container_width=True)
    
    # Show comparison if LTB controls
    if min(Mne, Mnl, Mnd) == Mne:
        st.warning(f"""
        ⚠️ **LTB Controls!** Consider adding sag rods to increase capacity:
        - Current ({sag_rod_config}): Lb = {Lb/1000:.2f} m → Mne = {Mne:.3f} kN·m
        - With 1 sag rod: Lb = {max_span/2/1000:.2f} m → Mne = {designer.calc_Mne(max_span/2, Cb)[0]:.3f} kN·m
        - With 2 sag rods: Lb = {max_span/3/1000:.2f} m → Mne = {designer.calc_Mne(max_span/3, Cb)[0]:.3f} kN·m
        """)

# =============================================================================
# TAB 4: DETAILED CALCULATIONS
# =============================================================================

with tab4:
    st.subheader("Detailed Design Calculations")
    st.markdown("*Professional calculation documentation with AISI S100-16/22 equation references*")
    
    # LTB Calculation
    with st.expander("🔹 Lateral-Torsional Buckling (Section F2.1)", expanded=False):
        st.markdown(format_flexure_ltb_calc(section, Fy, E, Lb, Cb, ltb_details))
    
    # Local Buckling
    with st.expander("🔹 Local Buckling (Section F3.1)", expanded=False):
        st.markdown(format_local_buckling_calc(section, Fy, E, Mne, local_details))
    
    # Distortional Buckling
    with st.expander("🔹 Distortional Buckling (Section F4.1)", expanded=False):
        st.markdown(format_distortional_buckling_calc(section, Fy, E, dist_details))
    
    # Shear
    with st.expander("🔹 Shear Strength (Section G2)", expanded=False):
        st.markdown(format_shear_calc(section, Fy, E, shear_details))
    
    # Web Crippling
    with st.expander("🔹 Web Crippling (Section G5)", expanded=False):
        st.markdown(format_web_crippling_calc(section, Fy, wc_details))
    
    # Combined Check
    with st.expander("🔹 Combined Bending & Shear (Section H1)", expanded=False):
        st.markdown(format_combined_check(
            Mu, design_results.phi_Mn, Vu, design_results.phi_Vn, 
            design_results.combined_ratio
        ))
    
    # Axial Force Calculations (if enabled)
    if axial_enabled and abs(axial_force) > 0:
        KLx_calc = K_factor * max_span
        KLy_calc = K_factor * Lb
        
        if is_compression:
            Pn_calc, axial_calc_details = designer.calc_Pn_compression(KLx_calc, KLy_calc)
            with st.expander("🔹 Axial Compression (Section C4)", expanded=False):
                st.markdown(format_compression_calc(section, Fy, E, axial_calc_details))
        else:
            Pn_calc, axial_calc_details = designer.calc_Pn_tension()
            with st.expander("🔹 Axial Tension (Section C2)", expanded=False):
                st.markdown(format_tension_calc(section, Fy, Fu, axial_calc_details))
        
        # Combined P+M interaction
        phi_c_calc = 0.85 if (design_method == "LRFD" and is_compression) else 0.90
        if design_method == "ASD":
            phi_c_calc = 1/1.80 if is_compression else 1/1.67
        
        phi_Pn_calc = phi_c_calc * Pn_calc
        _, pm_interaction_details = designer.calc_combined_axial_bending(
            Pu=abs(axial_force),
            Mu=Mu,
            phi_Pn=phi_Pn_calc,
            phi_Mn=design_results.phi_Mn,
            Cm=0.85,
            is_compression=is_compression
        )
        
        with st.expander("🔹 Combined Axial + Bending (Section H1)", expanded=False):
            st.markdown(format_axial_bending_interaction(pm_interaction_details))
    
    # Deflection Check
    with st.expander("🔹 Deflection Check (Serviceability)", expanded=False):
        # Always calculate L_over_delta from actual values
        actual_L_over_delta = max_span / delta_service if delta_service > 0.01 else 9999
        st.markdown(format_deflection_check(
            max_span, delta_service, delta_limit, actual_L_over_delta
        ))
    
    # Final Summary
    with st.expander("📋 Design Summary", expanded=True):
        # Determine overall adequacy including axial checks
        overall_is_adequate = (
            design_results.is_adequate and 
            axial_ok and 
            interaction_ok
        )
        
        # Determine governing check including axial
        all_check_ratios = [
            ("Flexure", design_results.flexure_ratio),
            ("Shear", design_results.shear_ratio),
            ("Web Crippling", design_results.wc_ratio),
            ("Combined B+V", design_results.combined_ratio),
            ("Deflection", design_results.deflection_ratio),
        ]
        if axial_enabled and abs(axial_force) > 0:
            all_check_ratios.append(("Axial", axial_ratio))
            all_check_ratios.append(("P+M Interaction", interaction_ratio))
        
        overall_governing = max(all_check_ratios, key=lambda x: x[1])
        
        summary_results = {
            "Mne": Mne, "Mnl": Mnl, "Mnd": Mnd, "Mn": design_results.Mn,
            "Mu": Mu, "phi_Mn": design_results.phi_Mn, 
            "flexure_ratio": design_results.flexure_ratio, "flexure_ok": design_results.flexure_ok,
            "Vu": Vu, "phi_Vn": design_results.phi_Vn,
            "shear_ratio": design_results.shear_ratio, "shear_ok": design_results.shear_ok,
            "Pu_wc": design_results.Pu_wc, "phi_Pn_wc": design_results.phi_Pn_wc,
            "wc_ratio": design_results.wc_ratio, "wc_ok": design_results.wc_ok,
            "combined_ratio": design_results.combined_ratio, "combined_ok": design_results.combined_ok,
            "delta_calc": delta_service, "delta_limit": delta_limit, "deflection_ok": design_results.deflection_ok,
            "is_adequate": overall_is_adequate,  # Use overall including axial
            "governing_check": f"{overall_governing[0]} (Ratio = {overall_governing[1]:.3f})",
            "ltb_mode": ltb_details.get("mode", "-"),
            "local_mode": local_details.get("mode", "-"),
            "dist_mode": dist_details.get("mode", "-"),
            # Add axial check results
            "axial_enabled": axial_enabled and abs(axial_force) > 0,
            "axial_force": axial_force if axial_enabled else 0,
            "phi_Pn": phi_Pn,
            "axial_ratio": axial_ratio,
            "axial_ok": axial_ok,
            "interaction_ratio": interaction_ratio,
            "interaction_ok": interaction_ok,
            "is_compression": is_compression if axial_enabled else True
        }
        st.markdown(format_summary_table(summary_results))

# =============================================================================
# TAB 5: GENERATE REPORT
# =============================================================================

# Add a 5th tab for report generation
st.markdown("---")
st.subheader("📄 Generate Design Report")

col1, col2 = st.columns([2, 1])

with col1:
    project_name = st.text_input("Project Name", value="Purlin Design Project")
    designer_name = st.text_input("Designer", value="")

with col2:
    report_date = st.date_input("Date", value=datetime.date.today())

if st.button("📥 Generate PDF Report", use_container_width=True, type="primary"):
    with st.spinner("Generating PDF report with diagrams..."):
        from reports import generate_report_figures, generate_pdf_report
        
        # Prepare project info
        project_info = {
            'project_name': project_name,
            'designer': designer_name if designer_name else "N/A",
            'date': report_date.strftime('%Y-%m-%d')
        }
        
        # Prepare material info
        material_info = {
            'Fy': Fy,
            'Fu': Fu,
            'E': E,
            'grade_name': selected_grade_name
        }
        
        # Prepare loads info
        loads_info = {
            'DL': DL,
            'LL': LL,
            'WL_down': WL_down,
            'WL_up': WL_up,
            'spacing': purlin_spacing,
            'design_method': design_method,
            'w_design': w_design,
            'controlling_combo': controlling_combo[0] if controlling_combo else 'N/A',
            'combinations': load_combinations
        }
        
        # Prepare design details
        design_details_full = {
            'Lb': Lb,
            'Cb': Cb,
            'Mne': Mne,
            'Mnl': Mnl,
            'Mnd': Mnd,
            'Mu': Mu,
            'Vu': Vu,
            'delta_service': delta_service,
            'delta_limit': delta_limit,
            'sag_rod_config': sag_rod_config,
            'overlap_length': overlap_length,
            'ltb_details': ltb_details,
            'local_details': local_details,
            'dist_details': dist_details,
            'shear_details': shear_details,
            'wc_details': wc_details,
            # Axial check info
            'axial_enabled': axial_enabled and abs(axial_force) > 0,
            'axial_force': axial_force if axial_enabled else 0,
            'phi_Pn': phi_Pn,
            'axial_ratio': axial_ratio,
            'axial_ok': axial_ok,
            'interaction_ratio': interaction_ratio,
            'interaction_ok': interaction_ok,
            'is_compression': is_compression if axial_enabled else True,
            'overall_is_adequate': (design_results.is_adequate and axial_ok and interaction_ok)
        }
        
        # Generate figures
        figures = generate_report_figures(
            section=section,
            span_lengths=span_lengths,
            w=w_design,
            reactions=analysis_result.reactions,
            analysis_result=analysis_result,
            overlap_length=overlap_length,
            sag_rod_config=sag_rod_config
        )
        
        # Generate PDF report
        pdf_path = f"/tmp/purlin_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        generate_pdf_report(
            project_info=project_info,
            section=section,
            material=material_info,
            spans=span_lengths,
            loads=loads_info,
            analysis_result=analysis_result,
            design_results=design_results,
            design_details=design_details_full,
            figures=figures,
            output_path=pdf_path
        )
        
        # Read PDF for download
        with open(pdf_path, 'rb') as f:
            st.session_state.report_pdf = f.read()
        st.session_state.report_pdf_name = f"purlin_design_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        st.success("✅ PDF Report generated successfully!")

# Download button
if 'report_pdf' in st.session_state:
    st.download_button(
        label="💾 Download PDF Report",
        data=st.session_state.report_pdf,
        file_name=st.session_state.get('report_pdf_name', 'purlin_report.pdf'),
        mime="application/pdf",
        use_container_width=True,
        type="primary"
    )

# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <small>PurlinDesignPro v3.0 | Cold-Formed Steel Design per AISI S100-16/22<br>
    Developed for professional structural engineering use</small>
</div>
""", unsafe_allow_html=True)
