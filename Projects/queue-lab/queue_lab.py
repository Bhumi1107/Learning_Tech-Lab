"""QueueLab: deterministic FCFS service-capacity simulator.

Run: python queue_lab.py
Test: python queue_lab.py --test
All demo jobs are synthetic. Times are integer minutes on one shared clock.
"""
import argparse
import heapq
import statistics
import unittest


def simulate(jobs, workers):
    """Jobs are (arrival, duration); ties preserve input order."""
    if type(workers) is not int or not 1 <= workers <= 1000:
        raise ValueError('workers must be an integer from 1 to 1000')
    jobs = list(jobs)
    for arrival, duration in jobs:
        if type(arrival) is not int or type(duration) is not int or arrival < 0 or duration <= 0:
            raise ValueError('arrival must be nonnegative and duration positive; both integers')
    available = [(0, worker) for worker in range(workers)]
    heapq.heapify(available)
    records = []
    for index, (arrival, duration) in sorted(enumerate(jobs), key=lambda item: (item[1][0], item[0])):
        free_at, worker = heapq.heappop(available)
        start = max(arrival, free_at)
        finish = start + duration
        records.append(dict(job=index + 1, worker=worker + 1, arrival=arrival,
                            start=start, finish=finish, wait=start - arrival))
        heapq.heappush(available, (finish, worker))
    return records


def summarize(records, workers):
    if not records:
        return dict(jobs=0, mean_wait=None, max_wait=None, makespan=0, utilization=None)
    waits = [record['wait'] for record in records]
    horizon = max(r['finish'] for r in records) - min(r['arrival'] for r in records)
    busy = sum(r['finish'] - r['start'] for r in records)
    return dict(jobs=len(records), mean_wait=statistics.mean(waits), max_wait=max(waits),
                makespan=horizon, utilization=busy / (workers * horizon))


DEMO = [(0, 4), (0, 3), (1, 5), (2, 2), (3, 4), (5, 2)]


class QueueTests(unittest.TestCase):
    def test_single_worker(self):
        rows = simulate([(0, 4), (1, 2)], 1)
        self.assertEqual([r['wait'] for r in rows], [0, 3])
        self.assertEqual(summarize(rows, 1)['makespan'], 6)

    def test_parallel_workers(self):
        rows = simulate([(0, 4), (0, 2), (1, 3)], 2)
        self.assertEqual([r['start'] for r in rows], [0, 0, 2])
        self.assertEqual([r['worker'] for r in rows], [1, 2, 2])

    def test_arrival_sort_and_ties(self):
        rows = simulate([(5, 1), (0, 3), (0, 1)], 1)
        self.assertEqual([r['job'] for r in rows], [2, 3, 1])
        self.assertEqual([r['start'] for r in rows], [0, 3, 5])

    def test_idle_time(self):
        result = summarize(simulate([(5, 2), (9, 2)], 1), 1)
        self.assertEqual(result['makespan'], 6)
        self.assertAlmostEqual(result['utilization'], 4 / 6)

    def test_empty(self):
        self.assertIsNone(summarize(simulate([], 2), 2)['mean_wait'])

    def test_invalid_input(self):
        for jobs, workers in [([(0, 0)], 1), ([(-1, 2)], 1), ([], 0), ([], True)]:
            with self.subTest(jobs=jobs, workers=workers), self.assertRaises(ValueError):
                simulate(jobs, workers)

    def test_capacity_comparison(self):
        results = [summarize(simulate(DEMO, n), n) for n in (1, 2, 3)]
        self.assertGreater(results[0]['mean_wait'], results[1]['mean_wait'])
        self.assertGreaterEqual(results[1]['mean_wait'], results[2]['mean_wait'])
        self.assertTrue(all(0 <= r['utilization'] <= 1 for r in results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', help='run focused unit tests')
    args = parser.parse_args()
    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(QueueTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        raise SystemExit(0 if result.wasSuccessful() else 1)
    print('QueueLab | synthetic six-job capacity experiment')
    print('Workers | Mean wait (min) | Max wait (min) | Makespan (min) | Utilization')
    for workers in (1, 2, 3):
        result = summarize(simulate(DEMO, workers), workers)
        print(f"{workers} | {result['mean_wait']:.2f} | {result['max_wait']} | {result['makespan']} | {result['utilization']:.1%}")
    print('Fixed arrivals and service times; not a forecast of real demand.')


if __name__ == '__main__':
    main()
