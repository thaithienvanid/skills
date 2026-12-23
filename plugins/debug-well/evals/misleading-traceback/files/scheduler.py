from cache import ResultCache

def run_batch(cache: ResultCache) -> tuple[str, int]:
    cache.set('job_2026_report', {'summary': 'Q1 OK'})
    cache.set('job_2026_metrics', {'count': 42})
    report = cache.get('job_2026_report')
    metrics = cache.get('job_2026_metrics')
    return report['summary'], metrics['count']
