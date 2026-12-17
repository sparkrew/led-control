const NUM_LEDS = 24;

let offset = 0;
let sending = false;
let mode = 1;

function setup() {
    createCanvas(960, 300);
    frameRate(30);
    colorMode(HSB, 360, 100, 100);
}

function draw() {
    background(0, 0, 8);
    const pixels = [];

    for (let i = 0; i < NUM_LEDS; i++) {
        let c;
        if (mode === 1) {
            // Moving rainbow
            const hue = (i * 15 + offset) % 360;
            c = color(hue, 100, 65);
        } else if (mode === 2) {
            // Moving white pixel
            const position = floor(frameCount / 4) % NUM_LEDS;
            c = color(0, 0, i === position ? 70 : 0);
        } else if (mode === 3) {
            // Breathing red
            const brightness = 35 + 35 * sin(frameCount * 0.08);
            c = color(0, 100, brightness);
        } else if (mode === 4) {
            // Mouse-controlled light
            const position = constrain(floor(mouseX / width * NUM_LEDS), 0, NUM_LEDS - 1);
            const distance = abs(i - position);
            c = color(190, 100, max(0, 75 - distance * 25));
        } else {
            c = color(0, 0, 0);
        }

        const x = (i + 0.5) * width / NUM_LEDS;
        noStroke();
        fill(c);
        rectMode(CENTER);
        rect(x, 115, 35, 85, 8);
        pixels.push(round(red(c)), round(green(c)), round(blue(c)));
    }

    offset = (offset + 3) % 360;
    sendLEDs(pixels);

    fill(0, 0, 100);
    textAlign(CENTER);
    textSize(16);
    text("1: Rainbow    2: Chase    3: Breathing    4: Mouse    0: OFF", width / 2, 220);
    text("Mode: " + mode, width / 2, 260);
}

async function sendLEDs(pixels) {
    if (sending) return;
    sending = true;
    try {
        const response = await fetch("/led", {
            method: "POST",
            body: new Uint8Array(pixels)
        });
        if (!response.ok) throw new Error("LED bridge HTTP " + response.status);
    } catch (error) {
        console.error(error);
    } finally {
        sending = false;
    }
}

function keyPressed() {
    if (["0", "1", "2", "3", "4"].includes(key)) {
        mode = Number(key);
    }
}
