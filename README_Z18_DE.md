# MakerBot Replicator Z18 – Orca Slicer 2.3 Setup (README)

**Stand:** 2025-08-16

Dieser Leitfaden beschreibt die komplette Einrichtung auf **Linux** und **Windows**:
- Download & Installation **Orca Slicer 2.3** (von GitHub)
- Installation **Python 3.8**
- Installation des Konverter-Skripts **Orca_gcode_2_Makerbot_Z18.py**
- Einrichtung von Orca Slicer
- Anlage & Konfiguration des **MakerBot Replicator Z18** inkl. Düsen-/Extruder-Profile
- Nutzung des Master-Bundles (v6) inkl. Extra-Presets

> **Hinweis:** Der Z18 besitzt serienmäßig **kein beheiztes Druckbett**; für ABS/ASA/PC/PA/PETG/TPU/PVA bitte dein **IDE-Heizbett** verwenden. Bauraum max. ca. **65 °C**.

---

## 1) Orca Slicer 2.3 herunterladen & installieren

### Linux
1. Besuche die Orca-Slicer GitHub Releases und lade das passende **AppImage** oder **.deb** herunter.
2. **AppImage:** `chmod +x OrcaSlicer-*.AppImage` → per Doppelklick starten.  
   **Debian/Ubuntu (.deb):** `sudo apt install ./OrcaSlicer-*.deb`
3. Starte Orca Slicer 2.3.

### Windows
1. Lade das **Installer-Setup** (`.exe`) von GitHub Releases herunter.
2. Installer ausführen → Orca Slicer 2.3 starten.

---

## 2) Python 3.8 installieren

> Python 3.8 ist älter; installiere genau die 3.8er-Version nur, wenn benötigt (unser Script ist 3.8+ kompatibel).

### Linux
- Debian/Ubuntu: `sudo apt install python3.8 python3.8-venv` *(falls verfügbar)*  
  Alternativ: `pyenv` nutzen oder den System-Python (3.10+) verwenden.

### Windows
1. Lade den **Python 3.8.x** Installer von python.org (Windows x86-64).
2. Beim Setup **„Add Python to PATH“** aktivieren.
3. Prüfen: `python --version` (oder `py -3.8 --version`).

---

## 3) Konverter-Skript installieren

Zielordner (empfohlen):
- **Linux:** `~/Makerbot_files/Orca_Slicer/`
- **Windows:** `C:\Users\<USER>\Makerbot_files\Orca_Slicer\`

1. Lege den Ordner an (falls nicht vorhanden).  
2. Speichere **Orca_gcode_2_Makerbot_Z18.py** dort ab.
3. Thumbnails & Vorlagen (optional, falls vorhanden) in denselben Ordner legen:
   - `isometric_thumbnail_120x120.png`, `isometric_thumbnail_320x320.png`, `isometric_thumbnail_640x640.png`
   - `thumbnail_55x40.png`, `thumbnail_110x80.png`, `thumbnail_320x200.png`
   - Vorlagen (optional): `(Makerbot)meta.json`, `(Makerbot)print.jsontoolpath`

---

## 4) Orca Slicer – Grundkonfiguration

### 4.1 Einmalig Drucker-Modell anlegen
1. **Add/Remove printers…** öffnen.
2. **Custom FFF (Marlin/RepRap)** hinzufügen.
3. **Model name** exakt: `Makerbot Replicator Z18`  
   Parameter:
   - **Bed size:** 305 × 305 mm
   - **Z height:** 457 mm
   - **Origin:** Center
   - **Extruders:** 1
   - **G-code flavor:** Marlin / Marlin2

4. **Start-/End-G-Code** in *Printer Settings → Custom G-code* einfügen:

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

### 4.2 Master-Bundle (v6) importieren
- **File → Import Configs…** → `Orca_Z18_MasterBundle.zip` (ZIP direkt importieren, **nicht** entpacken).
- Enthalten: **15 Drucker-Presets** (3 Extruder × 5 Düsen), **ExtraPresets** (Prozesse), **8 Filament-Presets**.

> Falls „0 configs imported“ erscheint: Prüfe, ob das **Drucker-Modell** („Makerbot Replicator Z18“) bereits existiert.

### 4.3 Auswahl im Betrieb
- **Printer:** z. B. `MakerBot Replicator Z18 (Smart Extruder+) - 0.4mm`  
- **Filament:** `Generic … @Z18` (PLA/ABS/ASA/PETG/TPU/Nylon/PC/PVA)  
- **Process:** Balanced / High Strength / Vase **+ ExtraPresets** (z. B. Ultra-Fine, High-Speed, Support-Heavy)

---

## 5) Post-Processing Script in Orca eintragen

**Print Settings → Output → Post-processing scripts**

- **Linux (direkt):**  
  `/home/<user>/Makerbot_files/Orca_Slicer/Orca_gcode_2_Makerbot_Z18.py`
- **Linux (mit Interpreter):**  
  `python3 "/home/<user>/Makerbot_files/Orca_Slicer/Orca_gcode_2_Makerbot_Z18.py"`
- **Windows:**  
  `python "C:\Users\<user>\Makerbot_files\Orca_Slicer\Orca_gcode_2_Makerbot_Z18.py"`

> Wichtig: Interpreter und Skript-Pfad müssen durch ein **Leerzeichen** getrennt sein.

---

## 6) Workflow & Ergebnis

1. Objekt slicen.
2. Orca erzeugt die `.gcode`-Datei und ruft das Script auf.
3. Das Script liest den **„printing object“-Namen** aus der G-Code-Datei und erzeugt eine **.makerbot**-Datei mit **demselben Objekt-Namen** (ohne Endung).
4. Ausgabeordner: `~/Makerbot_files/Orca_Slicer/`

---

## 7) Troubleshooting

- **„0 configs imported“**: Modell „Makerbot Replicator Z18“ existiert nicht → zuerst anlegen.
- **Keine .makerbot-Datei**: Pfad zum Script prüfen; Schreibrechte im Ausgabeordner prüfen.
- **Falscher Name**: Prüfe im `.gcode`, ob eine „printing object“-Zeile vorhanden ist; ansonsten wird der Dateiname verwendet.
