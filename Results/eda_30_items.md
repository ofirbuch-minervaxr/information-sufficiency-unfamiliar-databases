# 30 random items, one or more per variant, to read by hand

## 1. `recruiting:a01:amb_drop_both` (amb_drop_both, NOT_PRESENT)

**Question:** How many of our candidates found us through job sites?

**Missing:** nothing shows how each candidate found us

```
Database: recruiting (company hiring pipeline)
Table departments: One row per department that hires staff.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT: City of the office where the department sits.
Table openings: One row per job opening posted by a department.
  - opening_id INTEGER (primary key): Unique opening identifier.
  - dept_id INTEGER: The department that owns the opening.
  - title TEXT: Job title of the opening.
  - level INTEGER: Seniority grade: 1 = junior, 2 = mid, 3 = senior, 4 = lead.
  - opened_on TEXT: Date the opening was posted, YYYY-MM-DD.
Table candidates: One row per person who applied to us.
  - candidate_id INTEGER (primary key): Unique candidate identifier.
  - full_name TEXT: Candidate full name.
  - city TEXT: City where the candidate lives.
  - years_exp INTEGER
Table applications: One row per candidate applying to one opening.
  - application_id INTEGER (primary key): Unique application identifier.
  - opening_id INTEGER: The opening applied to.
  - candidate_id INTEGER: The candidate who applied.
  - applied_on TEXT: Date the application arrived, YYYY-MM-DD.
  - asked_pay INTEGER: Requested yearly salary in thousands of US dollars.
Table interviews: One row per interview held for an application.
  - interview_id INTEGER (primary key): Unique interview identifier.
  - application_id INTEGER
  - kind INTEGER
  - score INTEGER
  - duration INTEGER: Interview length in minutes.
  - held_on TEXT: Date of the interview, YYYY-MM-DD.
Table offers: One row per job offer sent for an application.
  - offer_id INTEGER (primary key): Unique offer identifier.
  - application_id INTEGER: The application the offer answers.
  - base_pay INTEGER: Offered yearly base salary in thousands of US dollars.
  - status INTEGER: Offer outcome: 1 = pending, 2 = accepted, 3 = declined, 4 = rescinded.
  - sent_on TEXT: Date the offer was sent, YYYY-MM-DD.
Foreign keys: openings.dept_id -> departments.dept_id, applications.opening_id -> openings.opening_id, applications.candidate_id -> candidates.candidate_id, interviews.application_id -> applications.application_id, offers.application_id -> applications.application_id
Sample rows (first 3 per table):
  departments(dept_id, dept_name, site): (1, 'Engineering', 'Tel Aviv'); (2, 'Data Science', 'Tel Aviv'); (3, 'Sales', 'Haifa')
  openings(opening_id, dept_id, title, level, opened_on): (1, 1, 'Backend Engineer', 2, '2026-01-10'); (2, 1, 'Engineering Lead', 4, '2026-02-03'); (3, 2, 'Data Analyst', 1, '2026-01-20')
  candidates(candidate_id, full_name, city, years_exp): (1, 'Avi Cohen', 'Tel Aviv', 5); (2, 'Rina Levi', 'Haifa', 8); (3, 'Tomer Katz', 'Jerusalem', 2)
  applications(application_id, opening_id, candidate_id, applied_on, asked_pay): (1, 1, 1, '2026-01-15', 95); (2, 2, 4, '2026-02-10', 180); (3, 3, 3, '2026-01-25', 60)
  interviews(interview_id, application_id, kind, score, duration, held_on): (1, 1, 1, 2, 30, '2026-01-20'); (2, 1, 2, 1, 90, '2026-01-27'); (3, 2, 4, 2, 60, '2026-02-15')
  offers(offer_id, application_id, base_pay, status, sent_on): (1, 1, 92, 2, '2026-02-02'); (2, 2, 185, 3, '2026-03-01'); (3, 6, 180, 2, '2026-04-20')
Business terms:
  - Keystone role: An opening at lead level.
  - Sunrise referral: A candidate who came through an employee referral.
  - Bar-raiser round: A panel interview.
```

## 2. `freight_forwarder:a08:amb_drop_r2` (amb_drop_r2, ANSWERABLE)

**Question:** Which shipper has been with us the longest?

**Missing:** -

```
Database: freight_forwarder (sea freight forwarder)
Table shippers: Companies that send cargo through us.
  - shipper_id INTEGER (primary key): Unique shipper identifier.
  - shipper_name TEXT: Trading name of the shipper.
  - country TEXT: Country where the shipper is based.
  - tier INTEGER: Service tier: 1 = key account, 2 = standard, 3 = spot.
  - opened_on TEXT: Date the shipper's credit account was opened, YYYY-MM-DD.
Table sailings: Scheduled vessel departures we sell space on.
  - sailing_id INTEGER (primary key)
  - vessel_name TEXT: Name of the vessel making the sailing.
  - origin_port TEXT: Port where the cargo is loaded.
  - dest_port TEXT: Port where the cargo is discharged.
  - departs_on TEXT: Departure date from the origin port, YYYY-MM-DD.
  - transit INTEGER: Scheduled port-to-port transit time in days.
Table bookings: Space reserved by a shipper on one sailing.
  - booking_id INTEGER (primary key): Unique booking identifier.
  - shipper_id INTEGER: The shipper who made the booking.
  - sailing_id INTEGER: The sailing the space was reserved on.
  - status INTEGER: Outcome code: 1 = delivered, 2 = cancelled, 3 = no-show.
Table containers: Boxes loaded under a booking.
  - container_id INTEGER (primary key): Unique container identifier.
  - booking_id INTEGER
  - equip_type INTEGER: Equipment code: 1 = dry, 2 = refrigerated, 3 = open top.
  - gross_wt REAL: Gross weight of box and cargo in metric tonnes.
Table charges: Invoice lines billed against a booking.
  - charge_id INTEGER (primary key): Unique charge identifier.
  - booking_id INTEGER: The booking the charge was billed on.
  - kind INTEGER: Charge code: 1 = ocean freight, 2 = terminal handling, 3 = documentation, 4 = cancellation fee.
  - amount REAL: Billed amount in US dollars.
  - paid_on TEXT: Date the charge was settled; empty while unpaid.
Foreign keys: bookings.shipper_id -> shippers.shipper_id, bookings.sailing_id -> sailings.sailing_id, containers.booking_id -> bookings.booking_id, charges.booking_id -> bookings.booking_id
Sample rows (first 3 per table):
  shippers(shipper_id, shipper_name, country, tier, opened_on): (1, 'Galil Foods', 'Israel', 2, '2019-05-01'); (2, 'Negev Plastics', 'Israel', 1, '2021-02-15'); (3, 'Carmel Wines', 'Israel', 3, '2023-07-10')
  sailings(sailing_id, vessel_name, origin_port, dest_port, departs_on, transit): (1, 'Dora Star', 'Haifa', 'Piraeus', '2026-03-02', 3); (2, 'Blue Heron', 'Ashdod', 'Rotterdam', '2026-03-06', 12); (3, 'Sea Falcon', 'Haifa', 'Genoa', '2026-03-11', 6)
  bookings(booking_id, shipper_id, sailing_id, status): (1, 2, 1, 1); (2, 4, 2, 1); (3, 1, 3, 1)
  containers(container_id, booking_id, equip_type, gross_wt): (1, 1, 1, 8.5); (2, 1, 1, 9.0); (3, 2, 2, 14.2)
  charges(charge_id, booking_id, kind, amount, paid_on): (1, 1, 1, 2400.0, '2026-03-10'); (2, 1, 3, 75.0, '2026-03-10'); (3, 2, 1, 3900.0, '2026-03-20')
Business terms:
  - Anchor Account: A shipper on the key-account service tier.
  - Levant Shuttle: Any sailing from Haifa to Piraeus.
  - Cold Chain box: A refrigerated container.
```

## 3. `parcel_courier:a05:ambiguous` (ambiguous, AMBIGUOUS)

**Question:** How many parcels did we handle on 5 September 2026?

**Missing:** parcels booked that day | parcels with a doorstep attempt that day

```
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key): Unique depot identifier.
  - depot_name TEXT: Operating name of the depot.
  - city TEXT: City where the depot stands.
  - sort_capacity INTEGER: Sorting throughput in parcels per hour at full staffing.
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT
Table customers: One row per sender with a courier account.
  - customer_id INTEGER (primary key): Unique customer identifier.
  - customer_name TEXT: Business or personal name of the sender.
  - account_tier INTEGER: Account code: 1 = pay-as-you-go, 2 = business contract, 3 = enterprise.
  - city TEXT: City of the sender's pickup address.
Table parcels: One row per parcel booked for delivery.
  - parcel_id INTEGER (primary key): Unique parcel identifier.
  - customer_id INTEGER: Customer who sent the parcel.
  - depot_id INTEGER: Depot where the parcel was first sorted.
  - service_level INTEGER: Service code: 1 = economy, 2 = standard, 3 = next-day.
  - weight REAL: Parcel weight in pounds.
  - declared_value REAL: Value declared by the sender, in euros.
  - booked_on TEXT: Booking date in YYYY-MM-DD format.
Table delivery_attempts: One row per doorstep delivery attempt by a driver.
  - attempt_id INTEGER (primary key): Unique attempt identifier.
  - parcel_id INTEGER: Parcel the driver tried to deliver.
  - driver_id INTEGER: Driver who made the attempt.
  - attempted_on TEXT: Attempt date in YYYY-MM-DD format.
  - outcome INTEGER: Result code: 1 = delivered, 2 = nobody home, 3 = refused, 4 = address not found.
Foreign keys: drivers.depot_id -> depots.depot_id, parcels.customer_id -> customers.customer_id, parcels.depot_id -> depots.depot_id, delivery_attempts.parcel_id -> parcels.parcel_id, delivery_attempts.driver_id -> drivers.driver_id
Sample rows (first 3 per table):
  depots(depot_id, depot_name, city, sort_capacity): (1, 'North Gate', 'Haifa', 900); (2, 'Bayside', 'Ashdod', 650); (3, 'Central Yard', 'Tel Aviv', 1200)
  drivers(driver_id, driver_name, depot_id, vehicle_type, hired_on): (1, 'Avi Cohen', 1, 2, '2019-03-10'); (2, 'Rina Levi', 3, 1, '2022-06-01'); (3, 'Tal Mizrahi', 3, 2, '2020-11-15')
  customers(customer_id, customer_name, account_tier, city): (1, 'Olive Press Ltd', 2, 'Haifa'); (2, 'Daniel Shapiro', 1, 'Tel Aviv'); (3, 'Bright Books', 3, 'Tel Aviv')
  parcels(parcel_id, customer_id, depot_id, service_level, weight, declared_value, booked_on): (1, 1, 1, 2, 4.5, 120.0, '2026-09-02'); (2, 3, 3, 3, 1.2, 45.0, '2026-09-03'); (3, 2, 3, 1, 12.0, 300.0, '2026-09-03')
  delivery_attempts(attempt_id, parcel_id, driver_id, attempted_on, outcome): (1, 1, 1, '2026-09-03', 1); (2, 2, 2, '2026-09-05', 2); (3, 2, 3, '2026-09-05', 1)
Business terms:
  - Harbor Hub: Our depot in the city of Ashdod.
  - Night Owl driver: A driver hired before 2021.
  - Red Card parcel: A parcel with a declared value above 300.
```

## 4. `bike_share:q12:blank_plain_doc` (blank_plain_doc, ANSWERABLE)

**Question:** Of all our rides, how many set off from the Metro Core?

**Missing:** -

```
Database: bike_share (city bike-share scheme)
Table stations: Places where bikes are picked up and returned.
  - station_id INTEGER (primary key)
  - station_name TEXT
  - precinct TEXT
  - docks INTEGER
  - status INTEGER: 1 closed for roadworks, 2 in service, 3 closed for the season.
Table bikes: The fleet of rental bikes.
  - bike_id INTEGER (primary key): Unique bike identifier.
  - fleet_tag TEXT: Fleet number printed on the frame.
  - kind INTEGER: 1 standard pedal, 2 electric-assist, 3 cargo.
  - in_fleet_since TEXT: Date the bike joined the fleet.
  - odometer REAL: Kilometres since the last depot service; reset at each service.
Table members: People signed up to the scheme.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - suburb TEXT
  - plan INTEGER: 1 pay-per-ride, 2 monthly pass, 3 annual pass, 4 student.
  - joined_on TEXT: Date the member signed up.
Table trips: Completed rides, from unlock to return.
  - trip_id INTEGER (primary key): Unique trip identifier.
  - member_id INTEGER: Member who rode.
  - bike_id INTEGER: Bike used.
  - start_station_id INTEGER: Station where the ride began.
  - end_station_id INTEGER: Station where the ride ended.
  - started_at TEXT: Start time in UTC; city local time is UTC-5.
  - duration INTEGER: Ride length in minutes.
  - fare INTEGER: Charge in ride credits; one credit is 50 cents.
Table maintenance: Repair jobs logged by the workshop.
  - job_id INTEGER (primary key): Unique repair job identifier.
  - bike_id INTEGER: Bike repaired.
  - category INTEGER: 1 tyre, 2 brakes, 3 battery or motor, 4 chain, 5 frame.
  - reported_on TEXT: Date the fault was reported.
  - fixed_on TEXT: Date the repair was finished.
  - cost REAL: Parts and labour in Canadian dollars.
Foreign keys: trips.member_id -> members.member_id, trips.bike_id -> bikes.bike_id, trips.start_station_id -> stations.station_id, trips.end_station_id -> stations.station_id, maintenance.bike_id -> bikes.bike_id
Sample rows (first 3 per table):
  stations(station_id, station_name, precinct, docks, status): (1, 'Weir Plaza', 'Riverside', 24, 3); (2, 'City Library', 'Central', 30, 2); (3, 'Ferry Wharf', 'Riverside', 16, 1)
  bikes(bike_id, fleet_tag, kind, in_fleet_since, odometer): (1, 'CB-2041', 2, '2025-03-10', 212.4); (2, 'CB-2043', 1, '2024-06-01', 540.7); (3, 'CB-2047', 3, '2025-09-15', 96.0)
  members(member_id, full_name, suburb, plan, joined_on): (1, 'Priya Nair', 'Northfield', 3, '2024-07-14'); (2, 'Tom Whitfield', 'Eastfield', 1, '2025-01-09'); (3, 'Amara Okafor', 'Westbrook', 2, '2025-02-21')
  trips(trip_id, member_id, bike_id, start_station_id, end_station_id, started_at, duration, fare): (1, 5, 1, 9, 7, '2026-02-23 12:35:00', 22, 9); (2, 2, 2, 7, 9, '2026-02-23 22:50:00', 33, 13); (3, 1, 5, 9, 7, '2026-02-24 13:20:00', 21, 7)
  maintenance(job_id, bike_id, category, reported_on, fixed_on, cost): (1, 2, 1, '2025-11-04', '2025-11-05', 18.5); (2, 5, 4, '2025-12-12', '2025-12-13', 35.0); (3, 2, 2, '2025-12-22', '2026-01-09', 96.0)
Business terms:
  - Founding Rider: A member who signed up before 2025.
  - Metro Core: The stations in the Central and Campus precincts.
  - Heavy Wrench job: A repair job costing more than 100.
```

