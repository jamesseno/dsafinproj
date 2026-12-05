import csv
import random
import time

# ==============================================================================
# CONDO QUARANTINE & ANOMALY SCREENING SYSTEM
# Theme: Japanese survival horror and analog surveillance
# Course: Data Structures and Algorithms (2BSIT-2)
# ==============================================================================

class VisitorRecord:
    def __init__(self, record_id, name, unit_or_zone, suspicion_score, status, notes):
        self.record_id = int(record_id)
        self.name = name
        self.unit_or_zone = unit_or_zone
        self.suspicion_score = int(suspicion_score)
        self.status = status
        self.notes = notes

    def __repr__(self):
        return (f"[ID:{self.record_id:06d} | {self.name:<20} | Zone:{self.unit_or_zone:<10} | "
                f"Threat:{self.suspicion_score:03d} | {self.status}]")


# ------------------------------------------------------------------------------
# 1. CSV DATASET GENERATOR & ARRAY LOADER (Programmer: James)
# ------------------------------------------------------------------------------
FIRST_NAMES = [
    "Rei", "Kuro", "Mio", "Mayu", "Sae", "Itsuki", "Ruka", "Misaki", "Choshiro",
    "Yuri", "Ren", "Miu", "Haruka", "Kageri", "Amane", "Tsubaki", "Hina", "Kaito",
    "Naomi", "Shinji", "Akira", "Yuki", "Sora", "Kenji", "Ayumi", "Takashi"
]
LAST_NAMES = [
    "Kurosawa", "Amakura", "Hinasaki", "Minazuki", "Asou", "Kirishima", "Kozukata",
    "Hojo", "Tachibana", "Sakaki", "Himuro", "Kuze", "Shiragiku", "Yomotsuki",
    "Kashiwagi", "Mori", "Fujimoto", "Sato", "Takahashi", "Watanabe"
]
ZONES = ["Hallway-3F", "Stairwell-B", "Garage-P04", "Rooftop", "Unit-416", "Lobby", "Elevator-2"]
STATUSES = ["HUMAN_VERIFIED", "SUSPECT", "ANOMALY_CONFIRMED", "UNSCREENED"]
NOTES_LIST = [
    "No reflection in mirror",
    "Normal pulse and steady breathing",
    "Cold skin, avoids flashlight beam",
    "Repeats exact words heard in hallway",
    "Carries old film camera, shaky hands",
    "Footsteps silent on concrete stairs",
    "Arrived after curfew from basement"
]

def generate_csv_dataset(filename="condo_screening_records.csv", count=1000):
    if count < 0:
        raise ValueError("Record count cannot be negative.")
    rng = random.Random(42)
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["record_id", "name", "unit_or_zone", "suspicion_score", "status", "notes"])
        cast_entries = [
            (1001, "James Seno", "Unit-416", 12, "HUMAN_VERIFIED", "Unit host holding screening log"),
            (1002, "Izer Molina", "Garage-P04", 89, "ANOMALY_CONFIRMED", "Claimed survivor; pulse stopped in garage"),
            (1003, "Nathalie Alancado", "Hallway-3F", 95, "ANOMALY_CONFIRMED", "Lurking near corridor door; cold aura"),
            (1004, "Princess Bea Roman", "Rooftop", 92, "ANOMALY_CONFIRMED", "Appeared on rooftop without using stairs"),
            (1005, "Rei Kurosawa", "Stairwell-B", 34, "UNSCREENED", "Waiting on stairwell step 2 with camera"),
        ]
        for row in cast_entries[:count]:
            writer.writerow(row)
        for i in range(6, count + 1):
            rec_id = 1000 + i
            full_name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
            zone = rng.choice(ZONES)
            score = rng.randint(1, 100)
            status = rng.choice(STATUSES)
            note = rng.choice(NOTES_LIST)
            writer.writerow([rec_id, full_name, zone, score, status, note])

def load_records_to_array(filename="condo_screening_records.csv"):
    records_array = []
    with open(filename, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            records_array.append(VisitorRecord(
                row["record_id"], row["name"], row["unit_or_zone"],
                row["suspicion_score"], row["status"], row["notes"]
            ))
    return records_array

def search_by_name_string(records_array, query):
    cleaned_query = query.strip().lower()
    return [r for r in records_array if cleaned_query in r.name.lower()]


# ------------------------------------------------------------------------------
# 2. LINKED LIST, STACK (UNDO), AND QUEUE (DOOR LINE) (Structures: NJ)
# ------------------------------------------------------------------------------
class RosterNode:
    def __init__(self, visitor):
        self.visitor = visitor
        self.next = None

class SafeUnitLinkedList:
    def __init__(self):
        self.head = None
        self.size = 0

    def add_resident(self, visitor):
        new_node = RosterNode(visitor)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
        self.size += 1

    def remove_resident(self, record_id):
        current = self.head
        prev = None
        while current:
            if current.visitor.record_id == record_id:
                if prev:
                    prev.next = current.next
                else:
                    self.head = current.next
                self.size -= 1
                return current.visitor
            prev = current
            current = current.next
        return None

    def display_roster(self):
        nodes = []
        current = self.head
        while current:
            nodes.append(f"{current.visitor.name} (ID:{current.visitor.record_id})")
            current = current.next
        return " -> ".join(nodes) if nodes else "[Empty Unit Roster]"

class ActionUndoStack:
    def __init__(self):
        self._stack = []

    def push_action(self, action_type, visitor):
        self._stack.append((action_type, visitor))

    def pop_undo(self):
        return self._stack.pop() if self._stack else None

class StairwellQueue:
    def __init__(self):
        self._queue = []

    def enqueue_visitor(self, visitor):
        self._queue.append(visitor)

    def dequeue_next(self):
        return self._queue.pop(0) if self._queue else None

    def view_line(self):
        return [f"{v.name} (ID:{v.record_id})" for v in self._queue]


# ------------------------------------------------------------------------------
# 3. LINEAR SEARCH, BINARY SEARCH & O(N^2) SELECTION SORT (Searcher: Izer)
# ------------------------------------------------------------------------------
def linear_search_by_id(records_array, target_id):
    comparisons = 0
    for idx, record in enumerate(records_array):
        comparisons += 1
        if record.record_id == target_id:
            return idx, record, comparisons
    return -1, None, comparisons

def binary_search_by_id(sorted_records, target_id):
    low, high, comparisons = 0, len(sorted_records) - 1, 0
    while low <= high:
        comparisons += 1
        mid = (low + high) // 2
        if sorted_records[mid].record_id == target_id:
            return mid, sorted_records[mid], comparisons
        elif sorted_records[mid].record_id < target_id:
            low = mid + 1
        else:
            high = mid - 1
    return -1, None, comparisons

def selection_sort_by_threat(records_array):
    arr = records_array[:]
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j].suspicion_score < arr[min_idx].suspicion_score:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr


# ------------------------------------------------------------------------------
# 4. O(N LOG N) MERGE SORT & SPEED BENCHMARK (Tester: Bea)
# ------------------------------------------------------------------------------
def merge_sort_by_threat(records_array):
    if len(records_array) <= 1:
        return records_array
    mid = len(records_array) // 2
    left_half = merge_sort_by_threat(records_array[:mid])
    right_half = merge_sort_by_threat(records_array[mid:])
    return _merge(left_half, right_half)

def _merge(left, right):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i].suspicion_score <= right[j].suspicion_score:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

def generate_synthetic_records(n):
    rng = random.Random(100)
    return [
        VisitorRecord(2000 + i, f"Subject_{i}", "Condo-Sector", rng.randint(1, 100), "UNSCREENED", "Generated")
        for i in range(n)
    ]

