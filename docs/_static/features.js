// Keep the gallery link as a fallback when scripting is disabled.
(() => {
    const tour = document.querySelector(".feature-tour");
    if (!tour) return;

    const link = document.querySelector(".home-actions a:last-child");
    const triangle = document.querySelector(".home-triangle");
    const back = tour.querySelector(".tour-back");
    const [previous, next] = tour.querySelectorAll(".tour-controls button");
    const count = tour.querySelector(".tour-count");
    const slides = Array.from(tour.querySelectorAll(".feature-slide"));
    let index = 0;

    tour.setAttribute("role", "region");
    tour.setAttribute("aria-roledescription", "carousel");
    tour.setAttribute("aria-label", "FASLR features");
    count.setAttribute("role", "status");
    link.href = "#features";

    // Each book uses two folder levels and a third level of reserving segments.
    const books = [
        {
            name: "Personal Lines",
            levels: [
                {label: "State", values: [
                    "California",
                    "Texas",
                ]},
                {label: "Product", values: [
                    "Auto",
                    "Motorcycle",
                ]},
                {label: "Coverage", values: [
                    "Bodily injury",
                    "Property damage",
                ]},
            ],
        },
        {
            name: "Commercial Lines",
            levels: [
                {label: "Product", values: [
                    "Fleet Auto",
                    "General Liability",
                ]},
                {label: "Coverage", values: [
                    "Bodily injury",
                    "Property damage",
                ]},
                {label: "Region", values: [
                    "East",
                    "West",
                ]},
            ],
        },
        {
            name: "Reinsurance",
            levels: [
                {label: "Treaty", values: [
                    "Property XL",
                    "Casualty XL",
                ]},
                {label: "Loss layer", values: [
                    "$1M xs $1M",
                    "$3M xs $2M",
                ]},
                {label: "Year", values: [
                    "2025",
                    "2026",
                ]},
            ],
        },
    ];
    const trees = tour.querySelector(".segment-trees");

    function branches([level, ...remaining]) {
        const list = document.createElement("ul");
        for (const value of level.values) {
            const item = document.createElement("li");
            if (remaining.length) {
                const folder = document.createElement("strong");
                folder.textContent = value;
                item.append(folder, branches(remaining));
            } else {
                item.textContent = value;
            }
            list.append(item);
        }
        return list;
    }

    function drawTrees() {
        for (const {name, levels} of books) {
            const tree = document.createElement("div");
            tree.className = "segment-tree";
            const title = document.createElement("strong");
            title.textContent = name;
            const order = document.createElement("span");
            order.textContent = levels.map(level => level.label).join(" → ");
            tree.append(title, order, branches(levels));
            trees.append(tree);
        }
    }

    drawTrees();

    function showSlide(position, entering = false) {
        // Determine direction before wrapping from the last slide to the first.
        tour.dataset.direction = !entering && position < index ? "previous" : "next";
        const outgoing = index;
        index = (position + slides.length) % slides.length;
        slides.forEach((slide, i) => {
            // Inactive slides still size the shared grid, but cannot receive focus.
            slide.inert = i !== index;
            slide.classList.toggle("leaving", !entering && i === outgoing && i !== index);
        });
        const title = slides[index].querySelector(".rubric").textContent;
        count.textContent = `${index + 1} / ${slides.length}`;
        count.setAttribute("aria-label", `Feature ${index + 1} of ${slides.length}. ${title}`);
        history.replaceState(history.state, "", `#features-${index + 1}`);
    }

    function syncTour() {
        const match = location.hash.match(/^#features(?:-(\d+))?$/);
        const wasOpen = tour.classList.contains("is-open");
        tour.classList.toggle("is-open", Boolean(match));
        triangle.classList.toggle("returning", wasOpen && !match);
        if (match) {
            showSlide(Number(match[1] || 1) - 1, !wasOpen);
            back.focus({preventScroll: true});
        } else if (wasOpen) {
            link.focus({preventScroll: true});
        }
    }

    function closeTour() {
        history.replaceState(history.state, "", location.pathname + location.search);
        syncTour();
    }

    back.addEventListener("click", closeTour);
    previous.addEventListener("click", () => showSlide(index - 1));
    next.addEventListener("click", () => showSlide(index + 1));
    tour.addEventListener("keydown", event => {
        if (event.altKey || event.ctrlKey || event.metaKey) return;
        if (event.key === "ArrowLeft") showSlide(index - 1);
        if (event.key === "ArrowRight") showSlide(index + 1);
        if (event.key === "Escape") closeTour();
    });
    window.addEventListener("hashchange", syncTour);
    syncTour();
})();
