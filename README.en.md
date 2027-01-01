# CASIO QV-70 Revival — Using a 1997 digital camera in 2027

[日本語](README.md) | English

This is a record of bringing a CASIO QV-70 back into everyday use with a Windows XP virtual machine on Windows 11. It covers the actual workflow, not just the successful outcome: shooting, transferring images over RS-232C, exporting a whole album in four formats, and making a modern USB-to-serial adapter connect automatically.

**Experiment date: January 1, 2027. Tested on one QV-70 unit.** Other QV models and VMware releases may behave differently. This is an independent project, not an official CASIO, BUFFALO, or VMware publication.

## 1. Why a QV-70 today?

For me, a camera was first and foremost a tool for documenting things. In middle school I took a CASIO compact camera to museums and aquariums and photographed whatever caught my attention. Some of those photographs are still in use as desktop wallpapers. I have a soft spot for the rather impersonal way that camera rendered its subjects, as though it was recording physical objects rather than trying to flatter the people in the picture.

In late 2026 I bought a little digital camera called Emote for ¥550 at a second-hand shop. Its packaging advertised 640×480 images, but in practice it looked surprisingly clean compared with the early digital photographs I wanted. It had a front-facing camera, too, though I found its field of view rather narrow and could not retrieve images from its internal memory. An older toy camera marked YSN DXSI, bought for around ¥330, delivered the rough, streaky images I preferred once I had installed Windows XP for its transfer software. Whether those streaks were related to the power supply remains a hypothesis, not a finding.

The goal became finding a genuinely old digital camera with an LCD. I looked at early toy-camera examples and the QV-10 and QV-11, then settled on a QV-70 offered with its cables.

There was also a topical, admittedly tongue-in-cheek motivation. Demand for memory from AI-related data centres contributed to rising flash-storage prices in 2026. What if I simply used a camera that did not need a memory card? The experiment is not proof of financial savings: an adapter, a virtual machine, and considerable time were still required.

## 2. The unit I bought

The camera cost ¥2,780 on Mercari. It came with the camera body, a CASIO-branded serial PC cable, a dedicated video cable with a yellow RCA connector, and a soft case. Batteries were unexpectedly included despite the listing saying otherwise.

The seller had checked power, the LCD and shutter operation, but had not tested the cables. I confirmed shooting and serial image transfer after receiving it, then submitted my buyer rating. The video cable has not yet been tested.

## 3. Model history and specifications

The QV-10 appeared in 1995 and helped popularise consumer digital cameras that let owners inspect a picture immediately on a built-in LCD. The QV-70 was announced on August 21, 1997, and released on August 23. It inherited the QV-11’s basic specifications and was the first QV camera with an optical viewfinder, allowing the LCD to be switched off to save power. Its volume and weight were approximately 67% and 88% of the QV-11’s, respectively, according to contemporary reporting by PC Watch. It is part of the early QV lineage, but I have not established whether its circuit board is identical to that of a QV-10 or QV-11, or why CASIO made particular manufacturing decisions.

The following are manufacturer specifications from the Japanese manual, pp. 90–92, and contemporary reporting. The Japanese launch list price was ¥38,000.

| Item | Specification |
|---|---|
| Sensor | 1/5-inch CCD, 250,000 total pixels |
| Computer output | 320×240, 76,800 pixels, 4:3 |
| Storage | 2 MB internal flash, up to 96 images, JPEG-based recording |
| Lens | 5.2 mm f/2.8, fixed focus, normal/macro switch |
| Aperture | Manual selection between f/2.8 and f/8 |
| Focus range | f/2.8: 0.6–3 m normal, 12–14 cm macro; f/8: 0.4 m to infinity normal, 10–18 cm macro |
| Metering/exposure | CCD-based centre-weighted TTL metering, aperture-priority AE, ±2 EV in 0.25 EV increments |
| Shutter | Electronic, 1/8–1/4000 sec, automatically controlled |
| White balance | Automatic |
| Self-timer | 10 seconds |
| LCD | 1.8-inch colour TFT, manufacturer-rated 61,380 pixels |
| Connections | DIGITAL terminal, NTSC composite video output, external power input |
| Power | Three AA alkaline or lithium primary cells, or specified AC adapter |
| Dimensions/weight | 103×66×34 mm; around 150 g without batteries |

