# Two daisy-chained LED tubes with p5.js

Run the Python bridge on the Linux laptop or Pi with Python 3.7+ and Chromium. Stop other Art-Net senders using UDP 6454. From the repository root run

```sh
python3 p5-led-test/server.py
```

Open [the sketch](http://127.0.0.1:8000) in Chromium on that computer. The first load needs internet access for p5.js from jsDelivr. Use the same browser profile and URL to keep your calibration.

## Measured 48-pixel layout

Both tubes share OUT1. The sketch starts with these groups and skips the unused channels between them.

| Tube | Physical direction in the calibration photos | Pixels | RGB groups | DMX channels |
| --- | --- | --- | --- | --- |
| Lower | Right to left, controller to joint | 1–24 | 25–48 | 73–144 |
| Upper | Left to right, joint to free end | 25–48 | 73–96 | 217–288 |

Press **2** to check that the dot crosses the joint from the lower left to the upper left. No address writing or manual calibration is required for this pair.

## Optional calibration for a different second tube

The first tube's group order is in server.py. The default second map in sketch.js can be overridden in the browser.

1. Click **Check addresses**. Tube 1 should be red and tube 2 blue. If tube 2 has red sections, those sections share addresses with tube 1. Independent control then requires distinct hardware addresses or a separate controller output with different universe data. The demo never rewrites hardware addresses.
2. If tube 2 is blue, click **Map tube 2**. Number the sections from 1 at the joint to 24 at the far end. For each of eight patterns, click the numbers of all white sections on tube 2. Ignore tube 1. If all sections are dark, leave that pattern empty. Click **Next** after each pattern, then **Calculate map**.
3. Select **Save and test chase**. The white dot should travel across both tubes. If tube 2 runs backwards, click **Reverse order** and save again. You can also paste 24 known RGB group numbers directly. Copy the numbers somewhere safe if you plan to clear browser storage.

Each pattern encodes one bit of a group number from 1 to 170. The bridge rejects duplicate and overlapping groups. Group n begins at DMX channel 3 × (n − 1) + 1.

## Controls

Press **1** for rainbow, **2** for chase, **3** for breathing red, **4** for mouse control or **0** for blackout. Click outside the map field before using keyboard shortcuts. Ctrl+C stops the bridge. Missing updates for two seconds trigger black frames.

## Network

Computer Ethernet 192.168.60.2/24, T-790K 192.168.60.22, MADRIX mode, one universe per port, DMX 250K. The bridge preserves the original transmission method and mirrors each frame to **all eight outputs** (Art-Net 152–159) with ArtSync to 192.168.60.255. Keep unrelated fixtures disconnected on this dedicated test setup. No Node.js dependencies are needed.
