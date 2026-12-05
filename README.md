# Condo 304

A fictional quarantine and anomaly screening desktop game for Data Structures and Algorithms (2BSIT-2).

## Run on Windows

Install Python 3.10 or newer with Tcl/Tk enabled. In PowerShell, open the project folder and run:

```powershell
py -3 CondoScreening.py
```

On Linux or macOS, run `python3 CondoScreening.py` from the project folder. The app uses the Python standard library. If Tkinter is missing, install your platform's Python distribution with Tk support.

The application generates and loads 1,000 deterministic starter records through a temporary CSV, then removes the temporary file. Roster, queue, and undo history last for the current session.

## Controls

- Use the sidebar or **Alt+1** through **Alt+7** to switch pages.
- Filter the visitor archive by name and classification. Double-click a record or select it and press **Enter** to open its dossier.
- Use a record ID to admit and remove visitors, undo roster changes, and add visitors to the stairwell queue. **Screen next** opens the first visitor's dossier.
- Compare linear and binary search by ID, compare selection and merge sort by score, or run the synthetic benchmark. The benchmark measures merge sort at all three sizes and projects selection sort at 100,000 records from a measured 10,000-record sample.
- Toggle **Motion** to pause the surveillance feed and page transitions. Open **Credits** with **F1**.

## Tests

Run `py -3 -m unittest -v` on Windows or `python3 -m unittest -v` on Linux and macOS. The application tests require a graphical display.
