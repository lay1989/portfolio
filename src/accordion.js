/**
 * Smooth open and close for <details> rows inside [data-accordion].
 * The native element still does the work (keyboard, find-in-page, no-JS); this only
 * animates the answer's height between its closed and open sizes.
 */
export function initAccordions() {
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
    document.querySelectorAll('[data-accordion] details').forEach(details => {
        const summary = details.querySelector('summary');
        const content = summary?.nextElementSibling;
        if (!summary || !content) return;
        let animation = null;
        const finish = open => {
            details.open = open;
            content.style.height = '';
            animation = null;
        };
        summary.addEventListener('click', event => {
            if (reduce.matches || !content.animate) return; // keep the instant native toggle
            event.preventDefault();
            const opening = !details.open || details.dataset.closing === 'true';
            // A closed row starts from nothing; a row caught mid-close starts where it is.
            const from = details.open ? content.getBoundingClientRect().height : 0;
            if (animation) animation.cancel();
            if (opening) {
                delete details.dataset.closing;
                details.open = true;
                content.style.height = 'auto';
                const to = content.getBoundingClientRect().height;
                animation = content.animate(
                    [{ height: `${from}px`, opacity: 0.4 }, { height: `${to}px`, opacity: 1 }],
                    { duration: 320, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' }
                );
                animation.onfinish = () => finish(true);
            } else {
                details.dataset.closing = 'true';
                animation = content.animate(
                    [{ height: `${from}px`, opacity: 1 }, { height: '0px', opacity: 0 }],
                    { duration: 260, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' }
                );
                animation.onfinish = () => { delete details.dataset.closing; finish(false); };
            }
        });
    });
}