def run_speed_benchmarks(on_result=None):
    results = []
    for n in (1000, 10000, 100000):
        dataset = generate_synthetic_records(n)
        start = time.perf_counter()
        merged = merge_sort_by_threat(dataset)
        merge_ms = (time.perf_counter() - start) * 1000.0

        start = time.perf_counter()
        selected = selection_sort_by_threat(dataset)
        selection_ms = (time.perf_counter() - start) * 1000.0

        expected = sorted(record.suspicion_score for record in dataset)
        for output in (selected, merged):
            if [record.suspicion_score for record in output] != expected:
                raise RuntimeError(f"Incorrect sort output for {n:,} records.")
        row = (n, selection_ms, merge_ms, "Measured directly")
        results.append(row)
        if on_result is not None:
            on_result(row)
    return results


# 5. GRAPHICAL INTERFACE (standard library only)
import tkinter as tk
from tkinter import filedialog, ttk, font as tkfont
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
import threading
import queue

BG = '#0b1512'
PANEL = '#14241e'
EDGE = '#263f34'
FG = '#e3efe4'
MUTED = '#a8c1b2'
GREEN = '#b5e1be'
RED = '#f09b8c'
AMBER = '#e2bd86'
SELECTED = '#294c3c'
FONT = 'TkFixedFont'
PAGES = (
    'Overview', 'Visitor records', 'Safe unit roster', 'Stairwell queue',
    'Search comparison', 'Sorting laboratory', 'Speed benchmark', 'Anomaly Symptoms',
)
CREDITS = (
    ('James Seno', 'CSV dataset generator and array loader'),
    ('Nathalie Alancado (NJ)', 'Linked list, undo stack, and queue'),
    ('Izer Molina', 'Linear and binary search, selection sort'),
    ('Princess Bea Roman', 'Merge sort and benchmark testing'),
)


def corridor_light(tick):
    # A brief localized dip, with no full-screen flash.
    return '#597c67' if tick % 92 in range(67, 73) else '#a6c6ae'


class SurveillanceFeed(tk.Canvas):
    def __init__(self, parent):
        super().__init__(parent, height=214, bg='#0f1c17', highlightthickness=1,
                         highlightbackground=EDGE, takefocus=False)
        self.tick = 0
        self.rain = []
        self.bind('<Configure>', self.paint)

    def paint(self, _event=None):
        self.delete('all')
        width, height = self.winfo_width(), self.winfo_height()
        def point(x, y):
            return (round(x * width), round(y * height))

        def polygon(points, fill):
            coords = [coord for x, y in points for coord in point(x, y)]
            self.create_polygon(*coords, fill=fill)

        self.create_rectangle(0, 0, width, height, fill='#1d3027', outline='')
        polygon([(0, 0), (.40, .24), (.69, .24), (1, 0)], '#111f19')
        polygon([(0, 1), (.40, .75), (.69, .75), (1, 1)], '#263e33')
        polygon([(0, 0), (.40, .24), (.40, .75), (0, 1)], '#284034')
        polygon([(1, 0), (.69, .24), (.69, .75), (1, 1)], '#344e41')
        self.create_rectangle(*point(.48, .32), *point(.60, .75),
                              fill='#08140f', outline='#557861', width=2)
        for left, right, top, bottom in [(.10, .23, .18, .91), (.28, .35, .25, .81),
                                          (.75, .81, .24, .84), (.88, .97, .13, .95)]:
            self.create_rectangle(*point(left, top), *point(right, bottom),
                                  fill='#15271e', outline='#41634e', width=2)
        self.create_line(*point(.08, .99), *point(.45, .75), fill='#375345')
        self.create_line(*point(.95, .99), *point(.64, .75), fill='#375345')
        self.lamp = self.create_line(*point(.49, .22), *point(.61, .22), width=3)
        self.create_text(14, 13, anchor='nw', text='CAM 03  /  HALLWAY-3F',
                         fill=FG, font=(FONT, 10, 'bold'))
        self.create_text(width - 14, height - 13, anchor='se', text='UNIT 416',
                         fill=MUTED, font=(FONT, 10))
        for y in range(4, height, 5):
            self.create_line(0, y, width, y, fill='#182b22')
        self.rain.clear()
        rng = random.Random(304)
        for _ in range(54):
            x, y, length = rng.random(), rng.random(), rng.randint(4, 12)
            item = self.create_line(0, 0, 0, 0, fill=rng.choice(('#2a4336', '#375647', '#4a6956')))
            self.rain.append((item, x, y, length))
        self.scan = self.create_line(0, 0, 0, 0, fill='#476555', width=2)
        self.signal = self.create_oval(width - 25, 15, width - 15, 25, fill=RED, outline='')
        self.draw_motion()

    def draw_motion(self):
        width, height = self.winfo_width(), self.winfo_height()
        for item, x, y, length in self.rain:
            px = (x * width - self.tick) % width
            py = (y * height + self.tick * 4) % height
            self.coords(item, px, py, px - 3, py + length)
        y = (self.tick * 2) % height
        self.coords(self.scan, 0, y, width, y)
        self.itemconfigure(self.signal, fill=GREEN if self.tick % 30 < 23 else '#466250')
        self.itemconfigure(self.lamp, fill=corridor_light(self.tick))

    def advance(self):
        if self.rain:
            self.tick += 1
            self.draw_motion()


