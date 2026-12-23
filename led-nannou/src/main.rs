//! Run with --help for controls. No network traffic without --send.
mod effects;
use effects::{dmx, render, Pixels, MODES};
use std::{
    io,
    net::UdpSocket,
    sync::atomic::{AtomicBool, Ordering},
    thread,
    time::{Duration, Instant},
};

static STOP: AtomicBool = AtomicBool::new(false);
const HELP: &str = "led-square [MODE] [--send] [--headless] [--out1-only] [--fps 30] [--speed 1.0]
0 off | 1 rainbow (default) | 2 chase | 3 breathe | 4 aurora | 5 comets
6 tide | 7 flare | 8 silk | 9 echoes | Q quit
Preview by default. --send enables Art-Net from 192.168.60.2 to 192.168.60.22.
Stop the Python server/player before sending. Use --no-default-features at build
time to omit nannou on the Pi. Headless playback requires --send.";

struct Options {
    mode: usize,
    fps: u32,
    speed: f64,
    send: bool,
    headless: bool,
    one: bool,
}
fn options() -> Result<Options, String> {
    let mut o = Options {
        mode: 1,
        fps: 30,
        speed: 1.,
        send: false,
        headless: !cfg!(feature = "preview"),
        one: false,
    };
    let mut args = std::env::args().skip(1);
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--help" | "-h" => {
                println!("{HELP}");
                std::process::exit(0)
            }
            "--send" => o.send = true,
            "--headless" => o.headless = true,
            "--out1-only" => o.one = true,
            "--fps" => {
                o.fps = args
                    .next()
                    .and_then(|s| s.parse().ok())
                    .ok_or("Expected integer fps")?
            }
            "--speed" => {
                o.speed = args
                    .next()
                    .and_then(|s| s.parse().ok())
                    .ok_or("Expected speed")?
            }
            s => {
                o.mode = MODES
                    .iter()
                    .position(|&m| m == s)
                    .ok_or_else(|| format!("Unknown option or mode {s}"))?
            }
        }
    }
    if !(1..=40).contains(&o.fps) || !(o.speed > 0. && o.speed <= 10.) {
        return Err("Use 1–40 fps and speed above 0 up to 10".into());
    }
    if o.headless && !o.send {
        return Err("Headless mode requires --send".into());
    }
    Ok(o)
}

struct Output {
    socket: UdpSocket,
    seq: u8,
    one: bool,
}
fn packet(seq: u8, data: &[u8; 512]) -> [u8; 530] {
    let mut p = [0; 530];
    p[..12].copy_from_slice(b"Art-Net\0\x00\x50\x00\x0e");
    p[12] = seq;
    p[14] = 152;
    p[16] = 2;
    p[18..].copy_from_slice(data);
    p
}
impl Output {
    fn open(one: bool) -> io::Result<Self> {
        let socket = UdpSocket::bind("192.168.60.2:6454")?;
        socket.set_broadcast(true)?;
        Ok(Self {
            socket,
            seq: 1,
            one,
        })
    }
    fn send(&mut self, data: &[u8; 512]) -> io::Result<()> {
        let mut p = packet(self.seq, data);
        for u in 152..=if self.one { 152 } else { 159 } {
            p[14] = u;
            self.socket.send_to(&p, "192.168.60.22:6454")?;
        }
        self.socket
            .send_to(b"Art-Net\0\x00\x52\x00\x0e\0\0", "192.168.60.255:6454")?;
        self.seq = self.seq % 255 + 1;
        Ok(())
    }
}
impl Drop for Output {
    fn drop(&mut self) {
        for _ in 0..3 {
            let _ = self.send(&[0; 512]);
            thread::sleep(Duration::from_millis(40));
        }
    }
}

struct Player {
    opts: Options,
    start: Instant,
    next: Instant,
    interval: Duration,
    pixels: Pixels,
    out: Option<Output>,
}
impl Player {
    fn new(opts: Options) -> io::Result<Self> {
        let out = if opts.send {
            Some(Output::open(opts.one)?)
        } else {
            None
        };
        let interval = Duration::from_secs_f64(1. / opts.fps as f64);
        let start = Instant::now();
        Ok(Self {
            opts,
            start,
            next: start,
            interval,
            pixels: [[0; 3]; 96],
            out,
        })
    }
    fn select(&mut self, mode: usize) {
        self.opts.mode = mode;
        self.start = Instant::now();
        self.next = self.start;
    }
    fn tick(&mut self) -> io::Result<()> {
        let now = Instant::now();
        if now < self.next {
            return Ok(());
        }
        self.pixels = render(
            self.opts.mode,
            (now - self.start).as_secs_f64() * self.opts.speed,
        );
        if let Some(out) = &mut self.out {
            out.send(&dmx(&self.pixels))?;
        }
        self.next += self.interval;
        if self.next <= now {
            self.next = now + self.interval;
        }
        Ok(())
    }
}

