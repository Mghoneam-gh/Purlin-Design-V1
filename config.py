"""
PurlinDesignPro v3 - Configuration Module
Material properties, safety factors, and constants per AISI S100-16/22
"""

from dataclasses import dataclass
from typing import Dict

# =============================================================================
# MATERIAL GRADES
# =============================================================================

@dataclass
class MaterialGrade:
    """Material grade properties"""
    name: str
    Fy: float  # Yield strength (MPa)
    Fu: float  # Ultimate strength (MPa)
    E: float = 200000.0  # Elastic modulus (MPa)
    G: float = 77200.0   # Shear modulus (MPa)
    nu: float = 0.3      # Poisson's ratio
    standard: str = ""   # Reference standard

# European Grades (EN 10025)
EU_GRADES: Dict[str, MaterialGrade] = {
    "S235": MaterialGrade("S235", 235, 360, standard="EN 10025"),
    "S275": MaterialGrade("S275", 275, 430, standard="EN 10025"),
    "S355": MaterialGrade("S355", 355, 510, standard="EN 10025"),
    "S450": MaterialGrade("S450", 450, 550, standard="EN 10025"),
}

# American Grades (ASTM)
US_GRADES: Dict[str, MaterialGrade] = {
    "A653 Grade 33": MaterialGrade("A653 Gr.33", 228, 311, standard="ASTM A653"),
    "A653 Grade 40": MaterialGrade("A653 Gr.40", 276, 345, standard="ASTM A653"),
    "A653 Grade 50": MaterialGrade("A653 Gr.50", 345, 414, standard="ASTM A653"),
    "A653 Grade 55": MaterialGrade("A653 Gr.55", 380, 450, standard="ASTM A653"),
    "A653 Grade 80": MaterialGrade("A653 Gr.80", 552, 586, standard="ASTM A653"),
    "A792 Grade 33": MaterialGrade("A792 Gr.33", 228, 311, standard="ASTM A792"),
    "A792 Grade 40": MaterialGrade("A792 Gr.40", 276, 345, standard="ASTM A792"),
    "A792 Grade 50": MaterialGrade("A792 Gr.50", 345, 414, standard="ASTM A792"),
    "A792 Grade 80": MaterialGrade("A792 Gr.80", 552, 586, standard="ASTM A792"),
}

# Combined grades dictionary
ALL_GRADES: Dict[str, MaterialGrade] = {**EU_GRADES, **US_GRADES}

# =============================================================================
# SAFETY FACTORS (AISI S100)
# =============================================================================

@dataclass
class SafetyFactors:
    """AISI S100 Safety/Resistance Factors"""
    # LRFD Resistance Factors (φ)
    phi_b: float = 0.90   # Bending
    phi_v: float = 0.95   # Shear
    phi_w: float = 0.85   # Web crippling
    phi_t: float = 0.90   # Tension
    phi_c: float = 0.85   # Compression
    
    # ASD Safety Factors (Ω)
    omega_b: float = 1.67  # Bending
    omega_v: float = 1.60  # Shear
    omega_w: float = 1.80  # Web crippling
    omega_t: float = 1.67  # Tension
    omega_c: float = 1.80  # Compression

LRFD_FACTORS = SafetyFactors()
ASD_FACTORS = SafetyFactors()

# =============================================================================
# LOAD COMBINATIONS
# =============================================================================

LRFD_COMBINATIONS = {
    "1.4D": {"D": 1.4, "L": 0.0, "S": 0.0, "W": 0.0},
    "1.2D+1.6L": {"D": 1.2, "L": 1.6, "S": 0.0, "W": 0.0},
    "1.2D+1.6S": {"D": 1.2, "L": 0.0, "S": 1.6, "W": 0.0},
    "1.2D+1.6S+0.5L": {"D": 1.2, "L": 0.5, "S": 1.6, "W": 0.0},
    "1.2D+1.0W+0.5S": {"D": 1.2, "L": 0.0, "S": 0.5, "W": 1.0},
    "0.9D+1.0W (uplift)": {"D": 0.9, "L": 0.0, "S": 0.0, "W": -1.0},
}

ASD_COMBINATIONS = {
    "D": {"D": 1.0, "L": 0.0, "S": 0.0, "W": 0.0},
    "D+L": {"D": 1.0, "L": 1.0, "S": 0.0, "W": 0.0},
    "D+S": {"D": 1.0, "L": 0.0, "S": 1.0, "W": 0.0},
    "D+0.75L+0.75S": {"D": 1.0, "L": 0.75, "S": 0.75, "W": 0.0},
    "D+0.6W": {"D": 1.0, "L": 0.0, "S": 0.0, "W": 0.6},
    "0.6D+0.6W (uplift)": {"D": 0.6, "L": 0.0, "S": 0.0, "W": -0.6},
}

# =============================================================================
# WEB CRIPPLING COEFFICIENTS (AISI S100 Table G5-3)
# =============================================================================

WEB_CRIPPLING_COEFFICIENTS = {
    # For single web C and Z sections without stiffened flanges
    # Format: (C, CR, CN, Ch, phi_w, omega_w)
    "EOF": {
        "fastened": (4.0, 0.40, 0.60, 0.0, 0.85, 1.80),
        "unfastened": (4.0, 0.40, 0.60, 0.0, 0.85, 1.80),
    },
    "IOF": {
        "fastened": (13.0, 0.32, 0.05, 0.04, 0.80, 1.90),
        "unfastened": (13.0, 0.32, 0.05, 0.04, 0.80, 1.90),
    },
    "ETF": {
        "fastened": (6.5, 0.40, 0.60, 0.0, 0.85, 1.80),
        "unfastened": (6.5, 0.40, 0.60, 0.0, 0.85, 1.80),
    },
    "ITF": {
        "fastened": (20.0, 0.15, 0.05, 0.003, 0.75, 2.00),
        "unfastened": (20.0, 0.15, 0.05, 0.003, 0.75, 2.00),
    },
}

# =============================================================================
# DEFLECTION LIMITS
# =============================================================================

DEFLECTION_LIMITS = {
    "L/180": 180,   # General roof
    "L/240": 240,   # Roof with ceiling
    "L/360": 360,   # Floor or strict
}

# =============================================================================
# SAG ROD CONFIGURATIONS
# =============================================================================

SAG_ROD_OPTIONS = {
    "None": 0,
    "1 at midspan": 1,
    "2 at third points": 2,
}

# =============================================================================
# CONSTANTS
# =============================================================================

PI = 3.141592653589793
STEEL_DENSITY = 7850  # kg/m³