class TitleScreen(tk.Canvas):
    """Original corridor artwork and keyboard-accessible menu."""

    def __init__(self, app):
        super().__init__(app, bg='#0b1715', highlightthickness=0, takefocus=False)
        self.tick = 0
        self.lamp = None
        assets = Path(__file__).resolve().parent / 'assets'
        self.scene = tk.PhotoImage(master=self, file=str(assets / 'stairwell-visitor.png'),
                                   format='png')
        self.woman_scene = tk.PhotoImage(master=self, file=str(assets / 'stairwell-woman.png'),
                                         format='png')
        self.anomaly_scene = tk.PhotoImage(master=self, file=str(assets / 'stairwell-anomaly.png'),
                                           format='png')
        self.motion = app.motion
        self.scan_ticks = 0
        self.scan_length = 44
        self.scan_result = None
        self.warm_subject = True
        self.findings = {}
        self.door_decision = None
        self.checklist = None
        menu = tk.Frame(self, bg='#0b1715', padx=22, pady=20)
        app.label(menu, 'CONDO 416', '#e0e7d7', 45, True).pack(anchor='w')
        app.label(menu, 'QUARANTINE & ANOMALY SCREENING', '#a7beab', 11, True).pack(
            anchor='w', pady=(0, 22))
        self.actions = {}
        for label, command in (
            ('Enter the terminal', app.enter_terminal),
            ('Scan visitor', self.start_scan),
            ('Anomaly Symptoms', app.nav['Anomaly Symptoms'].invoke),
            ('Credits', app.show_credits),
            ('Exit', app.destroy),
        ):
            button = app.button(menu, label, command)
            button.configure(anchor='w', bg='#20382f', fg='#e0e7d7',
                             highlightbackground='#426553', highlightcolor='#b9dcbd',
                             activebackground='#b9dcbd')
            button.pack(fill='x', pady=3)
            button.bind('<Return>', lambda _event, action=button: action.invoke())
            self.actions[label] = button

        tk.Checkbutton(menu, text='Motion', variable=app.motion, command=app.toggle_motion,
                       fg='#b9c9bc', bg='#0b1715', selectcolor='#20382f',
                       activebackground='#0b1715', activeforeground='#e0e7d7',
                       highlightcolor='#b9dcbd').pack(anchor='w', pady=(12, 0))
        self.create_window(30, 0, window=menu, anchor='w', tags=('menu',))
        self.bind('<Configure>', self.paint)

    def paint(self, event):
        self.delete('art')
        w, h = event.width, event.height

        # Keep the visitor anchored to the right and crop the lower hallway
        # on smaller windows. Camera overlays share the source image coordinates.
        image_x = w - self.scene.width()
        self.scene_frame = self.create_image(w, 0, anchor='ne', image=self.scene, tags=('art',))
        self.lamp = self.create_rectangle(image_x + 1181, 0, image_x + 1294, 108,
                                          fill='#15291f', stipple='gray50', outline='',
                                          state='hidden', tags=('art',))
        for y in range(3, h, 5):
            self.create_line(0, y, w, y, fill='#101e18', stipple='gray25', tags=('art',))
        self.create_text(w - 24, 22, anchor='ne', text='CAM 03 / STAIRWELL B',
                         fill='#b9c9bc', font=(FONT, 10), tags=('art',))
        self.draw_subject(image_x, h)
        self.tag_lower('art', 'menu')
        self.coords('menu', max(20, round(w * .055)), h / 2)
        self.update_scan()

    def draw_subject(self, image_x, height):
        center = image_x + 1128
        self.scan_box = (center - 58, 186, center + 59, 322)
        self.reticle = self.create_rectangle(*self.scan_box, outline='#83a795',
                                             dash=(4, 4), tags=('art',))
        self.beam = self.create_line(0, 0, 0, 0, width=2, fill=GREEN, tags=('art',))
        label_y = min(height - 30, 360)
        self.create_rectangle(center - 116, label_y - 22, center + 116, label_y + 22,
                              fill='#0b1715', outline='#345849', tags=('art',))
        self.scan_label = self.create_text(center, label_y, text='', fill=GREEN,
                                           justify='center', font=(FONT, 11, 'bold'),
                                           tags=('art',))

    def start_scan(self):
        if self.scan_ticks:
            return
        if self.scan_result is not None:
            if self.door_decision is None:
                self.open_checklist()
                return
            self.warm_subject = not self.warm_subject
        self.findings.clear()
        self.door_decision = None
        self.scan_result = None
        if self.motion.get():
            self.scan_ticks = 1
            self.actions['Scan visitor'].configure(state='disabled')
        else:
            self.finish_scan()
        self.update_scan()

    def finish_scan(self):
        self.scan_ticks = 0
        self.scan_result = 'warm' if self.warm_subject else 'cold'
        self.actions['Scan visitor'].configure(state='normal', text='Review checklist')
        self.open_checklist()

    def open_checklist(self):
        if self.winfo_ismapped() and (self.checklist is None or not self.checklist.winfo_exists()):
            self.checklist = InspectionChecklist(self)

    def update_scan(self):
        if self.lamp is None:
            return
        self.itemconfigure(self.beam, state='hidden')
        visitor_scene = self.scene if self.warm_subject else self.woman_scene
        color = GREEN
        if self.scan_ticks:
            left, top, right, bottom = self.scan_box
            y = top + (bottom - top) * self.scan_ticks / self.scan_length
            self.coords(self.beam, left, y, right, y)
            self.itemconfigure(self.beam, state='normal')
            status = 'THERMAL SWEEP'
        elif self.scan_result == 'warm':
            color = '#ffca78'
            status = 'HUMAN VERIFIED\nVISITOR ADMITTED' if self.door_decision else 'WARM SIGNATURE\nINSPECTION REQUIRED'
        elif self.scan_result == 'cold':
            color = RED
            if self.door_decision == 'locked':
                status = 'ANOMALY DETECTED\nDOOR LOCKED'
            elif len(self.findings) == len(INSPECTION_CHECKS):
                status = 'ANOMALY DETECTED\nLOCK THE DOOR'
            else:
                status = 'NO HEAT RETURN\nINSPECTION REQUIRED'
            visitor_scene = self.anomaly_scene
        else:
            status = 'FIGURE DETECTED'
        self.itemconfigure(self.scene_frame, image=visitor_scene)
        self.itemconfigure(self.reticle, outline=color)
        self.itemconfigure(self.scan_label, text=status, fill=color)

    def advance(self):
        if self.lamp is None:
            return
        self.tick += 1
        self.itemconfigure(self.lamp, state='normal' if 67 <= self.tick % 92 < 73
                           else 'hidden')
        if self.scan_ticks:
            self.scan_ticks += 1
            if self.scan_ticks >= self.scan_length:
                self.finish_scan()
            self.update_scan()


SYMPTOMS = (
    ('Teeth', 'Reflective enamel', 'In the Condo 416 story, the dental camera flags rows that reflect the inspection light as a single strip.'),
    ('Hands', 'Uneven thermal return', 'The palm scanner flags fingertips that stay cold while the rest of the hand warms up.'),
    ('Eyes', 'Persistent iris glow', 'The inspection camera flags an iris that stays bright after the corridor lamp dims.'),
    ('Armpits', 'Localized cold patch', 'The thermal camera flags a cold patch under the arm with a sharp boundary.'),
    ('Aura Cam', 'Broken outline', 'The aura camera flags a second outline that drifts out of sync with the visitor.'),
    ('Ears', 'Missing echo', 'The contactless echo sensor flags a return signal that cuts out near the ear.'),
)


class SymptomIllustration(tk.Canvas):
    """An original set of fictional inspection-camera illustrations."""

    def __init__(self, parent, subject, flagged=True, **kwargs):
        super().__init__(parent, background='#13261f', highlightthickness=0, **kwargs)
        self.subject = subject
        self.flagged = flagged
        self.bind('<Configure>', self.paint)

    def points(self, coordinates):
        width, height = self.winfo_width(), self.winfo_height()
        return [value * (width if i % 2 == 0 else height)
                for i, value in enumerate(coordinates)]

    def shape(self, color, *coordinates):
        self.create_polygon(*self.points(coordinates), fill=color, smooth=True,
                            splinesteps=18)

    def oval(self, color, *coordinates):
        self.create_oval(*self.points(coordinates), fill=color, outline='')

    def stroke(self, color, width, *coordinates):
        self.create_line(*self.points(coordinates), fill=color, width=width,
                         smooth=True, capstyle='round')

    def paint(self, _event):
        self.delete('all')
        self.oval('#1d342d', .08, -.45, .98, 1.45)
        self.oval('#29433a', .22, -.19, .87, 1.19)
        illustrations = {
            'Teeth': self.teeth, 'Hands': self.hands, 'Eyes': self.eyes,
            'Armpits': self.armpits, 'Aura Cam': self.aura, 'Ears': self.ears,
        }
        illustrations[self.subject]()
        width, height = self.winfo_width(), self.winfo_height()
        for y in range(3, height, 5):
            self.create_line(0, y, width, y, fill='#15251e', stipple='gray25')
        rng = random.Random(self.subject)
        for _ in range(100):
            x, y = rng.randrange(width), rng.randrange(height)
            color = rng.choice(('#4a6157', '#58736b', '#162922'))
            self.create_line(x, y, x + rng.randrange(1, 5), y, fill=color)
        for x in (.06, .94):
            for y in (.13, .87):
                dx, dy = (.05 if x < .5 else -.05), (.08 if y < .5 else -.08)
                self.stroke('#86a595', 1, x, y + dy, x, y, x + dx, y)

    def teeth(self):
        self.shape('#527267', .07, .54, .25, .28, .46, .43, .53, .39,
                   .77, .28, .94, .48, .74, .74, .52, .84, .28, .73)
        self.shape('#0b1714', .15, .49, .34, .43, .51, .48, .67, .42,
                   .87, .49, .71, .68, .51, .76, .31, .68)
        for index in range(10):
            x = .25 + .052 * index
            y = .46 + .06 * (1 - abs(index - 4.5) / 4.5)
            self.shape('#bab697', x, y, x + .051, y, x + .044, y + .13,
                       x + .008, y + .14)
        if self.flagged:
            self.stroke('#e9dfba', 2, .27, .49, .49, .55, .73, .48)

    def hands(self):
        scale = max(2, round(self.winfo_height() * .062))
        for center, direction in ((.31, 1), (.69, -1)):
            self.oval('#567a6e', center-.09, .48, center+.09, .79)
            self.stroke('#567a6e', scale + 3, center, .73, center + .03 * direction, .91)
            for offset, tip in ((-.065, .32), (-.023, .19), (.022, .17), (.061, .25)):
                x = center + direction * offset
                self.stroke('#648980', scale, x, .6, x + direction * offset * .34, tip)
                self.oval('#a0baab' if self.flagged else '#648980', x + direction * offset * .34 - .018, tip-.02,
                          x + direction * offset * .34 + .018, tip+.048)
            self.stroke('#648980', scale, center + .05 * direction, .66,
                        center + .14 * direction, .50)

    def eyes(self):
        self.shape('#4b6e63', .10, .53, .31, .23, .52, .19, .73, .24,
                   .92, .52, .74, .73, .51, .77, .29, .72)
        self.shape('#d3a9ad', .17, .53, .34, .32, .52, .29,
                   .73, .36, .86, .51, .67, .65, .47, .68, .29, .63)
        self.oval('#2a5249', .40, .30, .63, .67)
        self.oval('#78b593' if self.flagged else '#53685a', .418, .337, .611, .63)
        self.oval('#0c1b16', .468, .403, .556, .57)
        self.oval('#e4ecd3', .46, .38, .493, .431)

    def armpits(self):
        self.shape('#688a81', .29, 1, .32, .73, .24, .51, .29, .21, .39, .07,
                   .46, .32, .61, .38, .73, .56, .75, 1)
        if not self.flagged:
            return
        self.shape('#284d50', .34, .27, .43, .43, .57, .48, .52, .62,
                   .41, .62, .35, .51)
        for x, y in ((.42, .43), (.48, .48), (.45, .53), (.52, .55), (.39, .49)):
            self.oval('#85adac', x-.013, y-.022, x+.013, y+.022)

    def aura(self):
        self.stroke('#6380a0' if self.flagged else '#769d87', 3,
                    .29, .91, .22, .55, .40, .24, .58, .15, .74, .51, .72, .9)
        if self.flagged:
            self.stroke('#374f75', 10, .25, .93, .18, .58, .32, .28, .58, .13, .79, .48, .77, .89)
        self.shape('#b78391', .30, .91, .32, .63, .38, .43, .61, .39, .69, .62, .71, .91)
        self.oval('#cf9da8', .415, .19, .575, .48)
        self.stroke('#e5b6ac', 8, .34, .65, .53, .66, .67, .64)
        self.stroke('#7486a2', 5, .32, .76, .51, .77, .69, .75)

    def ears(self):
        self.shape('#658b82', .53, .15, .67, .18, .72, .36, .63, .60,
                   .60, .81, .48, .87, .34, .72, .29, .46, .34, .24)
        self.stroke('#9db8a4', 4, .42, .69, .34, .49, .38, .30,
                    .50, .22, .63, .30, .63, .43)
        self.shape('#172f29', .57, .33, .60, .45, .49, .55, .50, .74,
                   .41, .71, .40, .56, .47, .46, .48, .34)
        signal = (.75, .45, .80, .45) if self.flagged else (.75, .45, .80, .45, .82, .39, .85, .51, .89, .45)
        self.stroke('#588378', 2, *signal)


