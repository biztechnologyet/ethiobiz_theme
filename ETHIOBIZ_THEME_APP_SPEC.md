# EthioBiz Theme App Specification

**App Name**: `bismillah_ethiobiz`  
**Module**: `EthioBiz Theme`  
**Version**: 1.0.0 (InSha'Allah)  
**Purpose**: To provide a unified, premium, and dynamic branding overlay for the EthioBiz ERPNext platform, supporting multi-brand "Pillars" and deep UI customization without modifying core Frappe code.

---

## 1. Core Architecture

The app functions as a "Theme Overlay" that injects logic at three levels:
1.  **Server-Side (`hooks.py`)**: Injects CSS/JS assets into *every* page load (Desk and Web).
2.  **Database Level (DocTypes)**: Stores configuration and branding rules.
3.  **Client-Side (`ethiobiz_theme.js`)**: Dynamically applies styles, handles navigation logic, and manipulates the DOM for "Pillar" switching.

### Key Components

-   **`hooks.py`**:
    -   `app_include_css`: `/assets/bismillah_ethiobiz/css/ethiobiz_theme.css`
    -   `app_include_js`: `/assets/bismillah_ethiobiz/js/ethiobiz_theme.js`
    -   Ensures assets are loaded globally.

-   **CSS Variables**:
    -   The app relies heavily on overriding standard Frappe CSS Variables (`--primary-color`, `--text-color`, etc.) rather than hardcoded styles.
    -   This ensures compatibility with Dark Mode and future Frappe updates.

---

## 2. Feature Definitions

### A. Dynamic Global Branding
*   **Requirement**: The entire system must reflect the "EthioBiz" brand identity by default.
*   **Implementation**:
    -   **Primary Color**: Configurable via `EthioBiz Theme` settings. Defaults to Magala Green (`#2F6B4F`).
    -   **Logo & Favicon**: Dynamically replaced via JS and CSS injection.
    -   **Login Page**: Custom login background and layout settings.
    -   **Platform Name**: Renames "ERPNext" or "Frappe" to "EthioBiz" in the UI (Navbar, Page Titles).

### B. Brand Pillars (Multi-Tenancy Branding)
*   **Requirement**: Different functional areas (Workspaces) must feel like distinct sub-products (e.g., "Tibeb" for Creative, "Dagu" for Communication).
*   **Implementation**:
    -   **`EthioBiz Pillar Settings` (Child DocType)**:
        -   **Pillar Name**: e.g., "Dagu".
        -   **Workspaces**: Comma-separated list of workspaces (e.g., `CRM, Communication`).
        -   **Primary Color**: Unique color for this pillar (e.g., Orange).
    -   **Routing Logic**:
        -   `ethiobiz_theme.js` listens to route changes (`frappe.router`).
        -   On navigation, it checks if the current route matches a Pillar's workspace.
        -   If matched, it *instantly* injects a precise CSS override block (`#ethiobiz-nuclear-css`) to change buttons, links, and accents to the Pillar's color.

### C. Sidebar Management
*   **Requirement**: Maximize screen real estate for complex views (GIS, Grids).
*   **Implementation**:
    -   **Default Collapse**: A setting in `EthioBiz Theme` (`hide_sidebar`) forces the standard Frappe sidebar to collapse on load.
    -   **JS Logic**: Checks user preference vs. global setting and toggles the sidebar class `collapsed` programmatically.

### D. Real-Time Updates
*   **Requirement**: Admins should see changes immediately without clearing redis cache manually.
*   **Implementation**:
    -   **`on_update` Hook**: When `EthioBiz Theme` is saved, Python publishes `frappe.publish_realtime("ethiobiz_theme_updated")`.
    -   **Client Listener**: Active browser sessions receive this event and re-run `applyTheme()` instantly.

---

## 3. Data Structures (DocTypes)

### `EthioBiz Theme` (Single)
The central control panel.
-   **Branding**: `app_name`, `app_logo`, `favicon`, `primary_color`.
-   **Login**: `login_bg_image`, `login_btn_color`, `login_style`.
-   **Pillars**: Table field linking to `EthioBiz Pillar Settings`.
-   **Advanced**: `custom_css`, `hide_sidebar`.

### `EthioBiz Pillar Settings` (Child Table)
Defines the rules for sub-brands.
-   `pillar_name` (Data)
-   `workspaces` (Small Text) - Triggers.
-   `primary_color` (Color)
-   `pillar_logo` (Image) - Optional override.

---

## 4. Deployment Workflow

Since the app modifies the database schema (DocTypes) and static assets, deployment requires specific steps on the Dockerized server.

**Standard Procedure**:
1.  **File Sync**: Upload modified Python/JS/JSON files to the app directory in the container.
2.  **Registration**: Ensure `bismillah_ethiobiz` is in `sites/ethiobiz.et/site_config.json` -> `installed_apps`.
    -   *Why?* If missing, `bench migrate` ignores the app's DocTypes.
3.  **Migration**: Run `bench --site ethiobiz.et migrate` to sync JSON DocTypes to MariaDB tables.
4.  **Restart**: Run `bench restart` to reload Python code (`hooks.py`).
5.  **Cache Clear**: Run `bench --site ethiobiz.et clear-cache`.

**Emergency/Direct Deployment**:
Use the `deploy_theme_fix.py` script which automates the SSH connection, `site_config.json` patching, and migration loop.

---

## 5. Technical Constraints & Rules
-   **No Core Edits**: Never modify files in `apps/frappe` or `apps/erpnext`. All logic must live in `apps/bismillah_ethiobiz`.
-   **CSS Specificity**: Use `!important` sparingly, but necessary for overriding Frappe's utility classes. Prefer CSS Variables (`--primary`) where possible.
-   **Mobile Responsiveness**: Pillar logic runs on mobile routes; verify route parsing handles mobile URL structures.

---
**Verified Implementation Status**:
- [x] Global Branding
- [x] Pillar Logic
- [x] Sidebar Collapse
- [x] Deployment Script
