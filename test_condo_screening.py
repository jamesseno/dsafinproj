import csv
import random
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest.mock import patch

from CondoScreening import (
    CREDITS,
    PAGES,
    ScreeningApp,
    SYMPTOMS,
    SymptomIllustration,
    binary_search_by_id,
    generate_csv_dataset,
    generate_synthetic_records,
    linear_search_by_id,
    load_records_to_array,
    merge_sort_by_threat,
    run_speed_benchmarks,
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


    def test_benchmark_uses_full_matching_inputs_at_each_size(self):
        def efficient_reference(records):
            return sorted(records, key=lambda record: record.suspicion_score)

        with patch('CondoScreening.selection_sort_by_threat', side_effect=efficient_reference) as selection:
            with patch('CondoScreening.merge_sort_by_threat', side_effect=efficient_reference) as merge:
                progress = []
                results = run_speed_benchmarks(progress.append)
        self.assertEqual(results, progress)
        self.assertEqual([row[0] for row in results], [1000, 10000, 100000])
        for row, selection_call, merge_call in zip(results, selection.call_args_list, merge.call_args_list):
            self.assertIs(selection_call.args[0], merge_call.args[0])
            self.assertEqual(len(selection_call.args[0]), row[0])
            self.assertEqual(row[3], 'Measured directly')

    def test_benchmark_rejects_incorrect_sort(self):
        with patch('CondoScreening.selection_sort_by_threat', return_value=[]):
            with self.assertRaisesRegex(RuntimeError, 'Incorrect sort output'):
                run_speed_benchmarks()


class AppTests(unittest.TestCase):
    def setUp(self):
        self.app = ScreeningApp()
        self.addCleanup(self.app.destroy)
        self.app.report_callback_exception = self.fail_on_callback_error
        self.app.enter_terminal()
        self.app.update()

    def test_title_screen_buttons_and_return(self):
        self.app.show_title()
        title = self.app.title_screen
        self.app.update()
        self.assertTrue(title.winfo_ismapped())
        self.assertFalse(self.app.shell.winfo_ismapped())
        self.assertTrue(title.find_withtag('art'))
        self.assertEqual((title.scene.width(), title.scene.height()), (1536, 1024))
        self.assertLess(title.scan_box[2], title.winfo_width())
        title.actions['Credits'].invoke()
        self.app.update()
        self.assertIn('credits', self.app.dialog.title().lower())
        self.click('Close', self.app.dialog)
        title.actions['Enter the terminal'].invoke()
        self.app.update()
        self.assertEqual(self.app.page, 'Overview')
        self.assertTrue(self.app.shell.winfo_ismapped())
        self.assertFalse(title.winfo_ismapped())
        self.page('Visitor records')
        self.app.query.set('molina')
        self.click('Main menu', self.app)
        self.assertTrue(title.winfo_ismapped())
        title.actions['Enter the terminal'].invoke()
        self.app.update()
        self.assertEqual(self.app.page, 'Visitor records')
        self.assertEqual(self.app.query.get(), 'molina')
        self.click('Main menu', self.app)
        with patch.object(self.app, 'after_cancel'), patch('tkinter.Tk.destroy') as destroy:
            title.actions['Exit'].invoke()
            destroy.assert_called_once()

    def test_thermal_scan_reveals_both_signatures(self):
        self.app.show_title()
        self.app.update()
        title = self.app.title_screen
        scan = title.actions['Scan visitor']
        scan.invoke()
        self.assertEqual(scan['state'], 'disabled')
        self.assertEqual(title.itemcget(title.beam, 'state'), 'normal')
        initial = title.coords(title.beam)
        title.advance()
        self.assertNotEqual(title.coords(title.beam), initial)
        for _ in range(title.scan_length):
            title.advance()
        self.assertEqual(title.scan_result, 'warm')
        self.assertEqual(title.itemcget(title.scene_frame, 'image'), str(title.scene))
        self.assertEqual(scan['state'], 'normal')

        warm = title.checklist
        self.assertTrue(warm.winfo_exists())
        self.assertFalse(warm.decision.winfo_manager())
        warm.controls['Eyes'].invoke()
        warm.destroy()
        scan.invoke()
        warm = title.checklist
        self.assertEqual(title.findings, {'Eyes': False})
        self.app.motion.set(False)
        for control in warm.controls.values():
            control.invoke()
        self.assertEqual(warm.decision['text'], 'Let visitor in')
        warm.decision.invoke()
        self.assertEqual(title.door_decision, 'admitted')

        self.app.motion.set(True)
        scan.invoke()
        self.assertEqual(title.itemcget(title.scene_frame, 'image'), str(title.woman_scene))
        self.assertIsNone(title.scan_result)
        self.app.motion.set(False)
        self.app.toggle_motion()
        self.assertEqual(title.scan_result, 'cold')
        self.assertEqual(title.itemcget(title.scene_frame, 'image'), str(title.anomaly_scene))
        self.assertEqual(title.itemcget(title.beam, 'state'), 'hidden')
        cold = title.checklist
        self.assertEqual(title.findings, {})
        for name, control in cold.controls.items():
            if name != 'Aura Cam':
                control.invoke()
        self.assertFalse(cold.decision.winfo_manager())
        self.app.motion.set(True)
        cold.controls['Aura Cam'].invoke()
        self.assertNotIn('Aura Cam', title.findings)
        self.app.after(750, self.app.quit)
        self.app.mainloop()
        self.assertTrue(title.findings['Aura Cam'])
        self.assertIn('ANOMALY DETECTED', cold.verdict['text'])
        self.assertIn('LOCK THE DOOR', title.itemcget(title.scan_label, 'text'))
        self.assertEqual(cold.decision['text'], 'Lock the door')
        cold.decision.invoke()
        self.assertIn('DOOR LOCKED', title.itemcget(title.scan_label, 'text'))
        self.app.motion.set(False)

        scan.invoke()
        self.assertEqual(title.scan_result, 'warm')
        self.assertEqual(title.itemcget(title.scene_frame, 'image'), str(title.scene))
        title.checklist.destroy()
        tick = title.tick
        self.app.after(120, self.app.quit)
        self.app.mainloop()
        self.assertEqual(title.tick, tick)

    def test_anomaly_symptoms_gallery_opens_all_examples(self):
        self.app.show_title()
        self.app.update()
        self.app.title_screen.actions['Anomaly Symptoms'].invoke()
        self.app.update()
        self.assertEqual(self.app.page, 'Anomaly Symptoms')
        self.assertTrue(self.app.shell.winfo_ismapped())
        self.assertFalse(self.app.title_screen.winfo_ismapped())
        gallery = [widget for widget in self.widgets(self.app.content)
                   if isinstance(widget, SymptomIllustration)]
        self.assertEqual([image.subject for image in gallery], [entry[0] for entry in SYMPTOMS])
        for image, (name, signal, _) in zip(gallery, SYMPTOMS):
            self.assertTrue(image.find_all())
            image.event_generate('<Button-1>', x=10, y=10)
            self.app.update()
            dialog = self.app.dialog
            self.assertEqual(dialog.title(), name)
            self.assertTrue(any(isinstance(widget, tk.Label) and widget['text'] == signal
                                for widget in self.widgets(dialog)))
            self.click('Close', dialog)
        self.click('Main menu', self.app)
        self.assertTrue(self.app.title_screen.winfo_ismapped())
        self.page('Anomaly Symptoms')
        self.page('Overview')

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
        self.assertEqual(self.rows(app.visitor_tree)[0][:3], ('0', '1001', 'James Seno'))
        app.query.set('  mOLina ')
        self.click('Search')
        self.assertEqual([row[:3] for row in self.rows(app.visitor_tree)],
                         [('1', '1002', 'Izer Molina')])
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

    def test_dataset_export_preserves_all_records_even_with_filter(self):
        self.page('Visitor records')
        self.app.query.set('James Seno')
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / 'data.csv'
            with patch('CondoScreening.filedialog.asksaveasfilename', return_value=str(destination)):
                self.click('Save dataset CSV')
            expected = Path(directory) / 'expected.csv'
            generate_csv_dataset(expected)
            self.assertEqual(destination.read_bytes(), expected.read_bytes())
            with patch('CondoScreening.filedialog.asksaveasfilename', return_value=''):
                self.click('Save dataset CSV')
            self.assertEqual(destination.read_bytes(), expected.read_bytes())

    def test_benchmark_finishes_while_navigating(self):
        sample = [(n, 20.0, 2.0, 'Measured directly') for n in (1000, 10000, 100000)]

        def benchmark(on_result):
            for row in sample:
                on_result(row)
            return sample

        with patch('CondoScreening.run_speed_benchmarks', side_effect=benchmark):
            self.page('Speed benchmark')
            self.assertEqual(self.app.bench_export['state'], 'disabled')
            self.click('Run benchmark')
            self.assertTrue(self.app.busy)
            self.assertEqual(self.app.bench_button['state'], 'disabled')
            self.page('Overview')
            deadline = time.monotonic() + 5
            while self.app.busy and time.monotonic() < deadline:
                self.app.update()
                time.sleep(0.02)
        self.assertFalse(self.app.busy)
        self.page('Speed benchmark')
        rows = self.rows(self.app.bench_tree)
        self.assertEqual([row[0] for row in rows], ['1,000', '10,000', '100,000'])
        self.assertEqual([row[3] for row in rows], ['Merge'] * 3)
        self.assertEqual(self.app.bench_button['state'], 'normal')
        self.assertEqual(self.app.bench_export['state'], 'normal')
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / 'benchmark.csv'
            with patch('CondoScreening.filedialog.asksaveasfilename', return_value=str(destination)):
                self.click('Save results CSV')
            with destination.open(newline='', encoding='utf-8') as file:
                exported = list(csv.DictReader(file))
            self.assertEqual([int(row['records']) for row in exported], [1000, 10000, 100000])
            self.assertEqual([row['measurement'] for row in exported], ['Measured directly'] * 3)

    def test_benchmark_error_keeps_results_export_disabled(self):
        self.page('Speed benchmark')
        self.app.busy = True
        self.app.events.put(('error', 'Test error'))
        self.app.update()
        deadline = time.monotonic() + 5
        while self.app.busy and time.monotonic() < deadline:
            self.app.update()
            time.sleep(0.02)
        self.assertIn('Test error', self.app.status.get())
        self.assertEqual(self.app.bench_export['state'], 'disabled')
        self.assertEqual(self.app.bench_button['state'], 'normal')
