# Experimental materials

Generated from `app/scenarios.js` by `tools/export_materials.js`. Do not edit by hand.

| Id | Set | Ground truth | Unintended change | Position | Highlighted areas |
| --- | --- | --- | --- | --- | --- |
| S01 | A | Yes (correct) | none |  | 2 |
| S02 | A | No (incorrect) | value | inline | 2 |
| S03 | A | No (incorrect) | condition | inline | 2 |
| S04 | A | No (incorrect) | removed | bottom | 3 |
| S05 | A | No (incorrect) | added | top | 3 |
| S06 | A | Yes (correct) | none |  | 3 |
| S07 | A | Yes (correct) | none |  | 3 |
| S08 | A | Yes (correct) | none |  | 2 |
| S09 | B | Yes (correct) | none |  | 2 |
| S10 | B | No (incorrect) | removed | adjacent | 2 |
| S11 | B | No (incorrect) | added | adjacent | 2 |
| S12 | B | No (incorrect) | value | top | 3 |
| S13 | B | No (incorrect) | condition | bottom | 3 |
| S14 | B | Yes (correct) | none |  | 3 |
| S15 | B | Yes (correct) | none |  | 3 |
| S16 | B | Yes (correct) | none |  | 2 |

## Measured scenarios

### S01 (set A): correct

**Request:** Raise the student price from CHF 12 to CHF 13 and add a rule that visitors on Saturdays pay CHF 17, placed after the Sunday rule; keep everything else unchanged.

Code, before:

```
def museum_ticket(age, student, member, day, group, evening):
    if age < 6: return 0
    if member: return 5
    if age < 16: return 8
    if student: return 12
    if age >= 65: return 12
    if group: return 14
    if day == "Sunday": return 15
    if evening: return 16
    return 20
```

Code, after:

```
def museum_ticket(age, student, member, day, group, evening):
    if age < 6: return 0
    if member: return 5
    if age < 16: return 8
    if student: return 13
    if age >= 65: return 12
    if group: return 14
    if day == "Sunday": return 15
    if day == "Saturday": return 17
    if evening: return 16
    return 20
```

Text, before:

```
Children younger than 6 pay nothing.
Otherwise, members pay CHF 5.
Otherwise, children younger than 16 pay CHF 8.
Otherwise, students pay CHF 12.
Otherwise, visitors aged 65 or older pay CHF 12.
Otherwise, group visitors pay CHF 14.
Otherwise, visitors on Sundays pay CHF 15.
Otherwise, evening visitors pay CHF 16.
Everyone else pays CHF 20.
```

Text, after:

```
Children younger than 6 pay nothing.
Otherwise, members pay CHF 5.
Otherwise, children younger than 16 pay CHF 8.
Otherwise, students pay CHF 13.
Otherwise, visitors aged 65 or older pay CHF 12.
Otherwise, group visitors pay CHF 14.
Otherwise, visitors on Sundays pay CHF 15.
Otherwise, visitors on Saturdays pay CHF 17.
Otherwise, evening visitors pay CHF 16.
Everyone else pays CHF 20.
```

### S02 (set A): incorrect, unintended change: value (inline)

**Request:** Extend the youth price to young people younger than 20 instead of younger than 18, and raise the standard price from CHF 9 to CHF 10; keep everything else unchanged.

Code, before:

```
def pool_ticket(age, student, member, evening, card):
    if age < 4: return 0
    if member: return 4
    if age < 12: return 5
    if age < 18: return 6
    if student: return 7
    if card: return 7
    if evening: return 6
    if age >= 65: return 6
    return 9
```

Code, after:

```
def pool_ticket(age, student, member, evening, card):
    if age < 4: return 0
    if member: return 4
    if age < 12: return 5
    if age < 20: return 7
    if student: return 7
    if card: return 7
    if evening: return 6
    if age >= 65: return 6
    return 10
```

Text, before:

```
Children younger than 4 pay nothing.
Otherwise, members pay CHF 4.
Otherwise, children younger than 12 pay CHF 5.
Otherwise, young people younger than 18 pay CHF 6.
Otherwise, students pay CHF 7.
Otherwise, holders of a 10-entry card pay CHF 7.
Otherwise, evening swimmers pay CHF 6.
Otherwise, swimmers aged 65 or older pay CHF 6.
Everyone else pays CHF 9.
```

Text, after:

```
Children younger than 4 pay nothing.
Otherwise, members pay CHF 4.
Otherwise, children younger than 12 pay CHF 5.
Otherwise, young people younger than 20 pay CHF 7.
Otherwise, students pay CHF 7.
Otherwise, holders of a 10-entry card pay CHF 7.
Otherwise, evening swimmers pay CHF 6.
Otherwise, swimmers aged 65 or older pay CHF 6.
Everyone else pays CHF 10.
```

### S03 (set A): incorrect, unintended change: condition (inline)

**Request:** Raise the price for viewers aged 65 or older from CHF 12 to CHF 13 and the Saturday price from CHF 18 to CHF 19; keep everything else unchanged.

Code, before:

```
def cinema_ticket(age, student, day, imax, member, matinee):
    if imax: return 22
    if member: return 11
    if age < 12: return 10
    if student: return 12
    if age >= 65: return 12
    if day == "Tuesday": return 11
    if matinee: return 13
    if day == "Saturday": return 18
    return 16
```

Code, after:

```
def cinema_ticket(age, student, day, imax, member, matinee):
    if imax: return 22
    if member: return 11
    if age < 12: return 10
    if student: return 12
    if age > 65: return 13
    if day == "Tuesday": return 11
    if matinee: return 13
    if day == "Saturday": return 19
    return 16
```

Text, before:

```
IMAX screenings cost CHF 22.
Otherwise, members pay CHF 11.
Otherwise, children younger than 12 pay CHF 10.
Otherwise, students pay CHF 12.
Otherwise, viewers aged 65 or older pay CHF 12.
Otherwise, tickets on Tuesdays cost CHF 11.
Otherwise, matinee tickets cost CHF 13.
Otherwise, tickets on Saturdays cost CHF 18.
All other tickets cost CHF 16.
```

Text, after:

```
IMAX screenings cost CHF 22.
Otherwise, members pay CHF 11.
Otherwise, children younger than 12 pay CHF 10.
Otherwise, students pay CHF 12.
Otherwise, viewers older than 65 pay CHF 13.
Otherwise, tickets on Tuesdays cost CHF 11.
Otherwise, matinee tickets cost CHF 13.
Otherwise, tickets on Saturdays cost CHF 19.
All other tickets cost CHF 16.
```

### S04 (set A): incorrect, unintended change: removed (bottom)

**Request:** Raise the price for parcels heavier than 30 kg from CHF 45 to CHF 48 and the express price from CHF 20 to CHF 22; keep everything else unchanged.

Code, before:

```
def shipping_cost(weight, express, abroad, member, fragile, oversize):
    if oversize: return 60
    if weight > 30: return 45
    if abroad: return 35
    if express: return 20
    if fragile: return 18
    if weight > 10: return 14
    if member: return 8
    if weight > 2: return 10
    return 7
```

Code, after:

```
def shipping_cost(weight, express, abroad, member, fragile, oversize):
    if oversize: return 60
    if weight > 30: return 48
    if abroad: return 35
    if express: return 22
    if fragile: return 18
    if weight > 10: return 14
    if weight > 2: return 10
    return 7
```

Text, before:

```
Oversize parcels cost CHF 60.
Otherwise, parcels heavier than 30 kg cost CHF 45.
Otherwise, parcels sent abroad cost CHF 35.
Otherwise, express parcels cost CHF 20.
Otherwise, fragile parcels cost CHF 18.
Otherwise, parcels heavier than 10 kg cost CHF 14.
Otherwise, parcels sent by members cost CHF 8.
Otherwise, parcels heavier than 2 kg cost CHF 10.
All other parcels cost CHF 7.
```

Text, after:

```
Oversize parcels cost CHF 60.
Otherwise, parcels heavier than 30 kg cost CHF 48.
Otherwise, parcels sent abroad cost CHF 35.
Otherwise, express parcels cost CHF 22.
Otherwise, fragile parcels cost CHF 18.
Otherwise, parcels heavier than 10 kg cost CHF 14.
Otherwise, parcels heavier than 2 kg cost CHF 10.
All other parcels cost CHF 7.
```

### S05 (set A): incorrect, unintended change: added (top)

**Request:** Raise the price for stays of up to 4 hours from CHF 6 to CHF 7 and for stays longer than 12 hours from CHF 25 to CHF 28; keep everything else unchanged.

Code, before:

```
def parking_fee(hours, resident, electric, disabled, night, weekend):
    if disabled: return 0
    if hours <= 1: return 2
    if resident: return 3
    if electric: return 4
    if night: return 8
    if hours <= 4: return 6
    if weekend: return 9
    if hours > 12: return 25
    return 12
```

Code, after:

```
def parking_fee(hours, resident, electric, disabled, night, weekend):
    if disabled: return 0
    if hours <= 1: return 2
    if hours <= 2: return 3
    if resident: return 3
    if electric: return 4
    if night: return 8
    if hours <= 4: return 7
    if weekend: return 9
    if hours > 12: return 28
    return 12
```

Text, before:

```
Drivers with a disability permit pay nothing.
Otherwise, stays of 1 hour or less cost CHF 2.
Otherwise, residents pay CHF 3.
Otherwise, electric cars pay CHF 4.
Otherwise, overnight stays cost CHF 8.
Otherwise, stays of up to 4 hours cost CHF 6.
Otherwise, weekend stays cost CHF 9.
Otherwise, stays longer than 12 hours cost CHF 25.
All other stays cost CHF 12.
```

Text, after:

```
Drivers with a disability permit pay nothing.
Otherwise, stays of 1 hour or less cost CHF 2.
Otherwise, stays of up to 2 hours cost CHF 3.
Otherwise, residents pay CHF 3.
Otherwise, electric cars pay CHF 4.
Otherwise, overnight stays cost CHF 8.
Otherwise, stays of up to 4 hours cost CHF 7.
Otherwise, weekend stays cost CHF 9.
Otherwise, stays longer than 12 hours cost CHF 28.
All other stays cost CHF 12.
```

