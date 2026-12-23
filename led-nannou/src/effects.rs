use std::f64::consts::TAU;
pub const MODES: [&str; 10] = [
    "off", "rainbow", "chase", "breathe", "aurora", "comets", "tide", "flare", "silk", "echoes",
];
pub type Pixels = [[u8; 3]; 96];

fn pulse(x: f64, width: f64) -> f64 {
    (-(((x + 48.).rem_euclid(96.) - 48.) / width).powi(2)).exp()
}
fn tail(x: f64) -> f64 {
    let d = x.rem_euclid(96.);
    if d < 48. {
        (-(d - 1.).max(0.) / 10.).exp()
    } else {
        pulse(x + 1., 1.6)
    }
}
fn rainbow(h: usize) -> [u8; 3] {
    let f = (h % 128) as f64 / 128.;
    let up = (166. * f).round_ties_even() as u8;
    let down = 166 - up;
    match h / 128 {
        0 => [166, up, 0],
        1 => [down, 166, 0],
        2 => [0, 166, up],
        3 => [0, down, 166],
        4 => [up, 0, 166],
        _ => [166, 0, down],
    }
}

pub fn render(mode: usize, seconds: f64) -> Pixels {
    let mut pixels = [[0; 3]; 96];
    match mode {
        0 => return pixels,
        1 => return std::array::from_fn(|i| rainbow(((seconds * 192.) as usize + 8 * i) % 768)),
        2 => {
            let p = (seconds * 7.5) % 96.;
            let b = (120. * p.fract()).round_ties_even() as u8;
            pixels[p as usize] = [120 - b; 3];
            pixels[(p as usize + 1) % 96] = [b; 3];
            return pixels;
        }
        3 => {
            return [[
                (88. + 88. * (2.4 * seconds).sin()).round_ties_even() as u8,
                0,
                0,
            ]; 96]
        }
        _ => (),
    }
    // Eight-second Light Studies loop, starting at the preview phase.
    let t = (seconds / 8. + 0.04) % 1.;
    let a = TAU * t;
    let centers = [
        14. + 18. * a.sin(),
        44. + 10. * (2. * a).cos(),
        72. + 17. * a.cos(),
        94. + 13. * (2. * a).sin(),
    ];
    for (idx, pixel) in pixels.iter_mut().enumerate() {
        let i = idx as f64;
        let z = TAU * (i + 0.5) / 96.;
        let rgb = match mode {
            4 => {
                let wave = 0.5 + 0.5 * (3. * z - a + 1.5 * (2. * z + a).sin()).sin();
                let (u, v, w) = (
                    wave.powi(2),
                    (1. - wave).powi(2),
                    0.2 + 0.7 * (z + a).cos().powi(4),
                );
                [
                    108. * v + 20. * w,
                    230. * u + 20. * v + 120. * w,
                    141. * u + 220. * v + 165. * w,
                ]
            }
            5 => {
                let (x, y) = (192. * t + 12. - i, i + 96. * t - 61.);
                let (u, v, w) = (tail(x), tail(y), pulse(x, 1.25) + pulse(y, 1.25));
                [
                    255. * u + 150. * w,
                    66. * u + 172. * v + 185. * w,
                    10. * u + 255. * v + 195. * w,
                ]
            }
            6 => {
                let height = ((i - 23.5) / 24.).min((95.5 - i) / 24.).clamp(0., 1.);
                let h = 0.52 + 0.32 * (2. * a).sin() + 0.055 * (5. * z - 3. * a).sin() - height;
                let u = (h * 12. + 0.45).clamp(0., 1.);
                let v = (0.5 + 0.5 * (4. * z + 3. * a).sin()).powi(2) * (h * 7.).clamp(0., 1.);
                let w = (-(h / 0.085).powi(2)).exp();
                [
                    12. + 80. * w,
                    15. + 51. * u + 152. * v + 250. * w,
                    65. + 195. * u + 120. * v + 255. * w,
                ]
            }
            7 => {
                let f = (0.5 + 0.5 * (4. * z - 0.5 * a.sin()).cos()).powi(3)
                    * (0.65 + 0.32 * (5. * a + 3. * z).sin())
                    + 0.065 * (1. + (7. * z + 4. * a).sin()).powi(2);
                let (u, v, w) = ((f * 3. + 0.05).min(1.), f.powf(1.6), f.powi(5));
                [
                    235. * u + 70. * v + 115. * w,
                    15. * u + 185. * v + 140. * w,
                    u + 23. * v + 95. * w,
                ]
            }
            8 => {
                let [u, v, w, b] =
                    std::array::from_fn(|k| pulse(i - centers[k], 12. + 4. * (a + k as f64).sin()));
                [
                    255. * u + 56. * v + 250. * w + 255. * b,
                    6. * v + 33. * w + 60. * b,
                    90. * u + 235. * v + 12. * w + 177. * b,
                ]
            }
            9 => {
                let d = ((i + 36.5) % 96. - 48.).abs() - 96. * t;
                let [u, v, w] =
                    [0., 32., 64.].map(|k| pulse(d + k, 2.4) + 0.32 * pulse(d + k + 5., 3.));
                [
                    213. * u + 33. * v + 8. * w,
                    255. * u + 234. * v + 144. * w,
                    103. * u + 140. * v + 126. * w,
                ]
            }
            _ => unreachable!(),
        };
        *pixel = rgb.map(|c| c as u8);
    }
    pixels
}

// Physical order starts at the bottom right and runs clockwise.
// Right tube pixel 7 responds to RGB group 115 instead of 55.
pub fn dmx(pixels: &Pixels) -> [u8; 512] {
    let mut data = [0; 512];
    for (i, rgb) in pixels.iter().enumerate() {
        let group = if i == 78 {
            115
        } else {
            [25, 73, 1, 49][i / 24] + i % 24
        };
        let offset = 3 * (group - 1);
        data[offset..offset + 3].copy_from_slice(rgb);
    }
    data
}