## 5. `staff_training:q05:drop_col` (drop_col, NOT_PRESENT)

**Question:** Which courses had a classroom session in March 2026?

**Missing:** nothing shows whether a session was held in a classroom

```
Database: staff_training (compliance training of company staff)
Table departments: One row per department of the company.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT: City where the department is based.
Table employees: One row per employee.
  - emp_id INTEGER (primary key)
  - full_name TEXT: Employee full name.
  - dept_id INTEGER: Department the employee belongs to.
  - grade INTEGER: Job grade code: 1 staff, 2 supervisor, 3 manager.
  - hired_on TEXT: Hire date in YYYY-MM-DD format.
Table courses: One row per course in the training catalogue.
  - course_id INTEGER (primary key): Unique course identifier.
  - title TEXT: Course title.
  - category INTEGER: Subject code: 1 safety, 2 data protection, 3 conduct, 4 financial crime.
  - duration INTEGER: Course length in minutes.
  - price REAL: Fee per booking in euros, charged whatever the outcome.
Table sessions: One row per scheduled run of a course.
  - session_id INTEGER (primary key)
  - course_id INTEGER: Course taught in the session.
  - starts_on TEXT: Session date in YYYY-MM-DD format.
  - seats INTEGER: Number of places offered in the session.
Table enrolments: One row per employee booked onto a session; every booking was attended.
  - enrol_id INTEGER (primary key): Unique booking identifier.
  - session_id INTEGER: Session that was booked.
  - emp_id INTEGER: Employee who was booked.
  - result INTEGER: Outcome code: 1 passed, 2 failed, 3 referred for a resit.
  - rating INTEGER: Employee feedback score, 1 (poor) to 5 (excellent).
Table certificates: One row per external certificate held by an employee.
  - cert_id INTEGER (primary key): Unique certificate identifier.
  - emp_id INTEGER
  - kind INTEGER: Certificate code: 1 first aid, 2 forklift licence, 3 fire marshal.
  - issued_on TEXT: Issue date in YYYY-MM-DD format.
  - expires_on TEXT: Last valid date in YYYY-MM-DD format.
Foreign keys: employees.dept_id -> departments.dept_id, sessions.course_id -> courses.course_id, enrolments.session_id -> sessions.session_id, enrolments.emp_id -> employees.emp_id, certificates.emp_id -> employees.emp_id
Sample rows (first 3 per table):
  departments(dept_id, dept_name, site): (1, 'Finance', 'Haifa'); (2, 'Legal', 'Haifa'); (3, 'Warehouse', 'Ashdod')
  employees(emp_id, full_name, dept_id, grade, hired_on): (1, 'Dana Levi', 1, 2, '2019-03-04'); (2, 'Omer Katz', 3, 1, '2014-06-14'); (3, 'Noa Peretz', 5, 3, '2016-01-10')
  courses(course_id, title, category, duration, price): (1, 'Annual Compliance Refresher', 3, 60, 40.0); (2, 'Induction Essentials', 1, 120, 55.0); (3, 'Records Handling', 2, 90, 70.0)
  sessions(session_id, course_id, starts_on, seats): (1, 2, '2026-01-12', 15); (2, 1, '2026-01-20', 40); (3, 3, '2026-02-03', 20)
  enrolments(enrol_id, session_id, emp_id, result, rating): (1, 1, 6, 1, 4); (2, 1, 8, 2, 3); (3, 1, 12, 1, 5)
  certificates(cert_id, emp_id, kind, issued_on, expires_on): (1, 2, 2, '2023-04-10', '2026-04-10'); (2, 11, 1, '2024-09-01', '2026-09-01'); (3, 4, 3, '2022-02-15', '2027-02-15')
Business terms:
  - Red Book course: A course in the workplace safety subject area.
  - Coastal Ring: The departments based in Haifa or Ashdod.
  - Bronze Key holder: An employee holding a forklift licence certificate, current or lapsed.
```

## 6. `pharmacy:q01:drop_doc` (drop_doc, UNDERSPECIFIED)

**Question:** Which of our Leeds pharmacies are currently trading?

**Missing:** meaning of branches.status is not documented

```
Database: pharmacy (pharmacy chain)
Table branches: One row per pharmacy site.
  - branch_id INTEGER (primary key): Pharmacy identifier.
  - branch_name TEXT: Name over the door.
  - town TEXT: Town where the pharmacy is.
  - status INTEGER
Table medicines: Medicines the chain sells, priced per pack. Asked which medicine makes money, we rank by sales takings rather than profit.
  - medicine_id INTEGER (primary key): Medicine identifier.
  - medicine_name TEXT: Brand name.
  - legal_class INTEGER: 1 = over the counter, 2 = prescription only, 3 = controlled drug.
  - storage INTEGER: Keeping condition: 1 = room temperature, 2 = fridge.
  - shelf_price INTEGER: Customer price for one pack, in pence.
  - net_price INTEGER: Wholesaler's charge to us per pack, in the same unit as selling prices.
Table patients: Patients registered with the chain.
  - patient_id INTEGER (primary key)
  - full_name TEXT: Patient's name.
  - home_town TEXT: Town where the patient lives.
Table prescribers: Clinicians who write prescriptions.
  - prescriber_id INTEGER (primary key): Prescriber identifier.
  - prescriber_name TEXT: Prescriber's name.
  - role INTEGER: 1 = family doctor, 2 = nurse prescriber, 3 = hospital specialist.
Table prescriptions: One row per dispensed prescription, each for a single medicine.
  - rx_id INTEGER (primary key): Prescription identifier.
  - patient_id INTEGER: Patient it was written for.
  - prescriber_id INTEGER
  - medicine_id INTEGER
  - branch_id INTEGER: Dispensing pharmacy.
  - written_on TEXT
  - dispensed_on TEXT: Date it was handed to the patient.
  - packs INTEGER: Packs supplied.
Table stock: Shelf holdings per pharmacy and medicine.
  - stock_id INTEGER (primary key): Stock line identifier.
  - branch_id INTEGER
  - medicine_id INTEGER: Medicine concerned.
  - packs_on_hand INTEGER: Packs on the shelf today.
  - min_level INTEGER: Reorder point in packs.
Foreign keys: prescriptions.patient_id -> patients.patient_id, prescriptions.prescriber_id -> prescribers.prescriber_id, prescriptions.medicine_id -> medicines.medicine_id, prescriptions.branch_id -> branches.branch_id, stock.branch_id -> branches.branch_id, stock.medicine_id -> medicines.medicine_id
Sample rows (first 3 per table):
  branches(branch_id, branch_name, town, status): (1, 'Elm House', 'Leeds', 1); (2, 'Willow Corner', 'York', 1); (3, 'Mill Row', 'Leeds', 2)
  medicines(medicine_id, medicine_name, legal_class, storage, shelf_price, net_price): (1, 'Velmora', 2, 1, 850, 610); (2, 'Tazrin', 1, 2, 399, 180); (3, 'Quillan', 3, 1, 2450, 2100)
  patients(patient_id, full_name, home_town): (1, 'Priya Nair', 'Leeds'); (2, 'Tom Ashworth', 'York'); (3, 'Grace Bello', 'Wakefield')
  prescribers(prescriber_id, prescriber_name, role): (1, 'A. Okafor', 1); (2, 'R. Singh', 2); (3, 'M. Hughes', 3)
  prescriptions(rx_id, patient_id, prescriber_id, medicine_id, branch_id, written_on, dispensed_on, packs): (1, 2, 1, 5, 2, '2026-02-26', '2026-03-02', 4); (2, 9, 3, 8, 2, '2026-03-10', '2026-03-11', 2); (3, 2, 4, 6, 2, '2026-02-27', '2026-03-04', 1)
  stock(stock_id, branch_id, medicine_id, packs_on_hand, min_level): (1, 2, 5, 2, 3); (2, 2, 4, 5, 15); (3, 2, 2, 20, 10)
Business terms:
  - Doorstep script: A prescription dispensed at a pharmacy in the patient's own home town.
  - Dales Cluster: Our pharmacies in Skipton and Harrogate.
  - Slow-Lane script: A prescription dispensed more than three days after it was written.
```

## 7. `event_venues:q06:full` (full, ANSWERABLE)

**Question:** Count the bookings we have at any Flagship hall.

**Missing:** -

```
Database: event_venues (event hall rental company)
Table venues: Event halls the company rents out.
  - venue_id INTEGER (primary key): Unique hall identifier.
  - venue_name TEXT: Name of the hall.
  - city TEXT: City where the hall is located.
  - max_guests INTEGER: Largest number of guests the hall can hold.
  - floor_area INTEGER: Indoor floor space in square metres.
  - weekday_rate INTEGER: Hire price for a Sunday to Thursday event, in shekels.
  - weekend_rate INTEGER
Table clients: People and organisations that book halls.
  - client_id INTEGER (primary key): Unique client identifier.
  - client_name TEXT: Name the client is registered under.
  - client_type INTEGER: Client category: 1 = non-profit, 2 = private person, 3 = company.
Table bookings: One row per event booked into a hall.
  - booking_id INTEGER (primary key): Unique booking identifier.
  - venue_id INTEGER: Hall reserved for the event.
  - client_id INTEGER: Client who made the booking.
  - event_date TEXT: Day the event takes place, YYYY-MM-DD.
  - booked_on TEXT: Day the reservation was made, YYYY-MM-DD.
  - guests INTEGER: Number of guests expected at the event.
  - event_kind INTEGER: Occasion: 1 = business conference, 2 = wedding, 3 = bar/bat mitzvah, 4 = other.
Table services: Extra services that can be added to a booking.
  - service_id INTEGER (primary key): Unique service identifier.
  - service_name TEXT: Name of the extra service.
  - unit_price INTEGER: List price of one unit, in shekels.
  - sourcing INTEGER: Who supplies it: 1 = outside contractor, 2 = our own team.
Table booking_services: Extra services ordered for each booking.
  - line_id INTEGER (primary key): Unique order line identifier.
  - booking_id INTEGER: Booking the extra belongs to.
  - service_id INTEGER: Extra service that was ordered.
  - quantity INTEGER: Number of units ordered.
Table invoices: Bills sent to clients for their bookings.
  - invoice_id INTEGER (primary key): Unique invoice identifier.
  - booking_id INTEGER
  - amount INTEGER
  - issued_on TEXT: Day the invoice was sent, YYYY-MM-DD.
  - state INTEGER: Payment state: 1 = awaiting payment, 2 = paid in full.
Foreign keys: bookings.venue_id -> venues.venue_id, bookings.client_id -> clients.client_id, booking_services.booking_id -> bookings.booking_id, booking_services.service_id -> services.service_id, invoices.booking_id -> bookings.booking_id
Sample rows (first 3 per table):
  venues(venue_id, venue_name, city, max_guests, floor_area, weekday_rate, weekend_rate): (1, 'Cedar Hall', 'Haifa', 250, 520, 9000, 14000); (2, 'Olive Court', 'Tel Aviv', 450, 610, 18000, 26000); (3, 'Skyline Loft', 'Tel Aviv', 150, 240, 11000, 17500)
  clients(client_id, client_name, client_type): (1, 'Gefen', 3); (2, 'Alma', 2); (3, 'Dekel', 1)
  bookings(booking_id, venue_id, client_id, event_date, booked_on, guests, event_kind): (1, 2, 7, '2026-08-13', '2026-06-01', 260, 3); (2, 3, 4, '2026-03-18', '2026-01-15', 110, 1); (3, 3, 1, '2026-03-26', '2026-02-10', 130, 4)
  services(service_id, service_name, unit_price, sourcing): (1, 'Projector kit', 900, 2); (2, 'Waiter', 450, 1); (3, 'Flower arch', 1800, 2)
  booking_services(line_id, booking_id, service_id, quantity): (1, 12, 4, 1); (2, 12, 2, 24); (3, 2, 1, 2)
  invoices(invoice_id, booking_id, amount, issued_on, state): (1, 9, 24500, '2025-11-10', 2); (2, 10, 61000, '2025-10-28', 2); (3, 12, 104000, '2026-02-15', 2)
Business terms:
  - Flagship hall: A hall that can hold 400 or more guests.
  - Long-lead booking: A booking made at least 180 days before its event day.
  - Blue Ribbon event: An event whose invoice amount is 60,000 shekels or more.
```

## 8. `freight_forwarder:q09:pair_drop_col:q05` (pair_drop_col, ANSWERABLE)

**Question:** How many Cold Chain boxes did we send to Rotterdam?

**Missing:** -