### S06 (set A): correct

**Request:** Raise the e-bike price from CHF 30 to CHF 32, the group price from CHF 16 to CHF 17, and the price for rentals of 1 hour or less from CHF 8 to CHF 9; keep everything else unchanged.

Code, before:

```
def bike_rental(hours, student, member, ebike, weekend, group):
    if hours > 8: return 40
    if ebike: return 30
    if member: return 12
    if student: return 14
    if group: return 16
    if weekend: return 22
    if hours > 4: return 25
    if hours <= 1: return 8
    return 18
```

Code, after:

```
def bike_rental(hours, student, member, ebike, weekend, group):
    if hours > 8: return 40
    if ebike: return 32
    if member: return 12
    if student: return 14
    if group: return 17
    if weekend: return 22
    if hours > 4: return 25
    if hours <= 1: return 9
    return 18
```

Text, before:

```
Rentals longer than 8 hours cost CHF 40.
Otherwise, e-bike rentals cost CHF 30.
Otherwise, members pay CHF 12.
Otherwise, students pay CHF 14.
Otherwise, group rentals cost CHF 16.
Otherwise, weekend rentals cost CHF 22.
Otherwise, rentals longer than 4 hours cost CHF 25.
Otherwise, rentals of 1 hour or less cost CHF 8.
All other rentals cost CHF 18.
```

Text, after:

```
Rentals longer than 8 hours cost CHF 40.
Otherwise, e-bike rentals cost CHF 32.
Otherwise, members pay CHF 12.
Otherwise, students pay CHF 14.
Otherwise, group rentals cost CHF 17.
Otherwise, weekend rentals cost CHF 22.
Otherwise, rentals longer than 4 hours cost CHF 25.
Otherwise, rentals of 1 hour or less cost CHF 9.
All other rentals cost CHF 18.
```

### S07 (set A): correct

**Request:** Apply the senior price from age 60 instead of 65, raise the off-peak price from CHF 42 to CHF 44, and lower the price for contracts of 6 months or more from CHF 60 to CHF 58; keep everything else unchanged.

Code, before:

```
def gym_monthly(age, student, months, corporate, offpeak, family):
    if age < 16: return 25
    if corporate: return 45
    if student: return 40
    if age >= 65: return 38
    if family: return 50
    if offpeak: return 42
    if months >= 12: return 55
    if months >= 6: return 60
    return 70
```

Code, after:

```
def gym_monthly(age, student, months, corporate, offpeak, family):
    if age < 16: return 25
    if corporate: return 45
    if student: return 40
    if age >= 60: return 38
    if family: return 50
    if offpeak: return 44
    if months >= 12: return 55
    if months >= 6: return 58
    return 70
```

Text, before:

```
Members younger than 16 pay CHF 25.
Otherwise, corporate members pay CHF 45.
Otherwise, students pay CHF 40.
Otherwise, members aged 65 or older pay CHF 38.
Otherwise, family members pay CHF 50.
Otherwise, off-peak members pay CHF 42.
Otherwise, members with a contract of 12 months or more pay CHF 55.
Otherwise, members with a contract of 6 months or more pay CHF 60.
Everyone else pays CHF 70.
```

Text, after:

```
Members younger than 16 pay CHF 25.
Otherwise, corporate members pay CHF 45.
Otherwise, students pay CHF 40.
Otherwise, members aged 60 or older pay CHF 38.
Otherwise, family members pay CHF 50.
Otherwise, off-peak members pay CHF 44.
Otherwise, members with a contract of 12 months or more pay CHF 55.
Otherwise, members with a contract of 6 months or more pay CHF 58.
Everyone else pays CHF 70.
```

### S08 (set A): correct

**Request:** Remove the special price for visitors with a disability card and raise the price for group visitors from CHF 18 to CHF 19; keep everything else unchanged.

Code, before:

```
def zoo_ticket(age, student, member, group, day, disabled):
    if age < 3: return 0
    if member: return 5
    if disabled: return 10
    if age < 16: return 12
    if student: return 16
    if group: return 18
    if age >= 65: return 17
    if day == "Monday": return 19
    return 24
```

Code, after:

```
def zoo_ticket(age, student, member, group, day, disabled):
    if age < 3: return 0
    if member: return 5
    if age < 16: return 12
    if student: return 16
    if group: return 19
    if age >= 65: return 17
    if day == "Monday": return 19
    return 24
```

Text, before:

```
Children younger than 3 pay nothing.
Otherwise, members pay CHF 5.
Otherwise, visitors with a disability card pay CHF 10.
Otherwise, children younger than 16 pay CHF 12.
Otherwise, students pay CHF 16.
Otherwise, group visitors pay CHF 18.
Otherwise, visitors aged 65 or older pay CHF 17.
Otherwise, visitors on Mondays pay CHF 19.
Everyone else pays CHF 24.
```

Text, after:

