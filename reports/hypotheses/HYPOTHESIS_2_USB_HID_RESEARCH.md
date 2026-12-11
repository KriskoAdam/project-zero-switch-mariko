# Hypothesis 2 — USB HID report-descriptor research

**Date:** 2026-12-11  
**Scope:** Public standards/platform documentation, offline descriptor corpus, and host-only Raspberry Pi lab plan. No Switch was connected and no malformed descriptor was transmitted.  
**Verdict:** **NOT TESTED — BLOCKER: no console and no target call path to a report-descriptor parser. No vulnerability demonstrated.**

## What public sources establish

**CONFIRMED — public_source:** USB HID 1.11 defines HID descriptors and report descriptors, including report items and parser behavior; USB-IF describes the class definition as the format/device-driver contract and notes that unknown information can be skipped. See [USB-IF HID specifications](https://usb.org/hid) and the [HID 1.11 PDF](https://www.usb.org/sites/default/files/documents/hid1_11.pdf). These are normative format sources, not evidence of Nintendo's implementation.

**CONFIRMED — public_source, reverse-engineered:** Switchbrew documents Switch USB services and the `hid` service surface, but those service tables do not by themselves identify the exact process/function that parses a third-party USB HID report descriptor. See [USB services](https://switchbrew.org/wiki/USB_services) and [HID services](https://switchbrew.org/wiki/HID_services).

**UNKNOWN:** Whether the retail Switch host stack accepts generic USB HID keyboards at the relevant UI/state, which sysmodule owns HID report parsing, whether the stack uses a custom parser, and whether HOS 23.0.1 routes these malformed forms to a parser were not demonstrated. It would be inaccurate to state that `hid` sysmodule is definitely the parser merely because `hid` service APIs exist. Prior repo USB captures concern the Switch's own USB function/MTP/HID mode, not a peripheral presenting a descriptor to the console.

**Context only:** Other operating systems have had bugs in device-descriptor parsers, but that is not transferable evidence for the Switch. No Switch-specific HID report-descriptor vulnerability was identified in the sources reviewed here. Public Nintendo advisories should be checked for a new report before hardware testing: [Nintendo security notices](https://www.nintendo.com/security-advisories/en/index.html).

## Offline descriptor corpus

`scripts/hypotheses/generate_hid_descriptors.py` writes one baseline keyboard **report descriptor** and one-change variants: extreme Report Count, extreme Report Size, logical minimum greater than maximum, short-item size mismatch, missing End Collection, and a reserved item type. It emits only descriptor bytes and a hash manifest. It does not construct USB device/configuration descriptors, enumerate a gadget, send reports, or transmit over USB. Exact host parser behavior is intentionally not predicted.

Generate locally:

```sh
python3 scripts/hypotheses/generate_hid_descriptors.py --out /tmp/t3-hid
```

## Pi Zero 2 W host-only lab guide

The Pi Zero 2 W supports USB OTG on its USB data port; Raspberry Pi documentation explicitly distinguishes that port from PWR IN. See [Raspberry Pi Zero documentation](https://www.raspberrypi.com/documentation/computers/zero.html) and its [USB gadget mode note](https://www.raspberrypi.com/news/usb-gadget-mode-in-raspberry-pi-os-ssh-over-usb/). The Linux kernel’s `f_hid` gadget function can expose a chosen HID report descriptor when built/enabled; availability varies by kernel/config. This guide verifies the **host lab only**.

1. Use Raspberry Pi OS on a Pi Zero 2 W and a data-capable micro-USB cable. Connect the port closest to HDMI (USB/OTG), never PWR IN. Keep the first enumeration target to a MacBook or Linux test host.
2. Check kernel/configfs support locally (`mount | grep configfs`, `ls /sys/kernel/config/usb_gadget`, and `sudo modprobe libcomposite`; module presence may differ). Do not install or change kernel packages as part of this procedure. If configfs or `functions/hid.*` is unavailable, stop and mark the host setup blocked.
3. Prepare one descriptor file from the generated corpus. Configure configfs using a VID/PID allocated for your isolated lab (do not copy the example IDs below; fill in your own locally assigned values). Example setup, assuming configfs is mounted and a host-only ID has been selected:

   ```sh
   G=/sys/kernel/config/usb_gadget/t3lab
   sudo mkdir -p "$G"
   echo 0x0200 | sudo tee "$G/bcdUSB"
   echo 0x0100 | sudo tee "$G/bcdDevice"
   echo 0xYOUR | sudo tee "$G/idVendor"   # replace with lab-assigned hexadecimal ID
   echo 0xYOUR | sudo tee "$G/idProduct"  # replace with lab-assigned hexadecimal ID
   sudo mkdir -p "$G/strings/0x409" "$G/configs/c.1/strings/0x409"
   echo t3-lab-unique | sudo tee "$G/strings/0x409/serialnumber"
   echo ResearchLab | sudo tee "$G/strings/0x409/manufacturer"
   echo HIDDescriptorTest | sudo tee "$G/strings/0x409/product"
   echo OfflineCorpus | sudo tee "$G/configs/c.1/strings/0x409/configuration"
   sudo mkdir -p "$G/functions/hid.usb0"
   echo 1 | sudo tee "$G/functions/hid.usb0/subclass"
   echo 1 | sudo tee "$G/functions/hid.usb0/protocol"
   wc -c < /tmp/t3-hid/valid_keyboard.bin | sudo tee "$G/functions/hid.usb0/report_length"
   sudo sh -c 'cat "$1" > "$2"' sh /tmp/t3-hid/valid_keyboard.bin "$G/functions/hid.usb0/report_desc"
   sudo ln -s "$G/functions/hid.usb0" "$G/configs/c.1/hid.usb0"
   ls /sys/class/udc  # select the Pi UDC name; empty means stop
   echo UDC_NAME | sudo tee "$G/UDC"  # replace UDC_NAME with the listed name
   ```

   For each variant, first unbind (`echo '' | sudo tee "$G/UDC"`), write that case’s byte count and file to `report_length` / `report_desc`, then bind again. Check actual configfs attributes and `dmesg`; kernel behavior varies. Do not send HID reports or keystrokes. If the function rejects a malformed report descriptor before enumeration, record that as host gadget rejection, not a Switch result.
4. On Linux host, capture enumeration with `sudo modprobe usbmon`, `lsusb -v`, and (if already installed) Wireshark/tshark on the matching usbmon interface. Record control descriptor request/response bytes and host result. On macOS, `system_profiler SPUSBDataType` provides basic enumeration; that output alone does not prove the report-descriptor bytes received. If descriptor-level capture is unavailable, label it UNKNOWN rather than infer.
5. For each file, record host OS/kernel, Pi OS/kernel, gadget attributes, exact corpus SHA-256, enumeration result, any parser diagnostics, and whether the report descriptor bytes match. Run baseline first, then one variant at a time; power-cycle/unbind between trials if the host caches descriptors.
6. This is a safe parser/harness check on Mac/Linux, **not** a Switch result. Do not connect any malformed variant to a Switch in this phase.

Useful references: [Linux USB gadget configfs documentation](https://docs.kernel.org/usb/gadget_configfs.html) and [Raspberry Pi Zero 2 W documentation](https://www.raspberrypi.com/documentation/computers/zero.html). The precise command syntax for a custom `f_hid` gadget depends on kernel version and is deliberately not presented as universally valid.

## Exact confirmation and refutation criteria

**Confirmation on Switch requires:** identified HOS/build and exact parser owner; USB capture proving the console received the intended report descriptor; deterministic baseline behavior; then an individual malformed descriptor causes reproducible parser-specific abnormal behavior (structured error, crash/restart/hang) with logs/state and controls. A user-interface refusal alone confirms descriptor rejection, not a vulnerability.

**Bounded refutation:** for a specified HOS build and test corpus, captures show every descriptor either rejected/normalized safely or accepted without abnormal behavior, and relevant failure paths return normally. This refutes only those inputs/build/state. It does not prove all HID descriptors safe.

## Status

| Claim | Status | Evidence class |
|---|---|---|
| HID report descriptor format | CONFIRMED | public_source (USB-IF) |
| Switch USB/HID services exist | CONFIRMED | public_source reverse engineering (Switchbrew) |
| Exact Switch parser/process/call path | UNKNOWN | no verified target artifact or call flow in current task |
| Pi Zero 2 W can act as OTG device | CONFIRMED | public_source (Raspberry Pi) |
| Generated descriptors enumerate on host | NOT TESTED | no Pi/host run performed |
| Switch receives malformed descriptor | NOT TESTED | no console; no transmission |
| Vulnerability / jailbreak | NOT DEMONSTRATED | no target evidence |
