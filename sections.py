"""
PurlinDesignPro v3 - Sections Module
Cold-formed Z and C section databases and property calculations
VERSION: 3.1.1 - Fixed corner radius values
"""

SECTIONS_VERSION = "3.1.1"

from dataclasses import dataclass
from typing import Dict, Optional, Tuple
import math

@dataclass
class ColdFormedSection:
    """Cold-formed steel section properties"""
    name: str
    section_type: str  # "Z" or "C"
    D: float    # Total depth (mm)
    B: float    # Flange width (mm)
    d: float    # Lip depth (mm)
    t: float    # Thickness (mm)
    r: float    # Inside bend radius (mm)
    A: float    # Area (mm²)
    Ix: float   # Major axis moment of inertia (mm⁴)
    Iy: float   # Minor axis moment of inertia (mm⁴)
    Sx: float   # Major axis section modulus (mm³)
    Sy: float   # Minor axis section modulus (mm³)
    rx: float   # Major axis radius of gyration (mm)
    ry: float   # Minor axis radius of gyration (mm)
    J: float    # Torsional constant (mm⁴)
    Cw: float   # Warping constant (mm⁶)
    xo: float   # Shear center x-coordinate (mm) - for C sections
    weight: float  # Weight (kg/m)
    # Principal axis properties for Z-sections
    Iu: Optional[float] = None  # Principal axis u moment of inertia
    Iv: Optional[float] = None  # Principal axis v moment of inertia
    theta: Optional[float] = None  # Inclination angle of principal axis (degrees)

# =============================================================================
# Z-SECTION DATABASE (Metric)
# =============================================================================