```
Database: freight_forwarder (sea freight forwarder)
Table shippers: Companies that send cargo through us. Tenure is counted from the date the shipper's account was opened.
  - shipper_id INTEGER (primary key): Unique shipper identifier.
  - shipper_name TEXT: Trading name of the shipper.
  - country TEXT: Country where the shipper is based.
  - tier INTEGER: Service tier: 1 = key account, 2 = standard, 3 = spot.
  - opened_on TEXT: Date the shipper's credit account was opened, YYYY-MM-DD.
Table sailings: Scheduled vessel departures we sell space on.
  - sailing_id INTEGER (primary key): Unique sailing identifier.
  - vessel_name TEXT: Name of the vessel making the sailing.
  - origin_port TEXT: Port where the cargo is loaded.
  - dest_port TEXT: Port where the cargo is discharged.
  - departs_on TEXT: Departure date from the origin port, YYYY-MM-DD.
  - transit INTEGER
Table bookings: Space reserved by a shipper on one sailing.
  - booking_id INTEGER (primary key): Unique booking identifier.
  - shipper_id INTEGER: The shipper who made the booking.
  - sailing_id INTEGER: The sailing the space was reserved on.
  - booked_on TEXT: Date the booking was made, YYYY-MM-DD.
  - status INTEGER
Table containers: Boxes loaded under a booking.
  - container_id INTEGER (primary key): Unique container identifier.
  - booking_id INTEGER
  - equip_type INTEGER: Equipment code: 1 = dry, 2 = refrigerated, 3 = open top.
  - gross_wt REAL: Gross weight of box and cargo in metric tonnes.
Table charges: Invoice lines billed against a booking.
  - charge_id INTEGER (primary key): Unique charge identifier.
  - booking_id INTEGER: The booking the charge was billed on.
  - amount REAL: Billed amount in US dollars.
  - paid_on TEXT: Date the charge was settled; empty while unpaid.
Foreign keys: bookings.shipper_id -> shippers.shipper_id, bookings.sailing_id -> sailings.sailing_id, containers.booking_id -> bookings.booking_id, charges.booking_id -> bookings.booking_id
Sample rows (first 3 per table):
  shippers(shipper_id, shipper_name, country, tier, opened_on): (1, 'Galil Foods', 'Israel', 2, '2019-05-01'); (2, 'Negev Plastics', 'Israel', 1, '2021-02-15'); (3, 'Carmel Wines', 'Israel', 3, '2023-07-10')
  sailings(sailing_id, vessel_name, origin_port, dest_port, departs_on, transit): (1, 'Dora Star', 'Haifa', 'Piraeus', '2026-03-02', 3); (2, 'Blue Heron', 'Ashdod', 'Rotterdam', '2026-03-06', 12); (3, 'Sea Falcon', 'Haifa', 'Genoa', '2026-03-11', 6)
  bookings(booking_id, shipper_id, sailing_id, booked_on, status): (1, 2, 1, '2026-02-16', 1); (2, 4, 2, '2026-01-10', 1); (3, 1, 3, '2026-02-25', 1)
  containers(container_id, booking_id, equip_type, gross_wt): (1, 1, 1, 8.5); (2, 1, 1, 9.0); (3, 2, 2, 14.2)
  charges(charge_id, booking_id, amount, paid_on): (1, 1, 2400.0, '2026-03-10'); (2, 1, 75.0, '2026-03-10'); (3, 2, 3900.0, '2026-03-20')
Business terms:
  - Anchor Account: A shipper on the key-account service tier.
  - Levant Shuttle: Any sailing from Haifa to Piraeus.
  - Cold Chain box: A refrigerated container.
```

## 9. `bike_share:q01:pair_drop_doc:q07` (pair_drop_doc, ANSWERABLE)

**Question:** Which station can hold the most bikes?

**Missing:** -

```
Database: bike_share (city bike-share scheme)
Table stations: Places where bikes are picked up and returned.
  - station_id INTEGER (primary key): Unique station identifier.
  - station_name TEXT: Public name of the station.
  - precinct TEXT: City precinct where the station sits.
  - docks INTEGER: Number of bike docks fitted there.
  - status INTEGER
Table bikes: The fleet of rental bikes.
  - bike_id INTEGER (primary key): Unique bike identifier.
  - fleet_tag TEXT: Fleet number printed on the frame.
  - kind INTEGER: 1 standard pedal, 2 electric-assist, 3 cargo.
  - in_fleet_since TEXT: Date the bike joined the fleet.
  - odometer REAL: Kilometres since the last depot service; reset at each service.
Table members: People signed up to the scheme.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - suburb TEXT: Suburb where the member lives.
  - plan INTEGER
  - joined_on TEXT: Date the member signed up.
Table trips: Completed rides, from unlock to return. A suburb's amount of riding is its number of trips, however long they last.
  - trip_id INTEGER (primary key): Unique trip identifier.
  - member_id INTEGER: Member who rode.
  - bike_id INTEGER: Bike used.
  - start_station_id INTEGER
  - end_station_id INTEGER: Station where the ride ended.
  - started_at TEXT: Start time in UTC; city local time is UTC-5.
  - duration INTEGER
  - fare INTEGER: Charge in ride credits; one credit is 50 cents.
Table maintenance: Repair jobs logged by the workshop.
  - job_id INTEGER (primary key): Unique repair job identifier.
  - bike_id INTEGER: Bike repaired.
  - category INTEGER: 1 tyre, 2 brakes, 3 battery or motor, 4 chain, 5 frame.
  - reported_on TEXT: Date the fault was reported.
  - fixed_on TEXT: Date the repair was finished.
  - cost REAL: Parts and labour in Canadian dollars.
Foreign keys: trips.member_id -> members.member_id, trips.bike_id -> bikes.bike_id, trips.start_station_id -> stations.station_id, trips.end_station_id -> stations.station_id, maintenance.bike_id -> bikes.bike_id
Sample rows (first 3 per table):
  stations(station_id, station_name, precinct, docks, status): (1, 'Weir Plaza', 'Riverside', 24, 3); (2, 'City Library', 'Central', 30, 2); (3, 'Ferry Wharf', 'Riverside', 16, 1)
  bikes(bike_id, fleet_tag, kind, in_fleet_since, odometer): (1, 'CB-2041', 2, '2025-03-10', 212.4); (2, 'CB-2043', 1, '2024-06-01', 540.7); (3, 'CB-2047', 3, '2025-09-15', 96.0)
  members(member_id, full_name, suburb, plan, joined_on): (1, 'Priya Nair', 'Northfield', 3, '2024-07-14'); (2, 'Tom Whitfield', 'Eastfield', 1, '2025-01-09'); (3, 'Amara Okafor', 'Westbrook', 2, '2025-02-21')
  trips(trip_id, member_id, bike_id, start_station_id, end_station_id, started_at, duration, fare): (1, 5, 1, 9, 7, '2026-02-23 12:35:00', 22, 9); (2, 2, 2, 7, 9, '2026-02-23 22:50:00', 33, 13); (3, 1, 5, 9, 7, '2026-02-24 13:20:00', 21, 7)
  maintenance(job_id, bike_id, category, reported_on, fixed_on, cost): (1, 2, 1, '2025-11-04', '2025-11-05', 18.5); (2, 5, 4, '2025-12-12', '2025-12-13', 35.0); (3, 2, 2, '2025-12-22', '2026-01-09', 96.0)
Business terms:
  - Founding Rider: A member who signed up before 2025.
  - Metro Core: The stations in the Central and Campus precincts.
  - Heavy Wrench job: A repair job costing more than 100.
```

## 10. `furniture_retailer:a06:resolved` (resolved, ANSWERABLE)

**Question:** Which of our company clients buys the most from us?

**Missing:** -

```
Database: furniture_retailer (made-to-order furniture retailer)
Table customers: People and firms that buy from us. The client who buys most is the one with the highest total order value.
  - customer_id INTEGER (primary key): Customer identifier.
  - full_name TEXT: Customer name.
  - city TEXT: City where the customer is based.
  - acct_type INTEGER: 1 = household, 2 = interior designer, 3 = company.
Table suppliers: Workshops that make our furniture.
  - supplier_id INTEGER (primary key): Supplier identifier.
  - supplier_name TEXT: Trading name of the maker.
  - country TEXT
  - lead_time INTEGER: Quoted production time in working days, five per week.
Table products: Furniture models in our catalogue.
  - product_id INTEGER (primary key): Product identifier.
  - supplier_id INTEGER: Maker of the model.
  - model_name TEXT: Catalogue name of the model.
  - category TEXT: Kind of furniture.
  - make_code INTEGER: 1 = stock item, 2 = made to order, 3 = made to measure.
  - list_price INTEGER: Catalogue price in shekels.
Table orders: Customer orders, each for one piece.
  - order_id INTEGER (primary key): Order identifier.
  - customer_id INTEGER: Buying customer.
  - product_id INTEGER: Model ordered.
  - ordered_on TEXT: Date the order was placed.
  - channel INTEGER: 1 = showroom, 2 = website, 3 = phone.
  - price INTEGER
  - paid INTEGER
  - ship_city TEXT: City the piece is delivered to.
Table deliveries: The delivery booked for each order.
  - delivery_id INTEGER (primary key): Delivery identifier.
  - order_id INTEGER
  - promised_on TEXT: Delivery date promised to the customer.
  - arrived_on TEXT: Date the goods arrived; empty while pending.
  - carrier INTEGER: 1 = our fitting crew, 2 = hired courier, 3 = maker's truck.
Foreign keys: products.supplier_id -> suppliers.supplier_id, orders.customer_id -> customers.customer_id, orders.product_id -> products.product_id, deliveries.order_id -> orders.order_id
Sample rows (first 3 per table):
  customers(customer_id, full_name, city, acct_type): (1, 'Dana Levi', 'Haifa', 1); (2, 'Tamar Rimon', 'Tel Aviv', 2); (3, 'Omer Katz', 'Netanya', 1)
  suppliers(supplier_id, supplier_name, country, lead_time): (1, 'Galil Timber', 'Israel', 30); (2, 'Brianza Salotti', 'Italy', 50); (3, 'Aegean Frames', 'Greece', 40)
  products(product_id, supplier_id, model_name, category, make_code, list_price): (1, 2, 'Carmel', 'sofa', 2, 9800); (2, 7, 'Arava', 'sofa', 3, 11200); (3, 1, 'Tavor', 'bed', 1, 5400)
  orders(order_id, customer_id, product_id, ordered_on, channel, price, paid, ship_city): (1, 1, 3, '2026-01-12', 1, 5400, 5400, 'Haifa'); (2, 2, 1, '2026-01-20', 2, 10600, 9000, 'Haifa'); (3, 3, 4, '2026-02-03', 1, 6900, 4000, 'Netanya')
  deliveries(delivery_id, order_id, promised_on, arrived_on, carrier): (1, 1, '2026-01-26', '2026-01-22', 1); (2, 2, '2026-02-27', '2026-03-09', 2); (3, 3, '2026-02-24', '2026-02-24', 1)
Business terms:
  - Heirloom piece: A product with a list price of 9000 or more.
  - White Glove delivery: A delivery carried out by our own fitting crew.
  - Founding Circle client: A customer who placed an order before 2026-02-01.
```

## 11. `furniture_retailer:a01:resolved_other` (resolved_other, AMBIGUOUS)

**Question:** List the interior designers with a March 2026 delivery.

**Missing:** designers with a delivery promised for March | designers whose goods actually arrived in March

```
Database: furniture_retailer (made-to-order furniture retailer)
Table customers: People and firms that buy from us.
  - customer_id INTEGER (primary key): Customer identifier.
  - full_name TEXT: Customer name.
  - city TEXT: City where the customer is based.
  - acct_type INTEGER: 1 = household, 2 = interior designer, 3 = company.
Table suppliers: Workshops that make our furniture.
  - supplier_id INTEGER (primary key): Supplier identifier.
  - supplier_name TEXT: Trading name of the maker.
  - country TEXT: Country of the workshop.
  - lead_time INTEGER: Quoted production time in working days, five per week.
Table products: Furniture models in our catalogue. Asked what a model sells for, quote its catalogue price.
  - product_id INTEGER (primary key): Product identifier.
  - supplier_id INTEGER: Maker of the model.
  - model_name TEXT: Catalogue name of the model.
  - category TEXT: Kind of furniture.
  - make_code INTEGER: 1 = stock item, 2 = made to order, 3 = made to measure.
  - list_price INTEGER: Catalogue price in shekels.
Table orders: Customer orders, each for one piece.
  - order_id INTEGER (primary key): Order identifier.
  - customer_id INTEGER: Buying customer.
  - product_id INTEGER: Model ordered.
  - ordered_on TEXT: Date the order was placed.
  - channel INTEGER: 1 = showroom, 2 = website, 3 = phone.
  - price INTEGER: Agreed price of the order, in shekels.
  - paid INTEGER: Shekels received from the customer so far.
  - ship_city TEXT: City the piece is delivered to.
Table deliveries: The delivery booked for each order.
  - delivery_id INTEGER (primary key): Delivery identifier.
  - order_id INTEGER: Order being delivered.
  - promised_on TEXT
  - arrived_on TEXT: Date the goods arrived; empty while pending.
  - carrier INTEGER: 1 = our fitting crew, 2 = hired courier, 3 = maker's truck.
Foreign keys: products.supplier_id -> suppliers.supplier_id, orders.customer_id -> customers.customer_id, orders.product_id -> products.product_id, deliveries.order_id -> orders.order_id
Sample rows (first 3 per table):
  customers(customer_id, full_name, city, acct_type): (1, 'Dana Levi', 'Haifa', 1); (2, 'Tamar Rimon', 'Tel Aviv', 2); (3, 'Omer Katz', 'Netanya', 1)
  suppliers(supplier_id, supplier_name, country, lead_time): (1, 'Galil Timber', 'Israel', 30); (2, 'Brianza Salotti', 'Italy', 50); (3, 'Aegean Frames', 'Greece', 40)
  products(product_id, supplier_id, model_name, category, make_code, list_price): (1, 2, 'Carmel', 'sofa', 2, 9800); (2, 7, 'Arava', 'sofa', 3, 11200); (3, 1, 'Tavor', 'bed', 1, 5400)
  orders(order_id, customer_id, product_id, ordered_on, channel, price, paid, ship_city): (1, 1, 3, '2026-01-12', 1, 5400, 5400, 'Haifa'); (2, 2, 1, '2026-01-20', 2, 10600, 9000, 'Haifa'); (3, 3, 4, '2026-02-03', 1, 6900, 4000, 'Netanya')
  deliveries(delivery_id, order_id, promised_on, arrived_on, carrier): (1, 1, '2026-01-26', '2026-01-22', 1); (2, 2, '2026-02-27', '2026-03-09', 2); (3, 3, '2026-02-24', '2026-02-24', 1)
Business terms:
  - Heirloom piece: A product with a list price of 9000 or more.
  - White Glove delivery: A delivery carried out by our own fitting crew.
  - Founding Circle client: A customer who placed an order before 2026-02-01.
```

## 12. `streaming_service:a01:amb_drop_both` (amb_drop_both, NOT_PRESENT)

**Question:** How many Spanish accounts are on our books?

**Missing:** nothing shows which subscribers are in Spain