INSPECTION_CHECKS = (
    ('Eyes', 'Pupils react to the light.', 'The iris stays bright after the light dims.'),
    ('Armpits', 'The clothed shoulder scan shows an even thermal return.',
     'A distinct cold patch shows through the coat.'),
    ('Hands', 'The fingertips and palms warm evenly.', 'The fingertips remain cold.'),
    ('Ears', 'The echo returns without interruption.', 'The echo cuts out beside the ear.'),
    ('Teeth', 'The light reflects off individual teeth.', 'The teeth reflect as a single strip.'),
    ('Aura Cam', 'One steady outline surrounds the visitor.', 'A second outline drifts away from the visitor.'),
)


class InspectionChecklist(tk.Toplevel):
    def __init__(self, title_screen):
        app = title_screen.master
        super().__init__(app, bg=PANEL, padx=18, pady=14)
        self.session = title_screen
        self.timer = None
        self.title('Visitor inspection')
        self.transient(app)
        self.resizable(False, False)
        self.bind('<Escape>', lambda _event: self.destroy())
        app.label(self, 'Visitor inspection', GREEN, 18, True).pack(anchor='w')
        thermal = 'Warm return' if title_screen.warm_subject else 'No heat return'
        visitor = 'Visitor 01' if title_screen.warm_subject else 'Visitor 02'
        app.label(self, f'{visitor} · {thermal}', MUTED).pack(anchor='w', pady=(0, 8))
        source = title_screen.scene if title_screen.warm_subject else title_screen.anomaly_scene
        self.visitor_frame = tk.PhotoImage(master=self, width=260, height=184)
        self.tk.call(str(self.visitor_frame), 'copy', str(source), '-from', 998, 174, 1258, 358)
        body = tk.Frame(self, bg=PANEL)
        body.pack(fill='both')
        checks = tk.Frame(body, bg=PANEL)
        checks.pack(side='left', fill='y', padx=(0, 12))
        self.controls = {}
        for subject, _, _ in INSPECTION_CHECKS:
            label = 'Scan aura' if subject == 'Aura Cam' else f'Inspect {subject.lower()}'
            button = app.button(checks, label, lambda key=subject: self.inspect(key))
            button.pack(fill='x', pady=2)
            self.controls[subject] = button

        self.evidence = tk.Frame(body, bg=BG, padx=10, pady=8, width=320, height=262)
        self.evidence.pack(side='left', fill='both', expand=True)
        self.evidence.pack_propagate(False)
        self.progress = app.label(self, '', MUTED)
        self.progress.pack(anchor='w', pady=(8, 0))
        self.verdict = app.label(self, '', GREEN, 12, True)
        self.verdict.pack(anchor='w', pady=(3, 5))
        self.decision = app.button(self, '', self.apply_decision, accent=True)
        self.render_evidence()
        self.refresh()
        self.grab_set()
        self.controls['Eyes'].focus_set()

    def inspect(self, subject):
        if self.timer is not None:
            return
        if subject == 'Aura Cam' and subject not in self.session.findings and self.session.motion.get():
            self.render_evidence()
            app = self.session.master
            app.label(self.evidence, 'Aura scanner acquiring a return…', GREEN, 10).pack(pady=18)
            meter = ttk.Progressbar(self.evidence, maximum=8, length=230)
            meter.pack()

            def advance(step):
                self.timer = None
                meter.configure(value=step)
                if step < 8 and self.session.motion.get():
                    self.timer = self.after(65, advance, step + 1)
                else:
                    self.record_check(subject)

            advance(1)
        else:
            self.record_check(subject)

    def record_check(self, subject):
        self.session.findings[subject] = not self.session.warm_subject
        self.render_evidence(subject)
        self.refresh()

    def render_evidence(self, subject=None):
        for child in self.evidence.winfo_children():
            child.destroy()
        if subject is None:
            tk.Label(self.evidence, image=self.visitor_frame, bg=BG).pack(pady=(0, 8))
            self.session.master.label(self.evidence, 'Choose a check to view the camera feed.',
                                      MUTED, 10, wraplength=250, justify='left').pack(anchor='w')
            return
        flagged = self.session.findings[subject]
        _, clear_reading, flagged_reading = next(check for check in INSPECTION_CHECKS if check[0] == subject)
        app = self.session.master
        app.label(self.evidence, subject, FG, 12, True).pack(anchor='w')
        SymptomIllustration(self.evidence, subject, flagged=flagged, height=144).pack(fill='x', pady=5)
        app.label(self.evidence, flagged_reading if flagged else clear_reading,
                  RED if flagged else GREEN, 10, wraplength=275, justify='left').pack(anchor='w')

    def refresh(self):
        findings = self.session.findings
        for subject, button in self.controls.items():
            if subject in findings:
                button.configure(text=f"{subject} · {'Flagged' if findings[subject] else 'Clear'}")
        count = sum(findings.values())
        size = len(INSPECTION_CHECKS)
        self.progress.configure(text=f'{len(findings)}/{size} checks complete · {count} symptoms flagged')
        if len(findings) != size:
            return
        if count:
            self.verdict.configure(text='ANOMALY DETECTED · LOCK THE DOOR', fg=RED)
            self.decision.configure(text='Lock the door', bg=RED)
            self.session.update_scan()
        else:
            self.verdict.configure(text='HUMAN VERIFIED · ENTRY PERMITTED', fg=GREEN)
            self.decision.configure(text='Let visitor in')
        self.decision.pack(anchor='w')

    def apply_decision(self):
        if len(self.session.findings) != len(INSPECTION_CHECKS):
            return
        self.session.door_decision = 'locked' if any(self.session.findings.values()) else 'admitted'
        self.session.actions['Scan visitor'].configure(text='Scan next visitor')
        self.session.update_scan()
        self.destroy()

    def destroy(self):
        if self.timer is not None:
            self.after_cancel(self.timer)
            self.timer = None
        super().destroy()


