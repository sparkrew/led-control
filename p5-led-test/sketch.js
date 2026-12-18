const byId = id => document.getElementById(id);
const names = ["Off", "Rainbow", "Chase", "Breathing", "Mouse"];
const storageKey = "led-control.square96.v1";
const black = [0, 0, 0];
const colors = [[55,0,0], [0,0,55], [0,55,0], [55,25,0]];
let first = [], extra = [], marks = [];
let mode = 0, step = 0, started = 0, sending = false;
const field = t => byId("map" + t);
const range = start => Array.from({length:24}, (_, i) => start + i);

// Tube 1 comes from /first-map. Physical section 7 of tube 4 skips group 55.
const defaults = {
    2: range(73),
    3: range(1),
    4: range(49).map(group => group === 55 ? 115 : group)
};

function parse(text) {
    if (!text.trim()) return [];
    const values = text.trim().split(/[,\s]+/).map(Number);
    return values.length === 1 ? range(values[0]) : values;
}

function readMaps() {
    const used = new Set(first);
    const result = [];
    for (let t = 2; t <= 4; t++) {
        const groups = parse(field(t).value);
        if (!groups.length && t > 2) continue;
        if (result.length !== (t - 2) * 24) throw Error("Map tube 3 before tube 4.");
        if (groups.length !== 24 || groups.some(n => !Number.isInteger(n) || n < 1 || n > 170))
            throw Error("Tube " + t + " needs 24 groups from 1 to 170. Check any unlit sections.");
        for (const n of groups) {
            if (used.has(n)) throw Error("Tube " + t + " repeats RGB group " + n + ". Check the marks or shared addresses.");
            used.add(n);
            result.push(n);
        }
    }
    return result;
}

function applyMap() {
    try {
        extra = readMaps();
        for (let t = 2; t <= 4; t++) {
            field(t).value = extra.slice((t-2)*24, (t-1)*24).join(",");
            localStorage.setItem(storageKey + "." + t, field(t).value);
        }
        selectMode(2);
    } catch (err) {
        byId("status").textContent = err.message;
    }
}

function selectMode(value) {
    mode = value;
    started = frameCount;
    byId("wizard").hidden = mode !== "map";
    byId("status").textContent = mode === "check" ? "Checking saved addresses" :
        mode === "map" ? "Record tubes 3 and 4 together" :
        names[mode] + " · " + (24 + extra.length) + " pixels mapped";
    [...byId("modes").children].forEach((b,i) => b.setAttribute("aria-pressed", String(mode === i)));
}

function displayStep() {
    byId("step").textContent = "Pattern " + (step + 1) + " of 8";
    byId("back").disabled = step === 0;
    byId("next").textContent = step === 7 ? "Calculate map" : "Next";
    document.querySelectorAll("#segments button").forEach((b,i) =>
        b.setAttribute("aria-pressed", String(Boolean(marks[i] & (1 << step)))));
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
    names.forEach((label,i) => {
        const b = document.createElement("button");
        b.textContent = i + " · " + label;
        b.onclick = () => selectMode(i);
        byId("modes").appendChild(b);
    });
    for (let t = 2; t <= 4; t++) {
        const label = document.createElement("label");
        label.htmlFor = "map" + t;
        label.textContent = "Tube " + t + " · first consecutive group or 24 groups in cable order";
        const input = document.createElement("input");
        input.id = label.htmlFor;
        input.autocomplete = "off";
        input.placeholder = "Leave blank if unmapped";
        input.value = localStorage.getItem(storageKey + "." + t) ?? defaults[t].join(",");
        const reverse = document.createElement("button");
        reverse.textContent = "Reverse tube " + t;
        reverse.onclick = () => { input.value = parse(input.value).reverse().join(","); };
        byId("fields").append(label, input, reverse);
        if (t === 2) continue;
        const row = document.createElement("div");
        byId("segments").append("Tube " + t, row);
        for (let i = 0; i < 24; i++) {
            const b = document.createElement("button");
            b.textContent = i + 1;
            b.onclick = () => {
                marks[(t-3)*24 + i] ^= 1 << step;
                displayStep();
            };
            row.appendChild(b);
        }
    }
    byId("check").onclick = () => selectMode("check");
    byId("start").onclick = () => {
        marks = Array(48).fill(0);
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
            field(3).value = marks.slice(0,24).join(",");
            field(4).value = marks.slice(24).join(",");
            try {
                readMaps();
                byId("status").textContent = "Ready. Select Save and test chase.";
            } catch (err) {
                byId("status").textContent = err.message;
            }
        }
    };
    byId("apply").onclick = applyMap;
    byId("restore").onclick = () => {
        for (let t = 2; t <= 4; t++) field(t).value = defaults[t].join(",");
        applyMap();
    };
    try { extra = readMaps(); selectMode(0); }
    catch (err) { byId("status").textContent = err.message; }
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
    const order = first.concat(extra);
    if (probing) {
        for (let n = 1; n <= 170; n++) {
            const tube = Math.floor(order.indexOf(n) / 24);
            const c = mode === "check" ? (colors[tube] || [22,22,22]) :
                ((n & (1 << step)) ? [32,32,32] : black);
            rgb.push(...c);
        }
    }
    noStroke();
    textAlign(CENTER);
    for (let i = 0; i < 96; i++) {
        const x = 6 + Math.floor(i/24)*240 + (i%24)*9.5;
        if (i < order.length) {
            const start = (order[i]-1)*3;
            const c = probing ? rgb.slice(start,start+3) : animation(i,order.length);
            if (!probing) rgb.push(...c);
            fill("rgb(" + c.join(",") + ")");
        } else fill(220,25,18);
        rect(x,20,8,80,3);
    }
    fill(0,0,100);
    for (let t = 0; t < 4; t++) {
        const label = t*24 < order.length ? (t*24+1) + "–" + (t+1)*24 : "unmapped";
        text("Tube " + (t+1) + " · " + label,120+t*240,128);
    }
    sendLEDs(probing,rgb);
}

async function sendLEDs(probing, pixels) {
    if (sending) return;
    sending = true;
    try {
        const headers = !probing && extra.length ? {"X-Tube-Map": extra.join(",")} : {};
        const response = await fetch(probing ? "/probe" : "/led", {
            method: "POST", headers, body: new Uint8Array(pixels)
        });
        if (!response.ok) throw new Error("HTTP " + response.status);
        byId("error").textContent = "";
    } catch (error) {
        byId("error").textContent = "Bridge error: " + error.message;
    } finally { sending = false; }
}

function keyPressed() {
    if (first.length && document.activeElement.tagName !== "INPUT" && /^[0-4]$/.test(key))
        selectMode(Number(key));
}
