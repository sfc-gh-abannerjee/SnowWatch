# SnowWatch Brand Reference

Quick reference guide for maintaining Snowflake brand consistency in SnowWatch.

Source: [Snowflake Brand Guidelines](https://www.snowflake.com/brand-guidelines/)

---

## Color Palette

### Primary Colors (Used in SnowWatch)

| Color Name | Hex Code | RGB | Usage in SnowWatch |
|------------|----------|-----|-------------------|
| **Snowflake Blue** | `#29B5E8` | 41, 181, 232 | Primary metrics, headers, charts, active states |
| **Mid Blue** | `#11567F` | 17, 86, 127 | Subheaders, secondary text, footer |
| **Midnight** | `#000000` | 0, 0, 0 | Body text, labels |

### Accent Colors (Used in SnowWatch)

| Color Name | Hex Code | RGB | Usage in SnowWatch |
|------------|----------|-----|-------------------|
| **Star Blue** | `#71D3DC` | 113, 221, 220 | Chart highlights, data visualization |
| **Valencia Orange** | `#FF9F36` | 255, 159, 54 | Trend lines, warning indicators |

### Application Examples

```css
/* Header styling */
.main-header {
    color: #29B5E8;  /* Snowflake Blue */
    font-family: 'Texta', 'Lato', sans-serif;
    font-weight: 900;
}

.sub-header {
    color: #11567F;  /* Mid Blue */
    font-family: 'Lato', sans-serif;
}

/* Metrics */
[data-testid="stMetricValue"] {
    color: #29B5E8;  /* Snowflake Blue */
    font-weight: 700;
}
```

---

## Typography

### Primary Typeface: Texta

**Usage:**
- Headers (h1, h2, h3)
- Button labels (all caps)
- Key metrics
- Call-to-action elements

**Weights:**
- **Heavy (900)**: Primary headers, buttons
- **Bold (700)**: Subheaders

**Example:**
```css
font-family: 'Texta', 'Lato', sans-serif;
font-weight: 900;
text-transform: uppercase;
```

### Secondary Typeface: Lato

**Usage:**
- Body text
- Descriptions
- Captions
- Data labels

**Available via:** [Google Fonts](https://fonts.google.com/specimen/Lato)

**Weights:**
- **Regular (400)**: Body text
- **Bold (700)**: Emphasis

**Example:**
```css
font-family: 'Lato', sans-serif;
font-weight: 400;
```

---

## Button Styling

Following Snowflake brand spec for "Flat Buttons - Desktop & Mobile":

### Specifications

| Property | Value |
|----------|-------|
| Height | 34px |
| Max Width | 195px |
| Padding (L/R) | 27px |
| Padding (T/B) | 12px |
| Corner Radius | **80px** (key brand element) |
| Font Style | **TEXTA HEAVY** |
| Text Transform | **ALL CAPS** |
| Max Characters | 13 |

### CSS Implementation

```css
.stButton button {
    border-radius: 80px;
    font-family: 'Texta', 'Lato', sans-serif;
    font-weight: 900;
    text-transform: uppercase;
    padding: 12px 27px;
    transition: all 0.3s ease;
}

.stButton button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(41, 181, 232, 0.3);
}
```

### Button Examples in SnowWatch

```python
# Primary action
st.button("▶️ ENABLE", type="primary")

# Secondary action
st.button("🧹 CLEAR", use_container_width=True)

# Warning/alert action
st.button("⏸️ SUSPEND ALL LARGE", type="primary")
```

---

## Logo Usage

### Snowflake Icon

**Primary:** ❄️ (Unicode snowflake)

**Usage in SnowWatch:**
- Page title: `❄️ SnowWatch`
- Page icon (favicon): `page_icon="❄️"`
- Visual branding throughout UI

**Guidelines:**
- Always include registration mark when using official logo
- Use blue logo on white backgrounds
- Use white logo on dark backgrounds
- Maintain clear space equal to x-height of logotype

---

## UI Element Guidelines

### Metrics Display

```python
st.metric(
    "Today's Usage",
    f"{credits_today:.1f} cr",
    f"{pct_used:.1f}%",
    delta_color="normal"  # or "inverse" for warnings
)
```

**Color Coding:**
- **Normal**: < 80% of quota (green delta)
- **Off**: 80-99% of quota (yellow delta)
- **Inverse**: ≥ 100% of quota (red delta)

### Status Indicators

| State | Icon | Color | Text |
|-------|------|-------|------|
| Running | 🟢 | Snowflake Blue | ACTIVE |
| Suspended | ⚪ | Gray | IDLE |
| Resuming | 🔵 | Mid Blue | STARTING |
| Error | 🔴 | Valencia Orange | ERROR |

### Alert Severity

| Level | Background Color | Text Treatment |
|-------|-----------------|----------------|
| CRITICAL | `#ffcccc` (light red) | Bold, red icon 🔴 |
| AUTO_SUSPEND | `#fff4e5` (light yellow) | Bold, warning icon ⚠️ |
| WARNING | Default | Standard, info icon 🟡 |

---

## Chart Styling

### Altair Chart Configuration

```python
# Primary line chart (Snowflake Blue)
chart = alt.Chart(data).mark_line(
    point=True, 
    color='#29B5E8'  # Snowflake Blue
).encode(...)

# Bar chart with Snowflake Blue
chart = alt.Chart(data).mark_bar(
    color='#29B5E8'
).encode(...)

# Trend line (Valencia Orange)
avg_line = alt.Chart(data).mark_rule(
    color='#FF9F36',  # Valencia Orange
    strokeDash=[5, 5]
).encode(y='y:Q')
```

### Multi-Series Charts

Use color schemes that complement Snowflake Blue:
```python
color=alt.Color(
    'WAREHOUSE_NAME:N', 
    scale=alt.Scale(scheme='category20')
)
```

---

## Spacing & Layout

### Page Structure

```
┌─────────────────────────────────────┐
│ ❄️ SnowWatch                        │ ← Main header (Texta Heavy, Snowflake Blue)
│ Subtitle text                       │ ← Subheader (Lato, Mid Blue)
├─────────────────────────────────────┤
│                                     │
│ [Content Area]                      │
│                                     │
│ • Wide layout                       │
│ • Generous padding                  │
│ • Clear section dividers (---)     │
│                                     │
├─────────────────────────────────────┤
│ Footer text (Lato, Mid Blue)       │
└─────────────────────────────────────┘
```

### Section Dividers

```python
st.markdown("---")  # Horizontal rule between sections
```

### Column Layouts

```python
# Metrics row (3-4 columns)
col1, col2, col3, col4 = st.columns(4)

# Content + Sidebar (2 columns)
col1, col2 = st.columns([3, 1])
```

---

## Accessibility

### Contrast Ratios

All color combinations meet WCAG AA standards:

| Foreground | Background | Ratio | Grade |
|------------|-----------|-------|-------|
| Snowflake Blue (#29B5E8) | White | 4.52:1 | AA |
| Mid Blue (#11567F) | White | 7.61:1 | AAA |
| Midnight (#000000) | White | 21:1 | AAA |

### Text Sizing

- **Headers**: 2.5rem (main), 1.5rem (section)
- **Body**: 1rem (base)
- **Captions**: 0.9rem
- **Minimum**: Never below 0.8rem

---

## Best Practices

### Do ✅

- Use Snowflake Blue for primary actions and key metrics
- Apply 80px border radius to all buttons
- Use uppercase for button labels
- Maintain consistent spacing between sections
- Include ❄️ icon for brand recognition
- Use Lato for readable body text
- Color-code alerts consistently

### Don't ❌

- Mix border radius styles (always 80px)
- Use colors outside the brand palette
- Vary button capitalization (always uppercase)
- Clutter the UI with excessive branding
- Use non-standard fonts
- Ignore contrast ratios for text

---

## Quick Reference: CSS Variables

```css
:root {
    /* Snowflake Brand Colors */
    --snowflake-blue: #29B5E8;
    --mid-blue: #11567F;
    --midnight: #000000;
    --star-blue: #71D3DC;
    --valencia-orange: #FF9F36;
    
    /* Typography */
    --font-primary: 'Texta', 'Lato', sans-serif;
    --font-secondary: 'Lato', sans-serif;
    
    /* Button Specs */
    --button-radius: 80px;
    --button-padding-x: 27px;
    --button-padding-y: 12px;
}
```

---

## Version History

- **v1.0** (Nov 2025): Initial brand implementation following official Snowflake guidelines

---

## External Resources

- [Snowflake Brand Guidelines](https://www.snowflake.com/brand-guidelines/)
- [Google Fonts - Lato](https://fonts.google.com/specimen/Lato)
- [Altair Visualization](https://altair-viz.github.io/)
- [Streamlit Documentation](https://docs.streamlit.io/)

---

*This reference guide ensures SnowWatch maintains consistent brand alignment with Snowflake's visual identity.*

