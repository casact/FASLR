// Switches the browser tab favicon with light/dark/system mode.
(() => {
    const icon = document.querySelector('link[rel="icon"]');
    if (!icon) return;

    const light = icon.href;
    const dark = new URL('favicon-dark-32x32.png', light).href;
    const root = document.documentElement;
    function updateIcon() {
        icon.href = root.dataset.theme === 'dark' ? dark : light;
    }

    updateIcon();
    new MutationObserver(updateIcon).observe(root, { attributeFilter: ['data-theme'] });
})();