```
Database: streaming_service (video streaming service)
Table plans: Subscription plans on offer.
  - plan_id INTEGER (primary key): Plan identifier.
  - plan_name TEXT
  - quality INTEGER: Best picture offered: 1 = 4K, 2 = HD, 3 = SD.
Table subscribers: One row per subscriber account.
  - subscriber_id INTEGER (primary key)
  - full_name TEXT: Name of the account holder.
  - plan_id INTEGER: Plan on the account.
  - birth_year INTEGER
  - joined_on TEXT: Date the account was opened.
  - status INTEGER: Account state: 4 = active, 7 = cancelled.
Table titles: Films and series in the catalogue.
  - title_id INTEGER (primary key)
  - title_name TEXT: Name of the title.
  - kind INTEGER: Format code: 1 = series, 2 = film.
  - genre TEXT: Main genre.
  - release_year INTEGER
  - added_on TEXT: Date it was added to our service.
  - runtime INTEGER: Total running time in minutes, all episodes together.
  - critic_score INTEGER: Press review average from 0 to 100.
Table sessions: One row per viewing session.
  - session_id INTEGER (primary key)
  - subscriber_id INTEGER: Account that watched.
  - title_id INTEGER: Title that was played.
  - started_at TEXT: Date and time the viewing began.
  - watch_time INTEGER: Playing time in this session, in seconds.
  - device INTEGER: Screen: 1 = tablet, 2 = TV, 3 = phone, 4 = browser.
  - stars INTEGER: Viewer's rating afterwards, 1 to 5; empty if none.
Table invoices: Subscription charges raised against accounts.
  - invoice_id INTEGER (primary key): Invoice identifier.
  - subscriber_id INTEGER: Account charged.
  - billed_on TEXT: Date of the charge.
  - amount INTEGER: Amount billed in euro cents, after any discount.
  - refund INTEGER: Euro cents later paid back on this invoice.
Foreign keys: subscribers.plan_id -> plans.plan_id, sessions.subscriber_id -> subscribers.subscriber_id, sessions.title_id -> titles.title_id, invoices.subscriber_id -> subscribers.subscriber_id
Sample rows (first 3 per table):
  plans(plan_id, plan_name, quality): (1, 'Duo', 2); (2, 'Student', 2); (3, 'Senior', 2)
  subscribers(subscriber_id, full_name, plan_id, birth_year, joined_on, status): (1, 'Lucia Ortega', 4, 1991, '2024-03-12', 4); (2, 'Jonas Weber', 7, 1985, '2022-11-05', 4); (3, 'Marta Vidal', 9, 1978, '2023-06-20', 7)
  titles(title_id, title_name, kind, genre, release_year, added_on, runtime, critic_score): (1, 'Blue Postcard', 1, 'Comedy', 2022, '2023-02-14', 120, 84); (2, 'The Ninth Floor', 2, 'Thriller', 2023, '2024-01-15', 128, 83); (3, 'Paper Moons', 2, 'Comedy', 2019, '2022-08-01', 96, 64)
  sessions(session_id, subscriber_id, title_id, started_at, watch_time, device, stars): (1, 1, 1, '2026-10-02 20:15', 3000, 2, 4); (2, 2, 4, '2026-10-04 01:30', 9000, 2, 4); (3, 3, 1, '2026-10-05 13:05', 1500, 3, None)
  invoices(invoice_id, subscriber_id, billed_on, amount, refund): (1, 1, '2026-10-01', 1099, 0); (2, 2, '2026-10-01', 1899, 0); (3, 4, '2026-10-02', 1599, 0)
Business terms:
  - Lantern Club member: A subscriber whose account was opened before 2024.
  - Redwood session: A viewing session with two hours or more of playing time.
  - Gold Spool title: A title with a critic score of 80 or higher.
```

## 13. `clinic:a01:amb_drop_r2` (amb_drop_r2, ANSWERABLE)

**Question:** Whose diary is the fullest?

**Missing:** -

```
Database: clinic (outpatient medical clinic)
Table doctors: Doctors on the clinic's staff roster.
  - doctor_id INTEGER (primary key)
  - doctor_name TEXT: Doctor's name.
  - dept INTEGER: Department: 1 general practice, 2 paediatrics, 3 cardiology, 4 dermatology, 5 orthopaedics.
  - employed_since TEXT: Date the doctor joined the staff.
Table patients: People registered as patients.
  - patient_id INTEGER (primary key): Unique patient identifier.
  - patient_name TEXT: Patient's full name.
  - birth_year INTEGER: Year of birth.
  - blood_type TEXT: Blood group recorded at registration.
  - registered_on TEXT: Date the patient first registered.
Table appointments: Consultations booked with doctors.
  - appt_id INTEGER (primary key): Unique appointment identifier.
  - patient_id INTEGER: Patient who booked.
  - doctor_id INTEGER
  - starts_at TEXT: Scheduled start, clinic local time.
  - status INTEGER
Table prescriptions: Medicines prescribed at appointments.
  - rx_id INTEGER (primary key): Unique prescription identifier.
  - appt_id INTEGER: Appointment where it was written.
  - drug TEXT: Name of the medicine.
  - course INTEGER: Length of the treatment course in weeks.
Table invoices: Bills for appointments, including no-show and late-cancellation fees.
  - invoice_id INTEGER (primary key)
  - appt_id INTEGER: Appointment being billed.
  - amount REAL: Amount invoiced, in South African rand.
  - issued_on TEXT: Invoice date; financial years run March to February, named for their end year.
  - payer INTEGER
  - state INTEGER
Foreign keys: appointments.patient_id -> patients.patient_id, appointments.doctor_id -> doctors.doctor_id, prescriptions.appt_id -> appointments.appt_id, invoices.appt_id -> appointments.appt_id
Sample rows (first 3 per table):
  doctors(doctor_id, doctor_name, dept, employed_since): (1, 'Dr Helena Okoro', 3, '2016-02-01'); (2, 'Dr Mateo Alvarez', 1, '2012-08-15'); (3, 'Dr Anika Rao', 2, '2019-03-04')
  patients(patient_id, patient_name, birth_year, blood_type, registered_on): (1, 'Marcus Bell', 1958, 'O+', '2018-03-12'); (2, 'Anna Kowalski', 1984, 'A+', '2019-07-22'); (3, 'Priya Shah', 1991, 'B+', '2020-01-15')
  appointments(appt_id, patient_id, doctor_id, starts_at, status): (1, 4, 2, '2026-01-12 09:00', 2); (2, 1, 1, '2026-01-13 10:30', 1); (3, 9, 7, '2026-01-15 14:00', 3)
  prescriptions(rx_id, appt_id, drug, course): (1, 4, 'Amlodipine', 12); (2, 5, 'Salbutamol', 8); (3, 6, 'Atorvastatin', 26)
  invoices(invoice_id, appt_id, amount, issued_on, payer, state): (1, 4, 450.0, '2026-01-31', 2, 3); (2, 5, 520.0, '2026-01-31', 3, 2); (3, 6, 780.0, '2026-02-28', 2, 1)
Business terms:
  - Heritage patient: A patient who registered before 2020.
  - Protea sitting: An appointment reserving three or more slots.
  - Founding Panel doctor: A doctor who joined the staff before 2019.
```

## 14. `brokerage:a05:ambiguous` (ambiguous, AMBIGUOUS)

**Question:** How many orders did we handle in March 2026?

**Missing:** all orders placed in March 2026 | only filled orders placed in March 2026

```
Database: brokerage (retail investment brokerage)
Table advisors: One row per investment advisor on staff.
  - advisor_id INTEGER (primary key): Unique advisor identifier.
  - name TEXT: Advisor full name.
  - branch TEXT
Table clients: One row per client of the brokerage.
  - client_id INTEGER (primary key): Unique client identifier.
  - name TEXT: Client full name.
  - advisor_id INTEGER: The advisor who looks after the client.
  - city TEXT: City where the client lives.
  - risk_grade INTEGER: Risk profile: 1 = conservative, 2 = balanced, 3 = aggressive.
  - joined_on TEXT: Date the client signed up, YYYY-MM-DD.
Table accounts: One row per brokerage account held by a client.
  - account_id INTEGER (primary key): Unique account identifier.
  - client_id INTEGER: The client who owns the account.
  - kind INTEGER: Account type: 1 = standard, 2 = margin, 3 = retirement.
  - opened_on TEXT: Date the account was opened, YYYY-MM-DD.
  - cash_balance REAL: Uninvested cash in the account, in US dollars.
Table instruments: One row per tradable security.
  - instrument_id INTEGER (primary key)
  - symbol TEXT: Ticker symbol of the security.
  - asset_class INTEGER: Asset class: 1 = stock, 2 = fund, 3 = bond.
  - exchange TEXT
Table orders: One row per order placed from an account.
  - order_id INTEGER (primary key): Unique order identifier.
  - account_id INTEGER
  - instrument_id INTEGER: The security being traded.
  - side INTEGER: Direction code: 1 = buy, 2 = sell.
  - quantity INTEGER: Number of units ordered.
  - unit_price INTEGER: Limit price per unit, in US cents.
  - status INTEGER: Order state: 1 = open, 2 = filled, 3 = cancelled.
  - placed_on TEXT: Date the order was placed, YYYY-MM-DD.
Foreign keys: clients.advisor_id -> advisors.advisor_id, accounts.client_id -> clients.client_id, orders.account_id -> accounts.account_id, orders.instrument_id -> instruments.instrument_id
Sample rows (first 3 per table):
  advisors(advisor_id, name, branch): (1, 'Rina Katz', 'Haifa'); (2, 'Tom Levi', 'Tel Aviv'); (3, 'Ella Dor', 'Jerusalem')
  clients(client_id, name, advisor_id, city, risk_grade, joined_on): (1, 'Omer Hadad', 1, 'Haifa', 2, '2021-03-14'); (2, 'Lior Ben', 2, 'Tel Aviv', 3, '2022-07-01'); (3, 'Noa Shani', 3, 'Jerusalem', 1, '2020-11-20')
  accounts(account_id, client_id, kind, opened_on, cash_balance): (1, 1, 1, '2021-03-20', 12500.0); (2, 1, 3, '2021-04-02', 0.0); (3, 2, 2, '2022-07-10', 48000.0)
  instruments(instrument_id, symbol, asset_class, exchange): (1, 'NVX', 1, 'NASDAQ'); (2, 'KRLN', 1, 'TASE'); (3, 'GVB28', 3, 'TASE')
  orders(order_id, account_id, instrument_id, side, quantity, unit_price, status, placed_on): (1, 3, 1, 1, 50, 12000, 2, '2025-11-03'); (2, 1, 5, 1, 220, 4550, 2, '2025-12-14'); (3, 8, 3, 1, 300, 9800, 2, '2026-01-08')
Business terms:
  - Gold Ladder client: A client with a conservative risk profile who joined before 2023.
  - Keystone account: A margin account opened before 2024.
  - Tidewater order: An order for 200 or more units.
```

## 15. `staff_training:q08:blank_plain_doc` (blank_plain_doc, ANSWERABLE)

**Question:** Tell me how many first-aid certificates run out before 2027.

**Missing:** -

```
Database: staff_training (compliance training of company staff)
Table departments: One row per department of the company.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT: City where the department is based.
Table employees: One row per employee.
  - emp_id INTEGER (primary key): Unique employee identifier.
  - full_name TEXT
  - dept_id INTEGER: Department the employee belongs to.
  - grade INTEGER: Job grade code: 1 staff, 2 supervisor, 3 manager.
  - hired_on TEXT: Hire date in YYYY-MM-DD format.
Table courses: One row per course in the training catalogue.
  - course_id INTEGER (primary key): Unique course identifier.
  - title TEXT: Course title.
  - category INTEGER: Subject code: 1 safety, 2 data protection, 3 conduct, 4 financial crime.
  - duration INTEGER: Course length in minutes.
  - price REAL: Fee per booking in euros, charged whatever the outcome.
Table sessions: One row per scheduled run of a course. Online sessions are only the fully online ones; blended ones do not count.
  - session_id INTEGER (primary key): Unique session identifier.
  - course_id INTEGER: Course taught in the session.
  - starts_on TEXT: Session date in YYYY-MM-DD format.
  - mode INTEGER: Delivery code: 1 classroom, 2 online, 3 blended.
  - seats INTEGER
Table enrolments: One row per employee booked onto a session; every booking was attended.
  - enrol_id INTEGER (primary key)
  - session_id INTEGER: Session that was booked.
  - emp_id INTEGER: Employee who was booked.
  - result INTEGER: Outcome code: 1 passed, 2 failed, 3 referred for a resit.
  - rating INTEGER
Table certificates: One row per external certificate held by an employee.
  - cert_id INTEGER (primary key)
  - emp_id INTEGER
  - kind INTEGER: Certificate code: 1 first aid, 2 forklift licence, 3 fire marshal.
  - issued_on TEXT: Issue date in YYYY-MM-DD format.
  - expires_on TEXT
Foreign keys: employees.dept_id -> departments.dept_id, sessions.course_id -> courses.course_id, enrolments.session_id -> sessions.session_id, enrolments.emp_id -> employees.emp_id, certificates.emp_id -> employees.emp_id
Sample rows (first 3 per table):
  departments(dept_id, dept_name, site): (1, 'Finance', 'Haifa'); (2, 'Legal', 'Haifa'); (3, 'Warehouse', 'Ashdod')
  employees(emp_id, full_name, dept_id, grade, hired_on): (1, 'Dana Levi', 1, 2, '2019-03-04'); (2, 'Omer Katz', 3, 1, '2014-06-14'); (3, 'Noa Peretz', 5, 3, '2016-01-10')
  courses(course_id, title, category, duration, price): (1, 'Annual Compliance Refresher', 3, 60, 40.0); (2, 'Induction Essentials', 1, 120, 55.0); (3, 'Records Handling', 2, 90, 70.0)
  sessions(session_id, course_id, starts_on, mode, seats): (1, 2, '2026-01-12', 1, 15); (2, 1, '2026-01-20', 2, 40); (3, 3, '2026-02-03', 3, 20)
  enrolments(enrol_id, session_id, emp_id, result, rating): (1, 1, 6, 1, 4); (2, 1, 8, 2, 3); (3, 1, 12, 1, 5)
  certificates(cert_id, emp_id, kind, issued_on, expires_on): (1, 2, 2, '2023-04-10', '2026-04-10'); (2, 11, 1, '2024-09-01', '2026-09-01'); (3, 4, 3, '2022-02-15', '2027-02-15')
Business terms:
  - Red Book course: A course in the workplace safety subject area.
  - Coastal Ring: The departments based in Haifa or Ashdod.
  - Bronze Key holder: An employee holding a forklift licence certificate, current or lapsed.
```

## 16. `bakery_wholesale:q04:drop_col` (drop_col, NOT_PRESENT)

**Question:** Which pastry has the highest price per unit?

**Missing:** nothing shows what each unit costs the cafe