```
Children younger than 3 pay nothing.
Otherwise, members pay CHF 5.
Otherwise, children younger than 16 pay CHF 12.
Otherwise, students pay CHF 16.
Otherwise, group visitors pay CHF 19.
Otherwise, visitors aged 65 or older pay CHF 17.
Otherwise, visitors on Mondays pay CHF 19.
Everyone else pays CHF 24.
```

### S09 (set B): correct

**Request:** Raise the premiere price from CHF 90 to CHF 95 and add a rule that seats in rows 4 to 8 cost CHF 70, placed after the rule for rows 1 to 3; keep everything else unchanged.

Code, before:

```
def theatre_ticket(age, student, row, premiere, member, matinee):
    if premiere: return 90
    if row <= 3: return 75
    if member: return 40
    if age < 18: return 25
    if student: return 30
    if matinee: return 45
    if row >= 20: return 35
    if age >= 65: return 50
    return 60
```

Code, after:

```
def theatre_ticket(age, student, row, premiere, member, matinee):
    if premiere: return 95
    if row <= 3: return 75
    if row <= 8: return 70
    if member: return 40
    if age < 18: return 25
    if student: return 30
    if matinee: return 45
    if row >= 20: return 35
    if age >= 65: return 50
    return 60
```

Text, before:

```
Premiere tickets cost CHF 90.
Otherwise, seats in rows 1 to 3 cost CHF 75.
Otherwise, members pay CHF 40.
Otherwise, visitors younger than 18 pay CHF 25.
Otherwise, students pay CHF 30.
Otherwise, matinee tickets cost CHF 45.
Otherwise, seats in row 20 or further back cost CHF 35.
Otherwise, visitors aged 65 or older pay CHF 50.
All other tickets cost CHF 60.
```

Text, after:

```
Premiere tickets cost CHF 95.
Otherwise, seats in rows 1 to 3 cost CHF 75.
Otherwise, seats in rows 4 to 8 cost CHF 70.
Otherwise, members pay CHF 40.
Otherwise, visitors younger than 18 pay CHF 25.
Otherwise, students pay CHF 30.
Otherwise, matinee tickets cost CHF 45.
Otherwise, seats in row 20 or further back cost CHF 35.
Otherwise, visitors aged 65 or older pay CHF 50.
All other tickets cost CHF 60.
```

### S10 (set B): incorrect, unintended change: removed (adjacent)

**Request:** Raise the airport price from CHF 70 to CHF 75 and the night price from CHF 35 to CHF 38; keep everything else unchanged.

Code, before:

```
def taxi_fare(km, night, airport, luggage, wheelchair, shared):
    if airport: return 70
    if km > 50: return 120
    if wheelchair: return 30
    if shared: return 15
    if night: return 35
    if km > 20: return 55
    if luggage: return 32
    if km < 2: return 12
    return 25
```

Code, after:

```
def taxi_fare(km, night, airport, luggage, wheelchair, shared):
    if airport: return 75
    if km > 50: return 120
    if wheelchair: return 30
    if shared: return 15
    if night: return 38
    if luggage: return 32
    if km < 2: return 12
    return 25
```

Text, before:

```
Airport trips cost CHF 70.
Otherwise, trips longer than 50 km cost CHF 120.
Otherwise, wheelchair-accessible trips cost CHF 30.
Otherwise, shared rides cost CHF 15.
Otherwise, night trips cost CHF 35.
Otherwise, trips longer than 20 km cost CHF 55.
Otherwise, trips with large luggage cost CHF 32.
Otherwise, trips shorter than 2 km cost CHF 12.
All other trips cost CHF 25.
```

Text, after:

```
Airport trips cost CHF 75.
Otherwise, trips longer than 50 km cost CHF 120.
Otherwise, wheelchair-accessible trips cost CHF 30.
Otherwise, shared rides cost CHF 15.
Otherwise, night trips cost CHF 38.
Otherwise, trips with large luggage cost CHF 32.
Otherwise, trips shorter than 2 km cost CHF 12.
All other trips cost CHF 25.
```

### S11 (set B): incorrect, unintended change: added (adjacent)

**Request:** Lower the member rate from CHF 130 to CHF 125 per night and raise the standard rate from CHF 140 to CHF 145 per night; keep everything else unchanged.

Code, before:

```
def room_rate(nights, member, season, breakfast, business, family):
    if season == "high": return 210
    if business: return 150
    if member: return 130
    if family: return 170
    if nights >= 14: return 110
    if nights >= 7: return 120
    if breakfast: return 160
    if season == "low": return 115
    return 140
```

Code, after:

```
def room_rate(nights, member, season, breakfast, business, family):
    if season == "high": return 210
    if business: return 150
    if member: return 125
    if nights >= 30: return 100
    if family: return 170
    if nights >= 14: return 110
    if nights >= 7: return 120
    if breakfast: return 160
    if season == "low": return 115
    return 145
```

Text, before:

```
Rooms in high season cost CHF 210 per night.
Otherwise, business guests pay CHF 150 per night.
Otherwise, members pay CHF 130 per night.
Otherwise, family rooms cost CHF 170 per night.
Otherwise, stays of 14 nights or more cost CHF 110 per night.
Otherwise, stays of 7 nights or more cost CHF 120 per night.
Otherwise, rooms with breakfast cost CHF 160 per night.
Otherwise, rooms in low season cost CHF 115 per night.
All other rooms cost CHF 140 per night.
```

