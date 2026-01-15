/**
 * EthioBiz Theme Controller
 * Bismillah Ar-Rahman Ar-Rahim
 * 
 * Static theme deployment with pillar-based color switching
 * No external dependencies - all configuration inline
 * 
 * © 2025 EthioBiz | Powered by Biz Technology Solutions
 */

(function () {
    'use strict';

    // ============================================
    // BRAND CONFIGURATION (Static - Inline)
    // ============================================

    const BRAND_CONFIG = {
        // Master Brand
        app_name: "EthioBiz",
        app_tagline: "Uniting Humanity Through Shared Progress",
        app_logo: "/assets/bismillah_ethiobiz/images/ethiobiz_logo.png",

        // Core Colors
        colors: {
            turquoise: "#1FB6AE",
            obsidian: "#0E1A1A",
            ivory: "#F8F6F2",
            gold: "#C9A24D"
        },

        // Five Pillar Definitions
        pillars: [
            {
                id: "tibeb",
                name: "Tibeb",
                tagline: "One Source. Many Rivers.",
                domain: "Soul & Belief",
                routes: ["education", "lms", "tibeb"],
                primary_color: "#C9A24D",
                rgb: "201, 162, 77"
            },
            {
                id: "dagu",
                name: "Dagu",
                tagline: "Learning That Illuminates Life.",
                domain: "Mind & Knowledge",
                routes: ["communication", "website", "desk", "dagu"],
                primary_color: "#2E3A8C",
                rgb: "46, 58, 140"
            },
            {
                id: "magala",
                name: "Magala",
                tagline: "From Seed to Success.",
                domain: "Work & Economy",
                routes: ["selling", "buying", "stock", "crm", "accounting", "assets", "manufacturing", "magala"],
                primary_color: "#2F6B4F",
                rgb: "47, 107, 79"
            },
            {
                id: "walta",
                name: "Walta",
                tagline: "Securing the Self.",
                domain: "Security & Self",
                routes: ["hr", "hrms", "payroll", "projects", "settings", "users", "walta"],
                primary_color: "#0F3557",
                rgb: "15, 53, 87"
            },
            {
                id: "afocha",
                name: "Afocha",
                tagline: "One Human Family.",
                domain: "Community",
                routes: ["non_profit", "quality", "support", "afocha"],
                primary_color: "#B83A3A",
                rgb: "184, 58, 58"
            }
        ],

        // Default (EthioBiz Master Brand)
        default_theme: {
            id: "ethiobiz",
            name: "EthioBiz",
            primary_color: "#1FB6AE",
            rgb: "31, 182, 174"
        },

        // UI Settings
        ui: {
            sidebar_collapsed: true,
            show_greeting: true
        }
    };

    // ============================================
    // THEME ENGINE CLASS
    // ============================================

    class EthioBizTheme {
        constructor() {
            this.config = BRAND_CONFIG;
            this.currentPillar = null;
            this.initialized = false;
        }

        /**
         * Initialize the theme engine
         */
        init() {
            if (this.initialized) return;

            console.log('%c✨ EthioBiz Theme Initializing...', 'color: #1FB6AE; font-weight: bold;');

            // Wait for DOM ready
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', () => this.applyTheme());
            } else {
                this.applyTheme();
            }

            // Listen for route changes (Frappe SPA)
            if (typeof frappe !== 'undefined' && frappe.router) {
                frappe.router.on('change', () => this.handleRouteChange());
            }

            // Fallback: monitor URL changes
            this.setupRouteMonitor();

            this.initialized = true;
        }

        /**
         * Apply the theme based on current route
         */
        applyTheme() {
            try {
                // 1. Replace logo
                this.replaceLogo();
            } catch (e) {
                console.warn('[EthioBiz] Logo replacement failed:', e);
            }

            try {
                // 2. Replace app name
                this.replaceAppName();
            } catch (e) {
                console.warn('[EthioBiz] App name replacement failed:', e);
            }

            try {
                // 3. Apply pillar-based colors
                this.handleRouteChange();
            } catch (e) {
                console.warn('[EthioBiz] Route change handling failed:', e);
            }

            try {
                // 4. Collapse sidebar if configured
                console.log('ui config', this.config.ui)
                if (this.config.ui.sidebar_collapsed) {
                    this.collapseSidebar();
                }

                // 5. Setup Mobile Toggle
                this.setupMobileToggle();

            } catch (e) {
                console.warn('[EthioBiz] Sidebar collapse failed:', e);
            }

            try {
                // 5. Add greeting if on workspace
                if (this.config.ui.show_greeting) {
                    this.addGreeting();
                }
            } catch (e) {
                console.warn('[EthioBiz] Greeting addition failed:', e);
            }

            try {
                // 6. Replace Frappe theme names
                this.replaceThemeLabels();
            } catch (e) {
                console.warn('[EthioBiz] Theme label replacement failed:', e);
            }

            console.log('%c✅ EthioBiz Theme Applied Successfully!', 'color: #1FB6AE; font-weight: bold;');
        }

        /**
         * Replace all logo instances
         */
        replaceLogo() {
            const logoSelectors = [
                '.navbar-brand img',
                '.app-logo',
                'img[src*="frappe-framework-logo"]',
                'img[src*="erpnext-logo"]',
                '.navbar-home img',
                '#navbar-logo'
            ];

            logoSelectors.forEach(selector => {
                document.querySelectorAll(selector).forEach(img => {
                    if (img && img.src !== this.config.app_logo) {
                        img.src = this.config.app_logo;
                        img.alt = this.config.app_name;
                        img.style.maxHeight = '30px';
                        img.style.width = 'auto';
                    }
                });
            });

            // Also set favicon
            this.setFavicon();
        }

        /**
         * Set favicon
         */
        setFavicon() {
            let link = document.querySelector("link[rel*='icon']");
            if (!link) {
                link = document.createElement('link');
                link.rel = 'shortcut icon';
                document.head.appendChild(link);
            }
            link.href = this.config.app_logo;
        }

        /**
         * Replace app name in navbar and titles
         */
        replaceAppName() {
            // Navbar brand text
            const brandTextSelectors = [
                '.navbar-brand',
                '.app-name',
                '#navbar-breadcrumbs .navbar-brand-label'
            ];

            brandTextSelectors.forEach(selector => {
                document.querySelectorAll(selector).forEach(el => {
                    if (el.textContent.includes('ERPNext') || el.textContent.includes('Frappe')) {
                        el.textContent = el.textContent
                            .replace(/ERPNext/g, this.config.app_name)
                            .replace(/Frappe/g, this.config.app_name);
                    }
                });
            });

            // Page title
            if (document.title.includes('ERPNext') || document.title.includes('Frappe')) {
                document.title = document.title
                    .replace(/ERPNext/g, this.config.app_name)
                    .replace(/Frappe/g, this.config.app_name);
            }
        }

        /**
         * Replace Frappe theme labels
         */
        replaceThemeLabels() {
            const replacements = {
                'Frappe Light': 'EthioBiz Light',
                'Timeless Night': 'EthioBiz Dark',
                'Automatic': 'System Default'
            };

            // Find and replace text nodes
            const walker = document.createTreeWalker(
                document.body,
                NodeFilter.SHOW_TEXT,
                null,
                false
            );

            let node;
            while (node = walker.nextNode()) {
                Object.entries(replacements).forEach(([from, to]) => {
                    if (node.textContent.includes(from)) {
                        node.textContent = node.textContent.replace(from, to);
                    }
                });
            }
        }

        /**
         * Handle route changes and apply pillar colors
         */
        handleRouteChange() {
            const route = this.getCurrentRoute();
            const pillar = this.detectPillar(route);

            if (pillar && pillar.id !== this.currentPillar?.id) {
                this.currentPillar = pillar;
                this.applyPillarColors(pillar);
            }

            // Re-apply sidebar collapse on navigation (Desktop Only)
            if (this.config.ui.sidebar_collapsed) {
                this.collapseSidebar();
            }
        }

        /**
         * Get current route from URL
         */
        getCurrentRoute() {
            let route = '';

            // Try Frappe router first
            if (typeof frappe !== 'undefined' && frappe.get_route) {
                route = frappe.get_route().join('/').toLowerCase();
            } else {
                // Fallback to window location
                route = window.location.hash.replace('#', '').toLowerCase();
                if (!route) {
                    route = window.location.pathname.toLowerCase();
                }
            }

            return route;
        }

        /**
         * Detect which pillar matches the current route
         */
        detectPillar(route) {
            for (const pillar of this.config.pillars) {
                for (const routePattern of pillar.routes) {
                    if (route.includes(routePattern.toLowerCase())) {
                        return pillar;
                    }
                }
            }
            return this.config.default_theme;
        }

        /**
         * Apply pillar-specific colors
         */
        applyPillarColors(pillar) {
            console.log(`%c🎨 Applying ${pillar.name} pillar colors...`, `color: ${pillar.primary_color}; font-weight: bold;`);

            // Set data attribute for CSS
            document.body.setAttribute('data-pillar', pillar.id);

            // Inject dynamic CSS variables
            const styleId = 'ethiobiz-pillar-styles';
            let styleEl = document.getElementById(styleId);

            if (!styleEl) {
                styleEl = document.createElement('style');
                styleEl.id = styleId;
                document.head.appendChild(styleEl);
            }

            styleEl.textContent = `
                :root {
                    --primary-color: ${pillar.primary_color} !important;
                    --primary-rgb: ${pillar.rgb} !important;
                    --primary: ${pillar.primary_color} !important;
                    --blue-500: ${pillar.primary_color} !important;
                    --blue-600: ${pillar.primary_color} !important;
                    --btn-primary-bg: ${pillar.primary_color} !important;
                }
                
                .btn-primary,
                .btn-primary-dark,
                [data-action="primary"] {
                    background-color: ${pillar.primary_color} !important;
                    border-color: ${pillar.primary_color} !important;
                }
                
                a:not(.btn) {
                    color: ${pillar.primary_color};
                }
                
                .indicator-pill.blue,
                .indicator-pill.green {
                    background-color: ${pillar.primary_color} !important;
                    color: var(--text-color) !important;
                }
            `;
        }

        /**
         * Collapse sidebar by default (Universal logic)
         */
        collapseSidebar() {
            // Run multiple attempts to ensure it catches (extended for slower loads)
            const attempts = [
                0, 50, 100, 300, 500, 800,
                1000, 1500, 2000, 3000,
                5000, 8000
            ];

            attempts.forEach(delay => {
                setTimeout(() => {
                    try {
                        // Method 1: Frappe Standard API
                        if (typeof frappe !== 'undefined' && frappe.ui && frappe.ui.toolbar && frappe.ui.toolbar.toggle_sidebar) {
                            const sidebar = document.querySelector('.desk-sidebar');
                            // Only collapse if currently visible (not collapsed)
                            if (sidebar && !sidebar.classList.contains('collapsed')) {
                                frappe.ui.toolbar.toggle_sidebar(false); // Pass false to force collapse
                            }
                        }

                        // Method 2: Direct DOM manipulation (Universal - Desktop & Mobile)
                        const sidebars = document.querySelectorAll('.desk-sidebar, .layout-side-section, .list-sidebar');
                        sidebars.forEach(sidebar => {
                            if (!sidebar.classList.contains('collapsed')) {
                                sidebar.classList.add('collapsed');
                            }
                        });

                        // Ensure body doesn't have open class
                        document.body.classList.remove('ethiobiz-sidebar-open');

                    } catch (e) {
                        // Silent fail
                    }
                }, delay);
            });
        }

        /**
         * Setup Mobile Toggle Logic
         */
        setupMobileToggle() {
            // Remove existing listener to prevent duplicates
            $(document).off('click', '.sidebar-toggle-btn, .toggle-sidebar');

            // Add new listener
            $(document).on('click', '.sidebar-toggle-btn, .toggle-sidebar', (e) => {
                // Prevent default Frappe behavior to avoid conflicts
                e.preventDefault();
                e.stopPropagation();

                const isCurrentlyOpen = $('body').hasClass('ethiobiz-sidebar-open');

                if (isCurrentlyOpen) {
                    // CLOSE IT
                    $('body').removeClass('ethiobiz-sidebar-open');
                    $('.desk-sidebar, .layout-side-section, .list-sidebar').removeClass('opened').addClass('collapsed');

                    // Also try Frappe API if available
                    if (typeof frappe !== 'undefined' && frappe.ui && frappe.ui.toolbar && frappe.ui.toolbar.toggle_sidebar) {
                        try { frappe.ui.toolbar.toggle_sidebar(false); } catch (e) { }
                    }

                } else {
                    // OPEN IT
                    $('body').addClass('ethiobiz-sidebar-open');
                    $('.desk-sidebar, .layout-side-section, .list-sidebar').addClass('opened').removeClass('collapsed');

                    // Also try Frappe API if available
                    if (typeof frappe !== 'undefined' && frappe.ui && frappe.ui.toolbar && frappe.ui.toolbar.toggle_sidebar) {
                        try { frappe.ui.toolbar.toggle_sidebar(true); } catch (e) { }
                    }
                }
            });

            // Close when clicking overlay (pseudo-element on body)
            $(document).on('click', 'body.ethiobiz-sidebar-open', (e) => {
                // If clicking outside sidebar (on the overlay which is part of body)
                if (!$(e.target).closest('.desk-sidebar, .layout-side-section, .list-sidebar, .sidebar-toggle-btn, .toggle-sidebar').length) {
                    $('body').removeClass('ethiobiz-sidebar-open');
                    $('.desk-sidebar, .layout-side-section, .list-sidebar').removeClass('opened').addClass('collapsed');
                }
            });
        }

        /**
         * Add greeting on workspace pages
         */
        addGreeting() {
            const workspaceTitle = document.querySelector('.workspace-title, .page-title');
            if (workspaceTitle && !document.querySelector('.ethiobiz-greeting')) {
                const greeting = this.getTimeBasedGreeting();
                const userName = this.getUserName();

                const greetingEl = document.createElement('div');
                greetingEl.className = 'ethiobiz-greeting';
                greetingEl.style.cssText = `
                    font-size: 1rem;
                    color: var(--text-muted);
                    margin-bottom: 8px;
                    font-weight: 400;
                `;
                greetingEl.textContent = `${greeting}${userName ? ', ' + userName : ''} `;

                workspaceTitle.parentNode.insertBefore(greetingEl, workspaceTitle);
            }
        }

        /**
         * Get time-based greeting
         */
        getTimeBasedGreeting() {
            const hour = new Date().getHours();
            if (hour < 12) return 'Good morning';
            if (hour < 17) return 'Good afternoon';
            return 'Good evening';
        }

        /**
         * Get current user's name
         */
        getUserName() {
            if (typeof frappe !== 'undefined' && frappe.session && frappe.session.user_fullname) {
                return frappe.session.user_fullname.split(' ')[0];
            }
            return '';
        }

        /**
         * Setup route monitoring for SPAs
         */
        setupRouteMonitor() {
            let lastUrl = location.href;

            // Check periodically
            setInterval(() => {
                if (location.href !== lastUrl) {
                    lastUrl = location.href;
                    this.handleRouteChange();
                    this.replaceLogo();
                }
            }, 500);

            // Also listen to popstate
            window.addEventListener('popstate', () => {
                this.handleRouteChange();
                this.replaceLogo();
            });
        }
    }

    // ============================================
    // INITIALIZATION
    // ============================================

    // Create global instance
    window.EthioBizTheme = new EthioBizTheme();

    // Auto-init
    window.EthioBizTheme.init();

    // Re-apply on Frappe page-change event
    if (typeof frappe !== 'undefined') {
        $(document).on('page-change', function () {
            window.EthioBizTheme.applyTheme();
        });

        // Also on app ready
        frappe.ready(function () {
            window.EthioBizTheme.applyTheme();
        });
    }

})();
