# MakerBot Replicator Z18 – Orca Slicer 2.3 Setup (README)

**Updated:** 2025-08-16

This guide covers **Linux** and **Windows**:
- Download & install **Orca Slicer 2.3** (from GitHub)
- Install **Python 3.8**
- Install the converter script **Orca_gcode_2_Makerbot_Z18.py**
- Configure Orca Slicer
- Create & configure the **MakerBot Replicator Z18** (printer/extruder/nozzle presets)
- Use the Master Bundle (v6) incl. Extra Presets

> **Note:** The Z18 has **no stock heated bed**; use your **IDE heated bed** for ABS/ASA/PC/PA/PETG/TPU/PVA. Chamber max. about **65 °C**.

---

## 1) Get Orca Slicer 2.3

### Linux
1. Go to Orca Slicer GitHub releases and download the **AppImage** or **.deb**.
2. **AppImage:** `chmod +x OrcaSlicer-*.AppImage` → run.  
   **Debian/Ubuntu (.deb):** `sudo apt install ./OrcaSlicer-*.deb`
3. Launch Orca Slicer 2.3.

### Windows
1. Download the **installer** (`.exe`) from GitHub releases.
2. Run the installer → launch Orca Slicer 2.3.

---

## 2) Install Python 3.8

> Python 3.8 is older; install 3.8 specifically only if required (our script is compatible with 3.8+).

### Linux
- Debian/Ubuntu: `sudo apt install python3.8 python3.8-venv` *(if available)*  
  Alternatively, use `pyenv` or the system Python (3.10+).

### Windows
1. Get the **Python 3.8.x** installer from python.org (Windows x86-64).
2. Enable **“Add Python to PATH”** during setup.
3. Verify: `python --version` (or `py -3.8 --version`).

---

## 3) Install the converter script

Target directory (recommended):
- **Linux:** `~/Makerbot_files/Orca_Slicer/`
- **Windows:** `C:\Users\<USER>\Makerbot_files\Orca_Slicer\`

1. Create the folder if it does not exist.  
2. Save **Orca_gcode_2_Makerbot_Z18.py** there.
3. Optional templates in the same folder (if available):
   - `isometric_thumbnail_120x120.png`, `isometric_thumbnail_320x320.png`, `isometric_thumbnail_640x640.png`
   - `thumbnail_55x40.png`, `thumbnail_110x80.png`, `thumbnail_320x200.png`
   - `(Makerbot)meta.json`, `(Makerbot)print.jsontoolpath`

---

## 4) Orca Slicer – basic configuration

### 4.1 Create the printer model once
1. Open **Add/Remove printers…**
2. Add **Custom FFF (Marlin/RepRap)**.
3. **Model name** exactly: `Makerbot Replicator Z18`  
   Parameters:
   - **Bed size:** 305 × 305 mm
   - **Z height:** 457 mm
   - **Origin:** Center
   - **Extruders:** 1
   - **G-code flavor:** Marlin / Marlin2

4. Paste **Start/End G-code** into *Printer Settings → Custom G-code*:

**Start G-code**
```gcode
G21                      ; metric units
G90                      ; absolute positioning
M82                      ; absolute extrusion
M107                     ; fan off
G28 X0 Y0 Z0             ; home all axes
G1 X152.5 Y152.5 F15000  ; move to bed center (305x305 bed)
G1 Z35 F9000             ; lift to safe Z
```

**End G-code**
```gcode
M104 S0                  ; hotend off
M107                     ; fan off
G1 X0 Y300 F9000         ; park near front
G1 Z450 F600             ; raise Z to near top
```

### 4.2 Import the Master Bundle (v6)
- **File → Import Configs…** → `Orca_Z18_MasterBundle.zip` (import the ZIP directly, **do not extract**).
- Includes: **15 printer presets** (3 extruders × 5 nozzles), **ExtraPresets** (processes), **8 filament presets**.

> If you see “0 configs imported”: make sure the **printer model** (“Makerbot Replicator Z18”) already exists.

### 4.3 Day-to-day selection
- **Printer:** e.g. `MakerBot Replicator Z18 (Smart Extruder+) - 0.4mm`  
- **Filament:** `Generic … @Z18` (PLA/ABS/ASA/PETG/TPU/Nylon/PC/PVA)  
- **Process:** Balanced / High Strength / Vase **+ ExtraPresets** (e.g., Ultra-Fine, High-Speed, Support-Heavy)

---

## 5) Register the post-processing script

**Print Settings → Output → Post-processing scripts**

- **Linux (direct):**  
  `/home/<user>/Makerbot_files/Orca_Slicer/Orca_gcode_2_Makerbot_Z18.py`
- **Linux (with interpreter):**  
  `python3 "/home/<user>/Makerbot_files/Orca_Slicer/Orca_gcode_2_Makerbot_Z18.py"`
- **Windows:**  
  `python "C:\Users\<user>\Makerbot_files\Orca_Slicer\Orca_gcode_2_Makerbot_Z18.py"`

> Important: leave a **space** between the interpreter and the script path.

---

## 6) Workflow & output

1. Slice your object.
2. Orca writes the `.gcode` and invokes the script.
3. The script reads the **“printing object”** name from the G-code and creates a **.makerbot** file using **the same object name** (no extension).
4. Output folder: `~/Makerbot_files/Orca_Slicer/`

---

## 7) Troubleshooting

- **“0 configs imported”**: printer model “Makerbot Replicator Z18” does not exist yet → create it first.
- **No .makerbot file**: check the script path; verify write permissions.
- **Wrong name**: check your `.gcode` header contains a “printing object” line; otherwise the filename is used as fallback.