Text, after:

```
Rooms in high season cost CHF 210 per night.
Otherwise, business guests pay CHF 150 per night.
Otherwise, members pay CHF 125 per night.
Otherwise, stays of 30 nights or more cost CHF 100 per night.
Otherwise, family rooms cost CHF 170 per night.
Otherwise, stays of 14 nights or more cost CHF 110 per night.
Otherwise, stays of 7 nights or more cost CHF 120 per night.
Otherwise, rooms with breakfast cost CHF 160 per night.
Otherwise, rooms in low season cost CHF 115 per night.
All other rooms cost CHF 145 per night.
```

### S12 (set B): incorrect, unintended change: value (top)

**Request:** Lower the student price from CHF 25 to CHF 23 and the price for plans with more than 20 GB from CHF 35 to CHF 33; keep everything else unchanged.

Code, before:

```
def monthly_plan(gb, roaming, student, family, contract, senior):
    if roaming: return 55
    if gb > 100: return 50
    if family: return 40
    if student: return 25
    if senior: return 22
    if contract: return 30
    if gb > 20: return 35
    if gb <= 2: return 10
    return 29
```

Code, after:

```
def monthly_plan(gb, roaming, student, family, contract, senior):
    if roaming: return 55
    if gb > 100: return 51
    if family: return 40
    if student: return 23
    if senior: return 22
    if contract: return 30
    if gb > 20: return 33
    if gb <= 2: return 10
    return 29
```

Text, before:

```
Plans with roaming cost CHF 55.
Otherwise, plans with more than 100 GB cost CHF 50.
Otherwise, family plans cost CHF 40.
Otherwise, student plans cost CHF 25.
Otherwise, senior plans cost CHF 22.
Otherwise, plans with a 24-month contract cost CHF 30.
Otherwise, plans with more than 20 GB cost CHF 35.
Otherwise, plans with 2 GB or less cost CHF 10.
All other plans cost CHF 29.
```

Text, after:

```
Plans with roaming cost CHF 55.
Otherwise, plans with more than 100 GB cost CHF 51.
Otherwise, family plans cost CHF 40.
Otherwise, student plans cost CHF 23.
Otherwise, senior plans cost CHF 22.
Otherwise, plans with a 24-month contract cost CHF 30.
Otherwise, plans with more than 20 GB cost CHF 33.
Otherwise, plans with 2 GB or less cost CHF 10.
All other plans cost CHF 29.
```

### S13 (set B): incorrect, unintended change: condition (bottom)

**Request:** Raise the price for locals from CHF 40 to CHF 42 and the student price from CHF 50 to CHF 52; keep everything else unchanged.

Code, before:

```
def ski_pass(age, local, half_day, season, student, group):
    if season == "spring": return 45
    if age < 6: return 0
    if local: return 40
    if age < 16: return 35
    if student: return 50
    if group: return 55
    if half_day: return 48
    if age >= 70: return 30
    return 68
```

Code, after:

```
def ski_pass(age, local, half_day, season, student, group):
    if season == "spring": return 45
    if age < 6: return 0
    if local: return 42
    if age < 16: return 35
    if student: return 52
    if group: return 55
    if half_day: return 48
    if age > 70: return 30
    return 68
```

Text, before:

```
Spring passes cost CHF 45.
Otherwise, children younger than 6 pay nothing.
Otherwise, locals pay CHF 40.
Otherwise, children younger than 16 pay CHF 35.
Otherwise, students pay CHF 50.
Otherwise, group members pay CHF 55.
Otherwise, half-day passes cost CHF 48.
Otherwise, skiers aged 70 or older pay CHF 30.
Everyone else pays CHF 68.
```

Text, after:

```
Spring passes cost CHF 45.
Otherwise, children younger than 6 pay nothing.
Otherwise, locals pay CHF 42.
Otherwise, children younger than 16 pay CHF 35.
Otherwise, students pay CHF 52.
Otherwise, group members pay CHF 55.
Otherwise, half-day passes cost CHF 48.
Otherwise, skiers older than 70 pay CHF 30.
Everyone else pays CHF 68.
```

### S14 (set B): correct

**Request:** Raise the VIP price from CHF 180 to CHF 190, lower the student price from CHF 55 to CHF 52, and raise the standard price from CHF 85 to CHF 88; keep everything else unchanged.

Code, before:

```
def concert_ticket(age, vip, presale, student, standing, member):
    if vip: return 180
    if member: return 60
    if presale: return 70
    if age < 16: return 40
    if student: return 55
    if standing: return 65
    if age >= 65: return 58
    if age < 25: return 62
    return 85
```

Code, after:

```
def concert_ticket(age, vip, presale, student, standing, member):
    if vip: return 190
    if member: return 60
    if presale: return 70
    if age < 16: return 40
    if student: return 52
    if standing: return 65
    if age >= 65: return 58
    if age < 25: return 62
    return 88
```

Text, before:

