import test from "node:test";
import assert from "node:assert/strict";
import { ReviewPicks } from "../integrations/cg-image-filter/nikke-review.mjs";

test("reject by default: untouched takes all; reject and undo in gallery order", () => {
    const p = new ReviewPicks(12);
    assert.equal(p.mode, "reject");
    assert.equal(p.indexes().length, 12);
    p.toggle(2); p.toggle(7); p.toggle(2);
    assert.deepEqual(p.indexes(), Array.from({length:12}, (_, i) => String(i)).filter(i => i !== "7"));
});

test("accept starts empty, each mode retains independent choices only for this review", () => {
    const p = new ReviewPicks(4);
    p.toggle(1);
    p.mode = "accept";
    assert.deepEqual(p.indexes(), []);
    p.toggle(3); p.toggle(1);
    assert.deepEqual(p.indexes(), ["1","3"]);
    p.mode = "reject";
    assert.deepEqual(p.indexes(), ["0","2","3"]);
    p.mode = "accept";
    assert.deepEqual(p.indexes(), ["1","3"]);
    assert.equal(new ReviewPicks(4).indexes().length, 4);
});

test("single, all excluded, invalid keys never select another candidate", () => {
    const p = new ReviewPicks(1);
    for (const i of [1, -1, 0.5]) p.toggle(i);
    assert.deepEqual(p.indexes(), ["0"]);
    p.toggle(0);
    assert.deepEqual(p.indexes(), []);
    p.mode = "accept";
    assert.deepEqual(p.indexes(), []);
});