Z_SECTIONS: Dict[str, ColdFormedSection] = {
    # Name: D x B x d x t (mm)
    "Z100x50x15x1.2": ColdFormedSection(
        "Z100x50x15x1.2", "Z", 100, 50, 15, 1.2, 3.0,
        A=296, Ix=0.573e6, Iy=0.107e6, Sx=11.46e3, Sy=3.24e3,
        rx=44.0, ry=19.0, J=142, Cw=0.52e9, xo=0, weight=2.32,
        Iu=0.62e6, Iv=0.06e6, theta=18.5
    ),
    "Z100x50x15x1.5": ColdFormedSection(
        "Z100x50x15x1.5", "Z", 100, 50, 15, 1.5, 3.0,
        A=365, Ix=0.696e6, Iy=0.130e6, Sx=13.92e3, Sy=3.94e3,
        rx=43.7, ry=18.9, J=274, Cw=0.63e9, xo=0, weight=2.87,
        Iu=0.75e6, Iv=0.07e6, theta=18.2
    ),
    "Z120x50x15x1.5": ColdFormedSection(
        "Z120x50x15x1.5", "Z", 120, 50, 15, 1.5, 3.0,
        A=395, Ix=1.02e6, Iy=0.138e6, Sx=17.0e3, Sy=4.05e3,
        rx=50.8, ry=18.7, J=296, Cw=0.95e9, xo=0, weight=3.10,
        Iu=1.10e6, Iv=0.06e6, theta=14.8
    ),
    "Z120x50x15x2.0": ColdFormedSection(
        "Z120x50x15x2.0", "Z", 120, 50, 15, 2.0, 4.0,
        A=516, Ix=1.30e6, Iy=0.176e6, Sx=21.7e3, Sy=5.18e3,
        rx=50.2, ry=18.5, J=688, Cw=1.20e9, xo=0, weight=4.05,
        Iu=1.40e6, Iv=0.08e6, theta=14.5
    ),
    "Z140x60x20x1.5": ColdFormedSection(
        "Z140x60x20x1.5", "Z", 140, 60, 20, 1.5, 3.0,
        A=481, Ix=1.69e6, Iy=0.247e6, Sx=24.1e3, Sy=6.02e3,
        rx=59.3, ry=22.7, J=361, Cw=2.10e9, xo=0, weight=3.78,
        Iu=1.83e6, Iv=0.10e6, theta=15.2
    ),
    "Z140x60x20x2.0": ColdFormedSection(
        "Z140x60x20x2.0", "Z", 140, 60, 20, 2.0, 4.0,
        A=628, Ix=2.16e6, Iy=0.316e6, Sx=30.9e3, Sy=7.72e3,
        rx=58.7, ry=22.4, J=838, Cw=2.68e9, xo=0, weight=4.93,
        Iu=2.34e6, Iv=0.14e6, theta=14.8
    ),
    "Z150x60x20x1.5": ColdFormedSection(
        "Z150x60x20x1.5", "Z", 150, 60, 20, 1.5, 3.0,
        A=502, Ix=2.05e6, Iy=0.255e6, Sx=27.3e3, Sy=6.15e3,
        rx=63.9, ry=22.5, J=377, Cw=2.68e9, xo=0, weight=3.94,
        Iu=2.21e6, Iv=0.09e6, theta=13.5
    ),
    "Z150x60x20x2.0": ColdFormedSection(
        "Z150x60x20x2.0", "Z", 150, 60, 20, 2.0, 4.0,
        A=656, Ix=2.62e6, Iy=0.326e6, Sx=34.9e3, Sy=7.88e3,
        rx=63.2, ry=22.3, J=875, Cw=3.42e9, xo=0, weight=5.15,
        Iu=2.83e6, Iv=0.12e6, theta=13.2
    ),
    "Z150x65x20x2.0": ColdFormedSection(
        "Z150x65x20x2.0", "Z", 150, 65, 20, 2.0, 4.0,
        A=688, Ix=2.77e6, Iy=0.405e6, Sx=36.9e3, Sy=9.15e3,
        rx=63.5, ry=24.3, J=917, Cw=3.85e9, xo=0, weight=5.40,
        Iu=3.02e6, Iv=0.16e6, theta=14.5
    ),
    "Z175x60x20x2.0": ColdFormedSection(
        "Z175x60x20x2.0", "Z", 175, 60, 20, 2.0, 4.0,
        A=706, Ix=3.65e6, Iy=0.340e6, Sx=41.7e3, Sy=8.02e3,
        rx=71.9, ry=22.0, J=941, Cw=4.95e9, xo=0, weight=5.54,
        Iu=3.90e6, Iv=0.10e6, theta=10.8
    ),
    "Z175x65x20x2.0": ColdFormedSection(
        "Z175x65x20x2.0", "Z", 175, 65, 20, 2.0, 4.0,
        A=738, Ix=3.86e6, Iy=0.423e6, Sx=44.1e3, Sy=9.38e3,
        rx=72.3, ry=24.0, J=984, Cw=5.55e9, xo=0, weight=5.79,
        Iu=4.15e6, Iv=0.14e6, theta=11.8
    ),
    # Z200x45x12x2 - Properties from CFS Version 11 (A653 SS Grade 50)
    # Smaller flange and lip compared to standard Z200 sections
    "Z200x45x12x2.0": ColdFormedSection(
        "Z200x45x12x2.0", "Z", 200, 45, 12, 2.0, 2.0,
        A=620, Ix=3.40e6, Iy=0.215e6, Sx=34.0e3, Sy=4.10e3,
        rx=74.0, ry=18.6, J=840, Cw=1.7e9, xo=0, weight=4.87,
        Iu=3.55e6, Iv=0.06e6, theta=7.0
    ),
    "Z200x60x20x2.0": ColdFormedSection(
        "Z200x60x20x2.0", "Z", 200, 60, 20, 2.0, 4.0,
        A=756, Ix=4.88e6, Iy=0.352e6, Sx=48.8e3, Sy=8.15e3,
        rx=80.3, ry=21.6, J=1008, Cw=6.72e9, xo=0, weight=5.93,
        Iu=5.15e6, Iv=0.09e6, theta=8.8
    ),
    "Z200x65x20x2.0": ColdFormedSection(
        "Z200x65x20x2.0", "Z", 200, 65, 20, 2.0, 4.0,
        A=788, Ix=5.15e6, Iy=0.438e6, Sx=51.5e3, Sy=9.60e3,
        rx=80.8, ry=23.6, J=1050, Cw=7.50e9, xo=0, weight=6.19,
        Iu=5.48e6, Iv=0.11e6, theta=9.5
    ),
    "Z200x65x20x2.5": ColdFormedSection(
        "Z200x65x20x2.5", "Z", 200, 65, 20, 2.5, 5.0,
        A=968, Ix=6.25e6, Iy=0.535e6, Sx=62.5e3, Sy=11.7e3,
        rx=80.4, ry=23.5, J=2017, Cw=9.10e9, xo=0, weight=7.60,
        Iu=6.66e6, Iv=0.14e6, theta=9.3
    ),
    "Z200x70x20x2.5": ColdFormedSection(
        "Z200x70x20x2.5", "Z", 200, 70, 20, 2.5, 5.0,
        A=1018, Ix=6.60e6, Iy=0.662e6, Sx=66.0e3, Sy=13.5e3,
        rx=80.5, ry=25.5, J=2122, Cw=10.0e9, xo=0, weight=7.99,
        Iu=7.08e6, Iv=0.18e6, theta=10.5
    ),
    # Z250x65x15x2.5 - Small lip section at 45° angle (from CFS validation)
    # Note: CFS uses 45° lip angle, giving lower distortional capacity
    "Z250x65x15x2.5": ColdFormedSection(
        "Z250x65x15x2.5", "Z", 250, 65, 15, 2.5, 2.5,
        A=998, Ix=8.88e6, Iy=0.757e6, Sx=71.0e3, Sy=16.5e3,
        rx=94.3, ry=27.5, J=2080, Cw=14.5e9, xo=0, weight=7.84,
        Iu=9.52e6, Iv=0.13e6, theta=8.5
    ),
    "Z250x70x20x2.5": ColdFormedSection(
        "Z250x70x20x2.5", "Z", 250, 70, 20, 2.5, 5.0,
        A=1143, Ix=11.2e6, Iy=0.705e6, Sx=89.6e3, Sy=14.0e3,
        rx=99.0, ry=24.8, J=2381, Cw=17.0e9, xo=0, weight=8.97,
        Iu=11.75e6, Iv=0.15e6, theta=7.5
    ),
    "Z250x75x20x3.0": ColdFormedSection(
        "Z250x75x20x3.0", "Z", 250, 75, 20, 3.0, 6.0,
        A=1428, Ix=13.9e6, Iy=0.968e6, Sx=111.2e3, Sy=17.8e3,
        rx=98.7, ry=26.0, J=4284, Cw=21.5e9, xo=0, weight=11.21,
        Iu=14.6e6, Iv=0.22e6, theta=8.0
    ),
    "Z300x75x20x2.5": ColdFormedSection(
        "Z300x75x20x2.5", "Z", 300, 75, 20, 2.5, 5.0,
        A=1293, Ix=18.5e6, Iy=0.875e6, Sx=123.3e3, Sy=16.0e3,
        rx=119.6, ry=26.0, J=2694, Cw=30.0e9, xo=0, weight=10.15,
        Iu=19.2e6, Iv=0.18e6, theta=5.8
    ),
    "Z300x75x20x3.0": ColdFormedSection(
        "Z300x75x20x3.0", "Z", 300, 75, 20, 3.0, 6.0,
        A=1530, Ix=21.5e6, Iy=1.02e6, Sx=143.3e3, Sy=18.6e3,
        rx=118.6, ry=25.8, J=4590, Cw=35.0e9, xo=0, weight=12.01,
        Iu=22.35e6, Iv=0.21e6, theta=5.6
    ),
}

