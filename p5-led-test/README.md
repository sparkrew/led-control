# Four daisy-chained LED tubes with p5.js

Run the Python bridge on the Linux laptop or Pi with Python 3.7+ and Chromium. Stop other Art-Net senders using UDP 6454. From the repository root run

```sh
python3 p5-led-test/server.py
```

Open [the sketch](http://127.0.0.1:8000) in Chromium on that computer. The first load needs internet access for p5.js from jsDelivr. Use the same browser profile and URL to keep your calibration.

## First two tubes

All four tubes share OUT1. The sketch starts with these groups and skips the unused channels between them.

| Tube | Physical direction in the calibration photos | Pixels | RGB groups | DMX channels |
| --- | --- | --- | --- | --- |
| Lower | Right to left, controller to joint | 1–24 | 25–48 | 73–144 |
| Upper | Left to right, joint to free end | 25–48 | 73–96 | 217–288 |

Press **2** to check that the dot crosses the joint from the lower left to the upper left. No address writing or manual calibration is required for this pair.

## Add tubes 3 and 4

The page starts with output off. Leave the first two tubes in their original order. Each tube has 24 RGB sections. The new tubes have no assumed addresses.

1. Click **Check addresses**. With the default pair, expect red on tube 1, blue on tube 2 and white on unused groups. Red or blue on new tubes suggests overlap. White alone cannot rule out overlap between the new tubes.
2. Select **Map tubes 3 and 4**. For each of eight patterns, mark the white sections in each row. Count from 1 at each tube's input to 24 at its output. Leave dark sections unmarked. Press **Next** between patterns, then **Calculate map**. Alternatively, take one photo per pattern with both tubes visible and use the decoded numbers in the fields.
3. Each field accepts a starting RGB group for 24 consecutive groups or a list of 24 groups in physical order. Leave trailing unmapped tubes blank. **Save and test chase** stores the maps locally and runs the dot across the chain. Reverse any backward tube using its button and save again.

Each pattern represents one bit of a one-based RGB group, starting with the least significant bit. A lit section in pattern k adds 2^(k-1) to its group number. Valid groups are 1–170. Group n begins at DMX channel 3 × (n − 1) + 1. The bridge rejects duplicate groups. Sections sharing addresses on one output cannot be controlled independently. This app never writes hardware addresses.

## Controls

Press **1** for rainbow, **2** for chase, **3** for breathing red, **4** for mouse control or **0** for blackout. Click outside the map field before using keyboard shortcuts. Ctrl+C stops the bridge. Missing updates for two seconds trigger black frames.

## Network

Computer Ethernet 192.168.60.2/24, T-790K 192.168.60.22, MADRIX mode, one universe per port, DMX 250K. The bridge preserves the original transmission method and mirrors each frame to **all eight outputs** (Art-Net 152–159) with ArtSync to 192.168.60.255. Keep unrelated fixtures disconnected on this dedicated test setup. No Node.js dependencies are needed.
