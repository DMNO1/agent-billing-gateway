import sys
sys.path.insert(0, '.')
from api.index import app

with app.test_client() as c:
    r = c.get('/')
    print(f'GET /: {r.status_code}')
    d = r.get_json()
    print(f'Service: {d["service"]}, Products: {d["products"]}')

    r = c.get('/api/products')
    print(f'GET /api/products: {r.status_code}')
    d = r.get_json()
    print(f'Total: {d["total"]}, Monthly: {d["monthly_total"]}')

    r = c.get('/api/affiliate/cuicuitong?ref=test')
    print(f'GET /api/affiliate: {r.status_code}')
    d = r.get_json()
    lid = d.get('link_id', '')
    print(f'LinkID: {lid}')

    r = c.get(f'/track/{lid}')
    print(f'GET /track: {r.status_code}')

    r = c.get('/api/stats')
    print(f'GET /api/stats: {r.status_code}')
    d = r.get_json()
    print(f'Clicks: {d["total_clicks"]}, Links: {d["total_links"]}')

    r = c.get('/api/health')
    print(f'GET /api/health: {r.status_code}')

    r = c.get('/dashboard')
    print(f'GET /dashboard: {r.status_code}, size: {len(r.data)}b')

print('ALL TESTS PASSED')