There is no autofocus or optical shooting zoom. The ZOOM button enlarges an image during playback; the plus/minus controls can adjust exposure during shooting. Select f/8 for greater depth of field where light permits, and respect the distance ranges and light warnings. The precise 35 mm-equivalent field of view has not been measured, so I do not present a guessed equivalent focal length as a specification. The QV-70's lens assembly does not rotate for selfies like the QV-10/11.

## 4. Tested environment and required equipment

| Item | Environment used |
|---|---|
| Host | Windows 11 x64, AMD Ryzen 7 9700X, 32 GB RAM, RTX 5060 Ti 16 GB |
| Virtualisation | VMware Workstation (the screen reported hardware compatibility with Workstation 17.5 or later; exact application build was not recorded) |
| Guest | Windows XP Professional, 4 GB RAM, 1 vCPU, 40 GB IDE virtual disk |
| Camera cable | CASIO-branded PC serial cable with a 9-pin D-sub connector; exact model not confirmed. The manual lists QC-1D for IBM PC/AT compatibles |
| USB adapter | BUFFALO BSUSRC0705BS/N, 0.5 m, RS-232C, FTDI FT231X family |
| XP driver | BUFFALO BSUSRC07 Ver. 2.08.24, bsusrc07-2.08.24.exe |
| Transfer application | QV-LINK 2.6E from the 1998 LK-12S CD-ROM |
| Port | COM3 in this setup; other systems may assign a different number |
| Power | Three AA batteries; the manufacturer also recommends a specified AC adapter for extended communications |

Connect the equipment as shown below. A TTL-level USB UART adapter is not a substitute for a real RS-232C adapter. The yellow composite-video cable is a separate interface.

```mermaid
flowchart LR
  Q["QV-70 DIGITAL terminal"] --> C["CASIO PC cable"]
  C --> U["USB–RS-232C adapter"]
  U --> W["Windows 11 / VMware USB passthrough"]
  W --> X["XP: USB Serial Port (COM3)"]
  X --> L["QV-LINK 2.6E"]
  L --> F["CAM / BMP / TIFF / JPEG"]
  F --> S["Shared folder → host"]
```

Windows XP is an unsupported OS. Keep the guest offline and use drivers and applications from sources you trust. Check downloaded files on the host before transferring them. No third-party installers, OS images, CD images or product keys are redistributed in this repository.

## 5. Fresh setup: the shortest working route

### 5.1 Start XP and prepare the files

Use an existing XP installation or legitimate installation media. If the VM starts normally, skip the VM recovery section below. VMware Tools shared folders make it easier to move installers and exported photographs between guest and host.