class ScreeningApp(tk.Tk):
    def __init__(self, records=None):
        super().__init__()
        self.title('Condo 416 | Quarantine & Anomaly Screening')
        width = min(1240, self.winfo_screenwidth() - 30)
        height = min(790, self.winfo_screenheight() - 80)
        self.geometry(f'{width}x{height}')
        self.minsize(min(width, 940), min(height, 590))
        self.configure(bg=BG)
        self.loaded_from_csv = records is None
        if self.loaded_from_csv:
            with TemporaryDirectory(prefix='condo-screening-') as directory:
                path = Path(directory) / 'condo_screening_records.csv'
                generate_csv_dataset(path, 1000)
                records = load_records_to_array(path)
        self.records = records
        self.array_indexes = {record: index for index, record in enumerate(records)}
        self.sorted_by_id = sorted(records, key=lambda r: r.record_id)
        self.roster = SafeUnitLinkedList()
        self.undo = ActionUndoStack()
        self.line = StairwellQueue()
        self.events = queue.Queue()
        self.busy = False
        self.bench_results = []
        self.bench_complete = False
        self.page = ''
        self.nav = {}
        self.motion = tk.BooleanVar(value=True)
        self.feed = None
        self.transition = None
        self.dialog = None
        self.last_screened = None
        self.sorted_by_score = None
        source = 'CSV loaded into array' if self.loaded_from_csv else 'Array loaded'
        self.status = tk.StringVar(value=f'{source}  /  {len(records):,} visitor records')
        self.style_ui()
        self.build_shell()
        self.title_screen = TitleScreen(self)
        self.show_title()
        self.event_timer = self.after(100, self.poll_events)
        self.feed_timer = self.after(45, self.animate_feed)
        for index, page in enumerate(PAGES, 1):
            self.bind(f'<Alt-Key-{index}>', lambda _event, p=page: self.show(p))
        self.bind('<F1>', lambda _event: self.show_credits())

    def style_ui(self):
        default_font = tkfont.nametofont(FONT)
        self.font_family = default_font.actual('family')
        s = ttk.Style(self)
        s.theme_use('clam')
        s.configure('.', background=BG, foreground=FG, font=(self.font_family, 10))
        s.configure('Treeview', background=PANEL, fieldbackground=PANEL, foreground=FG,
                    rowheight=30, borderwidth=0, font=(self.font_family, 10))
        s.configure('Treeview.Heading', background=EDGE, foreground=FG,
                    relief='flat', font=(self.font_family, 10, 'bold'), padding=8)
        s.map('Treeview', background=[('selected',SELECTED)], foreground=[('selected','#ffffff')])
        s.map('Treeview.Heading', background=[('active',SELECTED)])
        s.configure('Vertical.TScrollbar', background=EDGE, troughcolor=BG, bordercolor=BG, arrowcolor=FG)
        s.configure('Horizontal.TScrollbar', background=EDGE, troughcolor=BG, bordercolor=BG, arrowcolor=FG)
        s.configure('TCombobox', fieldbackground=PANEL, background=EDGE, foreground=FG, arrowcolor=GREEN)
        s.map('TCombobox', fieldbackground=[('readonly',PANEL)], foreground=[('readonly',FG)])
        self.option_add('*TCombobox*Listbox.background', PANEL)
        self.option_add('*TCombobox*Listbox.foreground', FG)

    def label(self, parent, text='', color=FG, size=11, bold=False, bg=None, **kw):
        return tk.Label(parent, text=text, bg=bg or parent.cget('bg'), fg=color,
                        font=(self.font_family, size, 'bold' if bold else 'normal'), **kw)

    def button(self, parent, text, command, accent=False):
        return tk.Button(parent, text=text, command=command, bg=GREEN if accent else EDGE,
                         fg=BG if accent else FG, activebackground=AMBER, activeforeground=BG,
                         font=(self.font_family, 10, 'bold'), relief='flat', cursor='hand2', padx=12, pady=9,
                         bd=0, highlightthickness=1, highlightbackground=EDGE,
                         highlightcolor=RED, takefocus=True)

    def entry(self, parent, variable, width=19):
        return tk.Entry(parent, textvariable=variable, width=width, bg=PANEL, fg=FG,
                        insertbackground=GREEN, relief='flat', font=(self.font_family, 12),
                        highlightthickness=1, highlightbackground=EDGE, highlightcolor=GREEN)

    def show_title(self):
        self.toggle_motion()
        self.shell.pack_forget()
        self.title_screen.pack(fill='both', expand=True)
        self.title_screen.actions['Enter the terminal'].focus_set()

    def enter_terminal(self):
        self.show(self.page or 'Overview')
        self.nav[self.page].focus_set()

    def build_shell(self):
        self.shell = tk.Frame(self, bg=BG)
        top = tk.Frame(self.shell, bg=PANEL, padx=20, pady=10)
        top.pack(fill='x')
        self.label(top, 'CONDO 416', RED, 17, True).pack(side='left')
        self.label(top, 'Quarantine & Anomaly Screening', MUTED, 10).pack(side='left', padx=18)
        self.button(top, 'Credits', self.show_credits).pack(side='right')
        tk.Checkbutton(top, text='Motion', variable=self.motion, command=self.toggle_motion,
                       bg=PANEL, fg=FG, selectcolor=BG, activebackground=PANEL,
                       activeforeground=FG, highlightcolor=RED).pack(side='right', padx=12)
        self.progress = tk.Canvas(self.shell, height=2, bg=EDGE, highlightthickness=0)
        self.progress.pack(fill='x')
        foot = tk.Frame(self.shell, bg=PANEL, padx=15, pady=8)
        foot.pack(side='bottom', fill='x')
        self.label(foot, color=GREEN, size=10, textvariable=self.status, anchor='w').pack(fill='x')
        main = tk.Frame(self.shell, bg=BG)
        main.pack(fill='both', expand=True)
        side = tk.Frame(main, bg=PANEL, padx=12, pady=14)
        side.pack(side='left', fill='y')
        for name in PAGES:
            button = self.button(side, name, lambda p=name: self.show(p))
            button.configure(anchor='w', padx=10)
            button.pack(fill='x', pady=2)
            self.nav[name] = button
        self.button(side, 'Main menu', self.show_title).pack(fill='x', pady=(12, 2))
        self.content = tk.Frame(main, bg=BG, padx=20, pady=14)
        self.content.pack(side='left', fill='both', expand=True)

    def show(self, page):
        if self.title_screen.winfo_manager():
            self.title_screen.pack_forget()
            self.shell.pack(fill='both', expand=True)
            if self.page == page:
                return
        self.page = page
        self.feed = None
        for child in self.content.winfo_children():
            child.destroy()
        for name, button in self.nav.items():
            button.configure(bg=SELECTED if name == page else PANEL, fg=GREEN if name == page else FG)
        pages = dict(zip(PAGES, (self.overview, self.visitors, self.roster_page,
                                 self.queue_page, self.search_page, self.sort_page,
                                 self.benchmark_page, self.symptoms_page)))
        pages[page]()
        self.toggle_motion()
        if self.motion.get():
            self.sweep(0)

    def toggle_motion(self):
        if self.transition is not None:
            self.after_cancel(self.transition)
            self.transition = None
        self.progress.delete('all')
        if not self.motion.get() and self.title_screen.scan_ticks:
            self.title_screen.finish_scan()
            self.title_screen.update_scan()

    def sweep(self, frame):
        self.transition = None
        self.progress.delete('all')
        if frame < 16 and self.motion.get():
            width = self.progress.winfo_width()
            end = width * frame / 15
            self.progress.create_rectangle(max(0, end - width / 3), 0, end, 2, fill=GREEN, outline='')
            self.transition = self.after(16, self.sweep, frame + 1)

    def animate_feed(self):
        if self.motion.get():
            if self.title_screen.winfo_manager():
                self.title_screen.advance()
            elif self.feed is not None:
                self.feed.advance()
        self.feed_timer = self.after(45, self.animate_feed)

    def destroy(self):
        for timer in (self.event_timer, self.feed_timer, self.transition):
            if timer is not None:
                self.after_cancel(timer)
        super().destroy()

    def heading(self, title, subtitle):
        self.label(self.content, title, FG, 23, True).pack(anchor='w')
        self.label(self.content, subtitle, MUTED, 10, wraplength=600,
                   justify='left').pack(anchor='w', pady=(4, 12))

    def show_dialog(self, title, lines, illustration=None):
        if self.dialog is not None and self.dialog.winfo_exists():
            self.dialog.destroy()
        self.dialog = dialog = tk.Toplevel(self, bg=PANEL, padx=22, pady=18)
        dialog.title(title)
        dialog.transient(self)
        self.label(dialog, title, RED, 18, True).pack(anchor='w', pady=(0, 10))
        if illustration is not None:
            SymptomIllustration(dialog, illustration, width=400, height=160).pack(
                fill='x', pady=(0, 10))
        for line in lines:
            self.label(dialog, line, wraplength=410, justify='left').pack(anchor='w', pady=3)
        close = self.button(dialog, 'Close', dialog.destroy)
        close.pack(anchor='e', pady=(12, 0))
        dialog.bind('<Escape>', lambda _event: dialog.destroy())
        dialog.grab_set()
        close.focus_set()

    def symptoms_page(self):
        self.heading('Anomaly Symptoms', 'Fictional field guide · Select an image to inspect the camera evidence.')
        gallery = tk.Frame(self.content, bg=BG)
        gallery.pack(fill='both', expand=True)
        for column in range(3):
            gallery.columnconfigure(column, weight=1, uniform='symptom')
        for row in range(2):
            gallery.rowconfigure(row, weight=1, uniform='symptom')

        for index, (name, signal, description) in enumerate(SYMPTOMS):
            card = tk.Frame(gallery, bg=PANEL, highlightthickness=1, highlightbackground=EDGE)
            card.grid(row=index // 3, column=index % 3, sticky='nsew', padx=5, pady=5)
            button = self.button(card, name,
                                 lambda n=name, s=signal, d=description:
                                 self.show_dialog(n, (s, d), illustration=n))
            button.configure(anchor='w')
            button.bind('<Return>', lambda _event, control=button: control.invoke())
            button.pack(side='bottom', fill='x')
            photo = SymptomIllustration(card, name, width=140, height=85, cursor='hand2')
            photo.pack(fill='both', expand=True)
            photo.bind('<Button-1>', lambda _event, control=button: control.invoke())

    def show_credits(self):
        self.show_dialog('Programmer credits', ['Data Structures and Algorithms · 2BSIT-2',
                         *(f'{name} — {role}' for name, role in CREDITS)])

    def show_record(self, record):
        self.show_dialog(record.name, [
            f'Dossier {record.record_id:06d}  /  {record.unit_or_zone}',
            f'{record.status.replace("_", " ")}  /  Score {record.suspicion_score}',
            record.notes,
        ])

    def notify(self,text): self.status.set(text)

    def table(self,parent,columns, height=10):
        frame=tk.Frame(parent,bg=BG)
        frame.pack(fill='both',expand=True,pady=(6,0))
        frame.grid_rowconfigure(0,weight=1); frame.grid_columnconfigure(0,weight=1)
        tree=ttk.Treeview(frame,columns=[x[0] for x in columns],show='headings',height=height,selectmode='browse')
        for key,title,width in columns:
            tree.heading(key,text=title); tree.column(key,width=width,minwidth=55,stretch=key in ('name','notes','note'),anchor='w')
        y=ttk.Scrollbar(frame,orient='vertical',command=tree.yview)
        x=ttk.Scrollbar(frame,orient='horizontal',command=tree.xview)
        tree.configure(yscrollcommand=y.set,xscrollcommand=x.set)
        tree.grid(row=0,column=0,sticky='nsew'); y.grid(row=0,column=1,sticky='ns'); x.grid(row=1,column=0,sticky='ew')
        for tag,color in [('HUMAN_VERIFIED',GREEN),('SUSPECT',AMBER),('ANOMALY_CONFIRMED',RED),('UNSCREENED',MUTED)]:
            tree.tag_configure(tag,foreground=color)
        return tree

    def record_table(self, parent, show_index=False):
        columns = [('id', 'ID', 65), ('name', 'Visitor', 176),
                                   ('zone', 'Zone', 105), ('score', 'Score', 59),
                                   ('status', 'Classification', 155), ('notes', 'Observation', 270)]
        if show_index:
            columns.insert(0, ('index', 'Index', 58))
        tree = self.table(parent, columns)
        tree.bind('<Double-1>', lambda event: self.open_dossier(tree, tree.identify_row(event.y)))
        tree.bind('<Return>', lambda _event: self.open_dossier(tree, tree.focus()))
        return tree

    def open_dossier(self, tree, row):
        if row:
            record_id = int(tree.set(row, 'id'))
            _, record, _ = binary_search_by_id(self.sorted_by_id, record_id)
            if record is not None:
                self.show_record(record)

    def fill_records(self,tree,records):
        rows = tree.get_children()
        if rows:
            tree.delete(*rows)
        show_index = 'index' in tree['columns']
        for record in records:
            values = (record.record_id, record.name, record.unit_or_zone,
                      record.suspicion_score, record.status, record.notes)
            if show_index:
                values = (self.array_indexes[record], *values)
            tree.insert('', 'end', values=values, tags=(record.status,))

    def overview(self):
        self.heading('Night watch', 'Unit 416 · Fictional screening archive')
        self.feed = SurveillanceFeed(self.content)
        self.feed.configure(height=145 if self.winfo_screenheight() < 800 else 205)
        self.feed.pack(fill='x', pady=(0, 10))
        counts=Counter(r.status for r in self.records)
        stats=tk.Frame(self.content,bg=BG); stats.pack(fill='x')
        for title,val,color in [('RECORDS',len(self.records),FG),('VERIFIED',counts['HUMAN_VERIFIED'],GREEN),('SUSPECT',counts['SUSPECT'],AMBER),('ANOMALIES',counts['ANOMALY_CONFIRMED'],RED),('UNSCREENED',counts['UNSCREENED'],MUTED)]:
            card=tk.Frame(stats,bg=PANEL,padx=11,pady=12,highlightthickness=1,highlightbackground=EDGE)
            card.pack(side='left',fill='x',expand=True,padx=(0,5))
            self.label(card,title,MUTED,9,True).pack(anchor='w'); self.label(card,f'{val:,}',color,22,True).pack(anchor='w')
        row=tk.Frame(self.content,bg=BG); row.pack(fill='x',pady=9)
        self.label(row,f'UNIT ROSTER: {self.roster.size}    |    QUEUE: {len(self.line._queue)}    |    UNDO: {len(self.undo._stack)}',GREEN,11).pack(side='left')
        self.label(self.content,'Initial records · Double-click to open a dossier',MUTED,10,True).pack(anchor='w')
        self.fill_records(self.record_table(self.content),self.records[:5])

    def visitors(self):
        source = 'CSV loaded into Python list' if self.loaded_from_csv else 'Python list loaded'
        self.heading('Visitor records', f'{source} · {len(self.records):,} rows. Index starts at 0.')
        self.button(self.content, 'Save dataset CSV', self.export_dataset).pack(anchor='w', pady=(0, 8))
        controls=tk.Frame(self.content,bg=BG); controls.pack(fill='x')
        self.query=tk.StringVar(); self.filter_status=tk.StringVar(value='ALL')
        self.label(controls, 'Name', MUTED, 10).pack(side='left', padx=(0, 6))
        entry = self.entry(controls, self.query, 17)
        entry.pack(side='left', ipady=7)
        entry.bind('<Return>', lambda _event: self.filter_records())
        ttk.Combobox(controls,textvariable=self.filter_status,values=['ALL']+STATUSES,state='readonly',width=20).pack(side='left',padx=8,ipady=5)
        self.button(controls,'Search',self.filter_records,True).pack(side='left')
        self.button(controls,'Reset',self.reset_filter).pack(side='left',padx=6)
        self.match_text=tk.StringVar()
        tk.Label(self.content,textvariable=self.match_text,bg=BG,fg=MUTED,font=(self.font_family,10),anchor='w').pack(fill='x',pady=(12,0))
        self.visitor_tree = self.record_table(self.content, show_index=True)
        self.query.trace_add('write',lambda *_:self.filter_records())
        self.filter_status.trace_add('write',lambda *_:self.filter_records())
        self.filter_records()

    def save_csv(self, title, filename, headers, rows):
        path = filedialog.asksaveasfilename(parent=self, title=title,
                                           initialfile=filename, defaultextension='.csv',
                                           filetypes=[('CSV files', '*.csv')])
        if not path:
            return
        try:
            with open(path, 'w', encoding='utf-8', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(headers)
                writer.writerows(rows)
        except OSError as error:
            self.notify(f'CSV export failed / {error}')
            return
        self.notify(f'CSV saved / {Path(path).name}')

    def export_dataset(self):
        self.save_csv('Save visitor dataset', 'condo_screening_records.csv',
                      ('record_id', 'name', 'unit_or_zone', 'suspicion_score', 'status', 'notes'),
                      ((r.record_id, r.name, r.unit_or_zone, r.suspicion_score, r.status, r.notes)
                       for r in self.records))

    def reset_filter(self):
        self.query.set(''); self.filter_status.set('ALL')

    def filter_records(self):
        results=search_by_name_string(self.records,self.query.get())
        if self.filter_status.get()!='ALL': results=[r for r in results if r.status==self.filter_status.get()]
        self.fill_records(self.visitor_tree,results)
        label = 'MATCH' if len(results) == 1 else 'MATCHES'
        self.match_text.set(f'{len(results):,} {label} / {len(self.records):,} RECORDS')

    def get_record(self,var):
        try: rid=int(var.get().strip())
        except ValueError: self.notify('ERROR / Enter a numeric record ID.'); return None
        _,rec,_=linear_search_by_id(self.records,rid)
        if rec is None: self.notify(f'ERROR / ID {rid} not found.')
        return rec

    def roster_records(self):
        out=[]; node=self.roster.head
        while node: out.append(node.visitor); node=node.next
        return out

    def roster_page(self):
        self.heading('Safe unit roster','LINKED LIST + LIFO STACK  /  Add, remove, and undo fictional screening decisions.')
        row=tk.Frame(self.content,bg=BG); row.pack(fill='x')
        self.roster_id=tk.StringVar(value='1001')
        self.label(row,'Record ID',MUTED,10).pack(side='left',padx=(0,8))
        self.entry(row,self.roster_id,10).pack(side='left',ipady=6,padx=(0,8))
        self.button(row,'Admit',self.admit,True).pack(side='left',padx=(0,6))
        self.button(row,'Remove',self.remove).pack(side='left',padx=(0,6))
        self.button(row,'Undo last action',self.undo_last).pack(side='left')
        self.roster_summary=tk.StringVar()
        tk.Label(self.content,textvariable=self.roster_summary,bg=BG,fg=GREEN,font=(self.font_family,10),anchor='w',wraplength=720,justify='left').pack(fill='x',pady=(13,0))
        self.roster_tree=self.record_table(self.content)
        self.roster_tree.bind('<<TreeviewSelect>>',lambda e:self.pick_id(self.roster_tree,self.roster_id))
        self.refresh_roster()

    def pick_id(self,tree,var):
        sel=tree.selection()
        if sel: var.set(str(tree.item(sel[0],'values')[0]))

    def refresh_roster(self):
        self.fill_records(self.roster_tree,self.roster_records())
        self.roster_summary.set(f'HEAD → {self.roster.size} NODE(S) → NULL     |     UNDO STACK: {len(self.undo._stack)}')

    def admit(self):
        r=self.get_record(self.roster_id)
        if not r: return
        if any(v.record_id==r.record_id for v in self.roster_records()): self.notify('Roster already contains that visitor.'); return
        self.roster.add_resident(r); self.undo.push_action('ADMIT',r); self.refresh_roster(); self.notify(f'ADMITTED / {r.name}')

    def remove(self):
        r=self.get_record(self.roster_id)
        if not r: return
        # Save original index so undo restores the exact linked-list ordering.
        previous=self.roster_records()
        removed=self.roster.remove_resident(r.record_id)
        if not removed: self.notify('Visitor is not in the roster.'); return
        self.undo.push_action('REMOVE',(removed,previous.index(removed)))
        self.refresh_roster(); self.notify(f'REMOVED / {r.name}')

    def undo_last(self):
        action=self.undo.pop_undo()
        if not action: self.notify('Undo stack is empty.'); return
        kind,r=action
        if kind=='ADMIT': self.roster.remove_resident(r.record_id)
        else:
            r,index=r
            node=RosterNode(r)
            if index==0: node.next=self.roster.head; self.roster.head=node
            else:
                prev=self.roster.head
                for _ in range(index-1): prev=prev.next
                node.next=prev.next; prev.next=node
            self.roster.size+=1
        self.refresh_roster(); self.notify(f'UNDONE / {kind} / {r.name}')

    def queue_page(self):
        self.heading('Stairwell screening line','FIFO QUEUE  /  The first visitor in is the first visitor screened.')
        row=tk.Frame(self.content,bg=BG); row.pack(fill='x')
        self.queue_id=tk.StringVar(value='1005')
        self.label(row,'Record ID',MUTED,10).pack(side='left',padx=(0,8))
        self.entry(row,self.queue_id,10).pack(side='left',ipady=6,padx=(0,8))
        self.button(row,'Enqueue',self.enqueue,True).pack(side='left',padx=(0,6))
        self.button(row,'Screen next / Dequeue',self.dequeue).pack(side='left')
        self.queue_summary=tk.StringVar(); tk.Label(self.content,textvariable=self.queue_summary,bg=BG,fg=GREEN,font=(self.font_family,10),anchor='w').pack(fill='x',pady=(13,0))
        self.queue_tree = self.record_table(self.content)
        self.queue_tree.bind('<<TreeviewSelect>>', lambda _event: self.pick_id(self.queue_tree, self.queue_id))
        self.screened_button = self.button(self.content, 'View last screened', self.view_screened)
        self.screened_button.pack(anchor='w', pady=(8, 0))
        self.refresh_queue()

    def view_screened(self):
        if self.last_screened is not None:
            self.show_record(self.last_screened)

    def refresh_queue(self):
        self.fill_records(self.queue_tree,self.line._queue)
        first=self.line._queue[0].name if self.line._queue else 'EMPTY'
        self.queue_summary.set(f'FRONT: {first}     |     WAITING: {len(self.line._queue)}')
        self.screened_button.configure(state='normal' if self.last_screened else 'disabled')

    def enqueue(self):
        r=self.get_record(self.queue_id)
        if not r: return
        if any(v.record_id==r.record_id for v in self.line._queue): self.notify('Visitor already in the queue.'); return
        self.line.enqueue_visitor(r); self.refresh_queue(); self.notify(f'QUEUED / {r.name}')

    def dequeue(self):
        record = self.line.dequeue_next()
        if record is None:
            self.notify('Queue is empty.')
            return
        self.last_screened = record
        self.refresh_queue()
        self.notify(f'NOW SCREENING / {record.name}')
        self.view_screened()

    def search_page(self):
        self.heading('Search comparison','LINEAR O(n) vs BINARY O(log n)  /  Binary search uses a pre-sorted ID array.')
        row=tk.Frame(self.content,bg=BG); row.pack(fill='x')
        self.search_id=tk.StringVar(value='1999')
        ent=self.entry(row,self.search_id,14); ent.pack(side='left',ipady=7)
        self.button(row,'Compare algorithms',self.compare_search,True).pack(side='left',padx=8)
        ent.bind('<Return>',lambda e:self.compare_search())
        self.search_result=tk.StringVar(value='Enter a record ID to compare.')
        tk.Label(self.content,textvariable=self.search_result,bg=PANEL,fg=GREEN,font=(self.font_family,13),justify='left',anchor='w',padx=15,pady=17).pack(fill='x',pady=15)
        self.search_tree=self.record_table(self.content)

    def compare_search(self):
        try:
            rid = int(self.search_id.get().strip())
        except ValueError:
            self.search_result.set('Enter a numeric record ID.')
            self.fill_records(self.search_tree, [])
            self.notify('ERROR / Enter a numeric ID.')
            return
        t=time.perf_counter(); i,r,c=linear_search_by_id(self.records,rid); lt=(time.perf_counter()-t)*1e6
        t=time.perf_counter(); j,r2,d=binary_search_by_id(self.sorted_by_id,rid); bt=(time.perf_counter()-t)*1e6
        self.search_result.set(f'LINEAR SEARCH  | Index: {i:>4} | Comparisons: {c:>4} | {lt:8.2f} µs\nBINARY SEARCH  | Index: {j:>4} | Comparisons: {d:>4} | {bt:8.2f} µs\n\n'+(f'MATCH FOUND: {r.name}' if r else 'NO MATCH FOUND'))
        self.fill_records(self.search_tree,[r] if r else []); self.notify('SEARCH COMPLETE / Comparisons are exact; timings vary.')

    def sort_page(self):
        self.heading('Sorting laboratory','SELECTION O(n²) vs MERGE O(n log n)  /  Both sort the same full dataset by suspicion score.')
        row=tk.Frame(self.content,bg=BG); row.pack(fill='x')
        if not hasattr(self, 'sort_mode'):
            self.sort_mode = tk.StringVar(value='Lowest score first')
        direction = ttk.Combobox(row, textvariable=self.sort_mode,
                                 values=['Lowest score first', 'Highest score first'],
                                 state='readonly', width=21)
        direction.pack(side='left', ipady=5)
        direction.bind('<<ComboboxSelected>>', lambda _event: self.render_sort())
        self.button(row,'Run both sorts',self.compare_sort,True).pack(side='left',padx=8)
        if not hasattr(self, 'sort_result'):
            self.sort_result = tk.StringVar(value='Ready to sort all records.')
        tk.Label(self.content,textvariable=self.sort_result,bg=PANEL,fg=GREEN,font=(self.font_family,12),anchor='w',justify='left',padx=14,pady=12).pack(fill='x',pady=12)
        self.sort_tree=self.record_table(self.content)
        self.render_sort()

    def compare_sort(self):
        t=time.perf_counter(); a=selection_sort_by_threat(self.records); st=(time.perf_counter()-t)*1000
        t=time.perf_counter(); b=merge_sort_by_threat(self.records); mt=(time.perf_counter()-t)*1000
        same=[r.suspicion_score for r in a]==[r.suspicion_score for r in b]
        self.sort_result.set(f'SELECTION: {st:.3f} ms     |     MERGE: {mt:.3f} ms\n{len(b):,} records sorted  /  Score order agrees: {"YES" if same else "NO"}')
        self.sorted_by_score = b
        self.render_sort()
        self.notify('SORT COMPLETE / Original array unchanged.')

    def render_sort(self):
        if self.sorted_by_score is not None:
            records = self.sorted_by_score
            if self.sort_mode.get() == 'Highest score first':
                records = reversed(records)
            self.fill_records(self.sort_tree, records)

    def benchmark_page(self):
        self.heading('Speed benchmark', 'Measure both sorts on the same synthetic inputs at 1,000, 10,000 and 100,000 records.')
        controls = tk.Frame(self.content, bg=BG)
        controls.pack(fill='x')
        self.bench_button = self.button(controls, 'Run benchmark', self.start_benchmark, True)
        self.bench_button.pack(side='left')
        self.bench_export = self.button(controls, 'Save results CSV', self.export_benchmark)
        self.bench_export.pack(side='left', padx=8)
        self.bench_summary = self.label(self.content, color=MUTED, size=10, justify='left',
                                        wraplength=600)
        self.bench_summary.pack(anchor='w', pady=(10, 2))
        self.bench_tree = self.table(self.content, [
            ('n', 'Records', 95), ('selection', 'Selection (ms)', 139),
            ('merge', 'Merge (ms)', 123), ('note', 'Faster sort', 180),
        ])
        self.fill_bench()

    def export_benchmark(self):
        if self.bench_complete:
            self.save_csv('Save benchmark results', 'condo_benchmark.csv',
                          ('records', 'selection_ms', 'merge_ms', 'measurement'),
                          self.bench_results)

    def start_benchmark(self):
        if self.busy:
            return
        self.busy = True
        self.bench_complete = False
        self.bench_results.clear()
        self.fill_bench()
        self.notify('BENCHMARK RUNNING / Other pages remain available.')

        def worker():
            try:
                run_speed_benchmarks(lambda row: self.events.put(('row', row)))
            except Exception as error:
                self.events.put(('error', str(error)))
            else:
                self.events.put(('done', None))

        threading.Thread(target=worker, daemon=True).start()

    def poll_events(self):
        while True:
            try:
                kind, result = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == 'row':
                self.bench_results.append(result)
            else:
                self.busy = False
                self.bench_complete = kind == 'done'
                if self.bench_complete:
                    self.notify('BENCHMARK COMPLETE / Both sorts verified at all three sizes.')
                else:
                    self.notify(f'BENCHMARK ERROR / {result}')
            if self.page == 'Speed benchmark':
                self.fill_bench()
        self.event_timer = self.after(100, self.poll_events)

    def fill_bench(self):
        rows = self.bench_tree.get_children()
        if rows:
            self.bench_tree.delete(*rows)
        for n, selection, merge, _ in self.bench_results:
            if selection == merge:
                winner = 'Tie'
            else:
                winner = 'Merge' if merge < selection else 'Selection'
            self.bench_tree.insert('', 'end', values=(f'{n:,}', f'{selection:,.3f}', f'{merge:,.3f}', winner))
        self.bench_button.configure(state='disabled' if self.busy else 'normal',
                                    text='Benchmark running...' if self.busy else 'Run benchmark')
        self.bench_export.configure(state='normal' if self.bench_complete else 'disabled')
        if self.busy:
            summary = f'{len(self.bench_results)}/3 sizes finished. Selection sort at 100,000 can take several minutes.'
        elif self.bench_complete:
            summary = '3/3 sizes measured and verified. Save the results for your report.'
        else:
            summary = 'The 100,000-record selection sort can take several minutes.'
        self.bench_summary.configure(text=summary)


if __name__ == '__main__':
    ScreeningApp().mainloop()
