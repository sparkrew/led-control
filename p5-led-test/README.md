# p5.js LED tube test

Run this standalone demo on the Raspberry Pi with Python 3.7+ and Chromium.
Stop any other Art-Net sender using UDP port 6454 first.

From the repository root run

```sh
python3 p5-led-test/server.py
```

Open [the local sketch](http://127.0.0.1:8000) on the Pi. Chromium loads
p5.js from jsDelivr, so the first load requires internet access. The rainbow
starts immediately. Press **1** for rainbow, **2** for chase, **3** for
breathing red, **4** for mouse control, or **0** for blackout.
Ctrl+C stops the bridge. It also sends black frames when the sketch stops
sending updates for two seconds.

## Tested tube configuration

The Pi uses 192.168.60.2/24 on Ethernet. The T-790K at 192.168.60.22
uses MADRIX mode, one universe per port and DMX 250K. The tube is on OUT1.
The bridge mirrors each frame to **all eight outputs** (Art-Net 152–159)
and broadcasts ArtSync to 192.168.60.255. Use this on the dedicated test
link with only the test tube connected. Check the network constants and
PIXEL_MAP in server.py before using a different setup.

Edit sketch.js to change the animation. Each POST to /led contains 24 RGB
triplets in physical order. PIXEL_MAP translates each triplet to the
tube's measured one-based RGB group, where group n starts at DMX channel
3 × (n − 1) + 1. This demo runs independently of the Node.js examples.