1. Obtain and extract [BUFFALO's BSUSRC07 driver Ver. 2.08.24](https://www.buffalo.jp/support/download/detail/?dl_contents_id=62339).
2. Copy the extracted `CDM 2.08.24 WHQL Certified` directory into the XP guest.
3. Obtain the QV-LINK 2.6 LK-12S CD. The copy used was located at [Internet Archive](https://archive.org/details/casioqvlink2.6lk12s1998); check rights and terms before use. Mount the ISO in the VM's virtual CD/DVD drive.
4. Run the CD's `SETUP.EXE` inside XP and install QV-LINK. Using XP also avoids issues with older installers that cannot run under modern 64-bit Windows.

### 5.2 Pass the USB adapter through to XP

Plug the adapter into the host. In VMware choose **VM → Removable Devices → Future Devices USB HS SERIAL CONVERTER → Connect (Disconnect from host)**. The precise displayed device name can vary. The host and guest do not simultaneously own the same passed-through USB device.

In XP's Found New Hardware Wizard, decline Windows Update and choose to install from a specified location. Point the wizard at the extracted driver folder. Two devices are installed in succession: USB Serial Converter and USB Serial Port. Complete the wizard for both. They were recognised successfully on this unit.

Open Run inside XP and execute `devmgmt.msc`. Under Ports (COM & LPT), look for USB Serial Port (COM3). If Windows assigns a different COM number, use that number in the next step.

### 5.3 Export the pictures with QV-LINK

1. Connect the camera to its PC cable and switch it to PLAY with a reliable power source.
2. Launch QV-LINK. Under File → Preferences, select the detected COM port (COM3 here) and run the communication test.
3. Open the camera album and retrieve thumbnails.
4. Open the batch **Back Up Camera Images** dialog. Select a destination in Folder/Drives; use New Album if required. Select CAM as Image Format and click OK.
5. Repeat for the desired derivatives—BMP, TIFF and JPEG. All eight images were successfully exported in each format. Use consistent base filenames where the dialog permits, distinguished by their extensions.
6. Open the exported files and verify their contents and count before deleting anything from the camera.

Do not unplug the cable, turn the camera off, or change its REC/PLAY switch during communication. Replace weak batteries before starting. A memory reset is not part of normal transfer and could destroy data.

### 5.4 Copy to Windows 11

An example local path inside XP is `C:\QV70_CAM`. If the VMware shared folder is named Downloads, open `\\vmware-host\Shared Folders\Downloads` in XP's Explorer. Copy the exported files there; they will appear in the corresponding host directory. If the old QV-LINK dialog cannot handle UNC paths, export to a local guest folder first. Desktop shortcuts to both folders are useful.

Organise the host's photographs by shooting date and keep installers separate from image data. Eject a mounted virtual ISO before moving it. Back up the complete VM directory after a full guest shutdown.

## 6. What went wrong and how it was fixed

### 6.1 An existing XP virtual machine would not start

The VM was initially suspended. VMware reported that it could not open the VMCI kernel device, that DevicePowerOn failed, and that the host did not meet the VMFeature graphics requirement.

I first checked and started the relevant Windows services from an elevated host PowerShell. Execute individual commands, not the prompt or printed output.

```powershell
sc.exe query vmci
sc.exe query VMAuthdService
sc.exe query VMUSBArbService
sc.exe start vmci
sc.exe start VMAuthdService
sc.exe start VMUSBArbService
```

VMCI was initially stopped and switched to RUNNING after starting it. VMAuthdService had stopped with exit code 1067; VMUSBArbService had also stopped. Both subsequently reached RUNNING. Pasting the PowerShell prompt and its previous output back into the shell produced a ParserError; only the commands themselves belong in the shell.

Starting the services was not enough to restore the VM. During an attempted VMX edit, VMware also reported that the configuration file was corrupt. This made the importance of preserving the file's encoding and retaining a backup rather obvious.

Eventually, after closing VMware and creating a backup, the following entries were changed:

```ini
vmci0.present = "FALSE"
mks.enable3d = "FALSE"
checkpoint.vmState = ""
```

The associated suspended-state file (.vmss) was renamed as a backup rather than deleted, and the guest then booted normally. Discarding a suspended state can lose work that was not saved to disk. Do not delete virtual disks (.vmdk) or snapshot files. Back up first. I did not isolate which individual change resolved the error; disabling VMCI and 3D graphics may affect normal VM features, so these changes are not a blanket setup recommendation.

### 6.2 The adapter was no longer recognised after restarting the VM

The guest driver had worked, yet the communication test failed after starting XP again. Manually connecting the adapter in VMware's Removable Devices menu immediately restored communication. At that point the serial cable was demonstrably functional.

I considered remembering a dedicated USB connection rule in VMware's device-selection dialog, but neither the selection dialog nor a Forget Connection Rule entry appeared on this system.

### 6.3 Identify the USB adapter and add automatic connection

Read the VM log from the host PowerShell, replacing the path with that of your own VM:

```powershell
Select-String -Path 'C:\Virtual Machines\Windows XP Professional\vmware.log' -Pattern 'USB: Found device' | Select-Object -Last 30
```

The relevant device information was as follows (unique device identifiers removed):

```text
name:Future\ Devices\ USB\ HS\ SERIAL\ CONVERTER
vid:0403 pid:6015 speed:full family:vendor
```

The device was identified by vendor ID 0403 and product ID 6015. With the VM fully shut down and a backup taken, the following was added to its VMX (use an available device index):

```ini
usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
```

The autoclean option preserves the rule even when the device is absent. Since VID/PID identifies a type of device rather than an individual adapter, use care if more than one identical device is attached. The included [PowerShell helper](scripts/setup-usb-autoconnect.ps1) has been made more conservative about conflicting rules and backups. It serves the same purpose as the original interactive command, but the revised helper itself has not been run on the actual Windows machine.

After fully shutting down the guest and closing Workstation, run the helper from the repository root in host PowerShell. First preview the change; add `-Apply` only after reviewing it. The helper refuses to edit a configuration with other existing automatic connection rules.

```powershell
.\scripts\setup-usb-autoconnect.ps1 -VmxPath 'C:\Virtual Machines\Windows XP Professional\Windows XP Professional.vmx'
```

```powershell
.\scripts\setup-usb-autoconnect.ps1 -VmxPath 'C:\Virtual Machines\Windows XP Professional\Windows XP Professional.vmx' -Apply
```

The [read-only diagnostic helper](scripts/diagnose-vmware.ps1) accepts the same `-VmxPath` argument and reports the relevant services and log excerpts. These new helper scripts have not been tested on a Windows machine.

### 6.4 Automatic connection still failed

After rebooting the guest, the adapter still did not connect. Inspection of the VMX and log returned:

```text
usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
vmx DICT usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
vmx USB: Search for USB devices to connect (vid:0403 pid:6015).
vmx USBArbLib: OUT SET_AUTO_CONNECT: Not connected to arbitrator, autoconnect(0) ...
```

The VM had read the rule and attempted to locate the adapter, but it had not established communication with VMware's USB Arbitration Service (VMUSBArbService). Whether the service was stopped or simply not ready at that moment was not determined.

After shutting down all VMs and closing Workstation, I ran the following **one line in an elevated host PowerShell**:

```powershell
Set-Service -Name VMUSBArbService -StartupType Automatic -ErrorAction Stop; Restart-Service -Name VMUSBArbService -ErrorAction Stop; (Get-Service VMUSBArbService).WaitForStatus('Running','00:00:15'); Get-Service VMUSBArbService | Format-Table Name,Status,StartType
```

```text
Name             Status StartType
----             ------ ---------
VMUSBArbService  Running Automatic
```

With the USB adapter still plugged in, I started XP and successfully ran the QV-LINK communication test without manually connecting the device. Persistence across a complete Windows host reboot and behaviour with multiple identical adapters have not yet been verified.

## 7. File formats and measured results

The same eight photographs were exported in CAM, BMP, TIFF and JPEG for a total of 32 files. All directly decodable images were 320×240 RGB. The encoded files were kept unchanged and compared using Python and Pillow.

| Format | First image size | Purpose |
|---|---:|---|
| CAM | 26,456 B | CASIO proprietary transfer/archive original |
| BMP | 230,454 B | Export without additional lossy compression |
| TIFF | 230,604 B | Same (uncompressed in this output) |
| JPEG | 17,000 B | Viewing and sharing; re-encoding introduced pixel differences |

All eight BMP/TIFF pairs were identical at every decoded RGB pixel. The JPEGs differed from their corresponding BMPs; the per-channel mean absolute error ranged from about 1.85 to 4.23 on the 0–255 scale across images and channels. This compares QV-LINK's exports, not raw CCD sensor readings.

The [CSV with all eight measurements](data/measurements.csv) and [analysis script](scripts/analyze-images.py) are provided. The actual photos and CAM originals have been excluded from the publication-ready package because they show private indoor settings and people. Future tests can use publicly shareable subjects.

To reproduce the comparison with a directory or ZIP containing all four formats for each matching QV70_### basename, run:

```bash
python -m pip install -r requirements.txt
python scripts/analyze-images.py /path/to/exports.zip results.csv
```

The script refuses to overwrite an existing CSV.

### EXIF and capture time

- All eight JPEGs had zero EXIF tags; a JFIF header was present.
- TIFFs had 14 structural tags including dimensions, bit depth, strip offsets and 72 dpi, but no capture date, camera model or exposure information.
- No EXIF was found in the BMP files.
- The CAM files begin with the bytes `07 20 4D 4D`; each header contains the ASCII string `QV-10 series`. No EXIF signature was found. The proprietary fields have not been fully decoded. The string does not establish that the circuit board or sensor is identical to the QV-10.
- ZIP entry modification timestamps ran from 2027-01-01 19:30:36 to 19:33:18 (recorded local time). They follow the export order by format and refer to saving/transfer activity, not shutter release times.

The EXIF standard was established in 1995. Early QV cameras used the proprietary CAM format, so contemporary EXIF-based workflows do not necessarily apply to this model. The Japanese QV-70 manual does not list a clock or date/time-setting feature. Recovery of precise capture times from the camera files has not been demonstrated.

My proposed archive policy is to preserve CAM files unchanged, keep either BMP or TIFF as an analysis derivative, and use JPEG for everyday viewing. If adding metadata later with a tool such as ExifTool, enter only known maker/model/date information. Do not record export times as if they were original capture times.

## 8. What the pictures look like

I photographed stacks of books, a calendar, a desk and a kitchen. The results showed visible chromatic noise in shadows, coloured fringes around small characters, clipped highlights, soft edges and relatively flat-looking skin tones. To my eye they resemble still frames from old video recordings rather than highly processed smartphone images.

These samples were transferred digitally through the serial connection; no analog video capture was involved. The observed artifacts therefore do not require an extra analog capture stage. However, the individual contributions of the CCD, optics, exposure, internal processing and QV-LINK decoding have not been isolated. Neither battery voltage nor a hardware fault has been established as the cause.

## 9. Alternatives and future experiments

- **Dedicated floppy drive:** the FD-10 / FD-10v described in the manual (Japanese pp. 82–83) supports a dedicated connection cable, MS-DOS-formatted 3.5-inch 2DD/2HD disks and CAM files. A normal USB floppy drive cannot simply be connected directly to the camera. This route has not been tested.
- **Composite video:** the yellow RCA cable and a compatible NTSC capture device can capture played-back photographs. The manual limits television viewing to previously recorded images; this is not evidence of native video recording or a live camera feed. Additional colour bleeding and capture artefacts are future tests.
- **Direct transfer on modern hosts:** libgphoto2's Casio protocol documentation and projects such as WebQV offer other approaches. Compatibility with the QV-70 and this particular adapter has not been verified. XP is one working method, not necessarily the only one.
- Shoot matching scenes with the QV-70, DXSI and a modern iPhone, separating the effects of optics, exposure, field of view, compression and analog conversion.
- Photograph miniatures at Tobu World Square to explore whether very low resolution makes their scale less obvious.
- Investigate an iPhone camera processing pipeline based on controlled comparisons of public, non-private samples, including colour, resolution, clipping, fringing and noise. A simple retro filter should not be assumed to reproduce the original imaging chain perfectly.

## 10. References and software locations

- [CASIO QV-70 Japanese manual](https://support.casio.jp/manualfile.php?cid=001002009) — operation, connections pp. 80–83, and specifications pp. 90–92.
- [CASIO QV-70 Owner's Manual (English)](https://support.casio.com/pdf/001/qv70.pdf)
- [PC Watch: QV-70 with optical viewfinder (August 21, 1997, Japanese)](https://pc.watch.impress.co.jp/docs/article/970821/casio.htm)
- [BUFFALO BSUSRC07 XP driver Ver. 2.08.24](https://www.buffalo.jp/support/download/detail/?dl_contents_id=62339)
- [QV-Link 2.6 LK-12S (archive location)](https://archive.org/details/casioqvlink2.6lk12s1998)
- [Broadcom Community: Automatically connecting USB devices at virtual machine power on](https://community.broadcom.com/vmware-cloud-foundation/blogs/jahnin-rajamoni/2026/12/02/automatically-connecting-usb-devices-at-virtual-machine-power-on)
- [Broadcom Community: USB Arbitration Service fails to start](https://community.broadcom.com/vmware-cloud-foundation/blogs/jahnin-rajamoni/2026/12/04/vmware-usb-arbitration-service-fails-to-start-in-vmware-workstation)
- [UK National Archives PRONOM: Casio QV CAM (fmt/1772)](https://pronom.nationalarchives.gov.uk/fmt/1772)
- [CIPA: Overview of EXIF 3.0 (English)](https://www.cipa.jp/std/documents/e/Exif3.0-Overview_E.pdf)
- [libgphoto2: Casio serial protocol](https://github.com/gphoto/libgphoto2/tree/master/camlibs/casio)
- [QV-100 Windows 11 transfer / WebQV (independent experiment, Japanese)](https://darekasan-net.hatenablog.com/entry/2025/03/12/214851)
- [Digital Camera Watch: memory-card price revisions (January 6, 2026, Japanese)](https://dc.watch.impress.co.jp/docs/news/2075941.html)

This account has been reconstructed from actual session logs, the QV-70 manual and measurements of eight images. Generalised paths and revised helper scripts are labelled as such, and untested alternatives are kept separate from the confirmed results. Publication and licensing choices remain with the owner.
