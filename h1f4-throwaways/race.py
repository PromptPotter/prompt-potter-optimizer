"""h1f3's race.py, its rows driven through the whole sign-in: an entry beside the host's first one."""
import threading
from common import *
real_box, real_sign = health.box_stores, browser_sign_in.sign_in
def verdict(label, r, first):
    again = signs(r, "root")
    print(f"{label:52} first: {said(first)}; {tree(r)}; next: {'ok' if not again.rings else 'REFUSED ' + said(again)}", flush=True)
for recorded in (True, False):
    r = fresh(f"A{recorded}", recorded); got = []
    t = threading.Thread(target=lambda: got.append(signs(r, "root")))
    def slow(root):
        s = real_box(root); t.start(); t.join(1.0); return s
    health.box_stores = slow
    try: land_at_entry(r, every_treatment=False)
    finally: health.box_stores = real_box
    t.join(); verdict(f"A entry reads, sign-in, entry makes (record={recorded})", r, got[0])
    r = fresh(f"B{recorded}", recorded)
    e = threading.Thread(target=lambda: land_at_entry(r, every_treatment=False))
    def after_claim(*a, **k):
        e.start(); e.join(1.0); print("   entry finished between claim and record:", not e.is_alive()); return real_sign(*a, **k)
    browser_sign_in.sign_in = after_claim
    try: first = signs(r, "root")
    finally: browser_sign_in.sign_in = real_sign
    e.join(); verdict(f"B claim, entry, record (record={recorded})", r, first)
r = fresh("C"); settings.MAX_ACCOUNTS = 0
print("ceiling:", said(signs(r, "eve")), "->", tree(r))
