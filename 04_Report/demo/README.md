# Smart Doorbell for Remote Delivery Signatures

Hang-Wu Lin (b09605011), Introduction to IoT, National Taiwan University, 2026

A resident who is away signs for a parcel on a phone. The signature creates a one-time QR code, and only that code opens the parcel box. All clips were filmed on December 30, 2026.

## One delivery, step by step

| Step | Clip |
|---|---|
| **1. The courier chooses the item and presses the bell.** The server checks that the item is assigned to this courier and this door. | <img src="gif/1_ring.gif" width="220"> |
| **2. The resident checks the request.** The phone shows the item and a live view of the door. The door screen counts down. | <img src="gif/2_check.gif" width="220"> |
| **3. The resident signs.** The phone signs the item, door, courier, time and handwriting with its own key. | <img src="gif/3_sign.gif" width="220"> |
| **4. The courier scans the one-time QR code.** It appears only after the signature has been checked. | <img src="gif/4_scan.gif" width="220"> |
| **5. The box unlocks and the courier puts the item in.** | <img src="gif/5_load.gif" width="220"> |
| **6. The box checks the item and locks.** The light sensor on the inner lid must find an item before the box locks. | <img src="gif/6_lock.gif" width="220"> |
| **7. The delivery is recorded.** Both phones show the stamp. | <img src="gif/7_delivered.gif" width="220"> |
| **8. The resident opens the box with a key and takes the item.** | <img src="gif/8_pickup.gif" width="220"> |

## When something goes wrong

| Case | Clip |
|---|---|
| **A false resident signs first.** The tablet signs, but no QR code appears. The code appears only after the genuine phone signs. | <img src="gif/a_two_residents.gif" width="220"> |
| **A false courier.** At the end the tablet is told that it was the false courier (red stamp). The delivery belongs to the assigned phone. | <img src="gif/a_result.gif" width="220"> |
| **Nobody signs.** The request expires, the box stays locked and the bell returns to the start. The wait is cut from the clip. | <img src="gif/b_nobody_signs.gif" width="220"> |
| **The box is closed with nothing inside.** The screen asks the courier to open the lid and put the item in. | <img src="gif/c_no_item.gif" width="220"> |
| **Still no item after 90 seconds.** The red light turns on and the delivery is not recorded as complete. | <img src="gif/c_red_light.gif" width="220"> |

## What the courier sees

| Two versions | Clip |
|---|---|
| **Version 1:** the handwriting with a watermark. **Version 2:** only the result of the check. The last screen also tests the same signature on another item and with another drawing; both are refused. | <img src="gif/d_two_views.gif" width="220"> |

## Full videos

1. [Genuine and false phones](video/01_real_and_false_phones.mp4) (2:38)
2. [Failure cases](video/02_failure_cases.mp4) (5:10)
3. [What the courier sees](video/03_what_the_courier_sees.mp4) (1:26)
