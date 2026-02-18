# PurlinDesignPro v3

## Cold-Formed Steel Purlin Design Application
### Per AISI S100-16/22

---

## Features

- **Z and C Section Support**: Comprehensive database of cold-formed sections with accurate principal axis properties
- **Variable Span Configuration**: Define any number of spans with individual lengths
- **Overlap/Lapped Purlins**: Support for continuous purlins with lap connections
- **Sag Rod Bracing**: Options for no sag rod, 1 at midspan, or 2 at third points
- **Material Grades**: European (EN 10025) and American (ASTM A653/A792) standards
- **LRFD/ASD Design**: Both design methods supported
- **Professional Calculations**: Academic-style documentation with equation references

---

## Module Structure

```
PurlinDesignPro_v3/
├── config.py       # Material grades, safety factors, constants
├── sections.py     # Z and C section databases
├── analysis.py     # Continuous beam analysis (any number of spans)
├── design.py       # AISI S100 design calculations
├── plotting.py     # Section sketches, BMD/SFD diagrams
├── reports.py      # Professional calculation formatting
├── app.py          # Main Streamlit application
└── requirements.txt
```

---

## Installation

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
streamlit run app.py
```

---

## Design Checks (AISI S100-16/22)

1. **Flexural Strength**
   - Lateral-Torsional Buckling (Section F2.1)
   - Local Buckling (Section F3.1)
   - Distortional Buckling (Section F4.1)

2. **Shear Strength** (Section G2)

3. **Web Crippling** (Section G5)

4. **Combined Bending & Shear** (Section H1)

5. **Serviceability** - Deflection limits (L/180, L/240, L/360)

---

## Section Database

### Z-Sections (19 profiles)
- Z100×50×15 to Z300×75×20
- Thickness: 1.2 to 3.0 mm
- Principal axis properties (u-v axes with inclination angle θ)

### C-Sections (17 profiles)
- C100×50×15 to C300×75×20
- Thickness: 1.2 to 3.0 mm
- Shear center location (xo)

### Material Grades

**European (EN 10025):**
- S235, S275, S355, S450

**American (ASTM):**
- A653 Grade 33/40/50/55/80
- A792 Grade 33/40/50/80

---

## Code Reference

This application implements design provisions from:
- AISI S100-16 North American Specification
- AISI S100-22 Addendum
- AISC Design Guide 7 (for Cb factors)

---

## Author

Developed for professional structural engineering use.

---

## License

For educational and professional engineering use.