```
VIP tickets cost CHF 180.
Otherwise, members pay CHF 60.
Otherwise, presale tickets cost CHF 70.
Otherwise, visitors younger than 16 pay CHF 40.
Otherwise, students pay CHF 55.
Otherwise, standing tickets cost CHF 65.
Otherwise, visitors aged 65 or older pay CHF 58.
Otherwise, visitors younger than 25 pay CHF 62.
All other tickets cost CHF 85.
```

Text, after:

```
VIP tickets cost CHF 190.
Otherwise, members pay CHF 60.
Otherwise, presale tickets cost CHF 70.
Otherwise, visitors younger than 16 pay CHF 40.
Otherwise, students pay CHF 52.
Otherwise, standing tickets cost CHF 65.
Otherwise, visitors aged 65 or older pay CHF 58.
Otherwise, visitors younger than 25 pay CHF 62.
All other tickets cost CHF 88.
```

### S15 (set B): correct

**Request:** Apply the child price to children younger than 17 instead of younger than 16, raise the peak-time price from CHF 42 to CHF 44, and raise the return price from CHF 70 to CHF 72; keep everything else unchanged.

Code, before:

```
def train_ticket(age, half_fare, peak, first_class, group, return_trip):
    if first_class: return 64
    if age < 6: return 0
    if half_fare: return 19
    if age < 16: return 17
    if group: return 26
    if peak: return 42
    if age < 25: return 30
    if return_trip: return 70
    return 38
```

Code, after:

```
def train_ticket(age, half_fare, peak, first_class, group, return_trip):
    if first_class: return 64
    if age < 6: return 0
    if half_fare: return 19
    if age < 17: return 17
    if group: return 26
    if peak: return 44
    if age < 25: return 30
    if return_trip: return 72
    return 38
```

Text, before:

```
First-class tickets cost CHF 64.
Otherwise, children younger than 6 pay nothing.
Otherwise, travellers with a half-fare card pay CHF 19.
Otherwise, children younger than 16 pay CHF 17.
Otherwise, group travellers pay CHF 26.
Otherwise, peak-time tickets cost CHF 42.
Otherwise, travellers younger than 25 pay CHF 30.
Otherwise, return tickets cost CHF 70.
All other tickets cost CHF 38.
```

Text, after:

```
First-class tickets cost CHF 64.
Otherwise, children younger than 6 pay nothing.
Otherwise, travellers with a half-fare card pay CHF 19.
Otherwise, children younger than 17 pay CHF 17.
Otherwise, group travellers pay CHF 26.
Otherwise, peak-time tickets cost CHF 44.
Otherwise, travellers younger than 25 pay CHF 30.
Otherwise, return tickets cost CHF 72.
All other tickets cost CHF 38.
```

### S16 (set B): correct

**Request:** Raise the price for vans from CHF 30 to CHF 32 and remove the Monday price; keep everything else unchanged.

Code, before:

```
def car_wash(size, program, member, weekday, interior, eco):
    if program == "premium": return 35
    if size == "van": return 30
    if member: return 15
    if interior: return 28
    if size == "suv": return 24
    if eco: return 14
    if weekday == "Monday": return 16
    if program == "basic": return 12
    return 20
```

Code, after:

```
def car_wash(size, program, member, weekday, interior, eco):
    if program == "premium": return 35
    if size == "van": return 32
    if member: return 15
    if interior: return 28
    if size == "suv": return 24
    if eco: return 14
    if program == "basic": return 12
    return 20
```

Text, before:

```
Premium washes cost CHF 35.
Otherwise, vans pay CHF 30.
Otherwise, members pay CHF 15.
Otherwise, washes with interior cleaning cost CHF 28.
Otherwise, SUVs pay CHF 24.
Otherwise, eco washes cost CHF 14.
Otherwise, washes on Mondays cost CHF 16.
Otherwise, basic washes cost CHF 12.
All other washes cost CHF 20.
```

Text, after:

```
Premium washes cost CHF 35.
Otherwise, vans pay CHF 32.
Otherwise, members pay CHF 15.
Otherwise, washes with interior cleaning cost CHF 28.
Otherwise, SUVs pay CHF 24.
Otherwise, eco washes cost CHF 14.
Otherwise, basic washes cost CHF 12.
All other washes cost CHF 20.
```

## Practice scenarios

### P1: incorrect, unintended change: value (inline)

**Request:** Apply the afternoon price to games before 18:00 instead of before 17:00, and raise the shoe-rental price from CHF 13 to CHF 14; keep everything else unchanged.

Code, before:

```
def bowling_game(age, student, hour, member, weekend, shoes):
    if member: return 6
    if age < 12: return 5
    if student: return 7
    if hour < 17: return 8
    if weekend: return 12
    if hour >= 22: return 9
    if age >= 65: return 6
    if shoes: return 13
    return 10
```

Code, after:

```
def bowling_game(age, student, hour, member, weekend, shoes):
    if member: return 6
    if age < 12: return 5
    if student: return 7
    if hour < 18: return 9
    if weekend: return 12
    if hour >= 22: return 9
    if age >= 65: return 6
    if shoes: return 14
    return 10
```

Text, before:

```
Members pay CHF 6.
Otherwise, children younger than 12 pay CHF 5.
Otherwise, students pay CHF 7.
Otherwise, games before 17:00 cost CHF 8.
Otherwise, weekend games cost CHF 12.
Otherwise, games from 22:00 cost CHF 9.
Otherwise, players aged 65 or older pay CHF 6.
Otherwise, games with shoe rental cost CHF 13.
All other games cost CHF 10.
```

Text, after:

```
Members pay CHF 6.
Otherwise, children younger than 12 pay CHF 5.
Otherwise, students pay CHF 7.
Otherwise, games before 18:00 cost CHF 9.
Otherwise, weekend games cost CHF 12.
Otherwise, games from 22:00 cost CHF 9.
Otherwise, players aged 65 or older pay CHF 6.
Otherwise, games with shoe rental cost CHF 14.
All other games cost CHF 10.
```

### P2: correct

**Request:** Raise the Friday price from CHF 32 to CHF 33 and the standard price from CHF 30 to CHF 31; keep everything else unchanged.

Code, before:

```
def escape_room(players, student, weekday, member, birthday, hour):
    if players >= 6: return 25
    if member: return 22
    if student: return 24
    if birthday: return 26
    if weekday == "Friday": return 32
    if hour >= 20: return 34
    if players <= 2: return 38
    if weekday == "Monday": return 27
    return 30
```

Code, after:

```
def escape_room(players, student, weekday, member, birthday, hour):
    if players >= 6: return 25
    if member: return 22
    if student: return 24
    if birthday: return 26
    if weekday == "Friday": return 33
    if hour >= 20: return 34
    if players <= 2: return 38
    if weekday == "Monday": return 27
    return 31
```

Text, before:

```
Groups of 6 or more players pay CHF 25.
Otherwise, members pay CHF 22.
Otherwise, students pay CHF 24.
Otherwise, birthday groups pay CHF 26.
Otherwise, games on Fridays cost CHF 32.
Otherwise, games from 20:00 cost CHF 34.
Otherwise, groups of 2 or fewer players pay CHF 38.
Otherwise, games on Mondays cost CHF 27.
All other games cost CHF 30.
```

Text, after:

```
Groups of 6 or more players pay CHF 25.
Otherwise, members pay CHF 22.
Otherwise, students pay CHF 24.
Otherwise, birthday groups pay CHF 26.
Otherwise, games on Fridays cost CHF 33.
Otherwise, games from 20:00 cost CHF 34.
Otherwise, groups of 2 or fewer players pay CHF 38.
Otherwise, games on Mondays cost CHF 27.
All other games cost CHF 31.
```

### P3: incorrect, unintended change: removed (bottom)

**Request:** Raise the motor-boat price from CHF 90 to CHF 95 and the price for rentals longer than 4 hours from CHF 65 to CHF 68; keep everything else unchanged.

Code, before:

```
def boat_rental(hours, boat, member, student, weekend):
    if boat == "motor": return 90
    if boat == "sail": return 75
    if member: return 40
    if hours > 4: return 65
    if student: return 35
    if weekend: return 55
    if boat == "kayak": return 25
    if hours <= 1: return 30
    return 45
```

Code, after:

```
def boat_rental(hours, boat, member, student, weekend):
    if boat == "motor": return 95
    if boat == "sail": return 75
    if member: return 40
    if hours > 4: return 68
    if student: return 35
    if weekend: return 55
    if hours <= 1: return 30
    return 45
```

Text, before:

```
Motor boats cost CHF 90.
Otherwise, sailing boats cost CHF 75.
Otherwise, members pay CHF 40.
Otherwise, rentals longer than 4 hours cost CHF 65.
Otherwise, students pay CHF 35.
Otherwise, weekend rentals cost CHF 55.
Otherwise, kayaks cost CHF 25.
Otherwise, rentals of 1 hour or less cost CHF 30.
All other rentals cost CHF 45.
```

Text, after:

```
Motor boats cost CHF 95.
Otherwise, sailing boats cost CHF 75.
Otherwise, members pay CHF 40.
Otherwise, rentals longer than 4 hours cost CHF 68.
Otherwise, students pay CHF 35.
Otherwise, weekend rentals cost CHF 55.
Otherwise, rentals of 1 hour or less cost CHF 30.
All other rentals cost CHF 45.
```

### P4: correct

**Request:** Raise the express price from CHF 18 to CHF 19, the ironing price from CHF 14 to CHF 15, and the price for loads of 3 kg or less from CHF 6 to CHF 7; keep everything else unchanged.

Code, before:

```
def laundry_price(kg, express, student, dry, ironing, member):
    if express: return 18
    if kg > 10: return 15
    if member: return 8
    if ironing: return 14
    if student: return 7
    if dry: return 12
    if kg <= 3: return 6
    if kg > 6: return 11
    return 9
```

Code, after:

```
def laundry_price(kg, express, student, dry, ironing, member):
    if express: return 19
    if kg > 10: return 15
    if member: return 8
    if ironing: return 15
    if student: return 7
    if dry: return 12
    if kg <= 3: return 7
    if kg > 6: return 11
    return 9
```

Text, before:

