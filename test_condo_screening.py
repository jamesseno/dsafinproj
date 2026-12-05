import random
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk

from CondoScreening import (
    CREDITS,
    PAGES,
    ScreeningApp,
    binary_search_by_id,
    generate_csv_dataset,
    generate_synthetic_records,
    linear_search_by_id,
    load_records_to_array,
    merge_sort_by_threat,
    search_by_name_string,
    selection_sort_by_threat,
)


class AlgorithmTests(unittest.TestCase):
    def test_csv_round_trip_preserves_cast_and_count(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'records.csv'
            state = random.getstate()
            generate_csv_dataset(path)
            self.assertEqual(random.getstate(), state)
            records = load_records_to_array(path)
            self.assertEqual(len(records), 1000)
            self.assertEqual([record.name for record in records[:5]], [
                'James Seno', 'Izer Molina', 'Nathalie Alancado',
                'Princess Bea Roman', 'Rei Kurosawa',
            ])
            self.assertEqual([r.record_id for r in records], list(range(1001, 2001)))
            self.assertEqual(search_by_name_string(records, '  james seno '), records[:1])
            generate_csv_dataset(path, 0)
            self.assertEqual(load_records_to_array(path), [])
            generate_csv_dataset(path, 2)
            self.assertEqual(len(load_records_to_array(path)), 2)
            with self.assertRaises(ValueError):
                generate_csv_dataset(path, -1)
            self.assertEqual(len(load_records_to_array(path)), 2)

    def test_search_hit_miss_and_empty(self):
        records = generate_synthetic_records(21)
        for search in (linear_search_by_id, binary_search_by_id):
            index, record, comparisons = search(records, 2010)
            self.assertEqual((index, record), (10, records[10]))
            self.assertGreater(comparisons, 0)
            self.assertEqual(search(records, 99)[:2], (-1, None))
            self.assertEqual(search([], 99), (-1, None, 0))
        self.assertLess(binary_search_by_id(records, 2020)[2],
                        linear_search_by_id(records, 2020)[2])

    def test_sorts_preserve_array_and_record_identity(self):
        records = generate_synthetic_records(120)
        original = records[:]
        expected = sorted(record.suspicion_score for record in records)
        for sort in (selection_sort_by_threat, merge_sort_by_threat):
            result = sort(records)
            self.assertEqual([record.suspicion_score for record in result], expected)
            self.assertCountEqual(result, records)
            self.assertEqual(records, original)
            self.assertEqual(sort([]), [])


class AppTests(unittest.TestCase):
    def setUp(self):
        self.app = ScreeningApp()
        self.addCleanup(self.app.destroy)
        self.app.report_callback_exception = self.fail_on_callback_error
        self.app.update()

    def fail_on_callback_error(self, _kind, error, traceback):
        raise error.with_traceback(traceback)

    def page(self, name):
        self.app.nav[name].invoke()
        self.app.update()
        self.assertEqual(self.app.page, name)

    def widgets(self, parent):
        for child in parent.winfo_children():
            yield child
            yield from self.widgets(child)

    def click(self, label, parent=None):
        scope = self.app.content if parent is None else parent
        button = next(widget for widget in self.widgets(scope)
                      if isinstance(widget, tk.Button) and widget['text'] == label)
        button.invoke()
        self.app.update()

    def rows(self, tree):
        return [tree.item(row, 'values') for row in tree.get_children()]

    def test_overview_motion_navigation_and_credits(self):
        self.assertEqual(len(self.app.feed.rain), 54)
        self.assertEqual(self.rows(next(w for w in self.widgets(self.app.content)
                                        if isinstance(w, ttk.Treeview)))[0][1], 'James Seno')
        start = self.app.feed.tick
        self.app.after(120, self.app.quit)
        self.app.mainloop()
        self.assertGreater(self.app.feed.tick, start)
        toggle = next(w for w in self.widgets(self.app) if isinstance(w, tk.Checkbutton))
        toggle.invoke()
        paused = self.app.feed.tick
        self.app.after(120, self.app.quit)
        self.app.mainloop()
        self.assertEqual(self.app.feed.tick, paused)
        self.click('Credits', self.app)
        texts = [w['text'] for w in self.widgets(self.app.dialog) if isinstance(w, tk.Label)]
        for name, _ in CREDITS:
            self.assertTrue(any(name in text for text in texts))
        self.click('Close', self.app.dialog)
        for page in PAGES:
            self.page(page)
            self.assertIsNone(self.app.transition)

    def test_visitor_filters_reset_and_dossier(self):
        self.page('Visitor records')
        app = self.app
        self.assertEqual(len(self.rows(app.visitor_tree)), 1000)
        app.query.set('James Seno')
        self.click('Search')
        self.assertEqual(len(self.rows(app.visitor_tree)), 1)
        app.filter_status.set('SUSPECT')
        self.assertEqual(self.rows(app.visitor_tree), [])
        self.click('Reset')
        self.assertEqual(len(self.rows(app.visitor_tree)), 1000)
        tree = app.visitor_tree
        row = tree.get_children()[0]
        tree.focus(row)
        tree.focus_force()
        app.update()
        tree.event_generate('<Return>')
        app.update()
        self.assertEqual(app.dialog.title(), 'James Seno')
        self.click('Close', app.dialog)

    def test_roster_middle_removal_lifo_and_invalid_ids(self):
        self.page('Safe unit roster')
        app = self.app
        self.click('Undo last action')
        self.assertIn('empty', app.status.get())
        for value in ('bad', '0'):
            app.roster_id.set(value)
            self.click('Admit')
            self.assertIn('ERROR', app.status.get())
        self.click('Remove')
        for value in ('1001', '1002', '1003'):
            app.roster_id.set(value)
            self.click('Admit')
        self.click('Admit')
        self.assertEqual(app.roster.size, 3)
        row = app.roster_tree.get_children()[1]
        app.roster_tree.selection_set(row)
        app.update()
        self.assertEqual(app.roster_id.get(), '1002')
        self.click('Remove')
        self.assertEqual([r.record_id for r in app.roster_records()], [1001, 1003])
        self.click('Undo last action')
        self.assertEqual([r.record_id for r in app.roster_records()], [1001, 1002, 1003])
        self.click('Undo last action')
        self.assertEqual([r.record_id for r in app.roster_records()], [1001, 1002])
        self.page('Overview')
        self.page('Safe unit roster')
        self.assertEqual(len(self.rows(app.roster_tree)), 2)

    def test_queue_fifo_dossier_and_empty_state(self):
        self.page('Stairwell queue')
        app = self.app
        self.assertEqual(app.screened_button['state'], 'disabled')
        self.click('Screen next / Dequeue')
        self.assertIn('empty', app.status.get())
        for value in ('1005', '1001'):
            app.queue_id.set(value)
            self.click('Enqueue')
        self.click('Enqueue')
        self.assertEqual(len(app.line.view_line()), 2)
        for expected in ('Rei Kurosawa', 'James Seno'):
            self.click('Screen next / Dequeue')
            self.assertEqual(app.dialog.title(), expected)
            self.click('Close', app.dialog)
        self.assertEqual(app.line.view_line(), [])
        self.click('View last screened')
        self.assertEqual(app.dialog.title(), 'James Seno')
        self.click('Close', app.dialog)

    def test_search_and_sort_controls(self):
        self.page('Search comparison')
        app = self.app
        for value in ('1002', 'bad', '9999'):
            app.search_id.set(value)
            self.click('Compare algorithms')
            self.assertEqual(len(self.rows(app.search_tree)), int(value == '1002'))
        self.page('Sorting laboratory')
        self.click('Run both sorts')
        scores = [int(row[3]) for row in self.rows(app.sort_tree)]
        self.assertEqual(len(scores), 1000)
        self.assertEqual(scores, sorted(scores))
        self.assertIn('YES', app.sort_result.get())
        direction = next(w for w in self.widgets(app.content) if isinstance(w, ttk.Combobox))
        direction.current(1)
        direction.event_generate('<<ComboboxSelected>>')
        app.update()
        self.assertEqual([int(row[3]) for row in self.rows(app.sort_tree)], scores[::-1])
        self.page('Overview')
        self.page('Sorting laboratory')
        self.assertEqual([int(row[3]) for row in self.rows(app.sort_tree)], scores[::-1])

    def test_benchmark_finishes_while_navigating(self):
        self.page('Speed benchmark')
        self.click('Run benchmark')
        self.assertTrue(self.app.busy)
        self.assertEqual(self.app.bench_button['state'], 'disabled')
        self.page('Overview')
        deadline = time.monotonic() + 30
        while self.app.busy and time.monotonic() < deadline:
            self.app.update()
            time.sleep(0.02)
        self.assertFalse(self.app.busy)
        self.page('Speed benchmark')
        rows = self.rows(self.app.bench_tree)
        self.assertEqual([row[0] for row in rows], ['1,000', '10,000', '100,000'])
        self.assertEqual([row[3] for row in rows[:2]], ['Measured directly'] * 2)
        self.assertTrue(rows[-1][3].startswith('Projected'))
        self.assertEqual(self.app.bench_button['state'], 'normal')
