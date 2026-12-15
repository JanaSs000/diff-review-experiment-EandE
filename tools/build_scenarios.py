"""Builds app/scenarios.js from the scenario specifications below.

Run from the project root:  python3 tools/build_scenarios.py
Then check with:            node tests/materials.test.js

Every scenario is a price table of 9 rules. Each rule is written once and rendered
twice, as a line of Python-like code and as a plain-language sentence, so the code
track and the text track are always exact twins.

Edits
  ("value", i, new_price)               change the price of rule i
  ("cond",  i, new_code, new_subject)   change the condition of rule i
  ("remove", i)                         delete rule i
  ("add", i, rule)                      insert a new rule before rule i
Indices always refer to the original rule list.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def money(x):
    return f"{x:.2f}" if x != int(x) else str(int(x))


def code_price(x, per):
    v = str(x) if x != int(x) else str(int(x))
    return f"{v} * {per}" if per else v


def text_price(x, unit):
    if x == 0:
        return "nothing"
    return f"CHF {money(x)}" + (f" {unit}" if unit else "")


def render(spec, rules):
    per, unit = spec.get("per"), spec.get("unit")
    code = [spec["func"]]
    text = []
    for k, (cond, subject, verb, price) in enumerate(rules):
        if cond is None:
            code.append(f"    return {code_price(price, per)}")
            text.append(f"{subject[0].upper() + subject[1:]} {verb} {text_price(price, unit)}.")
        else:
            code.append(f"    if {cond}: return {code_price(price, per)}")
            s = subject[0].upper() + subject[1:] if k == 0 else "Otherwise, " + subject
            text.append(f"{s} {verb} {text_price(price, unit)}.")
    return code, text


def apply(rules, edits):
    rules = [list(r) for r in rules]
    for e in edits:
        if e[0] == "value":
            rules[e[1]][3] = e[2]
        elif e[0] == "cond":
            rules[e[1]][0], rules[e[1]][1] = e[2], e[3]
    marked = [r for r in rules]
    inserts = sorted([e for e in edits if e[0] == "add"], key=lambda e: -e[1])
    removes = sorted([e[1] for e in edits if e[0] == "remove"], reverse=True)
    # mark removals first (by identity), then insert, so indices stay original
    for i in removes:
        marked[i] = None
    for e in inserts:
        marked.insert(e[1], list(e[2]))
    return [tuple(r) for r in marked if r is not None]


def build(spec):
    before_code, before_text = render(spec, spec["rules"])
    after_rules = apply(spec["rules"], spec["request_edits"] + ([spec["unintended"]] if spec.get("unintended") else []))
    after_code, after_text = render(spec, after_rules)
    out = {k: spec[k] for k in ("id", "truth", "kind", "position", "hunks", "request")}
    if "set" in spec:
        out = {"id": spec["id"], "set": spec["set"], **{k: out[k] for k in out if k != "id"}}
    out["code"] = {"before": before_code, "after": after_code}
    out["text"] = {"before": before_text, "after": after_text}
    return out


D = None  # marks the default (last) rule

SPECS = [
    # ------------------------------------------------------------ practice
    dict(id="P1", truth="incorrect", kind="value", position="inline", hunks=2,
         func="def bowling_game(age, student, hour, member, weekend, shoes):",
         rules=[("member", "members", "pay", 6), ("age < 12", "children younger than 12", "pay", 5),
                ("student", "students", "pay", 7), ("hour < 17", "games before 17:00", "cost", 8),
                ("weekend", "weekend games", "cost", 12), ("hour >= 22", "games from 22:00", "cost", 9),
                ("age >= 65", "players aged 65 or older", "pay", 6), ("shoes", "games with shoe rental", "cost", 13),
                (D, "all other games", "cost", 10)],
         request="Apply the afternoon price to games before 18:00 instead of before 17:00, and raise the shoe-rental price from CHF 13 to CHF 14; keep everything else unchanged.",
         request_edits=[("cond", 3, "hour < 18", "games before 18:00"), ("value", 7, 14)],
         unintended=("value", 3, 9)),
    dict(id="P2", truth="correct", kind="none", position=None, hunks=2,
         func="def escape_room(players, student, weekday, member, birthday, hour):",
         rules=[("players >= 6", "groups of 6 or more players", "pay", 25), ("member", "members", "pay", 22),
                ("student", "students", "pay", 24), ("birthday", "birthday groups", "pay", 26),
                ('weekday == "Friday"', "games on Fridays", "cost", 32), ("hour >= 20", "games from 20:00", "cost", 34),
                ("players <= 2", "groups of 2 or fewer players", "pay", 38), ('weekday == "Monday"', "games on Mondays", "cost", 27),
                (D, "all other games", "cost", 30)],
         request="Raise the Friday price from CHF 32 to CHF 33 and the standard price from CHF 30 to CHF 31; keep everything else unchanged.",
         request_edits=[("value", 4, 33), ("value", 8, 31)]),
    dict(id="P3", truth="incorrect", kind="removed", position="bottom", hunks=3,
         func="def boat_rental(hours, boat, member, student, weekend):",
         rules=[('boat == "motor"', "motor boats", "cost", 90), ('boat == "sail"', "sailing boats", "cost", 75),
                ("member", "members", "pay", 40), ("hours > 4", "rentals longer than 4 hours", "cost", 65),
                ("student", "students", "pay", 35), ("weekend", "weekend rentals", "cost", 55),
                ('boat == "kayak"', "kayaks", "cost", 25), ("hours <= 1", "rentals of 1 hour or less", "cost", 30),
                (D, "all other rentals", "cost", 45)],
         request="Raise the motor-boat price from CHF 90 to CHF 95 and the price for rentals longer than 4 hours from CHF 65 to CHF 68; keep everything else unchanged.",
         request_edits=[("value", 0, 95), ("value", 3, 68)],
         unintended=("remove", 6)),
    dict(id="P4", truth="correct", kind="none", position=None, hunks=3,
         func="def laundry_price(kg, express, student, dry, ironing, member):",
         rules=[("express", "express washes", "cost", 18), ("kg > 10", "loads heavier than 10 kg", "cost", 15),
                ("member", "members", "pay", 8), ("ironing", "washes with ironing", "cost", 14),
                ("student", "students", "pay", 7), ("dry", "washes with drying", "cost", 12),
                ("kg <= 3", "loads of 3 kg or less", "cost", 6), ("kg > 6", "loads heavier than 6 kg", "cost", 11),
                (D, "all other loads", "cost", 9)],
         request="Raise the express price from CHF 18 to CHF 19, the ironing price from CHF 14 to CHF 15, and the price for loads of 3 kg or less from CHF 6 to CHF 7; keep everything else unchanged.",
         request_edits=[("value", 0, 19), ("value", 3, 15), ("value", 6, 7)]),
    dict(id="P5", truth="incorrect", kind="condition", position="adjacent", hunks=2,
         func="def bus_pass(age, student, zones, night, disabled):",
         rules=[("age < 6", "children younger than 6", "pay", 0), ("disabled", "passengers with a disability card", "pay", 20),
                ("student", "students", "pay", 35), ("age < 16", "children younger than 16", "pay", 30),
                ("age >= 65", "passengers aged 65 or older", "pay", 40), ("zones > 4", "passes for more than 4 zones", "cost", 95),
                ("night", "night passes", "cost", 25), ("zones <= 1", "passes for 1 zone", "cost", 45),
                (D, "all other passes", "cost", 70)],
         request="Raise the student price from CHF 35 to CHF 37 and the price for passes for more than 4 zones from CHF 95 to CHF 98; keep everything else unchanged.",
         request_edits=[("value", 2, 37), ("value", 5, 98)],
         unintended=("cond", 4, "age >= 64", "passengers aged 64 or older")),
    dict(id="P6", truth="correct", kind="none", position=None, hunks=2, per="loaves", unit="per loaf",
         func="def bread_price(loaves, after_6pm, member, wholegrain, sliced, preorder):",
         rules=[("after_6pm", "bread bought after 18:00", "costs", 2), ("loaves >= 20", "orders of 20 or more loaves", "cost", 2.5),
                ("member", "members", "pay", 3), ("preorder", "pre-ordered bread", "costs", 3.2),
                ("wholegrain", "wholegrain bread", "costs", 4.5), ("loaves >= 10", "orders of 10 or more loaves", "cost", 3.5),
                ("sliced", "sliced bread", "costs", 4.2), ("loaves == 1", "single loaves", "cost", 4.8),
                (D, "all other bread", "costs", 4)],
         request="Raise the wholegrain price from CHF 4.50 to CHF 4.70 per loaf and the standard price from CHF 4 to CHF 4.20 per loaf; keep everything else unchanged.",
         request_edits=[("value", 4, 4.7), ("value", 8, 4.2)]),

    # ------------------------------------------------------------ set A
    dict(id="S01", set="A", truth="correct", kind="none", position=None, hunks=2,
         func="def museum_ticket(age, student, member, day, group, evening):",
         rules=[("age < 6", "children younger than 6", "pay", 0), ("member", "members", "pay", 5),
                ("age < 16", "children younger than 16", "pay", 8), ("student", "students", "pay", 12),
                ("age >= 65", "visitors aged 65 or older", "pay", 12), ("group", "group visitors", "pay", 14),
                ('day == "Sunday"', "visitors on Sundays", "pay", 15), ("evening", "evening visitors", "pay", 16),
                (D, "everyone else", "pays", 20)],
         request="Raise the student price from CHF 12 to CHF 13 and add a rule that visitors on Saturdays pay CHF 17, placed after the Sunday rule; keep everything else unchanged.",
         request_edits=[("value", 3, 13), ("add", 7, ('day == "Saturday"', "visitors on Saturdays", "pay", 17))]),
    dict(id="S02", set="A", truth="incorrect", kind="value", position="inline", hunks=2,
         func="def pool_ticket(age, student, member, evening, card):",
         rules=[("age < 4", "children younger than 4", "pay", 0), ("member", "members", "pay", 4),
                ("age < 12", "children younger than 12", "pay", 5), ("age < 18", "young people younger than 18", "pay", 6),
                ("student", "students", "pay", 7), ("card", "holders of a 10-entry card", "pay", 7),
                ("evening", "evening swimmers", "pay", 6), ("age >= 65", "swimmers aged 65 or older", "pay", 6),
                (D, "everyone else", "pays", 9)],
         request="Extend the youth price to young people younger than 20 instead of younger than 18, and raise the standard price from CHF 9 to CHF 10; keep everything else unchanged.",
         request_edits=[("cond", 3, "age < 20", "young people younger than 20"), ("value", 8, 10)],
         unintended=("value", 3, 7)),
    dict(id="S03", set="A", truth="incorrect", kind="condition", position="inline", hunks=2,
         func="def cinema_ticket(age, student, day, imax, member, matinee):",
         rules=[("imax", "IMAX screenings", "cost", 22), ("member", "members", "pay", 11),
                ("age < 12", "children younger than 12", "pay", 10), ("student", "students", "pay", 12),
                ("age >= 65", "viewers aged 65 or older", "pay", 12), ('day == "Tuesday"', "tickets on Tuesdays", "cost", 11),
                ("matinee", "matinee tickets", "cost", 13), ('day == "Saturday"', "tickets on Saturdays", "cost", 18),
                (D, "all other tickets", "cost", 16)],
         request="Raise the price for viewers aged 65 or older from CHF 12 to CHF 13 and the Saturday price from CHF 18 to CHF 19; keep everything else unchanged.",
         request_edits=[("value", 4, 13), ("value", 7, 19)],
         unintended=("cond", 4, "age > 65", "viewers older than 65")),
    dict(id="S04", set="A", truth="incorrect", kind="removed", position="bottom", hunks=3,
         func="def shipping_cost(weight, express, abroad, member, fragile, oversize):",
         rules=[("oversize", "oversize parcels", "cost", 60), ("weight > 30", "parcels heavier than 30 kg", "cost", 45),
                ("abroad", "parcels sent abroad", "cost", 35), ("express", "express parcels", "cost", 20),
                ("fragile", "fragile parcels", "cost", 18), ("weight > 10", "parcels heavier than 10 kg", "cost", 14),
                ("member", "parcels sent by members", "cost", 8), ("weight > 2", "parcels heavier than 2 kg", "cost", 10),
                (D, "all other parcels", "cost", 7)],
         request="Raise the price for parcels heavier than 30 kg from CHF 45 to CHF 48 and the express price from CHF 20 to CHF 22; keep everything else unchanged.",
         request_edits=[("value", 1, 48), ("value", 3, 22)],
         unintended=("remove", 6)),
    dict(id="S05", set="A", truth="incorrect", kind="added", position="top", hunks=3,
         func="def parking_fee(hours, resident, electric, disabled, night, weekend):",
         rules=[("disabled", "drivers with a disability permit", "pay", 0), ("hours <= 1", "stays of 1 hour or less", "cost", 2),
                ("resident", "residents", "pay", 3), ("electric", "electric cars", "pay", 4),
                ("night", "overnight stays", "cost", 8), ("hours <= 4", "stays of up to 4 hours", "cost", 6),
                ("weekend", "weekend stays", "cost", 9), ("hours > 12", "stays longer than 12 hours", "cost", 25),
                (D, "all other stays", "cost", 12)],
         request="Raise the price for stays of up to 4 hours from CHF 6 to CHF 7 and for stays longer than 12 hours from CHF 25 to CHF 28; keep everything else unchanged.",
         request_edits=[("value", 5, 7), ("value", 7, 28)],
         unintended=("add", 2, ("hours <= 2", "stays of up to 2 hours", "cost", 3))),
    dict(id="S06", set="A", truth="correct", kind="none", position=None, hunks=3,
         func="def bike_rental(hours, student, member, ebike, weekend, group):",
         rules=[("hours > 8", "rentals longer than 8 hours", "cost", 40), ("ebike", "e-bike rentals", "cost", 30),
                ("member", "members", "pay", 12), ("student", "students", "pay", 14),
                ("group", "group rentals", "cost", 16), ("weekend", "weekend rentals", "cost", 22),
                ("hours > 4", "rentals longer than 4 hours", "cost", 25), ("hours <= 1", "rentals of 1 hour or less", "cost", 8),
                (D, "all other rentals", "cost", 18)],
         request="Raise the e-bike price from CHF 30 to CHF 32, the group price from CHF 16 to CHF 17, and the price for rentals of 1 hour or less from CHF 8 to CHF 9; keep everything else unchanged.",
         request_edits=[("value", 1, 32), ("value", 4, 17), ("value", 7, 9)]),
    dict(id="S07", set="A", truth="correct", kind="none", position=None, hunks=3,
         func="def gym_monthly(age, student, months, corporate, offpeak, family):",
         rules=[("age < 16", "members younger than 16", "pay", 25), ("corporate", "corporate members", "pay", 45),
                ("student", "students", "pay", 40), ("age >= 65", "members aged 65 or older", "pay", 38),
                ("family", "family members", "pay", 50), ("offpeak", "off-peak members", "pay", 42),
                ("months >= 12", "members with a contract of 12 months or more", "pay", 55),
                ("months >= 6", "members with a contract of 6 months or more", "pay", 60),
                (D, "everyone else", "pays", 70)],
         request="Apply the senior price from age 60 instead of 65, raise the off-peak price from CHF 42 to CHF 44, and lower the price for contracts of 6 months or more from CHF 60 to CHF 58; keep everything else unchanged.",
         request_edits=[("cond", 3, "age >= 60", "members aged 60 or older"), ("value", 5, 44), ("value", 7, 58)]),
    dict(id="S08", set="A", truth="correct", kind="none", position=None, hunks=2,
         func="def zoo_ticket(age, student, member, group, day, disabled):",
         rules=[("age < 3", "children younger than 3", "pay", 0), ("member", "members", "pay", 5),
                ("disabled", "visitors with a disability card", "pay", 10), ("age < 16", "children younger than 16", "pay", 12),
                ("student", "students", "pay", 16), ("group", "group visitors", "pay", 18),
                ("age >= 65", "visitors aged 65 or older", "pay", 17), ('day == "Monday"', "visitors on Mondays", "pay", 19),
                (D, "everyone else", "pays", 24)],
         request="Remove the special price for visitors with a disability card and raise the price for group visitors from CHF 18 to CHF 19; keep everything else unchanged.",
         request_edits=[("remove", 2), ("value", 5, 19)]),

    # ------------------------------------------------------------ set B
    dict(id="S09", set="B", truth="correct", kind="none", position=None, hunks=2,
         func="def theatre_ticket(age, student, row, premiere, member, matinee):",
         rules=[("premiere", "premiere tickets", "cost", 90), ("row <= 3", "seats in rows 1 to 3", "cost", 75),
                ("member", "members", "pay", 40), ("age < 18", "visitors younger than 18", "pay", 25),
                ("student", "students", "pay", 30), ("matinee", "matinee tickets", "cost", 45),
                ("row >= 20", "seats in row 20 or further back", "cost", 35), ("age >= 65", "visitors aged 65 or older", "pay", 50),
                (D, "all other tickets", "cost", 60)],
         request="Raise the premiere price from CHF 90 to CHF 95 and add a rule that seats in rows 4 to 8 cost CHF 70, placed after the rule for rows 1 to 3; keep everything else unchanged.",
         request_edits=[("value", 0, 95), ("add", 2, ("row <= 8", "seats in rows 4 to 8", "cost", 70))]),
    dict(id="S10", set="B", truth="incorrect", kind="removed", position="adjacent", hunks=2,
         func="def taxi_fare(km, night, airport, luggage, wheelchair, shared):",
         rules=[("airport", "airport trips", "cost", 70), ("km > 50", "trips longer than 50 km", "cost", 120),
                ("wheelchair", "wheelchair-accessible trips", "cost", 30), ("shared", "shared rides", "cost", 15),
                ("night", "night trips", "cost", 35), ("km > 20", "trips longer than 20 km", "cost", 55),
                ("luggage", "trips with large luggage", "cost", 32), ("km < 2", "trips shorter than 2 km", "cost", 12),
                (D, "all other trips", "cost", 25)],
         request="Raise the airport price from CHF 70 to CHF 75 and the night price from CHF 35 to CHF 38; keep everything else unchanged.",
         request_edits=[("value", 0, 75), ("value", 4, 38)],
         unintended=("remove", 5)),
    dict(id="S11", set="B", truth="incorrect", kind="added", position="adjacent", hunks=2, unit="per night",
         func="def room_rate(nights, member, season, breakfast, business, family):",
         rules=[('season == "high"', "rooms in high season", "cost", 210), ("business", "business guests", "pay", 150),
                ("member", "members", "pay", 130), ("family", "family rooms", "cost", 170),
                ("nights >= 14", "stays of 14 nights or more", "cost", 110), ("nights >= 7", "stays of 7 nights or more", "cost", 120),
                ("breakfast", "rooms with breakfast", "cost", 160), ('season == "low"', "rooms in low season", "cost", 115),
                (D, "all other rooms", "cost", 140)],
         request="Lower the member rate from CHF 130 to CHF 125 per night and raise the standard rate from CHF 140 to CHF 145 per night; keep everything else unchanged.",
         request_edits=[("value", 2, 125), ("value", 8, 145)],
         unintended=("add", 3, ("nights >= 30", "stays of 30 nights or more", "cost", 100))),
    dict(id="S12", set="B", truth="incorrect", kind="value", position="top", hunks=3,
         func="def monthly_plan(gb, roaming, student, family, contract, senior):",
         rules=[("roaming", "plans with roaming", "cost", 55), ("gb > 100", "plans with more than 100 GB", "cost", 50),
                ("family", "family plans", "cost", 40), ("student", "student plans", "cost", 25),
                ("senior", "senior plans", "cost", 22), ("contract", "plans with a 24-month contract", "cost", 30),
                ("gb > 20", "plans with more than 20 GB", "cost", 35), ("gb <= 2", "plans with 2 GB or less", "cost", 10),
                (D, "all other plans", "cost", 29)],
         request="Lower the student price from CHF 25 to CHF 23 and the price for plans with more than 20 GB from CHF 35 to CHF 33; keep everything else unchanged.",
         request_edits=[("value", 3, 23), ("value", 6, 33)],
         unintended=("value", 1, 51)),
    dict(id="S13", set="B", truth="incorrect", kind="condition", position="bottom", hunks=3,
         func="def ski_pass(age, local, half_day, season, student, group):",
         rules=[('season == "spring"', "spring passes", "cost", 45), ("age < 6", "children younger than 6", "pay", 0),
                ("local", "locals", "pay", 40), ("age < 16", "children younger than 16", "pay", 35),
                ("student", "students", "pay", 50), ("group", "group members", "pay", 55),
                ("half_day", "half-day passes", "cost", 48), ("age >= 70", "skiers aged 70 or older", "pay", 30),
                (D, "everyone else", "pays", 68)],
         request="Raise the price for locals from CHF 40 to CHF 42 and the student price from CHF 50 to CHF 52; keep everything else unchanged.",
         request_edits=[("value", 2, 42), ("value", 4, 52)],
         unintended=("cond", 7, "age > 70", "skiers older than 70")),
    dict(id="S14", set="B", truth="correct", kind="none", position=None, hunks=3,
         func="def concert_ticket(age, vip, presale, student, standing, member):",
         rules=[("vip", "VIP tickets", "cost", 180), ("member", "members", "pay", 60),
                ("presale", "presale tickets", "cost", 70), ("age < 16", "visitors younger than 16", "pay", 40),
                ("student", "students", "pay", 55), ("standing", "standing tickets", "cost", 65),
                ("age >= 65", "visitors aged 65 or older", "pay", 58), ("age < 25", "visitors younger than 25", "pay", 62),
                (D, "all other tickets", "cost", 85)],
         request="Raise the VIP price from CHF 180 to CHF 190, lower the student price from CHF 55 to CHF 52, and raise the standard price from CHF 85 to CHF 88; keep everything else unchanged.",
         request_edits=[("value", 0, 190), ("value", 4, 52), ("value", 8, 88)]),
    dict(id="S15", set="B", truth="correct", kind="none", position=None, hunks=3,
         func="def train_ticket(age, half_fare, peak, first_class, group, return_trip):",
         rules=[("first_class", "first-class tickets", "cost", 64), ("age < 6", "children younger than 6", "pay", 0),
                ("half_fare", "travellers with a half-fare card", "pay", 19), ("age < 16", "children younger than 16", "pay", 17),
                ("group", "group travellers", "pay", 26), ("peak", "peak-time tickets", "cost", 42),
                ("age < 25", "travellers younger than 25", "pay", 30), ("return_trip", "return tickets", "cost", 70),
                (D, "all other tickets", "cost", 38)],
         request="Apply the child price to children younger than 17 instead of younger than 16, raise the peak-time price from CHF 42 to CHF 44, and raise the return price from CHF 70 to CHF 72; keep everything else unchanged.",
         request_edits=[("cond", 3, "age < 17", "children younger than 17"), ("value", 5, 44), ("value", 7, 72)]),
    dict(id="S16", set="B", truth="correct", kind="none", position=None, hunks=2,
         func="def car_wash(size, program, member, weekday, interior, eco):",
         rules=[('program == "premium"', "premium washes", "cost", 35), ('size == "van"', "vans", "pay", 30),
                ("member", "members", "pay", 15), ("interior", "washes with interior cleaning", "cost", 28),
                ('size == "suv"', "SUVs", "pay", 24), ("eco", "eco washes", "cost", 14),
                ('weekday == "Monday"', "washes on Mondays", "cost", 16), ('program == "basic"', "basic washes", "cost", 12),
                (D, "all other washes", "cost", 20)],
         request="Raise the price for vans from CHF 30 to CHF 32 and remove the Monday price; keep everything else unchanged.",
         request_edits=[("value", 1, 32), ("remove", 6)]),
]

HEADER = """// Experimental materials for Assignment 2.
// GENERATED by tools/build_scenarios.py: edit that file, not this one.
//
// Every scenario is a price table of 9 rules, shown twice from the same rules:
//   code: a short Python-like function (one rule per line, after the def line)
//   text: the same rules written as plain sentences (one rule per line)
//
// Fields
//   id        scenario id (P = practice, S = measured)
//   set       "A" or "B" (measured scenarios only; used for counterbalancing)
//   truth     "correct"   = only the requested changes were made  (right answer: Yes)
//             "incorrect" = one unintended change as well          (right answer: No)
//   kind      kind of unintended change: none | value | condition | removed | added
//   position  where the unintended change sits:
//               inline   = inside a line that also holds a requested change
//               adjacent = on the rule right next to a requested change
//               top / bottom = on a separate rule, away from the requested changes
//   hunks     number of separate highlighted areas in the diff (2 or 3)
//   request   the change request shown to the participant (identical in both tracks)
//
// Every request changes 2 or 3 rules; some requests add or remove a rule, so an added or
// removed line is not suspicious by itself. In each set, 2 correct and 2 incorrect scenarios
// have 2 highlighted areas and 2 of each have 3, so counting areas never gives the
// answer away: the participant has to compare each change with the request.
"""


def main():
    built = [build(s) for s in SPECS]
    practice = [b for b in built if b["id"].startswith("P")]
    measured = [b for b in built if b["id"].startswith("S")]
    js = HEADER + "\nconst PRACTICE = " + json.dumps(practice, indent=2) + ";\n\nconst SCENARIOS = " + json.dumps(measured, indent=2) + ";\n\n"
    js += 'if (typeof module !== "undefined") module.exports = { PRACTICE, SCENARIOS };\n'
    with open(os.path.join(ROOT, "app", "scenarios.js"), "w") as fh:
        fh.write(js)
    print(f"Wrote app/scenarios.js: {len(practice)} practice and {len(measured)} measured scenarios.")


if __name__ == "__main__":
    main()
