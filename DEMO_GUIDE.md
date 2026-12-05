# Condo 416 demonstration guide

## Progress screen share

1. Launch the app, click **Enter the terminal**, and show the **Night watch** dashboard and sidebar menu.
2. Open **Visitor records**. Point out the 1,000 matches and index 0. Search for `mOLina` to show that a case-insensitive substring search finds Izer Molina at original index 1. Use **Save dataset CSV** if you want to show the source rows alongside the app.
3. Open **Stairwell queue**. Enqueue ID `1005` (Rei Kurosawa), then `1001` (James Seno). Click **Screen next / Dequeue**. Rei's dossier should open first. Close it and point out that James is now at the front.

## Final roleplay video

Use fictional visitor cards or simple props, then repeat each action on screen.

| Scene | Presenter | Action to demonstrate |
| --- | --- | --- |
| 1 · Archive opens | James Seno, Programmer | Show the menu. Lay out numbered record cards and explain how CSV rows become objects in a Python list. |
| 2 · Partial name | James Seno | Search for `mOLina`. Explain how stripping spaces, lowercasing, and substring matching help find the visitor. |
| 3 · Clear the safe unit | Nathalie Alancado, Structures | Admit IDs `1001` and `1005`. Remove `1001`, then show how the head points to the remaining node. |
| 4 · Reverse the decision | Nathalie Alancado | Click **Undo last action**. Show how the most recent action comes off the stack and James returns to the original position. |
| 5 · Stairwell screening | Nathalie Alancado | Queue Rei before James and reenact why the first in line is served first. |
| 6 · Find a record | Izer Molina, Searcher | Search for `1999`. Try checking cards sequentially, then repeatedly halving the ID-sorted cards. Point out the comparison counts. |
| 7 · Sort by threat | Izer Molina and Princess Bea Roman | Selection sort finds the minimum in the unsorted part and swaps it into place. Merge sort splits into smaller lists and merges them in order. Act out both on a few cards, then click **Run both sorts**. |
| 8 · Time trial | Princess Bea Roman, Tester | Show completed timings for all three sizes, identify the faster sort, and explain how the growth compares with Big O. Start this run before filming. |
| 9 · End credits | All members | Show the credits and name each member's role and contribution. |

Use a title card, scene labels, on-screen search counts and timings, clean cuts, and themed transitions or music. Each member should appear in costume and explain their own part. Use your own props and footage.

## PDF report checklist

- Cover page with title, group name, theme, members, roles, and the actual group leader clearly marked.
- Problem, theme, data source, and feature map. Explain that the app generates 1,000 fictional visitor records, writes them to CSV, and loads them into the array. The benchmark generates its own inputs.
- Programmer section. Loading takes O(n) in the number of rows for bounded record lengths. Name search scans O(n) records and also does work proportional to the string matching within each name.
- Structures section. Roster append and removal are O(n) worst case because the singly linked list is traversed. Stack push and pop are amortized O(1), while applying an undo to the roster can take O(n). The queue appends to a Python list in amortized O(1) and removes the first item in O(n) because following references shift.
- Searcher section. Linear search takes O(n) worst case. Binary search takes O(log n) once IDs are sorted because each comparison discards half the remaining interval. Selection sort takes O(n²).
- Tester section. Merge sort takes O(n log n). Use the actual measurement CSV for a table and chart. Explain timing variation and compare growth across sizes. A logarithmic time axis keeps both sorts readable on one chart.
- Each member's actual contributions and the full application source as an appendix.

The assignment calls for two final files, `GROUPNAME_FINALPROJECT.mp4` and `GROUPNAME_FINALPROJECT.pdf`. The group leader submits them. Use this guide to prepare your own roleplay and explanations.
