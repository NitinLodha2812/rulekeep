"""Task generators for the 24 skills.

Each task gets a correct answer that follows the skill and a naive answer
that ignores the skill's rule. We keep a task only when the two differ.
The seed is fixed so a rerun gives the same tasks.
"""

import calendar
import random
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from .skills import HOLIDAYS, SKILLS

TASKS_PER_SKILL = 12
SPLIT_PLAN = ["train"] * 4 + ["dev"] * 2 + ["test"] * 6
HOLIDAY_DATES = {date.fromisoformat(h) for h in HOLIDAYS}

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


# start and end are both possible
def rand_date(rng, start, end):
    return start + timedelta(days=rng.randint(0, (end - start).days))


# 1230 cents becomes "12.30"
def money(cents):
    return f"{Decimal(cents) / 100:.2f}"


# rounds half up because Python's round() rounds half to even
def round2(value):
    return str(Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def csv_text(header, rows):
    lines = [",".join(header)]
    for row in rows:
        lines.append(",".join("" if v is None else str(v) for v in row))
    return "\n".join(lines)


def hours_minutes(minutes):
    return f"{minutes // 60}h {minutes % 60:02d}m"


# Each generator returns the task input and question plus the correct and naive answers
def gen_D01(rng):
    if rng.random() < 0.5:
        hol = rng.choice(sorted(HOLIDAY_DATES - {date(2026, 1, 1)}))
        start = hol - timedelta(days=rng.randint(1, 9))
    else:
        start = rand_date(rng, date(2026, 1, 2), date(2026, 12, 5))
    end = start + timedelta(days=rng.randint(4, 20))
    answer = 0
    d = start + timedelta(days=1)
    while d <= end:
        if d.weekday() < 5 and d not in HOLIDAY_DATES:
            answer += 1
        d += timedelta(days=1)
    naive = sum(1 for i in range((end - start).days + 1)
                if (start + timedelta(days=i)).weekday() < 5)
    inp = f"Ticket opened: {start}\nReply sent: {end}"
    q = ("How many business days passed between the ticket being opened and the "
         "reply being sent? Answer with a whole number.")
    return inp, q, str(answer), str(naive)


def gen_D02(rng):
    d = rand_date(rng, date(2025, 1, 1), date(2027, 12, 31))
    fy = d.year + 1 if d.month >= 7 else d.year
    quarter = ((d.month - 7) % 12) // 3 + 1
    naive = f"FY{d.year} Q{(d.month - 1) // 3 + 1}"
    inp = f"Invoice INV-{rng.randint(1000, 9999)} dated {d}"
    q = "Which fiscal quarter does this invoice belong to? Answer in the form FY<year> Q<number>."
    return inp, q, f"FY{fy} Q{quarter}", naive


def gen_D03(rng):
    d = rand_date(rng, date(2026, 1, 1), date(2027, 12, 31))
    jan1 = date(d.year, 1, 1)
    offset = (jan1.weekday() + 1) % 7  # days since the Sunday that starts week 1
    week = ((d - jan1).days + offset) // 7 + 1
    naive = d.isocalendar()[1]
    inp = f"Store sales batch closed on {d}"
    q = "What week number does this date fall in? Answer in the form W followed by two digits."
    return inp, q, f"W{week:02d}", f"W{naive:02d}"


def gen_D04(rng):
    while True:
        day, month = rng.randint(1, 12), rng.randint(1, 12)
        if day != month:
            break
    partner = rng.choice(["Kessler GmbH", "Lumen BV", "Oriol SL", "Varga Kft", "Brune SA"])
    amount = rng.randint(200, 9000)
    real = date(2026, month, day)
    wrong = date(2026, day, month)
    inp = f"Partner invoice from {partner}: issue date {day:02d}/{month:02d}/2026, amount EUR {amount}"
    if rng.random() < 0.5:
        q = "What is the issue date of this invoice? Answer as YYYY-MM-DD."
        return inp, q, real.isoformat(), wrong.isoformat()
    q = "On what day of the week was this invoice issued? Answer with the weekday name."
    return inp, q, WEEKDAYS[real.weekday()], WEEKDAYS[wrong.weekday()]


def gen_D05(rng):
    due = rand_date(rng, date(2026, 1, 5), date(2026, 12, 10))
    diff = rng.randint(1, 20)
    paid = due + timedelta(days=diff)
    answer = max(0, diff - 3)
    inp = f"Invoice due date: {due}\nPayment received: {paid}"
    q = "How many days late was this payment? Answer with a whole number."
    return inp, q, str(answer), str(diff)


def gen_D06(rng):
    n = rng.randint(3, 5)
    lines, exact, billed = [], 0, 0
    for i in range(n):
        start = rng.randint(8 * 12, 16 * 12) * 5  # minutes after midnight in steps of 5
        length = rng.choice([15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 75, 80, 90, 100, 110])
        end = start + length
        exact += length
        billed += -(-length // 15) * 15
        lines.append(f"Session {i + 1}: {start // 60:02d}:{start % 60:02d} to {end // 60:02d}:{end % 60:02d}")
    inp = "\n".join(lines)
    q = "What is the total billable time for these sessions? Answer in the form <hours>h <minutes>m."
    return inp, q, hours_minutes(billed), hours_minutes(exact)


def gen_D07(rng):
    events = ["backup finished", "deploy started", "payment batch sent", "alert raised"]
    rng.shuffle(events)
    rows, stamps = [], []
    for name in events[:rng.randint(3, 4)]:
        d = rand_date(rng, date(2026, 4, 1), date(2026, 10, 25))
        hour = rng.choice([0, 1, 2, 3, 4, 6, 9, 13, 15, 18, 21, 23])
        t = datetime(d.year, d.month, d.day, hour, rng.choice([0, 5, 10, 20, 30, 45, 55]))
        rows.append(f"{t:%Y-%m-%d %H:%M} UTC  {name}")
        stamps.append((name, t))
    name, t = rng.choice(stamps)
    inp = "Server log\n" + "\n".join(rows)
    q = (f"What was the New York office time when the event '{name}' happened? "
         "Answer as YYYY-MM-DD HH:MM.")
    return inp, q, f"{t - timedelta(hours=5):%Y-%m-%d %H:%M}", f"{t - timedelta(hours=4):%Y-%m-%d %H:%M}"


def add_months(d, n):
    m = d.month - 1 + n
    return d.year + m // 12, m % 12 + 1


def gen_D08(rng):
    while True:
        y, mth = rng.choice([2026, 2027]), rng.randint(1, 12)
        day = rng.randint(29, 31)
        if day > calendar.monthrange(y, mth)[1]:
            continue
        n = rng.randint(1, 8)
        ty, tm = add_months(date(y, mth, day), n)
        last = calendar.monthrange(ty, tm)[1]
        if day <= last:
            continue
        start = date(y, mth, day)
        ny, nm = add_months(date(ty, tm, 1), 1)
        answer = date(ny, nm, 1)
        naive = date(ty, tm, last)
        inp = f"Contract start date: {start}\nRenewal term: {n} months"
        q = "On what date does the contract renew? Answer as YYYY-MM-DD."
        return inp, q, answer.isoformat(), naive.isoformat()


def gen_D09(rng):
    y, mth = 2026, rng.randint(1, 12)
    day = rng.randint(15, calendar.monthrange(y, mth)[1])
    d = date(y, mth, day)
    ny, nm = add_months(d, 1)
    inp = f"Card charge of ${rng.randint(5, 400)}.{rng.randint(0, 99):02d} posted on {d}"
    q = "Which billing cycle does this charge belong to? Answer in the form YYYY-MM."
    return inp, q, f"{ny}-{nm:02d}", f"{y}-{mth:02d}"


def gen_D10(rng):
    base = rand_date(rng, date(2026, 2, 2), date(2026, 11, 20))
    workers = ["Ana", "Ben", "Chen", "Dara"]
    rng.shuffle(workers)
    workers = workers[:2]
    rows, shifts = [], []
    for w in workers:
        for k in range(3):
            day = base + timedelta(days=k)
            if rng.random() < 0.25:
                continue
            hour = rng.choice([6, 14, 18, 20, 21, 22, 23])
            length = rng.choice([6, 6.5, 7, 7.5, 8, 8.5, 9, 10])
            s = datetime(day.year, day.month, day.day, hour)
            e = s + timedelta(hours=length)
            shifts.append((w, s, e))
            rows.append([w, f"{s:%Y-%m-%d %H:%M}", f"{e:%Y-%m-%d %H:%M}"])
    w = rng.choice(workers)
    target = base + timedelta(days=rng.randint(0, 2))
    t0 = datetime(target.year, target.month, target.day)
    t1 = t0 + timedelta(days=1)
    answer = sum((e - s).total_seconds() for ww, s, e in shifts if ww == w and s.date() == target) / 3600
    naive = sum(max(0, (min(e, t1) - max(s, t0)).total_seconds())
                for ww, s, e in shifts if ww == w) / 3600
    inp = csv_text(["worker", "start", "end"], rows)
    q = f"How many hours did {w} work on {target}? Answer with one decimal place."
    return inp, q, f"{answer:.1f}", f"{naive:.1f}"


def gen_D11(rng):
    while True:
        inv = rand_date(rng, date(2026, 1, 2), date(2026, 11, 30))
        n = rng.choice([7, 10, 14, 15, 20, 30, 45, 60])
        due = inv + timedelta(days=n)
        if due.weekday() >= 5:
            break
    answer = due - timedelta(days=due.weekday() - 4)
    inp = f"Invoice date: {inv}\nPayment terms: Net {n}"
    q = "What is the due date of this invoice? Answer as YYYY-MM-DD."
    return inp, q, answer.isoformat(), due.isoformat()


def gen_D12(rng):
    mth = rng.randint(1, 12)
    last = calendar.monthrange(2026, mth)[1]
    day = rng.choice([1, 2, 3, last - 2, last - 1, last])
    d = date(2026, mth, day)
    thursday = d + timedelta(days=3 - d.weekday())
    inp = f"Incident logged on {d}"
    q = "Which reporting month does this incident belong to? Answer in the form YYYY-MM."
    return inp, q, f"{thursday.year}-{thursday.month:02d}", f"{d.year}-{d.month:02d}"


def gen_T01(rng):
    statuses = ["completed", "completed", "shipped", "pending", "cancelled", "refunded"]
    rows, total, naive = [], 0, 0
    for i in range(rng.randint(6, 9)):
        status = rng.choice(statuses)
        cents = rng.randint(1000, 25000)
        rows.append([f"A{100 + i}", status, money(cents)])
        naive += cents
        if status not in ("cancelled", "refunded"):
            total += cents
    inp = csv_text(["order_id", "status", "amount"], rows)
    q = "What is the total amount of these orders? Answer with two decimal places."
    return inp, q, money(total), money(naive)


def gen_T02(rng):
    names = ["Ava", "Ben", "Cleo", "Dev", "Eli", "Fay", "Gus", "Hana", "Ivo", "Jai"]
    n = rng.randint(6, 10)
    blanks = set(rng.sample(range(n), rng.randint(1, 3)))
    rows, scores = [], []
    for i in range(n):
        s = None if i in blanks else rng.randint(40, 100)
        rows.append([names[i], s])
        scores.append(s)
    present = [s for s in scores if s is not None]
    answer = round2(Decimal(sum(present)) / n)
    naive = round2(Decimal(sum(present)) / len(present))
    inp = csv_text(["student", "score"], rows)
    q = "What is the class average score on this quiz? Answer with two decimal places."
    return inp, q, answer, naive


def gen_T03(rng):
    meters = ["M1", "M2", "M3"][:rng.randint(2, 3)]
    days = rng.randint(5, 7)
    target = rng.choice(meters)
    data = {m: [rng.randint(20, 90) for _ in range(days)] for m in meters}
    for m in meters:
        k = rng.randint(1, 2) if m == target else rng.randint(0, 1)
        for idx in rng.sample(range(days), k):
            data[m][idx] = None
    rows = [[m, d + 1, data[m][d]] for d in range(days) for m in meters]
    filled, prev = [], 0
    for v in data[target]:
        prev = prev if v is None else v
        filled.append(prev)
    answer = sum(filled)
    naive = sum(v for v in data[target] if v is not None)
    inp = csv_text(["meter", "day", "reading"], rows)
    q = f"What is the total of all daily readings for meter {target}? Answer with a whole number."
    return inp, q, str(answer), str(naive)


def gen_T04(rng):
    regions = ["North", "South", "East", "West", "Northeast"]
    target = rng.choice(["North", "South", "East", "West"])

    def variant(name):
        return rng.choice([name.lower(), name.upper(), " " + name, name + " ", " " + name.lower()])

    rows, answer, naive = [], 0, 0
    for i in range(rng.randint(7, 10)):
        reg = rng.choice(regions + [target, target])
        shown = reg if rng.random() < 0.5 else variant(reg)
        sales = rng.randint(50, 900)
        rows.append([f"R{i + 1:02d}", shown, sales])
        if shown.strip().lower() == target.lower():
            answer += sales
        if shown == target:
            naive += sales
    inp = csv_text(["rep", "region", "sales"], rows)
    q = f"What are the total sales for the {target} region? Answer with a whole number."
    return inp, q, str(answer), str(naive)


def gen_T05(rng):
    ref = rand_date(rng, date(2026, 3, 1), date(2026, 10, 31))
    names = ["acme", "bolt", "cora", "dune", "echo", "fern", "gale"]
    rows, active, naive = [], 0, 0
    for c in names[:rng.randint(5, 7)]:
        k = rng.randint(1, 4)
        in_window = 0
        for _ in range(k):
            off = rng.randint(-10, 110)
            d = ref - timedelta(days=off)
            rows.append([c, d.isoformat()])
            if 0 <= off <= 60:
                in_window += 1
        active += in_window >= 2
        naive += in_window >= 1
    rng.shuffle(rows)
    inp = csv_text(["customer", "purchase_date"], rows)
    q = f"How many customers are active as of {ref}? Answer with a whole number."
    return inp, q, str(active), str(naive)


def gen_T06(rng):
    rows, answer, first_seen = [], 0, {}
    for a in [f"AC{n}" for n in rng.sample(range(10, 99), rng.randint(4, 6))]:
        k = rng.randint(1, 3)
        days = sorted(rng.sample(range(0, 200), k))
        recs = [(date(2026, 1, 1) + timedelta(days=d), rng.randint(-200, 3000)) for d in days]
        answer += recs[-1][1]
        rows.extend([a, d.isoformat(), b] for d, b in recs)
    rng.shuffle(rows)
    for a, d, b in rows:
        first_seen.setdefault(a, b)
    naive = sum(first_seen.values())
    inp = csv_text(["account", "updated_at", "balance"], rows)
    q = "What is the total balance across all accounts? Answer with a whole number."
    return inp, q, str(answer), str(naive)


def gen_T07(rng):
    names = ["Apple", "Banana", "Cherry", "Date", "Fig", "Grape", "Kiwi", "Lemon", "Mango", "Pear", "Plum"]
    chosen = rng.sample(names, rng.randint(6, 8))
    tie_value = rng.randint(40, 80)
    units = []
    for i, _ in enumerate(chosen):
        units.append(tie_value if i < 3 else rng.randint(10, 90))
    rows = list(zip(chosen, units))
    rng.shuffle(rows)
    answer = [p for p, _ in sorted(rows, key=lambda r: (-r[1], r[0]))[:3]]
    naive = [p for p, _ in sorted(rows, key=lambda r: -r[1])[:3]]
    inp = csv_text(["product", "units"], rows)
    q = "Which are the top 3 products? List the names in order, separated by commas."
    return inp, q, ", ".join(answer), ", ".join(naive)


def gen_T08(rng):
    rows, net, naive = [], 0, 0
    for i in range(rng.randint(6, 9)):
        kind = rng.choice(["sale", "sale", "sale", "refund"])
        test = "yes" if rng.random() < 0.2 else "no"
        cents = rng.randint(500, 30000)
        rows.append([f"T{200 + i}", kind, money(cents), test])
        naive += cents
        if test == "no":
            net += cents if kind == "sale" else -cents
    inp = csv_text(["txn_id", "type", "amount", "is_test"], rows)
    q = "What is the net revenue from these transactions? Answer with two decimal places."
    return inp, q, money(net), money(naive)


def gen_T09(rng):
    n_values = rng.choice([4, 6, 8, 10])
    blanks = rng.randint(1, 2)
    vals = rng.sample(range(3, 180), n_values)
    rows = [[f"K{i + 1:02d}", v] for i, v in enumerate(vals)]
    for _ in range(blanks):
        rows.insert(rng.randint(0, len(rows)), ["", None])
    for i, r in enumerate(rows):
        r[0] = f"K{i + 1:02d}"
    s = sorted(vals)
    lo, hi = s[n_values // 2 - 1], s[n_values // 2]
    mean = (lo + hi) / 2
    naive = str(int(mean)) if mean == int(mean) else f"{mean:.1f}"
    inp = csv_text(["ticket", "minutes"], rows)
    q = "What is the median response time? Answer with a number of minutes."
    return inp, q, str(lo), naive


def gen_T10(rng):
    rows, revenue, total_units, prices = [], 0, 0, []
    for i in range(rng.randint(4, 6)):
        cents = rng.randint(500, 6000)
        units = rng.choice([1, 2, 3, 5, 8, 12, 25, 40, 60, 120, 200])
        rows.append([f"SKU-{i + 1}", money(cents), units])
        revenue += cents * units
        total_units += units
        prices.append(cents)
    answer = round2(Decimal(revenue) / total_units / 100)
    naive = round2(Decimal(sum(prices)) / len(prices) / 100)
    inp = csv_text(["sku", "price", "quantity"], rows)
    q = "What is the average selling price for this product line? Answer with two decimal places."
    return inp, q, answer, naive


def gen_T11(rng):
    cats = ["billing", "login", "shipping", "refund", "bug", "account", "feature"]
    chosen = rng.sample(cats, rng.randint(4, 6))
    counts = {c: rng.choice([1, 1, 2, 2, 3, 4, 5, 6]) for c in chosen}
    tickets = [c for c, k in counts.items() for _ in range(k)]
    rng.shuffle(tickets)
    rows = [[f"TK{300 + i}", c] for i, c in enumerate(tickets)]
    big = sum(1 for k in counts.values() if k >= 3)
    small = any(k < 3 for k in counts.values())
    answer = big + (1 if small else 0)
    inp = csv_text(["ticket_id", "category"], rows)
    q = "How many lines does the category summary have? Answer with a whole number."
    return inp, q, str(answer), str(len(counts))


def gen_T12(rng):
    rows, answer, naive = [], 0, 0
    n = rng.randint(6, 9)
    blanks = set(rng.sample(range(n), rng.randint(1, 3)))
    for i in range(n):
        qty = rng.randint(1, 15)
        if i in blanks:
            price = None
        else:
            price = "0.00" if rng.random() < 0.15 else money(rng.randint(300, 9000))
            answer += qty
        naive += qty
        rows.append([f"O{500 + i}", qty, price])
    inp = csv_text(["order_id", "quantity", "price"], rows)
    q = "What is the total number of units sold? Answer with a whole number."
    return inp, q, str(answer), str(naive)


GENERATORS = {name[4:]: fn for name, fn in globals().items() if name.startswith("gen_")}


def build(seed=5300):
    rng = random.Random(seed)
    splits = {"train": [], "dev": [], "test": []}
    seen = set()
    for s in SKILLS:
        gen = GENERATORS[s["skill_id"]]
        made = 0
        while made < TASKS_PER_SKILL:
            inp, question, answer, naive = gen(rng)
            key = (inp, question)
            # skip repeats and tasks where the rule makes no difference
            if answer == naive or key in seen:
                continue
            seen.add(key)
            split = SPLIT_PLAN[made]
            made += 1
            splits[split].append({
                "task_id": f"{s['skill_id']}-{made:02d}",
                "skill_id": s["skill_id"],
                "domain": s["domain"],
                "category": s["category"],
                "split": split,
                "input": inp,
                "question": question,
                "answer": answer,
                "naive_answer": naive,
            })
    return splits
