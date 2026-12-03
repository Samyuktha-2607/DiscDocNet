# DiscDockNet AutoDock 4.2.6 Installation & Verification Report

**Timestamp:** 2026-12-03 05:19 UTC  
**Host OS & Architecture:** Microsoft Windows 11 (`10.0.26300.0`, `X64`)  
**Project Execution Status:** The 45 DiscDockNet docking runs were **NOT** started; all receptor, ligand, `.gpf`, and `.dpf` files remain unmodified.

---

## 1. Environment Assessment & Native Windows Evaluation

1. **System Check:**
   - Host OS: `Microsoft Windows NT 10.0.26300.0` (`X64`)
   - Pre-existing AutoDock binaries on Windows `PATH`: None (`autodock4`, `autogrid4`, `vina` not found).
   - Available subsystems: **WSL2 (`Ubuntu`, `x86_64`)** already installed on the machine.

2. **Native Windows Distribution Evaluation (Unsuitable on Windows 11 x64 `10.0.26300`):**
   - Official Scripps download inspected: `https://autodock.scripps.edu/wp-content/uploads/sites/56/2021/10/autodocksuite-4.2.6.i86Windows.exe` (`577,275` bytes, SHA256 `306dc72a06e80a2da6f3c410ac6aba7ebdaeef6b702eca42de44c7c6c9d48755`).
   - Extracted the NSIS archive (`autodock4.exe`, `619,379` bytes; `autogrid4.exe`, `1,927,292` bytes; built `2014-07-19`) without modifying system settings.
   - **Verification Test Result — FAILED:** Running both `autogrid4.exe -v` and `autodock4.exe -v` on Windows 11 (`10.0.26300`) failed immediately with:
     > `{Illegal System DLL Relocation} The system DLL %hs was relocated in memory. The application will not run properly.`
   - **Root Cause:** The 2014 Scripps 32-bit `i86Windows` binaries lack modern ASLR/dynamicbase compatibility on Windows 11 build `26300`. Both incompatible `.exe` files were removed.

---

## 2. Installed Distribution: WSL2 Ubuntu (`64-bit amd64`, Official Repository)

Installed the official Ubuntu `universe` packages (`http://archive.ubuntu.com/ubuntu`) inside **WSL2 Ubuntu (`x86_64`)**:

- **Packages Installed:**
  - `autodock` (`4.2.6-9build1`, `amd64`)
  - `autogrid` (`4.2.6-9build1`, `amd64`)
- **Windows Accessibility Shims (Project-Local, No System Settings Modified):**
  - `d:\DiscDockNet\tools\autodock4\autodock4.cmd` & `autogrid4.cmd`
  - `d:\DiscDockNet\backend\.venv\Scripts\autodock4.cmd` & `autogrid4.cmd` (automatically on `PATH` whenever the backend `.venv` is activated)

---

## 3. Binary & Version Verification

Both executables ran cleanly in WSL2 Ubuntu (and via the `.cmd` wrappers):

- **`autogrid4 -v`:**
  - `AutoGrid 4.2.6`
  - `USE_DOUBLE: yes`, `NUM_RECEPTOR_TYPES: 20`, `MAX_ATOM_TYPES: 14`, `MAX_MAPS: 16`, `MAX_GRID_PTS: 1025`
- **`autodock4 -v`:**
  - `AutoDock 4.2.6`
  - `USE_DOUBLE: yes`, `MAX_TORS: 32`, `MAX_ATOMS: 2048`, `MAX_MAPS: 16`, `MAX_GRID_PTS: 1025`

---

## 4. Non-Project Smoke Test Verification

Executed a synthetic, isolated toy docking test outside `DiscDockNet/datasets/` (`test_rec.pdbqt` 5-atom Ala fragment + `test_ethanol.pdbqt` generated from SMILES `CCO`, `npts 30 30 30`, `ga_run 2`, `ga_num_evals 10000`) using `autogrid4.cmd` and `autodock4.cmd`:

1. **`autogrid4.cmd -p test.gpf -l test.glg`:**
   - Exit code: **`0`**
   - Output verified (`test.glg` line 717): `autogrid4: Successful Completion.`
2. **`autodock4.cmd -p test.dpf -l test.dlg`:**
   - Exit code: **`0`**
   - Output verified (`test.dlg` lines 170, 227, 404): 2 docked poses generated (`-1.25 kcal/mol`, `-1.22 kcal/mol`) and `autodock4: Successful Completion on "24P81A0512-5E-5E"`.

---

## 5. Usage Instructions (When Ready to Run Project Docking)

### From Windows PowerShell (with project `.venv` activated or using `tools/autodock4/`):
```powershell
cd d:\DiscDockNet
.\backend\.venv\Scripts\Activate.ps1
autogrid4.cmd -v
autodock4.cmd -v
```
*(Or invoke directly from any directory via `wsl -d Ubuntu -e autogrid4 ...` and `wsl -d Ubuntu -e autodock4 ...`.)*

### Staging a Project Target Run (Example Pattern — Do Not Run Inside `datasets/processed/` Directly):
1. Copy the target receptor `.pdbqt`, ligand `.pdbqt`, `.gpf`, and `.dpf` into an isolated run directory (e.g., `runs/ADAMTS5_6YJM/`).
2. Run AutoGrid4 once per target: `autogrid4.cmd -p ADAMTS5_6YJM.gpf -l ADAMTS5_6YJM.glg`
3. Run AutoDock4 per ligand: `autodock4.cmd -p Curcumin_ADAMTS5_6YJM.dpf -l Curcumin_ADAMTS5_6YJM.dlg`

---

## 6. Conclusion

**AutoDock 4.2.6 (`autogrid4` and `autodock4`) is installed, verified via version output, and validated end-to-end with a passing non-project AutoGrid4 + AutoDock4 execution test via WSL2 Ubuntu.** All 45 project configurations remain untouched and ready for execution.