# =============================================================================
# C-SECTION DATABASE (Metric)
# =============================================================================

C_SECTIONS: Dict[str, ColdFormedSection] = {
    "C100x50x15x1.2": ColdFormedSection(
        "C100x50x15x1.2", "C", 100, 50, 15, 1.2, 3.0,
        A=296, Ix=0.573e6, Iy=0.134e6, Sx=11.46e3, Sy=4.28e3,
        rx=44.0, ry=21.3, J=142, Cw=0.68e9, xo=32.5, weight=2.32
    ),
    "C100x50x15x1.5": ColdFormedSection(
        "C100x50x15x1.5", "C", 100, 50, 15, 1.5, 3.0,
        A=365, Ix=0.696e6, Iy=0.163e6, Sx=13.92e3, Sy=5.19e3,
        rx=43.7, ry=21.1, J=274, Cw=0.82e9, xo=32.0, weight=2.87
    ),
    "C120x50x15x1.5": ColdFormedSection(
        "C120x50x15x1.5", "C", 120, 50, 15, 1.5, 3.0,
        A=395, Ix=1.02e6, Iy=0.171e6, Sx=17.0e3, Sy=5.38e3,
        rx=50.8, ry=20.8, J=296, Cw=1.22e9, xo=30.5, weight=3.10
    ),
    "C120x50x15x2.0": ColdFormedSection(
        "C120x50x15x2.0", "C", 120, 50, 15, 2.0, 4.0,
        A=516, Ix=1.30e6, Iy=0.218e6, Sx=21.7e3, Sy=6.89e3,
        rx=50.2, ry=20.6, J=688, Cw=1.54e9, xo=30.0, weight=4.05
    ),
    "C140x60x20x1.5": ColdFormedSection(
        "C140x60x20x1.5", "C", 140, 60, 20, 1.5, 3.0,
        A=481, Ix=1.69e6, Iy=0.318e6, Sx=24.1e3, Sy=8.15e3,
        rx=59.3, ry=25.7, J=361, Cw=2.72e9, xo=38.0, weight=3.78
    ),
    "C140x60x20x2.0": ColdFormedSection(
        "C140x60x20x2.0", "C", 140, 60, 20, 2.0, 4.0,
        A=628, Ix=2.16e6, Iy=0.407e6, Sx=30.9e3, Sy=10.4e3,
        rx=58.7, ry=25.5, J=838, Cw=3.48e9, xo=37.5, weight=4.93
    ),
    "C150x60x20x1.5": ColdFormedSection(
        "C150x60x20x1.5", "C", 150, 60, 20, 1.5, 3.0,
        A=502, Ix=2.05e6, Iy=0.328e6, Sx=27.3e3, Sy=8.35e3,
        rx=63.9, ry=25.6, J=377, Cw=3.45e9, xo=37.5, weight=3.94
    ),
    "C150x60x20x2.0": ColdFormedSection(
        "C150x60x20x2.0", "C", 150, 60, 20, 2.0, 4.0,
        A=656, Ix=2.62e6, Iy=0.420e6, Sx=34.9e3, Sy=10.7e3,
        rx=63.2, ry=25.3, J=875, Cw=4.40e9, xo=37.0, weight=5.15
    ),
    "C175x65x20x2.0": ColdFormedSection(
        "C175x65x20x2.0", "C", 175, 65, 20, 2.0, 4.0,
        A=738, Ix=3.86e6, Iy=0.540e6, Sx=44.1e3, Sy=12.5e3,
        rx=72.3, ry=27.1, J=984, Cw=7.10e9, xo=40.5, weight=5.79
    ),
    "C200x60x20x2.0": ColdFormedSection(
        "C200x60x20x2.0", "C", 200, 60, 20, 2.0, 4.0,
        A=756, Ix=4.88e6, Iy=0.448e6, Sx=48.8e3, Sy=10.9e3,
        rx=80.3, ry=24.3, J=1008, Cw=8.52e9, xo=36.5, weight=5.93
    ),
    "C200x65x20x2.0": ColdFormedSection(
        "C200x65x20x2.0", "C", 200, 65, 20, 2.0, 4.0,
        A=788, Ix=5.15e6, Iy=0.558e6, Sx=51.5e3, Sy=12.8e3,
        rx=80.8, ry=26.6, J=1050, Cw=9.55e9, xo=39.5, weight=6.19
    ),
    "C200x65x20x2.5": ColdFormedSection(
        "C200x65x20x2.5", "C", 200, 65, 20, 2.5, 5.0,
        A=968, Ix=6.25e6, Iy=0.682e6, Sx=62.5e3, Sy=15.6e3,
        rx=80.4, ry=26.5, J=2017, Cw=11.6e9, xo=39.0, weight=7.60
    ),
    "C200x75x20x2.5": ColdFormedSection(
        "C200x75x20x2.5", "C", 200, 75, 20, 2.5, 5.0,
        A=1068, Ix=6.85e6, Iy=0.962e6, Sx=68.5e3, Sy=19.5e3,
        rx=80.1, ry=30.0, J=2225, Cw=13.8e9, xo=44.5, weight=8.38
    ),
    "C250x75x20x2.5": ColdFormedSection(
        "C250x75x20x2.5", "C", 250, 75, 20, 2.5, 5.0,
        A=1193, Ix=11.8e6, Iy=1.02e6, Sx=94.4e3, Sy=20.0e3,
        rx=99.5, ry=29.3, J=2485, Cw=22.5e9, xo=43.5, weight=9.37
    ),
    "C250x75x20x3.0": ColdFormedSection(
        "C250x75x20x3.0", "C", 250, 75, 20, 3.0, 6.0,
        A=1410, Ix=13.8e6, Iy=1.19e6, Sx=110.4e3, Sy=23.4e3,
        rx=98.9, ry=29.0, J=4230, Cw=26.2e9, xo=43.0, weight=11.07
    ),
    "C300x75x20x2.5": ColdFormedSection(
        "C300x75x20x2.5", "C", 300, 75, 20, 2.5, 5.0,
        A=1318, Ix=19.3e6, Iy=1.08e6, Sx=128.7e3, Sy=21.0e3,
        rx=121.0, ry=28.6, J=2744, Cw=38.5e9, xo=42.0, weight=10.34
    ),
    "C300x75x20x3.0": ColdFormedSection(
        "C300x75x20x3.0", "C", 300, 75, 20, 3.0, 6.0,
        A=1560, Ix=22.5e6, Iy=1.26e6, Sx=150.0e3, Sy=24.5e3,
        rx=120.1, ry=28.4, J=4680, Cw=44.8e9, xo=41.5, weight=12.25
    ),
}