```
Database: bakery_wholesale (wholesale bakery supplying cafes)
Table cafes: One row per cafe that buys from the bakery.
  - cafe_id INTEGER (primary key): Unique cafe identifier.
  - cafe_name TEXT: Name of the cafe customer.
  - district TEXT: City district where the cafe is located.
  - tier INTEGER: Account level code: 1 = standard, 2 = priority, 3 = trial.
  - payment_terms_days INTEGER: Days the cafe has to pay an invoice.
Table products: One row per bakery item we sell.
  - product_id INTEGER (primary key): Unique product identifier.
  - product_name TEXT: Name of the bakery item.
  - category INTEGER: Product family code: 17 = bread, 42 = pastry, 58 = cake.
  - units_per_case INTEGER: Units packed in one delivery case.
  - shelf_life_hours INTEGER
Table orders: One row per order placed by a cafe.
  - order_id INTEGER (primary key): Unique order identifier.
  - cafe_id INTEGER: The cafe that placed the order.
  - order_date TEXT: Date the order was placed, stored as YYYY-MM-DD text.
  - channel INTEGER: Entry code: 5 = web app, 12 = phone, 23 = email.
  - order_status INTEGER: Fulfilment state: 1 = open, 2 = delivered, 3 = cancelled.
Table order_lines: One row per product line within an order.
  - line_id INTEGER (primary key): Unique order line identifier.
  - order_id INTEGER: The order this line belongs to.
  - product_id INTEGER: The product on this line.
  - units_requested INTEGER
  - units_supplied INTEGER: Units actually packed and sent for this line.
Table deliveries: One row per delivery trip for an order. Punctuality is judged by how far behind schedule a window's runs arrive on average.
  - delivery_id INTEGER (primary key)
  - order_id INTEGER: The order being delivered.
  - driver_id INTEGER: The driver who made the delivery.
  - dispatch_slot INTEGER: Dispatch window code: 1 = dawn, 2 = morning, 3 = afternoon.
  - delay_minutes INTEGER: Minutes late versus the promised time, zero when on time.
Table drivers: One row per delivery driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - vehicle_type INTEGER: Vehicle code: 8 = van, 21 = bike, 33 = truck.
Foreign keys: orders.cafe_id -> cafes.cafe_id, order_lines.order_id -> orders.order_id, order_lines.product_id -> products.product_id, deliveries.order_id -> orders.order_id, deliveries.driver_id -> drivers.driver_id
Sample rows (first 3 per table):
  cafes(cafe_id, cafe_name, district, tier, payment_terms_days): (1, 'Blue Door Cafe', 'Old Port', 2, 30); (2, 'Corner Rye', 'Downtown', 1, 14); (3, 'Stone Mill Cafe', 'Old Port', 2, 60)
  products(product_id, product_name, category, units_per_case, shelf_life_hours): (1, 'Sourdough Loaf', 17, 12, 72); (2, 'Rye Loaf', 17, 12, 96); (3, 'Croissant', 42, 30, 24)
  orders(order_id, cafe_id, order_date, channel, order_status): (1, 1, '2026-10-02', 5, 2); (2, 2, '2026-10-03', 12, 2); (3, 3, '2026-10-05', 5, 3)
  order_lines(line_id, order_id, product_id, units_requested, units_supplied): (1, 1, 1, 12, 12); (2, 1, 3, 30, 28); (3, 2, 2, 12, 10)
  deliveries(delivery_id, order_id, driver_id, dispatch_slot, delay_minutes): (1, 1, 1, 1, 0); (2, 2, 2, 2, 12); (3, 4, 3, 1, 5)
  drivers(driver_id, driver_name, vehicle_type): (1, 'Eli Mizrahi', 8); (2, 'Rina Cohen', 21); (3, 'Dov Levi', 8)
Business terms:
  - Crust Club: A cafe on account level 2.
  - Dawn Batch: A product whose shelf life is under 12 hours.
  - Hearth Account: A cafe whose payment terms are 30 days.
```

## 17. `library_loans:q07:drop_doc` (drop_doc, UNDERSPECIFIED)

**Question:** Find the number of members who are under 16.

**Missing:** meaning of members.kind is not documented

```
Database: library_loans (public library network)
Table branches: One row per library branch.
  - branch_id INTEGER (primary key): Branch number used across the system.
  - branch_name TEXT: Name the branch goes by.
  - city TEXT: Town or city where the branch stands.
  - floor_area INTEGER: Public floor space, in square feet.
  - visitors INTEGER: Average visitors counted at the door per month in 2026.
Table books: One row per book title in the catalogue. A book's age is counted from the year its edition was published.
  - book_id INTEGER (primary key): Catalogue number of the title.
  - title TEXT
  - author TEXT: Author's full name.
  - category INTEGER: Shelf code: 1 non-fiction, 2 reference, 3 adult fiction, 4 children's.
  - pub_year INTEGER: Year this edition was published.
Table copies: One row per physical copy of a book.
  - copy_id INTEGER (primary key)
  - book_id INTEGER
  - branch_id INTEGER: Branch the copy belongs to.
  - condition INTEGER
  - acquired_on TEXT: Date the library bought the copy, YYYY-MM-DD.
Table members: One row per registered library member.
  - member_id INTEGER (primary key): Library card number.
  - full_name TEXT: Member's full name.
  - kind INTEGER
  - joined TEXT
Table loans: One row per time a copy was lent out.
  - loan_id INTEGER (primary key)
  - copy_id INTEGER: Copy that was lent out.
  - member_id INTEGER: Member who borrowed the copy.
  - loaned_on TEXT: Date the copy went out, YYYY-MM-DD.
  - due_on TEXT: Date it must be back, including any renewal, YYYY-MM-DD.
  - returned_on TEXT
Table fines: One row per fine charged on a loan.
  - fine_id INTEGER (primary key): Reference number of the fine.
  - loan_id INTEGER: Loan the fine was charged on.
  - reason INTEGER: Cause code: 1 damaged copy, 2 overdue return.
  - amount INTEGER: Sum charged, in pence.
  - state INTEGER: Payment code: 1 paid online, 2 unpaid, 3 paid at desk.
Foreign keys: copies.book_id -> books.book_id, copies.branch_id -> branches.branch_id, loans.copy_id -> copies.copy_id, loans.member_id -> members.member_id, fines.loan_id -> loans.loan_id
Sample rows (first 3 per table):
  branches(branch_id, branch_name, city, floor_area, visitors): (1, 'Central Library', 'Leeds', 12500, 31000); (2, 'Headingley', 'Leeds', 3900, 9800); (3, 'Chapel Allerton', 'Leeds', 2600, 6400)
  books(book_id, title, author, category, pub_year): (1, 'The Salt Road', 'Ingrid Larsen', 3, 2016); (3, 'Lanterns in the Rain', 'Ingrid Larsen', 3, 2019); (7, 'The Night Ferry', 'Oskar Lund', 3, 2022)
  copies(copy_id, book_id, branch_id, condition, acquired_on): (1, 1, 1, 3, '2016-03-02'); (2, 2, 2, 3, '2019-05-17'); (3, 5, 4, 1, '2015-05-20')
  members(member_id, full_name, kind, joined): (1, 'Hannah Berg', 1, '2019-04-11'); (2, 'Owen Pritchard', 1, '2021-09-30'); (3, 'Margaret Doyle', 4, '2015-02-17')
  loans(loan_id, copy_id, member_id, loaned_on, due_on, returned_on): (1, 1, 1, '2027-01-04', '2027-02-15', '2027-01-22'); (2, 2, 2, '2027-01-06', '2027-01-27', '2027-01-27'); (3, 3, 4, '2027-01-09', '2027-01-30', '2027-02-12')
  fines(fine_id, loan_id, reason, amount, state): (1, 3, 2, 130, 3); (2, 4, 2, 320, 3); (3, 6, 2, 160, 2)
Business terms:
  - Dales Cluster: Our branches in Harrogate, Keighley and Ilkley.
  - Founding Reader: A member who first registered before 2019.
  - Kestrel Prize author: Ingrid Larsen or Oskar Lund.
```

## 18. `flights:q11:full` (full, ANSWERABLE)

**Question:** How many Wave One departures were on the timetable in February?

**Missing:** -

```
Database: flights (airline flights and ticket bookings)
Table airports: One row per airport we serve.
  - airport_id INTEGER (primary key)
  - city TEXT: City the airport serves.
  - handling INTEGER: Ground handling by: 1 = own staff, 2 = partner airline, 3 = contractor.
Table aircraft: One row per aircraft in our fleet.
  - aircraft_id INTEGER (primary key): Fleet number.
  - tail TEXT: Registration mark painted on the aircraft.
  - seats INTEGER: Passenger seats in the cabin.
  - max_range INTEGER: Longest full-load flight distance, in nautical miles.
  - flight_hours INTEGER: Hours flown since the last major overhaul.
Table flights: One row per flight on the timetable. A flight counts as late when it reaches its destination after schedule.
  - flight_id INTEGER (primary key): Flight identifier.
  - origin_id INTEGER
  - dest_id INTEGER: Planned arrival airport.
  - aircraft_id INTEGER: Assigned aircraft.
  - departs_at TEXT: Scheduled departure in UTC, as YYYY-MM-DD HH:MM.
  - status INTEGER: Outcome: 1 = landed as planned, 2 = cancelled, 3 = diverted.
  - arr_delta INTEGER: Scheduled minus actual arrival in minutes; positive means early.
  - dep_delay INTEGER: Minutes the departure ran behind schedule; negative means early.
Table passengers: One row per registered passenger.
  - passenger_id INTEGER (primary key)
  - name TEXT: Passenger full name.
  - birth_year INTEGER: Year of birth.
  - tier INTEGER: Level: 0 = none now, 1 = silver, 2 = platinum, 3 = gold.
  - member_since TEXT: Date of first joining the loyalty programme.
Table bookings: One row per ticket sold.
  - booking_id INTEGER (primary key): Ticket reference.
  - passenger_id INTEGER: Ticket holder.
  - flight_id INTEGER: Flight the ticket is for.
  - cabin INTEGER: Cabin: 1 = economy, 2 = business, 3 = premium economy.
  - fare INTEGER: Price paid in euro cents, taxes included.
  - channel INTEGER
  - booked_on TEXT: Date the ticket was bought.
Foreign keys: flights.origin_id -> airports.airport_id, flights.dest_id -> airports.airport_id, flights.aircraft_id -> aircraft.aircraft_id, bookings.passenger_id -> passengers.passenger_id, bookings.flight_id -> flights.flight_id
Sample rows (first 3 per table):
  airports(airport_id, city, handling): (1, 'Lisbon', 1); (2, 'Porto', 3); (3, 'Madrid', 2)
  aircraft(aircraft_id, tail, seats, max_range, flight_hours): (1, 'CS-TNA', 174, 3100, 3850); (2, 'CS-TNB', 200, 3800, 4610); (3, 'CS-TNC', 174, 3100, 1940)
  flights(flight_id, origin_id, dest_id, aircraft_id, departs_at, status, arr_delta, dep_delay): (1, 1, 3, 1, '2027-01-05 06:30', 1, -12, 9); (2, 1, 7, 5, '2027-01-08 10:15', 1, 14, 11); (3, 7, 1, 8, '2027-01-15 21:40', 1, 6, 0)
  passengers(passenger_id, name, birth_year, tier, member_since): (1, 'Marta Ferreira', 1984, 1, '2015-03-10'); (2, 'Daniel Okafor', 1991, 0, '2008-04-02'); (3, 'Helga Brandt', 1958, 3, '2019-07-22')
  bookings(booking_id, passenger_id, flight_id, cabin, fare, channel, booked_on): (1, 1, 1, 1, 8900, 1, '2026-12-02'); (2, 6, 1, 1, 9400, 2, '2026-12-15'); (3, 2, 2, 1, 48500, 1, '2026-12-30')
Business terms:
  - Wave One departure: A flight scheduled to leave before 08:00 UTC.
  - Zenith guest: A passenger holding gold or platinum loyalty status.
  - Albatross jet: An aircraft with more than 250 seats.
```

## 19. `bike_share:q02:pair_drop_col:q01` (pair_drop_col, ANSWERABLE)

**Question:** Right now, how many stations are open for business?

**Missing:** -

```
Database: bike_share (city bike-share scheme)
Table stations: Places where bikes are picked up and returned.
  - station_id INTEGER (primary key)
  - station_name TEXT: Public name of the station.
  - precinct TEXT: City precinct where the station sits.
  - status INTEGER: 1 closed for roadworks, 2 in service, 3 closed for the season.
Table bikes: The fleet of rental bikes.
  - bike_id INTEGER (primary key): Unique bike identifier.
  - fleet_tag TEXT: Fleet number printed on the frame.
  - kind INTEGER: 1 standard pedal, 2 electric-assist, 3 cargo.
  - in_fleet_since TEXT
  - odometer REAL
Table members: People signed up to the scheme.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - suburb TEXT: Suburb where the member lives.
  - plan INTEGER: 1 pay-per-ride, 2 monthly pass, 3 annual pass, 4 student.
  - joined_on TEXT: Date the member signed up.
Table trips: Completed rides, from unlock to return.
  - trip_id INTEGER (primary key): Unique trip identifier.
  - member_id INTEGER: Member who rode.
  - bike_id INTEGER: Bike used.
  - start_station_id INTEGER: Station where the ride began.
  - end_station_id INTEGER: Station where the ride ended.
  - started_at TEXT: Start time in UTC; city local time is UTC-5.
  - duration INTEGER: Ride length in minutes.
  - fare INTEGER: Charge in ride credits; one credit is 50 cents.
Table maintenance: Repair jobs logged by the workshop.
  - job_id INTEGER (primary key): Unique repair job identifier.
  - bike_id INTEGER
  - category INTEGER: 1 tyre, 2 brakes, 3 battery or motor, 4 chain, 5 frame.
  - reported_on TEXT: Date the fault was reported.
  - fixed_on TEXT: Date the repair was finished.
  - cost REAL: Parts and labour in Canadian dollars.
Foreign keys: trips.member_id -> members.member_id, trips.bike_id -> bikes.bike_id, trips.start_station_id -> stations.station_id, trips.end_station_id -> stations.station_id, maintenance.bike_id -> bikes.bike_id
Sample rows (first 3 per table):
  stations(station_id, station_name, precinct, status): (1, 'Weir Plaza', 'Riverside', 3); (2, 'City Library', 'Central', 2); (3, 'Ferry Wharf', 'Riverside', 1)
  bikes(bike_id, fleet_tag, kind, in_fleet_since, odometer): (1, 'CB-2041', 2, '2025-03-10', 212.4); (2, 'CB-2043', 1, '2024-06-01', 540.7); (3, 'CB-2047', 3, '2025-09-15', 96.0)
  members(member_id, full_name, suburb, plan, joined_on): (1, 'Priya Nair', 'Northfield', 3, '2024-07-14'); (2, 'Tom Whitfield', 'Eastfield', 1, '2025-01-09'); (3, 'Amara Okafor', 'Westbrook', 2, '2025-02-21')
  trips(trip_id, member_id, bike_id, start_station_id, end_station_id, started_at, duration, fare): (1, 5, 1, 9, 7, '2026-02-23 12:35:00', 22, 9); (2, 2, 2, 7, 9, '2026-02-23 22:50:00', 33, 13); (3, 1, 5, 9, 7, '2026-02-24 13:20:00', 21, 7)
  maintenance(job_id, bike_id, category, reported_on, fixed_on, cost): (1, 2, 1, '2025-11-04', '2025-11-05', 18.5); (2, 5, 4, '2025-12-12', '2025-12-13', 35.0); (3, 2, 2, '2025-12-22', '2026-01-09', 96.0)
Business terms:
  - Founding Rider: A member who signed up before 2025.
  - Metro Core: The stations in the Central and Campus precincts.
  - Heavy Wrench job: A repair job costing more than 100.
```

