// Enhance Sphinx's full-size image links while keeping normal browser navigation.
(() => {
    const links = document.querySelectorAll(".bd-article a.image-reference");
    if (!links.length || !window.HTMLDialogElement) return;

    const dialog = document.createElement("dialog");
    dialog.className = "image-lightbox";
    dialog.setAttribute("aria-label", "Enlarged image");

    const close = document.createElement("button");
    close.type = "button";
    close.setAttribute("aria-label", "Close image");
    close.textContent = "×";
    const preview = document.createElement("img");
    dialog.append(close, preview);
    document.body.append(dialog);

    dialog.addEventListener("click", () => dialog.close());

    for (const link of links) {
        const image = link.querySelector("img");
        if (!image || link.href !== image.src) continue;

        link.setAttribute("aria-haspopup", "dialog");
        link.addEventListener("click", event => {
            if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
            event.preventDefault();
            preview.src = link.href;
            preview.alt = image.alt;
            dialog.showModal();
        });
    }
})();
