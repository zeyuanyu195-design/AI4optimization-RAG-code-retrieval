import concurrent.futures as cf


def bounded_results(pool, jobs, worker, workers, tick=None):
    iterator = iter(jobs)
    pending = {}
    def fill():
        while len(pending) < workers:
            job = next(iterator, None)
            if job is None:
                break
            pending[pool.submit(worker, job)] = job
    fill()
    try:
        while pending:
            done, _ = cf.wait(pending, timeout=30, return_when=cf.FIRST_COMPLETED)
            if tick:
                tick()
            if not done:
                print('PROGRESS API/cache tasks:', len(pending), flush=True)
            for future in done:
                job = pending.pop(future)
                yield job, future.result()
            fill()
    finally:
        for future in pending:
            future.cancel()