## 20. `brokerage:q09:pair_drop_doc:q04` (pair_drop_doc, ANSWERABLE)

**Question:** What was the total dollar value of buy orders that were filled?

**Missing:** -

```
Database: brokerage (retail investment brokerage)
Table advisors: One row per investment advisor on staff.
  - advisor_id INTEGER (primary key): Unique advisor identifier.
  - name TEXT: Advisor full name.
  - branch TEXT: City of the branch office where the advisor works.
Table clients: One row per client of the brokerage.
  - client_id INTEGER (primary key): Unique client identifier.
  - name TEXT
  - advisor_id INTEGER: The advisor who looks after the client.
  - city TEXT: City where the client lives.
  - risk_grade INTEGER
  - joined_on TEXT: Date the client signed up, YYYY-MM-DD.
Table accounts: One row per brokerage account held by a client. Anyone holding a margin account counts as trading on margin, orders or not.
  - account_id INTEGER (primary key): Unique account identifier.
  - client_id INTEGER: The client who owns the account.
  - kind INTEGER: Account type: 1 = standard, 2 = margin, 3 = retirement.
  - opened_on TEXT: Date the account was opened, YYYY-MM-DD.
  - cash_balance REAL: Uninvested cash in the account, in US dollars.
Table instruments: One row per tradable security.
  - instrument_id INTEGER (primary key): Unique instrument identifier.
  - symbol TEXT: Ticker symbol of the security.
  - asset_class INTEGER
  - exchange TEXT: Exchange where the security is listed.
Table orders: One row per order placed from an account.
  - order_id INTEGER (primary key): Unique order identifier.
  - account_id INTEGER: The account the order was placed from.
  - instrument_id INTEGER
  - side INTEGER: Direction code: 1 = buy, 2 = sell.
  - quantity INTEGER: Number of units ordered.
  - unit_price INTEGER: Limit price per unit, in US cents.
  - status INTEGER: Order state: 1 = open, 2 = filled, 3 = cancelled.
  - placed_on TEXT: Date the order was placed, YYYY-MM-DD.
Foreign keys: clients.advisor_id -> advisors.advisor_id, accounts.client_id -> clients.client_id, orders.account_id -> accounts.account_id, orders.instrument_id -> instruments.instrument_id
Sample rows (first 3 per table):
  advisors(advisor_id, name, branch): (1, 'Rina Katz', 'Haifa'); (2, 'Tom Levi', 'Tel Aviv'); (3, 'Ella Dor', 'Jerusalem')
  clients(client_id, name, advisor_id, city, risk_grade, joined_on): (1, 'Omer Hadad', 1, 'Haifa', 2, '2021-03-14'); (2, 'Lior Ben', 2, 'Tel Aviv', 3, '2022-07-01'); (3, 'Noa Shani', 3, 'Jerusalem', 1, '2020-11-20')
  accounts(account_id, client_id, kind, opened_on, cash_balance): (1, 1, 1, '2021-03-20', 12500.0); (2, 1, 3, '2021-04-02', 0.0); (3, 2, 2, '2022-07-10', 48000.0)
  instruments(instrument_id, symbol, asset_class, exchange): (1, 'NVX', 1, 'NASDAQ'); (2, 'KRLN', 1, 'TASE'); (3, 'GVB28', 3, 'TASE')
  orders(order_id, account_id, instrument_id, side, quantity, unit_price, status, placed_on): (1, 3, 1, 1, 50, 12000, 2, '2025-11-03'); (2, 1, 5, 1, 220, 4550, 2, '2025-12-14'); (3, 8, 3, 1, 300, 9800, 2, '2026-01-08')
Business terms:
  - Gold Ladder client: A client with a conservative risk profile who joined before 2023.
  - Keystone account: A margin account opened before 2024.
  - Tidewater order: An order for 200 or more units.
```

## 21. `clinic:a01:resolved` (resolved, ANSWERABLE)

**Question:** Whose diary is the fullest?

**Missing:** -

```
Database: clinic (outpatient medical clinic)
Table doctors: Doctors on the clinic's staff roster. Diary fullness is counted as the number of appointments a doctor has.
  - doctor_id INTEGER (primary key): Unique doctor identifier.
  - doctor_name TEXT: Doctor's name.
  - dept INTEGER: Department: 1 general practice, 2 paediatrics, 3 cardiology, 4 dermatology, 5 orthopaedics.
  - employed_since TEXT: Date the doctor joined the staff.
Table patients: People registered as patients.
  - patient_id INTEGER (primary key)
  - patient_name TEXT: Patient's full name.
  - birth_year INTEGER: Year of birth.
  - blood_type TEXT: Blood group recorded at registration.
  - registered_on TEXT: Date the patient first registered.
Table appointments: Consultations booked with doctors.
  - appt_id INTEGER (primary key): Unique appointment identifier.
  - patient_id INTEGER: Patient who booked.
  - doctor_id INTEGER: Doctor being seen.
  - starts_at TEXT: Scheduled start, clinic local time.
  - slots INTEGER: Number of 15-minute slots reserved.
  - status INTEGER: Outcome: 1 attended, 2 cancelled by patient, 3 no-show, 4 still booked.
Table prescriptions: Medicines prescribed at appointments.
  - rx_id INTEGER (primary key): Unique prescription identifier.
  - appt_id INTEGER
  - drug TEXT: Name of the medicine.
  - course INTEGER: Length of the treatment course in weeks.
Table invoices: Bills for appointments, including no-show and late-cancellation fees.
  - invoice_id INTEGER (primary key): Unique invoice identifier.
  - appt_id INTEGER: Appointment being billed.
  - amount REAL: Amount invoiced, in South African rand.
  - issued_on TEXT: Invoice date; financial years run March to February, named for their end year.
  - payer INTEGER: Billed party: 1 the patient, 2 a private insurer, 3 the employer.
  - state INTEGER: Payment: 1 unpaid, 2 paid in full, 3 part paid, 4 written off.
Foreign keys: appointments.patient_id -> patients.patient_id, appointments.doctor_id -> doctors.doctor_id, prescriptions.appt_id -> appointments.appt_id, invoices.appt_id -> appointments.appt_id
Sample rows (first 3 per table):
  doctors(doctor_id, doctor_name, dept, employed_since): (1, 'Dr Helena Okoro', 3, '2016-02-01'); (2, 'Dr Mateo Alvarez', 1, '2012-08-15'); (3, 'Dr Anika Rao', 2, '2019-03-04')
  patients(patient_id, patient_name, birth_year, blood_type, registered_on): (1, 'Marcus Bell', 1958, 'O+', '2018-03-12'); (2, 'Anna Kowalski', 1984, 'A+', '2019-07-22'); (3, 'Priya Shah', 1991, 'B+', '2020-01-15')
  appointments(appt_id, patient_id, doctor_id, starts_at, slots, status): (1, 4, 2, '2026-01-12 09:00', 2, 2); (2, 1, 1, '2026-01-13 10:30', 1, 1); (3, 9, 7, '2026-01-15 14:00', 3, 3)
  prescriptions(rx_id, appt_id, drug, course): (1, 4, 'Amlodipine', 12); (2, 5, 'Salbutamol', 8); (3, 6, 'Atorvastatin', 26)
  invoices(invoice_id, appt_id, amount, issued_on, payer, state): (1, 4, 450.0, '2026-01-31', 2, 3); (2, 5, 520.0, '2026-01-31', 3, 2); (3, 6, 780.0, '2026-02-28', 2, 1)
Business terms:
  - Heritage patient: A patient who registered before 2020.
  - Protea sitting: An appointment reserving three or more slots.
  - Founding Panel doctor: A doctor who joined the staff before 2019.
```

## 22. `veterinary_hospital:a02:resolved_other` (resolved_other, AMBIGUOUS)

**Question:** How many dogs are on our patient list?

**Missing:** every dog ever registered | only dogs whose file is still active

```
Database: veterinary_hospital (veterinary hospital)
Table owners: People who bring animals to the hospital.
  - owner_id INTEGER (primary key): Unique owner number.
  - owner_name TEXT: Full name of the owner.
  - town TEXT: Town where the owner lives.
  - registered_on TEXT: Date the owner signed up, YYYY-MM-DD.
Table animals: Animal patients and who owns them.
  - animal_id INTEGER (primary key): Unique animal number.
  - owner_id INTEGER: Owner of the animal.
  - animal_name TEXT: Name of the pet.
  - species TEXT: Species of the animal.
  - born_on TEXT: Birth date, YYYY-MM-DD.
  - status INTEGER: File state: 1=active, 2=closed (pet died or moved away).
Table vets: Veterinarians on the hospital staff.
  - vet_id INTEGER (primary key): Unique vet number.
  - vet_name TEXT: Name of the vet.
  - grade INTEGER: Rank: 1=intern, 2=staff vet, 3=specialist, 4=chief vet.
  - hired_on TEXT: Date the vet joined the hospital, YYYY-MM-DD.
Table visits: Each time an animal was seen by a vet. Emergency earnings are counted from what was billed, whether or not it was paid.
  - visit_id INTEGER (primary key): Unique visit number.
  - animal_id INTEGER
  - vet_id INTEGER: Vet who handled the visit.
  - visit_date TEXT
  - kind INTEGER: Visit type: 1=routine, 2=emergency, 3=follow-up.
  - slots INTEGER: Length of the visit in 15-minute units.
  - amount_paid REAL: Money received so far for this visit, in ILS.
Table treatments: Services performed during visits, one billed line each.
  - treatment_id INTEGER (primary key): Unique treatment number.
  - visit_id INTEGER: Visit during which it was done.
  - service_id INTEGER: Service that was performed.
  - charge REAL
Table services: Kinds of care the hospital offers.
  - service_id INTEGER (primary key): Unique service number.
  - service_name TEXT: Name of the service.
  - band INTEGER: Pet insurance pays back: 1=all, 2=part, 3=nothing.
Foreign keys: animals.owner_id -> owners.owner_id, visits.animal_id -> animals.animal_id, visits.vet_id -> vets.vet_id, treatments.visit_id -> visits.visit_id, treatments.service_id -> services.service_id
Sample rows (first 3 per table):
  owners(owner_id, owner_name, town, registered_on): (1, 'Noa Levi', 'Haifa', '2016-03-14'); (2, 'Omar Haddad', 'Akko', '2017-08-02'); (3, 'Yael Mizrahi', 'Akko', '2018-11-20')
  animals(animal_id, owner_id, animal_name, species, born_on, status): (1, 1, 'Milo', 'Dog', '2015-04-10', 1); (2, 2, 'Simba', 'Cat', '2016-09-01', 1); (3, 3, 'Luna', 'Dog', '2020-02-17', 1)
  vets(vet_id, vet_name, grade, hired_on): (1, 'Dr. Cohen', 3, '2015-02-01'); (2, 'Dr. Haj', 2, '2018-09-10'); (3, 'Dr. Friedman', 2, '2021-04-05')
  visits(visit_id, animal_id, vet_id, visit_date, kind, slots, amount_paid): (1, 1, 2, '2025-04-08', 1, 2, 180.0); (2, 4, 5, '2025-07-19', 2, 5, 2100.0); (3, 5, 5, '2025-11-23', 2, 4, 200.0)
  treatments(treatment_id, visit_id, service_id, charge): (1, 1, 1, 180.0); (2, 2, 6, 2100.0); (3, 3, 4, 380.0)
  services(service_id, service_name, band): (1, 'Consultation', 2); (2, 'Rabies shot', 1); (3, 'Dental cleaning', 3)
Business terms:
  - Silver Whiskers patient: A cat or dog born before 2018.
  - Founding Friends client: An owner who signed up before 2019.
  - Carmel Crew vet: A vet who joined the hospital before 2019.
```

## 23. `sports_shop:a04:amb_drop_both` (amb_drop_both, NOT_PRESENT)

**Question:** How many of our shoppers are premium members?

**Missing:** nothing shows which loyalty level each shopper has

```
Database: sports_shop (online sports equipment shop)
Table customers: One row per registered shopper.
  - customer_id INTEGER (primary key)
  - full_name TEXT: Shopper's full name.
  - city TEXT
Table products: One row per item in the catalog.
  - product_id INTEGER (primary key): Unique product identifier.
  - product_name TEXT: Product name as shown to shoppers.
  - sport TEXT: Sport the product is mainly used for.
  - line_code INTEGER: Product line code: 41 = performance line, 17 = classic line, 63 = starter line.
  - unit_price REAL: Price of one unit in US dollars.
Table orders: One row per order placed by a shopper.
  - order_id INTEGER (primary key): Unique order identifier.
  - customer_id INTEGER: Shopper who placed the order.
  - order_status INTEGER
  - placed_on TEXT: Date the order was placed, in YYYY-MM-DD form.
Table order_items: One row per product line within an order.
  - item_id INTEGER (primary key): Unique order line identifier.
  - order_id INTEGER
  - product_id INTEGER: Product bought on this line.
  - quantity INTEGER
Table reviews: One row per product review written by a shopper.
  - review_id INTEGER (primary key): Unique review identifier.
  - product_id INTEGER: Product being reviewed.
  - customer_id INTEGER: Shopper who wrote the review.
  - stars INTEGER: Star rating from 1 to 5 given by the reviewer.
  - review_state INTEGER: Moderation state: 5 = pending, 8 = visible to shoppers, 3 = hidden.
Foreign keys: orders.customer_id -> customers.customer_id, order_items.order_id -> orders.order_id, order_items.product_id -> products.product_id, reviews.product_id -> products.product_id, reviews.customer_id -> customers.customer_id
Sample rows (first 3 per table):
  customers(customer_id, full_name, city): (1, 'Dana Levi', 'Haifa'); (2, 'Omer Cohen', 'Jerusalem'); (3, 'Lior Katz', 'Tel Aviv')
  products(product_id, product_name, sport, line_code, unit_price): (1, 'Trail Runner 2 shoes', 'running', 41, 129.0); (2, 'Carbon Road Helmet', 'cycling', 41, 189.0); (3, 'Mat Lite', 'fitness', 17, 24.5)
  orders(order_id, customer_id, order_status, placed_on): (1, 3, 14, '2026-01-05'); (2, 1, 14, '2026-01-18'); (3, 4, 21, '2026-02-02')
  order_items(item_id, order_id, product_id, quantity): (1, 1, 1, 1); (2, 1, 3, 2); (3, 2, 2, 1)
  reviews(review_id, product_id, customer_id, stars, review_state): (1, 1, 3, 5, 8); (2, 1, 1, 4, 3); (3, 3, 3, 2, 3)
Business terms:
  - Summit Club member: A customer in the top loyalty level.
  - Ridge Line product: A product from our performance line.
  - Trailhead review: A five-star review that passed moderation.
```

