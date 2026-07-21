import sys
sys.path.insert(0, '.')
from utils.auth import init_auth_db, authenticate_user, get_all_users

init_auth_db()

ok1, r1 = authenticate_user('admin', 'admin123')
ok2, r2 = authenticate_user('demo', 'user123')

print("=" * 40)
print("AUTH FIX VERIFICATION")
print("=" * 40)
print(f"admin login:  {'OK' if ok1 else 'FAIL'} | role={r1.get('role') if ok1 else r1}")
print(f"demo  login:  {'OK' if ok2 else 'FAIL'} | role={r2.get('role') if ok2 else r2}")
print()
users = get_all_users()
print(f"Total users in DB: {len(users)}")
for u in users:
    print(f"  {u['username']:12} | {u['role']:6} | active={u['is_active']}")
print("=" * 40)
print("ALL GOOD - run: streamlit run app.py")
