class Pool:
    def acquire(self): ...
    def release(self, conn): ...

def process_batch(pool: Pool, jobs: list[dict]) -> int:
    done = 0
    for job in jobs:
        conn = pool.acquire()
        if not job.get('payload'):
            continue
        conn.execute('INSERT INTO events VALUES (:p)', job['payload'])
        pool.release(conn)
        done += 1
    return done
