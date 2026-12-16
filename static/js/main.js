(() => {
    "use strict";

    const $ = (selector, root = document) => root.querySelector(selector);
    const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    document.addEventListener("DOMContentLoaded", () => {
        /* 1. Navbar background + back-to-top button */
        const navbar = $("#mainNav");
        const backToTop = $("#backToTop");

        function onScroll() {
            const y = window.scrollY;
            if (navbar) navbar.classList.toggle("scrolled", y > 50);
            if (backToTop) backToTop.classList.toggle("visible", y > 400);
        }
        window.addEventListener("scroll", onScroll, { passive: true });
        onScroll();

        if (backToTop) {
            backToTop.addEventListener("click", () =>
                window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" })
            );
        }

        /* 2. Close the mobile menu after choosing a link */
        const navMenu = $("#navMenu");
        if (navMenu) {
            $$(".nav-link:not(.dropdown-toggle), .dropdown-item, .btn", navMenu).forEach((link) => {
                link.addEventListener("click", () => {
                    if (navMenu.classList.contains("show")) {
                        bootstrap.Collapse.getOrCreateInstance(navMenu).hide();
                    }
                });
            });
        }

        /* 3. Highlight the nav link of the section currently in view */
        const sections = $$("main section[id]");
        const navLinks = navMenu ? $$("a[href*='#']:not([href='#'])", navMenu) : [];

        if (sections.length && navLinks.length) {
            const spy = new IntersectionObserver(
                (entries) => {
                    entries.forEach((entry) => {
                        if (!entry.isIntersecting) return;
                        navLinks.forEach((link) => {
                            const target = link.getAttribute("href").split("#")[1];
                            link.classList.toggle("active", target === entry.target.id);
                        });
                        // Keep the "More" dropdown highlighted when one of its items is active
                        $$(".dropdown-toggle", navMenu).forEach((toggle) => {
                            const menu = toggle.parentElement.querySelector(".dropdown-menu");
                            toggle.classList.toggle("active", !!(menu && menu.querySelector(".active")));
                        });
                    });
                },
                { rootMargin: "-45% 0px -50% 0px" }
            );
            sections.forEach((section) => spy.observe(section));
        }

        /* 4. Typing animation for the hero role */
        const typedEl = $("#typedText");
        const typingData = $("#typing-data");
        if (typedEl && typingData && !reduceMotion) {
            let words = [];
            try { words = JSON.parse(typingData.textContent).filter(Boolean); } catch (e) { words = []; }

            if (words.length) {
                let wordIndex = 0;
                let charIndex = 0;
                let deleting = false;

                const tick = () => {
                    const current = words[wordIndex];
                    charIndex += deleting ? -1 : 1;
                    typedEl.textContent = current.slice(0, charIndex);

                    let delay = deleting ? 40 : 85;
                    if (!deleting && charIndex === current.length) {
                        delay = 1700;
                        deleting = true;
                    } else if (deleting && charIndex === 0) {
                        deleting = false;
                        wordIndex = (wordIndex + 1) % words.length;
                        delay = 300;
                    }
                    setTimeout(tick, delay);
                };
                setTimeout(tick, 2200);
            }
        }

        /* 5. Reveal-on-scroll (also animates skill bars) */
        const revealItems = $$(".reveal");
        if ("IntersectionObserver" in window) {
            const revealObserver = new IntersectionObserver(
                (entries, observer) => {
                    entries.forEach((entry) => {
                        if (entry.isIntersecting) {
                            entry.target.classList.add("show");
                            observer.unobserve(entry.target);
                        }
                    });
                },
                { threshold: 0.12 }
            );
            revealItems.forEach((el) => revealObserver.observe(el));
        } else {
            revealItems.forEach((el) => el.classList.add("show"));
        }

        /* 6. Contact form: prevent double submit, auto-dismiss success alert */
        const form = $("#contactForm");
        if (form) {
            form.addEventListener("submit", () => {
                const button = $("#contactSubmit", form);
                if (!button) return;
                button.disabled = true;
                $(".btn-label", button).classList.add("d-none");
                $(".btn-loading", button).classList.remove("d-none");
            });
        }
        $$(".alert-success").forEach((alert) => {
            setTimeout(() => bootstrap.Alert.getOrCreateInstance(alert).close(), 9000);
        });

        /* 7. After a failed form submit the server re-renders the page: jump to the form */
        const contactSection = $("[data-scroll-to-contact]");
        if (contactSection) {
            contactSection.querySelectorAll(".reveal").forEach((el) => el.classList.add("show"));
            contactSection.scrollIntoView({ behavior: "auto", block: "start" });
        }
    });
})();
