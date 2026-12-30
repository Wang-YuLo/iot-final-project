# Remote Signing for Parcel Delivery

Sign for a parcel while away from home. The signature creates a one-time QR code, and only that code opens the parcel box at the door.

**[Demo page with a clip for every step](https://wang-yulo.github.io/iot-final-project/)** | [Report (PDF)](04_Report/report/report.pdf) | [Slides (PDF, Chinese)](04_Report/slides/遠端簽收包裹.pdf)

![The box in use](04_Report/figures/08_photos.jpg)

## How one delivery works

1. The courier chooses the item and presses the bell.
2. The resident's phone shows the item and a live view of the door, and the resident signs.
3. The server checks the signature, and the door screen shows a one-time QR code.
4. The courier scans it, the box unlocks, and the item goes in.
5. A light sensor finds the item, the latch locks, and the delivery is recorded.

Full videos: [genuine and false phones](https://youtu.be/hzGaMZJl6j4), [failure cases](https://youtu.be/4C2aD_EirHs), [what the courier sees](https://youtu.be/nZIEdZ_aJvE).

## Architecture

![Four layers](04_Report/demo/architecture.svg)

## Results

| Test | Result |
|---|---|
| Deliveries on the finished box | 14 of 16 completed; the other two were not recorded as delivered |
| Bell to locked, by people | 45 s on average (27 to 64 s) |
| Forged signatures and invalid scans | 158 of 158 refused |

## Files

| Folder | Content |
|---|---|
| [03_Project/src](03_Project/src/) | Arduino firmware, MQTT gateway, server, web pages, tests |
| [03_Project/data](03_Project/data/) | Test records |
| [03_Project/manual](03_Project/manual/) | Assembly and wiring manual (Chinese) |
| [01_Research/trials/doorbell_laser](01_Research/trials/doorbell_laser/) | Laser-cutting files for the box |
| [02_Proposal](02_Proposal/), [04_Report](04_Report/) | Proposal, report, slides, demo page |

## Run it

On a Raspberry Pi 4 with the UNO connected by USB:

```bash
cd 03_Project/src
bash start.sh 3
```

`start.sh` prints the public address. The number is the stage: 1 shows the courier the watermarked signature, 2 adds the key on the resident's phone, 3 adds the courier assignment check.

Hang-Wu Lin, National Taiwan University, Introduction to IoT, 2026. Built with the help of Claude Code and Codex.
