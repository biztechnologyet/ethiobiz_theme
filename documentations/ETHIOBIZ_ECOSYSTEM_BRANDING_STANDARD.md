# ETHIOBIZ ECOSYSTEM BRANDING STANDARD
## Technical & Visual Specification V1.0

> **"One Civilization. Many Paths."**

This document establishes the definitive branding, technical implementation, and customization standards for the EthioBiz Ecosystem. It bridges the gap between the **Sacred Ecosystem Philosophy** and the **Frappe/ERPNext Technical Architecture**.

---

## 1. THE FIVE PILLAR ARCHITECTURE

The EthioBiz ecosystem is divided into five distinct pillars, each with a unique visual identity and domain.

| Pillar | Domain | Primary Color | Hex Code | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **MAGALA** | **Work & Economy** | **Earth Green** | `#2F6B4F` | ERP, Commerce, Jobs, Logistics. (Current Default) |
| **TIBEB** | **Soul & Belief** | **Sacred Gold** | `#C9A24D` | Education, Religious Institutions. |
| **DAGU** | **Mind & Knowledge** | **Indigo Blue** | `#2E3A8C` | Learning Management (LMS), News, Research. |
| **WALTA** | **Security & Self** | **Guardian Blue** | `#0F3557` | Security, Identity, Admin. |
| **AFOCHA** | **Community** | **Unity Red** | `#B83A3A` | Social, Charity, Forum. |

### The Master Unifier: Turquoise
*   **Color**: `#1FB6AE`
*   **Usage**: The ONLY color allowed to cross between systems. Used for accents, primary actions, and connection points in *all* apps.

---

## 2. TECHNICAL IMPLEMENTATION (THEME ENGINE)

The **EthioBiz Theme** app (`bismillah_ethiobiz`) is the central engine enforcing these standards. It uses a "Brute Force & Variable" strategy to ensure branding persists over default ERPNext styles.

### 2.1 CSS Architecture (`ethiobiz_theme.css`)
We ignore standard Frappe theming in favor of strict CSS Variable enforcement.

#### Core Variables (System-Wide)
These variables MUST be defined in `:root` and overridden as needed.

```css
:root {
    /* IDENTITY */
    --primary-color: #2F6B4F; /* Sets the Pillar Color */
    
    /* SYSTEM OVERRIDES (Required for Frappe V15) */
    --primary: var(--primary-color) !important;
    --blue-500: var(--primary-color) !important; /* Overrides default buttons */
    
    /* LAYOUT */
    --navbar-bg: #FFFFFF;
    --sidebar-bg: #FFFFFF;
    --body-bg: #F4F5F7;
    
    /* TEXT */
    --sidebar-text-color: #0E1A1A; /* Obsidian Black */
    --navbar-text-color: #0E1A1A;
}
```

### 2.2 JavaScript Logic (`ethiobiz_theme.js`)
The JS engine (`EthioBizTheme` class) handles dynamic asset replacement that CSS cannot reach.

1.  **Logo Replacement**:
    *   **Logic**: Scans `.navbar-brand img`, `.app-logo`, and `img[src*="frappe-framework-logo"]`.
    *   **Source**: Replaces `src` with the **App Logo** defined in *EthioBiz Theme* settings.
    *   **Requirement**: All custom apps must use standard Frappe navbar structure to inherit this fix.

2.  **Label Remediation (Translations)**:
    *   **Problem**: "Frappe Light" / "Timeless Night" labels are hardcoded in Frappe.
    *   **Solution**: 
        *   **Primary**: Server-side `Translation` records (Source: "Frappe Light", Target: "EthioBiz Light").
        *   **Secondary**: `ethiobiz_theme.js` runtime text replacement (Fallback).

---

## 3. CONFIGURATION GUIDELINES

To configure a specific EthioBiz site/app (e.g., configuring a "Tibeb" school site):

1.  **Open 'EthioBiz Theme' DocType**.
2.  **Select Colors**:
    *   **Primary Color**: Set to Pillar Color (e.g., `#C9A24D` for Tibeb).
    *   **Button/Accent**: Set to Pillar Color.
3.  **App Logo**: Upload the specific Pillar Logo.
4.  **Save**: The `ethiobiz_theme.js` engine will automatically propagate these colors to `--primary`, `--blue-500`, and replace the logo.

---

## 4. BRANDING RULES FOR DEVELOPERS

1.  **Never Hardcode Colors**: Use `var(--primary-color)` or `var(--body-bg)`. Never use hex codes in app-specific CSS.
2.  **Respect the Sidebar**: The sidebar is White (`#FFFFFF`) with Black text (`#0E1A1A`) by default. Do not invert this (Dark Sidebar) unless creating a specific "Dark Mode" variant.
3.  **Turquoise is Sacred**: Use `#1FB6AE` *only* for "Call to Action" buttons or critical alerts. It signifies the "Master Brand" intervention.
4.  **Logo Specs**:
    *   **Format**: SVG or PNG (Transparent Background).
    *   **Height**: Max 30px (Navbar constraint).
    *   **Aspect**: Horizontal preferred.

---

## 5. CURRENT DEPLOYMENT STATUS (MAGALA)

**System**: EthioBiz ERP (Magala Pillar)
*   **Primary Color**: **Earth Green** (`#2F6B4F`)
*   **Logo**: Magala / EthioBiz Combined Logo.
*   **Theme**: EthioBiz Light (Renamed from Frappe Light).
*   **Sidebar**: Collapsed by Default (Focus on Workspace).

---

© 2025 EthioBiz Technical Division | bismillah_ethiobiz