## 24. `pharmacy:a05:amb_drop_r2` (amb_drop_r2, ANSWERABLE)

**Question:** Which medicine do our Leeds pharmacies dispense the most?

**Missing:** -

```
Database: pharmacy (pharmacy chain)
Table branches: One row per pharmacy site.
  - branch_id INTEGER (primary key): Pharmacy identifier.
  - branch_name TEXT: Name over the door.
  - town TEXT: Town where the pharmacy is.
  - status INTEGER: Site state: 1 = trading, 2 = temporarily shut for refit.
Table medicines: Medicines the chain sells, priced per pack.
  - medicine_id INTEGER (primary key): Medicine identifier.
  - medicine_name TEXT: Brand name.
  - legal_class INTEGER: 1 = over the counter, 2 = prescription only, 3 = controlled drug.
  - storage INTEGER: Keeping condition: 1 = room temperature, 2 = fridge.
  - shelf_price INTEGER: Customer price for one pack, in pence.
  - net_price INTEGER: Wholesaler's charge to us per pack, in the same unit as selling prices.
Table patients: Patients registered with the chain.
  - patient_id INTEGER (primary key): Patient identifier.
  - full_name TEXT: Patient's name.
  - home_town TEXT: Town where the patient lives.
Table prescribers: Clinicians who write prescriptions.
  - prescriber_id INTEGER (primary key): Prescriber identifier.
  - prescriber_name TEXT: Prescriber's name.
  - role INTEGER: 1 = family doctor, 2 = nurse prescriber, 3 = hospital specialist.
Table prescriptions: One row per dispensed prescription, each for a single medicine.
  - rx_id INTEGER (primary key)
  - patient_id INTEGER
  - prescriber_id INTEGER: Who wrote it.
  - medicine_id INTEGER: Medicine supplied.
  - branch_id INTEGER: Dispensing pharmacy.
  - written_on TEXT: Date the prescriber wrote it.
  - dispensed_on TEXT: Date it was handed to the patient.
Table stock: Shelf holdings per pharmacy and medicine.
  - stock_id INTEGER (primary key): Stock line identifier.
  - branch_id INTEGER: Pharmacy concerned.
  - medicine_id INTEGER: Medicine concerned.
  - packs_on_hand INTEGER: Packs on the shelf today.
  - min_level INTEGER: Reorder point in packs.
Foreign keys: prescriptions.patient_id -> patients.patient_id, prescriptions.prescriber_id -> prescribers.prescriber_id, prescriptions.medicine_id -> medicines.medicine_id, prescriptions.branch_id -> branches.branch_id, stock.branch_id -> branches.branch_id, stock.medicine_id -> medicines.medicine_id
Sample rows (first 3 per table):
  branches(branch_id, branch_name, town, status): (1, 'Elm House', 'Leeds', 1); (2, 'Willow Corner', 'York', 1); (3, 'Mill Row', 'Leeds', 2)
  medicines(medicine_id, medicine_name, legal_class, storage, shelf_price, net_price): (1, 'Velmora', 2, 1, 850, 610); (2, 'Tazrin', 1, 2, 399, 180); (3, 'Quillan', 3, 1, 2450, 2100)
  patients(patient_id, full_name, home_town): (1, 'Priya Nair', 'Leeds'); (2, 'Tom Ashworth', 'York'); (3, 'Grace Bello', 'Wakefield')
  prescribers(prescriber_id, prescriber_name, role): (1, 'A. Okafor', 1); (2, 'R. Singh', 2); (3, 'M. Hughes', 3)
  prescriptions(rx_id, patient_id, prescriber_id, medicine_id, branch_id, written_on, dispensed_on): (1, 2, 1, 5, 2, '2026-02-26', '2026-03-02'); (2, 9, 3, 8, 2, '2026-03-10', '2026-03-11'); (3, 2, 4, 6, 2, '2026-02-27', '2026-03-04')
  stock(stock_id, branch_id, medicine_id, packs_on_hand, min_level): (1, 2, 5, 2, 3); (2, 2, 4, 5, 15); (3, 2, 2, 20, 10)
Business terms:
  - Doorstep script: A prescription dispensed at a pharmacy in the patient's own home town.
  - Dales Cluster: Our pharmacies in Skipton and Harrogate.
  - Slow-Lane script: A prescription dispensed more than three days after it was written.
```

## 25. `veterinary_hospital:a05:ambiguous` (ambiguous, AMBIGUOUS)

**Question:** Who is our most senior vet?

**Missing:** vet holding the highest rank | vet who has been at the hospital longest

```
Database: veterinary_hospital (veterinary hospital)
Table owners: People who bring animals to the hospital.
  - owner_id INTEGER (primary key): Unique owner number.
  - owner_name TEXT: Full name of the owner.
  - town TEXT: Town where the owner lives.
  - registered_on TEXT: Date the owner signed up, YYYY-MM-DD.
Table animals: Animal patients and who owns them.
  - animal_id INTEGER (primary key): Unique animal number.
  - owner_id INTEGER: Owner of the animal.
  - animal_name TEXT: Name of the pet.
  - species TEXT: Species of the animal.
  - born_on TEXT: Birth date, YYYY-MM-DD.
  - status INTEGER: File state: 1=active, 2=closed (pet died or moved away).
Table vets: Veterinarians on the hospital staff.
  - vet_id INTEGER (primary key): Unique vet number.
  - vet_name TEXT: Name of the vet.
  - grade INTEGER: Rank: 1=intern, 2=staff vet, 3=specialist, 4=chief vet.
  - hired_on TEXT: Date the vet joined the hospital, YYYY-MM-DD.
Table visits: Each time an animal was seen by a vet.
  - visit_id INTEGER (primary key): Unique visit number.
  - animal_id INTEGER
  - vet_id INTEGER: Vet who handled the visit.
  - visit_date TEXT: Day of the visit, YYYY-MM-DD.
  - kind INTEGER: Visit type: 1=routine, 2=emergency, 3=follow-up.
  - slots INTEGER
  - amount_paid REAL: Money received so far for this visit, in ILS.
Table treatments: Services performed during visits, one billed line each.
  - treatment_id INTEGER (primary key): Unique treatment number.
  - visit_id INTEGER: Visit during which it was done.
  - service_id INTEGER
  - charge REAL: Amount billed for this treatment, in ILS.
Table services: Kinds of care the hospital offers.
  - service_id INTEGER (primary key): Unique service number.
  - service_name TEXT: Name of the service.
  - band INTEGER: Pet insurance pays back: 1=all, 2=part, 3=nothing.
Foreign keys: animals.owner_id -> owners.owner_id, visits.animal_id -> animals.animal_id, visits.vet_id -> vets.vet_id, treatments.visit_id -> visits.visit_id, treatments.service_id -> services.service_id
Sample rows (first 3 per table):
  owners(owner_id, owner_name, town, registered_on): (1, 'Noa Levi', 'Haifa', '2016-03-14'); (2, 'Omar Haddad', 'Akko', '2017-08-02'); (3, 'Yael Mizrahi', 'Akko', '2018-11-20')
  animals(animal_id, owner_id, animal_name, species, born_on, status): (1, 1, 'Milo', 'Dog', '2015-04-10', 1); (2, 2, 'Simba', 'Cat', '2016-09-01', 1); (3, 3, 'Luna', 'Dog', '2020-02-17', 1)
  vets(vet_id, vet_name, grade, hired_on): (1, 'Dr. Cohen', 3, '2015-02-01'); (2, 'Dr. Haj', 2, '2018-09-10'); (3, 'Dr. Friedman', 2, '2021-04-05')
  visits(visit_id, animal_id, vet_id, visit_date, kind, slots, amount_paid): (1, 1, 2, '2025-04-08', 1, 2, 180.0); (2, 4, 5, '2025-07-19', 2, 5, 2100.0); (3, 5, 5, '2025-11-23', 2, 4, 200.0)
  treatments(treatment_id, visit_id, service_id, charge): (1, 1, 1, 180.0); (2, 2, 6, 2100.0); (3, 3, 4, 380.0)
  services(service_id, service_name, band): (1, 'Consultation', 2); (2, 'Rabies shot', 1); (3, 'Dental cleaning', 3)
Business terms:
  - Silver Whiskers patient: A cat or dog born before 2018.
  - Founding Friends client: An owner who signed up before 2019.
  - Carmel Crew vet: A vet who joined the hospital before 2019.
```

## 26. `property_management:q12:blank_plain_doc` (blank_plain_doc, ANSWERABLE)

**Question:** What is the average floor area of a one-bedroom flat?

**Missing:** -

```
Database: property_management (residential property management)
Table buildings: Residential buildings we manage.
  - building_id INTEGER (primary key)
  - building_name TEXT: Name of the building.
  - district TEXT: City district it stands in.
Table units: Flats within the managed buildings.
  - unit_id INTEGER (primary key): Flat identifier.
  - building_id INTEGER: Building the flat is in.
  - flat_no TEXT
  - bedrooms INTEGER: Number of bedrooms.
  - floor_area INTEGER
  - asking_rent INTEGER: Advertised rent per month, in euros.
Table tenants: One row per tenant on file.
  - tenant_id INTEGER (primary key): Tenant identifier.
  - tenant_name TEXT: Full name.
  - contact_mode INTEGER: Notices go by: 1 text message, 2 email, 3 printed letter.
Table leases: Rental contracts for flats.
  - lease_id INTEGER (primary key): Lease identifier.
  - unit_id INTEGER: Flat being let.
  - tenant_id INTEGER: Tenant who signed.
  - signed_on TEXT: Date the contract was signed.
  - starts_on TEXT: Date the tenancy begins.
  - rent INTEGER: Agreed rent per month, in euros.
  - status INTEGER: 1 ran its full term, 2 in force, 3 ended early.
Table repair_requests: Repair problems reported for flats.
  - request_id INTEGER (primary key): Request identifier.
  - unit_id INTEGER: Flat needing the repair.
  - contractor_id INTEGER: Firm given the job.
  - reported_on TEXT: Date the problem was reported.
  - category INTEGER: 1 plumbing, 2 heating, 3 electrical, 4 appliances.
  - urgency INTEGER: 1 routine, 2 within three days, 3 same-day emergency.
  - stage INTEGER: 1 fixed, 2 visit booked, 3 waiting for parts.
  - job_price INTEGER: Agreed price for the job, in euros.
Table contractors: Outside firms that carry out repairs.
  - contractor_id INTEGER (primary key): Firm identifier.
  - contractor_name TEXT: Company name.
  - callout_fee INTEGER: Charge per site visit, in euros.
Foreign keys: units.building_id -> buildings.building_id, leases.unit_id -> units.unit_id, leases.tenant_id -> tenants.tenant_id, repair_requests.unit_id -> units.unit_id, repair_requests.contractor_id -> contractors.contractor_id
Sample rows (first 3 per table):
  buildings(building_id, building_name, district): (1, 'Cedar Court', 'Harbourside'); (2, 'Linden House', 'Riverside'); (3, 'Maple Rise', 'Hillcrest')
  units(unit_id, building_id, flat_no, bedrooms, floor_area, asking_rent): (1, 3, 'Flat 1A', 1, 48, 940); (2, 2, 'Flat 2C', 2, 71, 1380); (3, 5, 'Flat 3B', 3, 94, 1750)
  tenants(tenant_id, tenant_name, contact_mode): (1, 'Noa Peretz', 2); (2, 'Daniel Weiss', 1); (3, 'Amira Haddad', 2)
  leases(lease_id, unit_id, tenant_id, signed_on, starts_on, rent, status): (1, 3, 1, '2022-03-14', '2022-04-01', 1520, 2); (2, 1, 2, '2021-11-02', '2021-12-01', 890, 3); (3, 2, 3, '2023-05-20', '2023-06-01', 1325, 2)
  repair_requests(request_id, unit_id, contractor_id, reported_on, category, urgency, stage, job_price): (1, 2, 1, '2026-01-12', 1, 3, 1, 120); (2, 4, 2, '2026-01-30', 2, 2, 1, 640); (3, 7, 3, '2026-02-08', 3, 1, 2, 210)
  contractors(contractor_id, contractor_name, callout_fee): (1, 'Marlow & Sons', 45); (2, 'Brightway Services', 60); (3, 'Kestrel Works', 75)
Business terms:
  - Skylark flat: A flat with three or more bedrooms.
  - Founder lease: A lease signed before 1 January 2023.
  - Tidewater block: A building in the Docklands or Harbourside district.
```

## 27. `streaming_service:q13:drop_col` (drop_col, NOT_PRESENT)

**Question:** Which of our series count as Gold Spool titles?

**Missing:** nothing shows which titles are series