# =============================================================================
# COMBINED SECTION DATABASE
# =============================================================================

ALL_SECTIONS: Dict[str, ColdFormedSection] = {**Z_SECTIONS, **C_SECTIONS}


def calculate_custom_section(
    section_type: str, D: float, B: float, d: float, t: float, r: float = None
) -> ColdFormedSection:
    """
    Calculate properties for custom Z or C section
    Using centerline model approximations
    
    Args:
        section_type: "Z" or "C"
        D: Total depth (mm)
        B: Flange width (mm)
        d: Lip depth (mm)
        t: Thickness (mm)
        r: Inside bend radius (mm), default = 2*t
    """
    if r is None:
        r = 2 * t
    
    # Centerline dimensions
    h = D - t  # Web height (centerline)
    b = B - t/2  # Flange width (centerline)
    c = d - t/2  # Lip length (centerline)
    
    # Area
    A = t * (h + 2*b + 2*c)
    
    # Centroid (from bottom)
    y_bar = D / 2  # Symmetric about mid-height
    
    # Moment of inertia about x-axis (major)
    Ix = (t * h**3 / 12 + 
          2 * b * t**3 / 12 + 2 * b * t * (D/2 - t/2)**2 +
          2 * t * c**3 / 12 + 2 * c * t * (D/2 - c/2)**2)
    
    # Moment of inertia about y-axis (minor)
    if section_type == "C":
        # C-section: flanges on one side
        x_bar = (2*b*t*(b/2) + 2*c*t*b) / A  # Approximate centroid
        Iy = (h * t**3 / 12 + 
              2 * t * b**3 / 12 + 2 * b * t * (b/2 - x_bar)**2 +
              2 * c * t**3 / 12 + 2 * c * t * (b - x_bar)**2)
        xo = x_bar  # Shear center offset
    else:
        # Z-section: point-symmetric
        Iy = (h * t**3 / 12 + 
              2 * t * b**3 / 12 + 
              2 * c * t**3 / 12)
        xo = 0  # Shear center at centroid for point-symmetric
    
    # Section moduli
    Sx = Ix / (D / 2)
    Sy = Iy / (B / 2) if section_type == "C" else Iy / B
    
    # Radii of gyration
    rx = math.sqrt(Ix / A)
    ry = math.sqrt(Iy / A)
    
    # Torsional constant (thin-walled open section)
    J = (h + 2*b + 2*c) * t**3 / 3
    
    # Warping constant (approximate)
    if section_type == "C":
        Cw = (h**2 * b**3 * t / 12) * (3*b + 2*h) / (6*b + h)
    else:
        # Z-section warping constant
        Cw = (t * b**3 * h**2 / 12) * (2*b + h) / (3*b + h)
    
    # Weight
    weight = A * 7.85e-6  # kg/mm * 1000mm/m = kg/m
    
    # Principal axes for Z-section
    if section_type == "Z":
        # Product of inertia
        Ixy = 2 * b * t * (b/2) * (D/2 - t/2)  # Approximate
        # Principal angle
        theta = 0.5 * math.atan2(2 * Ixy, (Ix - Iy)) * 180 / math.pi
        # Principal moments
        Iu = (Ix + Iy) / 2 + math.sqrt(((Ix - Iy) / 2)**2 + Ixy**2)
        Iv = (Ix + Iy) / 2 - math.sqrt(((Ix - Iy) / 2)**2 + Ixy**2)
    else:
        Iu, Iv, theta = None, None, None
    
    name = f"{section_type}{int(D)}x{int(B)}x{int(d)}x{t:.1f}"
    
    return ColdFormedSection(
        name=name,
        section_type=section_type,
        D=D, B=B, d=d, t=t, r=r,
        A=A, Ix=Ix, Iy=Iy, Sx=Sx, Sy=Sy,
        rx=rx, ry=ry, J=J, Cw=Cw, xo=xo,
        weight=weight,
        Iu=Iu, Iv=Iv, theta=theta
    )