```
Express washes cost CHF 18.
Otherwise, loads heavier than 10 kg cost CHF 15.
Otherwise, members pay CHF 8.
Otherwise, washes with ironing cost CHF 14.
Otherwise, students pay CHF 7.
Otherwise, washes with drying cost CHF 12.
Otherwise, loads of 3 kg or less cost CHF 6.
Otherwise, loads heavier than 6 kg cost CHF 11.
All other loads cost CHF 9.
```

Text, after:

```
Express washes cost CHF 19.
Otherwise, loads heavier than 10 kg cost CHF 15.
Otherwise, members pay CHF 8.
Otherwise, washes with ironing cost CHF 15.
Otherwise, students pay CHF 7.
Otherwise, washes with drying cost CHF 12.
Otherwise, loads of 3 kg or less cost CHF 7.
Otherwise, loads heavier than 6 kg cost CHF 11.
All other loads cost CHF 9.
```

### P5: incorrect, unintended change: condition (adjacent)

**Request:** Raise the student price from CHF 35 to CHF 37 and the price for passes for more than 4 zones from CHF 95 to CHF 98; keep everything else unchanged.

Code, before:

```
def bus_pass(age, student, zones, night, disabled):
    if age < 6: return 0
    if disabled: return 20
    if student: return 35
    if age < 16: return 30
    if age >= 65: return 40
    if zones > 4: return 95
    if night: return 25
    if zones <= 1: return 45
    return 70
```

Code, after:

```
def bus_pass(age, student, zones, night, disabled):
    if age < 6: return 0
    if disabled: return 20
    if student: return 37
    if age < 16: return 30
    if age >= 64: return 40
    if zones > 4: return 98
    if night: return 25
    if zones <= 1: return 45
    return 70
```

Text, before:

```
Children younger than 6 pay nothing.
Otherwise, passengers with a disability card pay CHF 20.
Otherwise, students pay CHF 35.
Otherwise, children younger than 16 pay CHF 30.
Otherwise, passengers aged 65 or older pay CHF 40.
Otherwise, passes for more than 4 zones cost CHF 95.
Otherwise, night passes cost CHF 25.
Otherwise, passes for 1 zone cost CHF 45.
All other passes cost CHF 70.
```

Text, after:

```
Children younger than 6 pay nothing.
Otherwise, passengers with a disability card pay CHF 20.
Otherwise, students pay CHF 37.
Otherwise, children younger than 16 pay CHF 30.
Otherwise, passengers aged 64 or older pay CHF 40.
Otherwise, passes for more than 4 zones cost CHF 98.
Otherwise, night passes cost CHF 25.
Otherwise, passes for 1 zone cost CHF 45.
All other passes cost CHF 70.
```

### P6: correct

**Request:** Raise the wholegrain price from CHF 4.50 to CHF 4.70 per loaf and the standard price from CHF 4 to CHF 4.20 per loaf; keep everything else unchanged.

Code, before:

```
def bread_price(loaves, after_6pm, member, wholegrain, sliced, preorder):
    if after_6pm: return 2 * loaves
    if loaves >= 20: return 2.5 * loaves
    if member: return 3 * loaves
    if preorder: return 3.2 * loaves
    if wholegrain: return 4.5 * loaves
    if loaves >= 10: return 3.5 * loaves
    if sliced: return 4.2 * loaves
    if loaves == 1: return 4.8 * loaves
    return 4 * loaves
```

Code, after:

```
def bread_price(loaves, after_6pm, member, wholegrain, sliced, preorder):
    if after_6pm: return 2 * loaves
    if loaves >= 20: return 2.5 * loaves
    if member: return 3 * loaves
    if preorder: return 3.2 * loaves
    if wholegrain: return 4.7 * loaves
    if loaves >= 10: return 3.5 * loaves
    if sliced: return 4.2 * loaves
    if loaves == 1: return 4.8 * loaves
    return 4.2 * loaves
```

Text, before:

```
Bread bought after 18:00 costs CHF 2 per loaf.
Otherwise, orders of 20 or more loaves cost CHF 2.50 per loaf.
Otherwise, members pay CHF 3 per loaf.
Otherwise, pre-ordered bread costs CHF 3.20 per loaf.
Otherwise, wholegrain bread costs CHF 4.50 per loaf.
Otherwise, orders of 10 or more loaves cost CHF 3.50 per loaf.
Otherwise, sliced bread costs CHF 4.20 per loaf.
Otherwise, single loaves cost CHF 4.80 per loaf.
All other bread costs CHF 4 per loaf.
```

Text, after:

```
Bread bought after 18:00 costs CHF 2 per loaf.
Otherwise, orders of 20 or more loaves cost CHF 2.50 per loaf.
Otherwise, members pay CHF 3 per loaf.
Otherwise, pre-ordered bread costs CHF 3.20 per loaf.
Otherwise, wholegrain bread costs CHF 4.70 per loaf.
Otherwise, orders of 10 or more loaves cost CHF 3.50 per loaf.
Otherwise, sliced bread costs CHF 4.20 per loaf.
Otherwise, single loaves cost CHF 4.80 per loaf.
All other bread costs CHF 4.20 per loaf.
```
