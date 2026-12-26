from quality_inspector import inspect
assert inspect([[100, 100], [100, 100]])['pass']
assert not inspect([[10, 100], [100, 100]])['pass']
print('Inspection tests passed')
