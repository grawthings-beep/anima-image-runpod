// Only the NIKKE review graph opts in. The vendor still owns preview, zoom and transport.
export class ReviewPicks {
    constructor(count) {
        this.count = count;
        this.mode = "reject";
        this.reject = new Set(Array.from({length: count}, (_, i) => String(i)));
        this.accept = new Set();
    }

    get kept() { return this[this.mode]; }

    toggle(index) {
        if (!Number.isInteger(index) || index < 0 || index >= this.count) return;
        const key = String(index);
        if (!this.kept.delete(key)) this.kept.add(key);
    }

    indexes() {
        return Array.from(this.kept).sort((a, b) => Number(a) - Number(b));
    }
}

export class NikkeReview {
    constructor(popup) {
        this.popup = popup;
    }

    get enabled() {
        return this.popup.node?.properties?.anima_candidate_review === true;
    }

    initControls() {
        const css = document.createElement("link");
        css.rel = "stylesheet";
        css.href = new URL("./nikke-review.css", import.meta.url).href;
        document.head.append(css);
        this.modes = document.createElement("div");
        this.modes.className = "nikke-modes";
        this.modes.setAttribute("role", "group");
        this.modes.setAttribute("aria-label", "候補の選び方");
        for (const [mode, label] of [["reject", "不採用を選ぶ"], ["accept", "採用を選ぶ"]]) {
            const button = document.createElement("button");
            button.type = "button";
            button.textContent = label;
            button.dataset.mode = mode;
            button.onclick = () => {
                this.state.mode = mode;
                this.popup.picked = this.state.kept;
                this.popup.redraw();
                this.popup.render();
            };
            this.modes.append(button);
        }
        // Let native button activation handle Enter/Space, not the gallery's global Enter-to-send.
        this.modes.onkeydown = e => { if (["Enter", " "].includes(e.key)) e.stopPropagation(); };
        this.popup.button_row.before(this.modes);
    }

    start(count) {
        if (!this.enabled) return;
        if (!this.modes) this.initControls();
        const p = this.popup;
        this.state = new ReviewPicks(count);
        p.picked = this.state.kept;
        p.classList.add("nikke-review");
        p.floating_window.classList.add("nikke-review-bar");
        for (let i = 0; i < count; i++) {
            const badge = document.createElement("span");
            badge.className = "nikke-badge";
            badge.setAttribute("aria-hidden", "true");
            p.overlaygrid.append(badge);
        }
    }

    sync() {
        if (!this.state) return;
        const p = this.popup, {mode, kept, count} = this.state;
        p.dataset.mode = mode;
        for (const b of this.modes.children) b.setAttribute("aria-pressed", String(mode === b.dataset.mode));
        for (let i = 0; i < count; i++) {
            const keep = kept.has(String(i));
            const img = p.grid.children[i], badge = p.overlaygrid.children[i];
            img.alt = `候補 ${i + 1}: ${keep ? "採用" : "不採用"}`;
            const mark = mode === "reject" ? (keep ? "" : "×") : (keep ? "✓" : "");
            if (badge.textContent !== mark) badge.textContent = mark;
        }
        if (p.zoomed_image_holder && p.zoomed_image_holder.parentNode === p.grid) {
            const i = p.zoomed_image_holder.image_index;
            p.zoomed_number.textContent = `${i + 1}/${count} · ${kept.has(String(i)) ? "採用" : "不採用"}`;
        }
        p.send_button.disabled = false; // An explicit empty selection interrupts before the second sampler.
        p.send_button.textContent = kept.size ? `残り${kept.size}枚を仕上げる` : "0枚で終了";
        p.cancel_button.textContent = "キャンセル";
    }

    end() {
        if (!this.state) return;
        const p = this.popup;
        this.state = null;
        p.classList.remove("nikke-review");
        delete p.dataset.mode;
        p.floating_window.classList.remove("nikke-review-bar");
        p.send_button.textContent = "Send";
        p.cancel_button.textContent = "Cancel";
    }
}
