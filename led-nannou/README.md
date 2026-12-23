# Light Studies · Rust + nannou

Standalone port of ../p5-led-test/pi_player.py for four 24-pixel RGB tubes.
Use a recent stable Rust toolchain (tested with 1.88). Run from led-nannou.

## Desktop preview

    cargo run --release -- aurora

This opens a nannou window with no network output. A graphical session
and wgpu-compatible graphics driver are required. Add --send to drive
the lights while previewing. Use the window's number keys to switch.

## Raspberry Pi

Stop server.py or pi_player.py before sending. Configure Ethernet as
192.168.60.2/24. To avoid building the window and GPU dependencies, run

    cargo build --release --no-default-features -j 1
    ./target/release/led-square aurora --send --out1-only

With a desktop build, use --headless --send to skip the window.
Without --out1-only, the same frame goes to universes 152–159 on
192.168.60.22 port 6454, followed by ArtSync to 192.168.60.255.
OUT1 alone uses universe 152. This sends live values only. The fixed
mapping in src/effects.rs ignores browser calibration changes.

## Controls

Use a mode name at startup or a number while running.

| Key | Mode |
| --- | --- |
| 0 | off |
| 1 | rainbow (default) |
| 2 | chase |
| 3 | breathe |
| 4 | aurora |
| 5 | comets |
| 6 | tide |
| 7 | flare |
| 8 | silk |
| 9 | echoes |

Q or Ctrl+C exits and sends three blackout frames when live.
--fps 30 sets the target frame rate (1–40, default 30).
--speed 1.0 sets animation speed (above 0 through 10, default 1).
At --speed 0.5 each eight-second study takes sixteen seconds.
Run cargo test --no-default-features to check mapping and loop behavior.