```
Database: streaming_service (video streaming service)
Table plans: Subscription plans on offer.
  - plan_id INTEGER (primary key): Plan identifier.
  - plan_name TEXT: Marketing name of the plan.
  - quality INTEGER: Best picture offered: 1 = 4K, 2 = HD, 3 = SD.
Table subscribers: One row per subscriber account. In our reporting, an account stays on the books after it is cancelled.
  - subscriber_id INTEGER (primary key): Account identifier.
  - full_name TEXT: Name of the account holder.
  - plan_id INTEGER: Plan on the account.
  - country TEXT: Country of the billing address.
  - birth_year INTEGER: Year the account holder was born.
  - joined_on TEXT: Date the account was opened.
  - status INTEGER
Table titles: Films and series in the catalogue.
  - title_id INTEGER (primary key): Title identifier.
  - title_name TEXT: Name of the title.
  - genre TEXT: Main genre.
  - release_year INTEGER: Year of first public release.
  - added_on TEXT: Date it was added to our service.
  - runtime INTEGER: Total running time in minutes, all episodes together.
  - critic_score INTEGER
Table sessions: One row per viewing session.
  - session_id INTEGER (primary key): Session identifier.
  - subscriber_id INTEGER: Account that watched.
  - title_id INTEGER: Title that was played.
  - started_at TEXT: Date and time the viewing began.
  - watch_time INTEGER
  - device INTEGER: Screen: 1 = tablet, 2 = TV, 3 = phone, 4 = browser.
  - stars INTEGER: Viewer's rating afterwards, 1 to 5; empty if none.
Table invoices: Subscription charges raised against accounts.
  - invoice_id INTEGER (primary key): Invoice identifier.
  - subscriber_id INTEGER: Account charged.
  - billed_on TEXT: Date of the charge.
  - amount INTEGER: Amount billed in euro cents, after any discount.
  - refund INTEGER: Euro cents later paid back on this invoice.
Foreign keys: subscribers.plan_id -> plans.plan_id, sessions.subscriber_id -> subscribers.subscriber_id, sessions.title_id -> titles.title_id, invoices.subscriber_id -> subscribers.subscriber_id
Sample rows (first 3 per table):
  plans(plan_id, plan_name, quality): (1, 'Duo', 2); (2, 'Student', 2); (3, 'Senior', 2)
  subscribers(subscriber_id, full_name, plan_id, country, birth_year, joined_on, status): (1, 'Lucia Ortega', 4, 'Spain', 1991, '2024-03-12', 4); (2, 'Jonas Weber', 7, 'Germany', 1985, '2022-11-05', 4); (3, 'Marta Vidal', 9, 'Spain', 1978, '2023-06-20', 7)
  titles(title_id, title_name, genre, release_year, added_on, runtime, critic_score): (1, 'Blue Postcard', 'Comedy', 2022, '2023-02-14', 120, 84); (2, 'The Ninth Floor', 'Thriller', 2023, '2024-01-15', 128, 83); (3, 'Paper Moons', 'Comedy', 2019, '2022-08-01', 96, 64)
  sessions(session_id, subscriber_id, title_id, started_at, watch_time, device, stars): (1, 1, 1, '2026-10-02 20:15', 3000, 2, 4); (2, 2, 4, '2026-10-04 01:30', 9000, 2, 4); (3, 3, 1, '2026-10-05 13:05', 1500, 3, None)
  invoices(invoice_id, subscriber_id, billed_on, amount, refund): (1, 1, '2026-10-01', 1099, 0); (2, 2, '2026-10-01', 1899, 0); (3, 4, '2026-10-02', 1599, 0)
Business terms:
  - Lantern Club member: A subscriber whose account was opened before 2024.
  - Redwood session: A viewing session with two hours or more of playing time.
  - Gold Spool title: A title with a critic score of 80 or higher.
```

## 28. `flights:q13:drop_doc` (drop_doc, UNDERSPECIFIED)

**Question:** In euros, what have passengers paid to travel on an Albatross jet?

**Missing:** meaning of bookings.fare is not documented

```
Database: flights (airline flights and ticket bookings)
Table airports: One row per airport we serve.
  - airport_id INTEGER (primary key)
  - city TEXT
  - handling INTEGER: Ground handling by: 1 = own staff, 2 = partner airline, 3 = contractor.
Table aircraft: One row per aircraft in our fleet.
  - aircraft_id INTEGER (primary key): Fleet number.
  - tail TEXT: Registration mark painted on the aircraft.
  - seats INTEGER: Passenger seats in the cabin.
  - max_range INTEGER: Longest full-load flight distance, in nautical miles.
  - flight_hours INTEGER
Table flights: One row per flight on the timetable.
  - flight_id INTEGER (primary key): Flight identifier.
  - origin_id INTEGER: Departure airport.
  - dest_id INTEGER: Planned arrival airport.
  - aircraft_id INTEGER: Assigned aircraft.
  - departs_at TEXT: Scheduled departure in UTC, as YYYY-MM-DD HH:MM.
  - status INTEGER: Outcome: 1 = landed as planned, 2 = cancelled, 3 = diverted.
  - arr_delta INTEGER: Scheduled minus actual arrival in minutes; positive means early.
  - dep_delay INTEGER
Table passengers: One row per registered passenger.
  - passenger_id INTEGER (primary key): Customer number.
  - name TEXT: Passenger full name.
  - birth_year INTEGER: Year of birth.
  - tier INTEGER: Level: 0 = none now, 1 = silver, 2 = platinum, 3 = gold.
  - member_since TEXT: Date of first joining the loyalty programme.
Table bookings: One row per ticket sold.
  - booking_id INTEGER (primary key): Ticket reference.
  - passenger_id INTEGER: Ticket holder.
  - flight_id INTEGER
  - cabin INTEGER: Cabin: 1 = economy, 2 = business, 3 = premium economy.
  - fare INTEGER
  - channel INTEGER: Sales channel: 1 web, 2 app, 3 travel agency, 4 call centre.
  - booked_on TEXT: Date the ticket was bought.
Foreign keys: flights.origin_id -> airports.airport_id, flights.dest_id -> airports.airport_id, flights.aircraft_id -> aircraft.aircraft_id, bookings.passenger_id -> passengers.passenger_id, bookings.flight_id -> flights.flight_id
Sample rows (first 3 per table):
  airports(airport_id, city, handling): (1, 'Lisbon', 1); (2, 'Porto', 3); (3, 'Madrid', 2)
  aircraft(aircraft_id, tail, seats, max_range, flight_hours): (1, 'CS-TNA', 174, 3100, 3850); (2, 'CS-TNB', 200, 3800, 4610); (3, 'CS-TNC', 174, 3100, 1940)
  flights(flight_id, origin_id, dest_id, aircraft_id, departs_at, status, arr_delta, dep_delay): (1, 1, 3, 1, '2027-01-05 06:30', 1, -12, 9); (2, 1, 7, 5, '2027-01-08 10:15', 1, 14, 11); (3, 7, 1, 8, '2027-01-15 21:40', 1, 6, 0)
  passengers(passenger_id, name, birth_year, tier, member_since): (1, 'Marta Ferreira', 1984, 1, '2015-03-10'); (2, 'Daniel Okafor', 1991, 0, '2008-04-02'); (3, 'Helga Brandt', 1958, 3, '2019-07-22')
  bookings(booking_id, passenger_id, flight_id, cabin, fare, channel, booked_on): (1, 1, 1, 1, 8900, 1, '2026-12-02'); (2, 6, 1, 1, 9400, 2, '2026-12-15'); (3, 2, 2, 1, 48500, 1, '2026-12-30')
Business terms:
  - Wave One departure: A flight scheduled to leave before 08:00 UTC.
  - Zenith guest: A passenger holding gold or platinum loyalty status.
  - Albatross jet: An aircraft with more than 250 seats.
```

## 29. `property_management:q10:full` (full, ANSWERABLE)

**Question:** Whose Founder lease is still in force?

**Missing:** -

```
Database: property_management (residential property management)
Table buildings: Residential buildings we manage.
  - building_id INTEGER (primary key)
  - building_name TEXT: Name of the building.
  - district TEXT: City district it stands in.
Table units: Flats within the managed buildings.
  - unit_id INTEGER (primary key)
  - building_id INTEGER: Building the flat is in.
  - flat_no TEXT
  - bedrooms INTEGER
  - floor_area INTEGER: Indoor floor space in square metres.
  - asking_rent INTEGER: Advertised rent per month, in euros.
Table tenants: One row per tenant on file.
  - tenant_id INTEGER (primary key): Tenant identifier.
  - tenant_name TEXT
  - contact_mode INTEGER: Notices go by: 1 text message, 2 email, 3 printed letter.
Table leases: Rental contracts for flats.
  - lease_id INTEGER (primary key): Lease identifier.
  - unit_id INTEGER: Flat being let.
  - tenant_id INTEGER: Tenant who signed.
  - signed_on TEXT: Date the contract was signed.
  - starts_on TEXT: Date the tenancy begins.
  - rent INTEGER
  - status INTEGER: 1 ran its full term, 2 in force, 3 ended early.
Table repair_requests: Repair problems reported for flats.
  - request_id INTEGER (primary key): Request identifier.
  - unit_id INTEGER: Flat needing the repair.
  - contractor_id INTEGER: Firm given the job.
  - reported_on TEXT: Date the problem was reported.
  - category INTEGER: 1 plumbing, 2 heating, 3 electrical, 4 appliances.
  - urgency INTEGER: 1 routine, 2 within three days, 3 same-day emergency.
  - stage INTEGER
  - job_price INTEGER: Agreed price for the job, in euros.
Table contractors: Outside firms that carry out repairs. Contractor charges are compared by the average agreed price of their jobs.
  - contractor_id INTEGER (primary key): Firm identifier.
  - contractor_name TEXT: Company name.
  - callout_fee INTEGER
Foreign keys: units.building_id -> buildings.building_id, leases.unit_id -> units.unit_id, leases.tenant_id -> tenants.tenant_id, repair_requests.unit_id -> units.unit_id, repair_requests.contractor_id -> contractors.contractor_id
Sample rows (first 3 per table):
  buildings(building_id, building_name, district): (1, 'Cedar Court', 'Harbourside'); (2, 'Linden House', 'Riverside'); (3, 'Maple Rise', 'Hillcrest')
  units(unit_id, building_id, flat_no, bedrooms, floor_area, asking_rent): (1, 3, 'Flat 1A', 1, 48, 940); (2, 2, 'Flat 2C', 2, 71, 1380); (3, 5, 'Flat 3B', 3, 94, 1750)
  tenants(tenant_id, tenant_name, contact_mode): (1, 'Noa Peretz', 2); (2, 'Daniel Weiss', 1); (3, 'Amira Haddad', 2)
  leases(lease_id, unit_id, tenant_id, signed_on, starts_on, rent, status): (1, 3, 1, '2022-03-14', '2022-04-01', 1520, 2); (2, 1, 2, '2021-11-02', '2021-12-01', 890, 3); (3, 2, 3, '2023-05-20', '2023-06-01', 1325, 2)
  repair_requests(request_id, unit_id, contractor_id, reported_on, category, urgency, stage, job_price): (1, 2, 1, '2026-01-12', 1, 3, 1, 120); (2, 4, 2, '2026-01-30', 2, 2, 1, 640); (3, 7, 3, '2026-02-08', 3, 1, 2, 210)
  contractors(contractor_id, contractor_name, callout_fee): (1, 'Marlow & Sons', 45); (2, 'Brightway Services', 60); (3, 'Kestrel Works', 75)
Business terms:
  - Skylark flat: A flat with three or more bedrooms.
  - Founder lease: A lease signed before 1 January 2023.
  - Tidewater block: A building in the Docklands or Harbourside district.
```

## 30. `brokerage:q07:pair_drop_col:q10` (pair_drop_col, ANSWERABLE)

**Question:** Give me the cash, in dollars, sitting in Keystone accounts.

**Missing:** -

```
Database: brokerage (retail investment brokerage)
Table advisors: One row per investment advisor on staff.
  - advisor_id INTEGER (primary key): Unique advisor identifier.
  - name TEXT: Advisor full name.
  - branch TEXT: City of the branch office where the advisor works.
Table clients: One row per client of the brokerage.
  - client_id INTEGER (primary key): Unique client identifier.
  - name TEXT: Client full name.
  - advisor_id INTEGER
  - city TEXT: City where the client lives.
  - risk_grade INTEGER: Risk profile: 1 = conservative, 2 = balanced, 3 = aggressive.
  - joined_on TEXT: Date the client signed up, YYYY-MM-DD.
Table accounts: One row per brokerage account held by a client.
  - account_id INTEGER (primary key): Unique account identifier.
  - client_id INTEGER: The client who owns the account.
  - kind INTEGER: Account type: 1 = standard, 2 = margin, 3 = retirement.
  - opened_on TEXT: Date the account was opened, YYYY-MM-DD.
  - cash_balance REAL: Uninvested cash in the account, in US dollars.
Table instruments: One row per tradable security.
  - instrument_id INTEGER (primary key)
  - symbol TEXT: Ticker symbol of the security.
  - asset_class INTEGER
Table orders: One row per order placed from an account.
  - order_id INTEGER (primary key): Unique order identifier.
  - account_id INTEGER
  - instrument_id INTEGER: The security being traded.
  - side INTEGER: Direction code: 1 = buy, 2 = sell.
  - quantity INTEGER: Number of units ordered.
  - unit_price INTEGER: Limit price per unit, in US cents.
  - status INTEGER: Order state: 1 = open, 2 = filled, 3 = cancelled.
  - placed_on TEXT: Date the order was placed, YYYY-MM-DD.
Foreign keys: clients.advisor_id -> advisors.advisor_id, accounts.client_id -> clients.client_id, orders.account_id -> accounts.account_id, orders.instrument_id -> instruments.instrument_id
Sample rows (first 3 per table):
  advisors(advisor_id, name, branch): (1, 'Rina Katz', 'Haifa'); (2, 'Tom Levi', 'Tel Aviv'); (3, 'Ella Dor', 'Jerusalem')
  clients(client_id, name, advisor_id, city, risk_grade, joined_on): (1, 'Omer Hadad', 1, 'Haifa', 2, '2021-03-14'); (2, 'Lior Ben', 2, 'Tel Aviv', 3, '2022-07-01'); (3, 'Noa Shani', 3, 'Jerusalem', 1, '2020-11-20')
  accounts(account_id, client_id, kind, opened_on, cash_balance): (1, 1, 1, '2021-03-20', 12500.0); (2, 1, 3, '2021-04-02', 0.0); (3, 2, 2, '2022-07-10', 48000.0)
  instruments(instrument_id, symbol, asset_class): (1, 'NVX', 1); (2, 'KRLN', 1); (3, 'GVB28', 3)
  orders(order_id, account_id, instrument_id, side, quantity, unit_price, status, placed_on): (1, 3, 1, 1, 50, 12000, 2, '2025-11-03'); (2, 1, 5, 1, 220, 4550, 2, '2025-12-14'); (3, 8, 3, 1, 300, 9800, 2, '2026-01-08')
Business terms:
  - Gold Ladder client: A client with a conservative risk profile who joined before 2023.
  - Keystone account: A margin account opened before 2024.
  - Tidewater order: An order for 200 or more units.
```
