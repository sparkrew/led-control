const byId = id => document.getElementById(id);
const names = ["Off", "Rainbow", "Chase", "Breathing", "Mouse"];
const defaultSecond = Array.from({length: 24}, (_, i) => 73 + i);
const storageKey = "led-control.tube2.first25-48.v1";
let first = [], second = [], marks = [];
let mode = 0, step = 0, started = 0, sending = false;
const black = [0, 0, 0];

function validate(groups) {
    if (groups.length !== 24 || groups.some(n => !Number.isInteger(n) || n < 1 || n > 170)) {
        return "Enter 24 RGB groups from 1 to 170. Zero means a section was never marked.";
    }
    const shared = groups.filter(n => first.includes(n));
    if (shared.length) return "Shared with tube 1: " + shared.join(", ") + ". Check the pattern or use separate DMX addresses.";
    if (new Set(groups).size !== 24) return "Repeated group on tube 2. Check the lit sections or address assignments.";
    return "";
}

function applyMap() {
    const groups = byId("map").value.trim().split(/[,\s]+/).map(Number);
    const problem = validate(groups);
    if (problem) {
        byId("status").textContent = problem;
        return;
    }
    second = groups;
    localStorage.setItem(storageKey, groups.join(","));
    selectMode(2);
}

function selectMode(value) {
    mode = value;
    started = frameCount;
    byId("wizard").hidden = mode !== "map";
    byId("status").textContent = mode === "check" ? "Look for red sections on tube 2." :
        mode === "map" ? "Record the white sections on tube 2." :
        names[mode] + (second.length ? " · 48 pixels" : " · Tube 1 only until tube 2 is mapped");
    [...byId("modes").children].forEach((button, i) =>
        button.setAttribute("aria-pressed", String(mode === i)));
}

function displayStep() {
    byId("step").textContent = "Pattern " + (step + 1) + " of 8";
    byId("back").disabled = step === 0;
    byId("next").textContent = step === 7 ? "Calculate map" : "Next";
    [...byId("segments").children].forEach((button, i) =>
        button.setAttribute("aria-pressed", String(Boolean(marks[i] & (1 << step)))));
}

async function setup() {
    createCanvas(960, 150).parent("preview");
    frameRate(30);
    colorMode(HSB, 360, 100, 100);
    try {
        first = await (await fetch("/first-map")).json();
    } catch {
        byId("error").textContent = "Start server.py and open http://127.0.0.1:8000";
        return;
    }
    names.forEach((label, i) => {
        const button = document.createElement("button");
        button.textContent = i + " · " + label;
        button.onclick = () => selectMode(i);
        byId("modes").appendChild(button);
    });
    for (let i = 0; i < 24; i++) {
        const button = document.createElement("button");
        button.textContent = i + 1;
        button.onclick = () => {
            marks[i] ^= 1 << step;
            displayStep();
        };
        byId("segments").appendChild(button);
    }
    byId("check").onclick = () => selectMode("check");
    byId("start").onclick = () => {
        marks = Array(24).fill(0);
        step = 0;
        selectMode("map");
        displayStep();
    };
    byId("back").onclick = () => { step--; displayStep(); };
    byId("next").onclick = () => {
        if (step < 7) {
            step++;
            displayStep();
        } else {
            byId("map").value = marks.join(",");
            byId("status").textContent = validate(marks) || "Ready. Select Save and test chase.";
        }
    };
    byId("apply").onclick = applyMap;
    byId("reverse").onclick = () => {
        byId("map").value = byId("map").value.trim().split(/[,\s]+/).reverse().join(",");
    };
    second = defaultSecond.slice();
    byId("map").value = second.join(",");
    const saved = localStorage.getItem(storageKey);
    if (saved && !validate(saved.split(",").map(Number))) {
        second = saved.split(",").map(Number);
        byId("map").value = saved;
    }
    selectMode(1);
}

function animation(i, count) {
    const t = frameCount - started;
    if (mode === 0) return black;
    if (mode === 2) return i === floor(t / 4) % count ? [120, 120, 120] : black;
    if (mode === 3) return [round(88 + 88 * sin(t * 0.08)), 0, 0];
    if (mode === 4) {
        const pos = constrain(floor(mouseX / width * count), 0, count - 1);
        const level = max(0, 180 - abs(i - pos) * 60);
        return [0, round(level * 0.83), level];
    }
    const c = color((i * 360 / count + t * 3) % 360, 100, 65);
    return [round(red(c)), round(green(c)), round(blue(c))];
}

function draw() {
    if (!first.length) return;
    background(0, 0, 5);
    const probing = mode === "check" || mode === "map";
    const rgb = [];
    if (probing) {
        for (let n = 1; n <= 170; n++) {
            // Each of eight masks displays one bit of a one-based RGB group.
            const c = mode === "check" ? (first.includes(n) ? [90, 0, 0] : [0, 0, 90]) :
                ((n & (1 << step)) ? [55, 55, 55] : black);
            rgb.push(...c);
        }
    }
    const order = first.concat(second);
    noStroke();
    textAlign(CENTER);
    for (let i = 0; i < 48; i++) {
        const x = 10 + i * 19.6 + (i >= 24 ? 9 : 0);
        if (i < order.length) {
            const start = (order[i] - 1) * 3;
            const c = probing ? rgb.slice(start, start + 3) : animation(i, order.length);
            if (!probing) rgb.push(...c);
            fill("rgb(" + c.join(",") + ")");
        } else {
            fill(220, 25, 18);
        }
        rect(x, 20, 16, 80, 4);
    }
    fill(0, 0, 100);
    text("Tube 1 · 1–24", 240, 128);
    text(second.length ? "Tube 2 · 25–48" : "Tube 2 · unmapped", 720, 128);
    sendLEDs(probing, rgb);
}

async function sendLEDs(probing, pixels) {
    if (sending) return;
    sending = true;
    try {
        const headers = !probing && second.length ? {"X-Tube-Map": second.join(",")} : {};
        const response = await fetch(probing ? "/probe" : "/led", {
            method: "POST", headers, body: new Uint8Array(pixels)
        });
        if (!response.ok) throw new Error("HTTP " + response.status);
        byId("error").textContent = "";
    } catch (error) {
        byId("error").textContent = "Bridge error: " + error.message;
    } finally {
        sending = false;
    }
}

function keyPressed() {
    if (first.length && document.activeElement !== byId("map") && /^[0-4]$/.test(key)) {
        selectMode(Number(key));
    }
}