fn headless(mut player: Player) -> io::Result<()> {
    use crossterm::{
        event::{self, Event, KeyCode, KeyModifiers},
        terminal,
    };
    use std::io::IsTerminal;
    struct Raw;
    impl Drop for Raw {
        fn drop(&mut self) {
            let _ = terminal::disable_raw_mode();
        }
    }
    let keyboard = io::stdin().is_terminal();
    let _guard = if keyboard {
        println!("{HELP}");
        terminal::enable_raw_mode()?;
        Some(Raw)
    } else {
        None
    };
    while !STOP.load(Ordering::Relaxed) {
        player.tick()?;
        let delay = player.next.saturating_duration_since(Instant::now());
        if !keyboard {
            thread::sleep(delay);
        } else if event::poll(delay)? {
            if let Event::Key(key) = event::read()? {
                match key.code {
                    KeyCode::Char('q' | 'Q') | KeyCode::Esc => break,
                    KeyCode::Char('c') if key.modifiers.contains(KeyModifiers::CONTROL) => break,
                    KeyCode::Char(c @ '0'..='9') => player.select(c as usize - '0' as usize),
                    _ => (),
                }
            }
        }
    }
    Ok(())
}

#[cfg(feature = "preview")]
mod preview {
    use super::*;
    use nannou::prelude::{pt2, srgba8, App, Frame, Key, Update};
    static INITIAL: std::sync::Mutex<Option<Player>> = std::sync::Mutex::new(None);
    pub fn run(player: Player) {
        *INITIAL.lock().unwrap() = Some(player);
        nannou::app(model)
            .update(update)
            .exit(|_, mut p| drop(p.out.take()))
            .run();
    }
    fn model(app: &App) -> Player {
        let p = INITIAL.lock().unwrap().take().unwrap();
        app.new_window()
            .size(640, 640)
            .title("Light Studies  /  0–9 effects  ·  Q quit")
            .key_pressed(key)
            .view(view)
            .build()
            .unwrap();
        p
    }
    fn key(app: &App, p: &mut Player, k: Key) {
        use Key::*;
        if k == Q {
            app.quit();
        }
        if let Some(i) = [Key0, Key1, Key2, Key3, Key4, Key5, Key6, Key7, Key8, Key9]
            .iter()
            .position(|&v| v == k)
        {
            p.select(i);
        }
    }
    fn update(app: &App, p: &mut Player, _: Update) {
        if STOP.load(Ordering::Relaxed) {
            app.quit();
            return;
        }
        if let Err(e) = p.tick() {
            eprintln!("Art-Net failed: {e}");
            app.quit();
        }
    }
    fn view(app: &App, p: &Player, frame: Frame) {
        let draw = app.draw();
        draw.background().color(srgba8(6, 8, 15, 255));
        let rect = app.window_rect();
        let r = rect.w().min(rect.h()) * 0.39;
        let step = r / 12.;
        for (i, &[red, green, blue]) in p.pixels.iter().enumerate() {
            let x = r - (i % 24) as f32 * step;
            let point = |x| match i / 24 {
                0 => pt2(x, -r),
                1 => pt2(-r, -x),
                2 => pt2(-x, r),
                _ => pt2(r, x),
            };
            draw.line()
                .start(point(x))
                .end(point(x - step))
                .weight(step * 0.86)
                .rgb8(22, 26, 35);
            for (width, alpha) in [(3., 12), (1.7, 40), (0.8, 255)] {
                draw.line()
                    .start(point(x))
                    .end(point(x - step))
                    .weight(step * width)
                    .color(srgba8(red, green, blue, alpha));
            }
        }
        let label = if p.opts.send { "LIVE" } else { "PREVIEW" };
        draw.text(&format!(
            "{}   /   {}",
            label,
            MODES[p.opts.mode].to_uppercase()
        ))
        .font_size(15)
        .rgb8(195, 205, 224);
        draw.to_frame(app, &frame).unwrap();
    }
}
fn main() -> io::Result<()> {
    let opts = options().unwrap_or_else(|e| {
        eprintln!("{e}\n{HELP}");
        std::process::exit(2)
    });
    ctrlc::set_handler(|| STOP.store(true, Ordering::Relaxed)).expect("signal handler");
    let player = Player::new(opts).inspect_err(|_| {
        eprintln!("Check Ethernet IP 192.168.60.2 and stop any other Art-Net sender.")
    })?;
    #[cfg(feature = "preview")]
    if !player.opts.headless {
        preview::run(player);
        return Ok(());
    }
    headless(player)
}

#[test]
fn verify_output() {
    let mut pixels = [[0; 3]; 96];
    for (i, c) in pixels.iter_mut().enumerate() {
        *c = [i as u8 + 1; 3];
    }
    let data = dmx(&pixels);
    assert_eq!(data.iter().filter(|&&v| v != 0).count(), 288);
    for (group, level) in [
        (25, 1),
        (73, 25),
        (1, 49),
        (49, 73),
        (55, 0),
        (115, 79),
        (72, 96),
    ] {
        assert_eq!(data[3 * (group - 1)], level);
    }
    let p = packet(255, &data);
    assert_eq!(&p[12..18], &[255, 0, 152, 0, 2, 0]);
    assert_eq!(&p[18..], &data);
    assert_eq!(render(0, 1.), [[0; 3]; 96]);
    for m in 4..10 {
        assert_eq!(render(m, 0.5), render(m, 8.5));
    }
}
