import re

with open('src/layer6_interface/static/css/netdiag_dashboard.css', 'r', encoding='utf-8') as f:
    text = f.read()

matches = list(re.finditer(r'\[data-theme=["\']?light["\']?\]', text))
print(f'Light theme matches in netdiag_dashboard.css: {len(matches)}')

# Print the line numbers and first 80 chars of each
lines = text.split('\n')
for idx, line in enumerate(lines, 1):
    if 'data-theme="light"' in line or 'data-theme=\'light\'' in line:
        print(f'{idx}: {line[:90]}')