def get_section(name: str) -> Optional[ColdFormedSection]:
    """Get section by name from database"""
    return ALL_SECTIONS.get(name)


def get_sections_by_type(section_type: str) -> Dict[str, ColdFormedSection]:
    """Get all sections of a given type ('Z' or 'C')"""
    if section_type == "Z":
        return Z_SECTIONS
    elif section_type == "C":
        return C_SECTIONS
    else:
        return ALL_SECTIONS


@dataclass
class LappedSectionProperties:
    """Properties of two lapped/nested purlin sections"""
    name: str
    config: str  # "nested_Z", "back_to_back_C", "face_to_face_C"
    
    # Single section reference
    single_section: ColdFormedSection
    
    # Combined properties
    A_lap: float      # mm² - combined area
    Ix_lap: float     # mm⁴ - combined moment of inertia
    Iy_lap: float     # mm⁴ - combined Iy
    Sx_lap: float     # mm³ - combined section modulus
    Sy_lap: float     # mm³ - combined Sy
    rx_lap: float     # mm - radius of gyration
    ry_lap: float     # mm
    J_lap: float      # mm⁴ - torsional constant
    weight_lap: float # kg/m - combined weight
    
    # Ratio for analysis
    I_ratio: float    # Ix_lap / Ix_single
    
    # Centroid offset (for calculating combined I)
    d_offset: float   # mm - distance between centroids


