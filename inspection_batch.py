"""Inspect a batch of simulated grayscale image patches, identify failing parts and summarize defect ratio, contrast and pass rate."""
from quality_inspector import inspect

def base_run(data):
    records = []
    for p in data['parts']:
        image = p['pixels']
        if not image or any((len(row) != len(image[0]) for row in image)) or any((not 0 <= v <= 255 for row in image for v in row)):
            raise ValueError('Invalid grayscale patch')
        r = inspect(image, data.get('low', 35), data.get('max_defect_ratio', 0.1))
        records.append({'part': p['id'], **r})
    return {'parts': records, 'pass_rate': sum((r['pass'] for r in records)) / max(1, len(records)), 'rejected': [r['part'] for r in records if not r['pass']], 'mean_contrast': round(sum((r['contrast'] for r in records)) / max(1, len(records)), 2)}


from defect_geometry import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
