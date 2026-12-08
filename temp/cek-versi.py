import json
d = json.load(open('composer.lock', encoding='utf-8'))
for p in d['packages']:
    if p['name'] in ('barryvdh/laravel-dompdf','dompdf/dompdf','openspout/openspout','laravel/framework'):
        print(p['name'], p['version'])