def calculate_lapped_section(
    section: ColdFormedSection,
    lap_config: str = "nested_Z"
) -> LappedSectionProperties:
    """
    Calculate combined properties for two lapped purlin sections
    
    Configurations:
    - "nested_Z": Two Z-purlins nested (one flipped), lips interlocking
    - "back_to_back_C": Two C-purlins back-to-back (webs touching)
    - "face_to_face_C": Two C-purlins face-to-face (flanges touching)
    - "stacked": Two sections stacked vertically (one on top of other)
    
    Args:
        section: Single section properties
        lap_config: Configuration type
    
    Returns:
        LappedSectionProperties with combined values
    """
    D = section.D
    B = section.B
    t = section.t
    d = section.d
    
    A_single = section.A
    Ix_single = section.Ix
    Iy_single = section.Iy
    
    if lap_config == "nested_Z":
        # Two Z-purlins nested with one flipped
        # The sections nest together with small gap
        # Centroid offset is approximately the thickness
        d_offset = t  # Small offset due to nesting
        
        # Combined area
        A_lap = 2 * A_single
        
        # Combined Ix using parallel axis theorem
        # Ix_lap = 2*Ix + 2*A*d² (conservative - assumes no composite action)
        # For nested Z, the sections are close to the same centroid
        Ix_lap = 2 * Ix_single + 2 * A_single * (d_offset/2)**2
        
        # Combined Iy - sections are at same y-location
        Iy_lap = 2 * Iy_single
        
    elif lap_config == "back_to_back_C":
        # Two C-purlins with webs touching (back-to-back)
        # Creates a symmetric I-like section
        d_offset = 0  # Webs touching, same centroid
        
        A_lap = 2 * A_single
        
        # Ix is simply doubled (same neutral axis)
        Ix_lap = 2 * Ix_single
        
        # Iy needs parallel axis theorem - flanges are offset by web thickness
        # Each section's y-centroid is at xo from the web
        Iy_lap = 2 * Iy_single + 2 * A_single * (section.xo)**2
        
    elif lap_config == "face_to_face_C":
        # Two C-purlins facing each other (flanges/lips touching)
        # Creates a box-like configuration
        d_offset = 0
        
        A_lap = 2 * A_single
        Ix_lap = 2 * Ix_single
        
        # Iy - flanges are separated by approximately 2*B
        separation = 2 * B - 2 * t  # Gap between webs
        Iy_lap = 2 * Iy_single + 2 * A_single * (separation/2)**2
        
    elif lap_config == "stacked":
        # Two sections stacked vertically (one on top of other)
        # This creates a deeper combined section
        d_offset = D  # Full depth separation
        
        A_lap = 2 * A_single
        
        # Ix with parallel axis - each section is D/2 from combined centroid
        Ix_lap = 2 * Ix_single + 2 * A_single * (D/2)**2
        
        # Iy is simply doubled
        Iy_lap = 2 * Iy_single
        
    else:
        # Default: simple doubling (conservative)
        d_offset = t
        A_lap = 2 * A_single
        Ix_lap = 2 * Ix_single
        Iy_lap = 2 * Iy_single
    
    # Calculate derived properties
    Sx_lap = Ix_lap / (D/2 + d_offset/2) if d_offset > 0 else 2 * section.Sx
    Sy_lap = Iy_lap / B  # Approximate
    
    rx_lap = (Ix_lap / A_lap) ** 0.5
    ry_lap = (Iy_lap / A_lap) ** 0.5
    
    # Torsional constant - approximately doubled for two sections
    J_lap = 2 * section.J
    
    # Weight
    weight_lap = 2 * section.weight
    
    # Ratio of lapped to single I
    I_ratio = Ix_lap / Ix_single
    
    return LappedSectionProperties(
        name=f"{section.name} (Lapped - {lap_config})",
        config=lap_config,
        single_section=section,
        A_lap=A_lap,
        Ix_lap=Ix_lap,
        Iy_lap=Iy_lap,
        Sx_lap=Sx_lap,
        Sy_lap=Sy_lap,
        rx_lap=rx_lap,
        ry_lap=ry_lap,
        J_lap=J_lap,
        weight_lap=weight_lap,
        I_ratio=I_ratio,
        d_offset=d_offset
    )
