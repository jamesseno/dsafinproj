# Condo 416

A fictional quarantine and anomaly screening desktop application for DSA in Action (2BSIT-2).

## Run the app

**Windows:** Extract the ZIP. Open the extracted folder and double-click **Start-Condo416.cmd**. Python 3.10 or newer with Tcl/Tk must be installed. You can also run `python .\CondoScreening.py` from PowerShell in that folder.

**Linux or macOS:** Run `python3 CondoScreening.py`. The app uses the Python standard library. If Tkinter is missing, install Python with Tcl/Tk support for your platform.

## Show the project

Choose **Scan visitor** on the title screen. The thermal scan opens a checklist with close-ups for eyes, armpits, hands, ears, and teeth, plus a fictional **Scan aura** reading. With every check complete, **Let visitor in** admits a clear visitor. The anomaly triggers **ANOMALY DETECTED** and **LOCK THE DOOR**. Use the button to lock the in-game door, then choose **Scan next visitor**. If you close the checklist early, **Review checklist** resumes that inspection.

Choose **Enter the terminal** to open Night watch. **Main menu** returns to the title screen.

- **Visitor records** shows the 1,000 records read from the generated CSV into a Python list. The **Index** column stays tied to each record's original zero-based position when you filter. Use **Save dataset CSV** to open the complete dataset separately.
- **Safe unit roster** adds and removes linked-list nodes. **Undo last action** pops the stack and restores the last change.
- **Stairwell queue** screens visitors in arrival order. Double-click a record to inspect its dossier.
- **Search comparison** displays linear and binary search comparison counts. **Sorting laboratory** compares selection and merge sort on the visitor records.
- **Speed benchmark** measures both sorts at 1,000, 10,000, and 100,000 synthetic records. The longest selection-sort run can take several minutes. You can use the other pages while it runs. **Save results CSV** becomes available when all three sizes finish and both outputs pass verification.
- **Anomaly Symptoms** opens the illustrated field guide from the main menu or terminal sidebar. Click a panel to inspect its fictional camera evidence.
- **Motion** pauses the surveillance animation, flicker, and transitions. Thermal results appear immediately with Motion off. **F1** opens the credits.

Roster, queue, and undo history last for the current session. For the progress demo, roleplay cues, and report checklist, see [DEMO_GUIDE.md](DEMO_GUIDE.md).

## Test

Run `python -m unittest -v` on Windows or `python3 -m unittest -v` on Linux and macOS in a graphical session. To verify the real full-size timing run on your machine, use **Run benchmark** in the app.
