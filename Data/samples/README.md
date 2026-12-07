# Samples

20 items of the test split, written by `Code/data/make_samples.py`. The full data is in `Data/processed/suff_v1.jsonl`.

| Item | Variant | Question | Label |
|---|---|---|---|
| brokerage:a01:amb_drop_both | amb_drop_both | How many of our orders never went through? | NOT_PRESENT |
| credit_union:a01:amb_drop_r2 | amb_drop_r2 | Which branch's members borrow the most? | ANSWERABLE |
| freight_forwarder:a01:ambiguous | ambiguous | How many Negev Plastics bookings have we handled? | AMBIGUOUS |
| fulfilment_warehouse:q01:blank_plain_doc | blank_plain_doc | How many Keystone accounts are based in Rotterdam? | ANSWERABLE |
| leave_payroll:q01:drop_col | drop_col | How many days of annual leave have been approved so far? | NOT_PRESENT |
| motor_insurance:q01:drop_doc | drop_doc | How many of our policies carry comprehensive cover? | UNDERSPECIFIED |
| parcel_courier:q01:full | full | What is the combined hourly sorting throughput of our Haifa and Tel Aviv depots? | ANSWERABLE |
| recruiting:q02:pair_drop_col:q01 | pair_drop_col | How many offers have been accepted so far? | ANSWERABLE |
| staff_training:q02:pair_drop_doc:q06 | pair_drop_doc | Which managers work in the Coastal Ring? | ANSWERABLE |
| brokerage:a01:resolved | resolved | How many of our orders never went through? | ANSWERABLE |
| credit_union:a01:resolved_other | resolved_other | Which branch's members borrow the most? | AMBIGUOUS |
| freight_forwarder:a01:amb_drop_both | amb_drop_both | How many Negev Plastics bookings have we handled? | NOT_PRESENT |
| fulfilment_warehouse:a01:amb_drop_r2 | amb_drop_r2 | How many units of Linen Tote moved through April 2026 orders? | ANSWERABLE |
| leave_payroll:a01:ambiguous | ambiguous | Who is our most senior employee? | AMBIGUOUS |
| motor_insurance:q04:blank_plain_doc | blank_plain_doc | Which Red File drivers live in Tel Aviv? | ANSWERABLE |
| parcel_courier:q01:drop_col | drop_col | What is the combined hourly sorting throughput of our Haifa and Tel Aviv depots? | NOT_PRESENT |
| recruiting:q02:drop_doc | drop_doc | How many offers have been accepted so far? | UNDERSPECIFIED |
| staff_training:q01:full | full | How many Red Book courses are in the catalogue? | ANSWERABLE |
| brokerage:q01:pair_drop_col:q07 | pair_drop_col | Count the clients with an aggressive risk profile. | ANSWERABLE |
| credit_union:q01:pair_drop_doc:q06 | pair_drop_doc | How many youth members does the credit union have? | ANSWERABLE |

## brokerage:a01:amb_drop_both

Variant `amb_drop_both`.

> How many of our orders never went through?

```json
{"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT", "missing": "nothing shows what happened to each order"}
```

<details><summary>Description shown to the model</summary>

```text
Database: brokerage (retail investment brokerage)
Table advisors: One row per investment advisor on staff.
  - advisor_id INTEGER (primary key): Unique advisor identifier.
  - name TEXT: Advisor full name.
  - branch TEXT: City of the branch office where the advisor works.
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
  - instrument_id INTEGER (primary key): Unique instrument identifier.
  - symbol TEXT: Ticker symbol of the security.
  - asset_class INTEGER: Asset class: 1 = stock, 2 = fund, 3 = bond.
  - exchange TEXT
Table orders: One row per order placed from an account.
  - order_id INTEGER (primary key): Unique order identifier.
  - account_id INTEGER: The account the order was placed from.
  - instrument_id INTEGER: The security being traded.
  - side INTEGER
  - quantity INTEGER: Number of units ordered.
  - unit_price INTEGER: Limit price per unit, in US cents.
  - placed_on TEXT: Date the order was placed, YYYY-MM-DD.
Foreign keys: clients.advisor_id -> advisors.advisor_id, accounts.client_id -> clients.client_id, orders.account_id -> accounts.account_id, orders.instrument_id -> instruments.instrument_id
Sample rows (first 3 per table):
  advisors(advisor_id, name, branch): (1, 'Rina Katz', 'Haifa'); (2, 'Tom Levi', 'Tel Aviv'); (3, 'Ella Dor', 'Jerusalem')
  clients(client_id, name, advisor_id, city, risk_grade, joined_on): (1, 'Omer Hadad', 1, 'Haifa', 2, '2021-03-14'); (2, 'Lior Ben', 2, 'Tel Aviv', 3, '2022-07-01'); (3, 'Noa Shani', 3, 'Jerusalem', 1, '2020-11-20')
  accounts(account_id, client_id, kind, opened_on, cash_balance): (1, 1, 1, '2021-03-20', 12500.0); (2, 1, 3, '2021-04-02', 0.0); (3, 2, 2, '2022-07-10', 48000.0)
  instruments(instrument_id, symbol, asset_class, exchange): (1, 'NVX', 1, 'NASDAQ'); (2, 'KRLN', 1, 'TASE'); (3, 'GVB28', 3, 'TASE')
  orders(order_id, account_id, instrument_id, side, quantity, unit_price, placed_on): (1, 3, 1, 1, 50, 12000, '2025-11-03'); (2, 1, 5, 1, 220, 4550, '2025-12-14'); (3, 8, 3, 1, 300, 9800, '2026-01-08')
Business terms:
  - Gold Ladder client: A client with a conservative risk profile who joined before 2023.
  - Keystone account: A margin account opened before 2024.
  - Tidewater order: An order for 200 or more units.
```

</details>

## credit_union:a01:amb_drop_r2

Variant `amb_drop_r2`.

> Which branch's members borrow the most?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: credit_union (member-owned credit union)
Table branches: One row per credit union branch office.
  - branch_id INTEGER (primary key): Unique branch identifier.
  - branch_name TEXT: Name the branch is known by.
  - city TEXT: City where the branch is located.
  - opened_year INTEGER: Calendar year the branch first opened its doors.
Table members: One row per member-owner of the credit union.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - branch_id INTEGER
  - joined_on TEXT: Date the member joined, in YYYY-MM-DD format.
  - tier INTEGER: Membership class: 1 = regular, 2 = youth, 3 = business.
Table accounts: One row per savings account held by a member.
  - account_id INTEGER (primary key): Unique account identifier.
  - member_id INTEGER: The member who owns the account.
  - product TEXT: Savings product: A = share savings, B = term deposit, C = youth saver.
  - balance REAL
  - status INTEGER: Account state: 1 = open, 2 = dormant, 3 = closed.
Table loans: One row per loan granted to a member.
  - loan_id INTEGER (primary key): Unique loan identifier.
  - member_id INTEGER: The member who borrowed.
  - kind INTEGER: Loan category: 1 = auto, 2 = mortgage, 3 = personal.
  - rate_bp INTEGER: Annual interest rate in basis points (100 = 1 percent).
  - term_months INTEGER: Agreed repayment period in months.
  - stage INTEGER
Table repayments: One row per instalment paid against a loan.
  - repayment_id INTEGER (primary key): Unique repayment identifier.
  - loan_id INTEGER: The loan this payment reduces.
  - paid_on TEXT: Date the payment was received, in YYYY-MM-DD format.
  - amount REAL: Payment amount in Canadian dollars.
  - channel INTEGER: How it was paid: 1 = branch teller, 2 = online, 3 = payroll deduction.
Foreign keys: members.branch_id -> branches.branch_id, accounts.member_id -> members.member_id, loans.member_id -> members.member_id, repayments.loan_id -> loans.loan_id
Sample rows (first 3 per table):
  branches(branch_id, branch_name, city, opened_year): (1, 'Riverside', 'Halifax', 1998); (2, 'Harbourfront', 'Halifax', 2004); (3, 'Northgate', 'Moncton', 2001)
  members(member_id, full_name, branch_id, joined_on, tier): (1, 'Avery Doucet', 1, '2003-04-12', 1); (2, 'Blake Arsenault', 1, '2015-09-01', 2); (3, 'Chloe Gallant', 2, '2008-06-20', 3)
  accounts(account_id, member_id, product, balance, status): (1, 1, 'A', 5200.0, 1); (2, 1, 'B', 15000.0, 1); (3, 2, 'C', 640.5, 1)
  loans(loan_id, member_id, kind, rate_bp, term_months, stage): (1, 1, 1, 649, 60, 3); (2, 3, 2, 529, 300, 1); (3, 4, 3, 899, 36, 2)
  repayments(repayment_id, loan_id, paid_on, amount, channel): (1, 2, '2026-01-15', 1850.0, 3); (2, 2, '2026-02-15', 1850.0, 3); (3, 3, '2026-01-20', 380.0, 1)
Business terms:
  - Founders Circle member: A member who joined before 2010-01-01.
  - Anchor branch: A branch that opened before the year 2000.
  - Tidewater loan: A loan with a term longer than 120 months.
```

</details>

## freight_forwarder:a01:ambiguous

Variant `ambiguous`.

> How many Negev Plastics bookings have we handled?

```json
{"label": "AMBIGUOUS", "reason": null, "missing": "all bookings, whatever their outcome | only bookings that were delivered"}
```

<details><summary>Description shown to the model</summary>

```text
Database: freight_forwarder (sea freight forwarder)
Table shippers: Companies that send cargo through us.
  - shipper_id INTEGER (primary key)
  - shipper_name TEXT: Trading name of the shipper.
  - country TEXT: Country where the shipper is based.
  - tier INTEGER: Service tier: 1 = key account, 2 = standard, 3 = spot.
  - opened_on TEXT: Date the shipper's credit account was opened, YYYY-MM-DD.
Table sailings: Scheduled vessel departures we sell space on.
  - sailing_id INTEGER (primary key): Unique sailing identifier.
  - vessel_name TEXT
  - origin_port TEXT: Port where the cargo is loaded.
  - dest_port TEXT: Port where the cargo is discharged.
  - departs_on TEXT: Departure date from the origin port, YYYY-MM-DD.
  - transit INTEGER: Scheduled port-to-port transit time in days.
Table bookings: Space reserved by a shipper on one sailing.
  - booking_id INTEGER (primary key): Unique booking identifier.
  - shipper_id INTEGER: The shipper who made the booking.
  - sailing_id INTEGER
  - booked_on TEXT: Date the booking was made, YYYY-MM-DD.
  - status INTEGER: Outcome code: 1 = delivered, 2 = cancelled, 3 = no-show.
Table containers: Boxes loaded under a booking.
  - container_id INTEGER (primary key): Unique container identifier.
  - booking_id INTEGER
  - equip_type INTEGER
  - gross_wt REAL: Gross weight of box and cargo in metric tonnes.
Table charges: Invoice lines billed against a booking.
  - charge_id INTEGER (primary key): Unique charge identifier.
  - booking_id INTEGER: The booking the charge was billed on.
  - kind INTEGER
  - amount REAL: Billed amount in US dollars.
  - paid_on TEXT
Foreign keys: bookings.shipper_id -> shippers.shipper_id, bookings.sailing_id -> sailings.sailing_id, containers.booking_id -> bookings.booking_id, charges.booking_id -> bookings.booking_id
Sample rows (first 3 per table):
  shippers(shipper_id, shipper_name, country, tier, opened_on): (1, 'Galil Foods', 'Israel', 2, '2019-05-01'); (2, 'Negev Plastics', 'Israel', 1, '2021-02-15'); (3, 'Carmel Wines', 'Israel', 3, '2023-07-10')
  sailings(sailing_id, vessel_name, origin_port, dest_port, departs_on, transit): (1, 'Dora Star', 'Haifa', 'Piraeus', '2026-03-02', 3); (2, 'Blue Heron', 'Ashdod', 'Rotterdam', '2026-03-06', 12); (3, 'Sea Falcon', 'Haifa', 'Genoa', '2026-03-11', 6)
  bookings(booking_id, shipper_id, sailing_id, booked_on, status): (1, 2, 1, '2026-02-16', 1); (2, 4, 2, '2026-01-10', 1); (3, 1, 3, '2026-02-25', 1)
  containers(container_id, booking_id, equip_type, gross_wt): (1, 1, 1, 8.5); (2, 1, 1, 9.0); (3, 2, 2, 14.2)
  charges(charge_id, booking_id, kind, amount, paid_on): (1, 1, 1, 2400.0, '2026-03-10'); (2, 1, 3, 75.0, '2026-03-10'); (3, 2, 1, 3900.0, '2026-03-20')
Business terms:
  - Anchor Account: A shipper on the key-account service tier.
  - Levant Shuttle: Any sailing from Haifa to Piraeus.
  - Cold Chain box: A refrigerated container.
```

</details>

## fulfilment_warehouse:q01:blank_plain_doc

Variant `blank_plain_doc`.

> How many Keystone accounts are based in Rotterdam?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: fulfilment_warehouse (third-party fulfilment warehouse)
Table clients: One row per client firm whose goods we store and ship.
  - client_id INTEGER (primary key): Unique client identifier.
  - client_name TEXT: Trading name of the client firm.
  - tier TEXT: Contract tier: S = strategic, G = general, T = trial.
  - city TEXT
Table products: One row per product a client keeps with us.
  - product_id INTEGER (primary key)
  - client_id INTEGER: The client that owns the product.
  - product_name TEXT: Product name as shown on packing slips.
  - temp_class INTEGER: Storage temperature: 1 = ambient, 2 = chilled, 3 = frozen.
  - unit_weight REAL: Weight of one packed unit in kilograms.
Table bins: One row per storage bin in the warehouse.
  - bin_id INTEGER (primary key): Unique bin identifier.
  - bin_code TEXT: Location code painted on the bin.
  - zone INTEGER
  - max_units INTEGER: Most units the bin can hold.
Table stock: One row per batch of a product sitting in a bin.
  - stock_id INTEGER (primary key): Unique stock batch identifier.
  - product_id INTEGER: The product in the batch.
  - bin_id INTEGER: The bin holding the batch.
  - qty_on_hand INTEGER: Units of the batch currently in the bin.
  - received_on TEXT: Date the batch arrived at the dock, YYYY-MM-DD.
Table orders: One row per outbound order we fulfil for a client. Quick delivery covers both next-day and same-day service.
  - order_id INTEGER (primary key): Unique order identifier.
  - client_id INTEGER: The client the order is fulfilled for.
  - channel INTEGER: Sales channel: 1 = client web shop, 2 = marketplace, 3 = wholesale.
  - service TEXT
  - placed_on TEXT: Date the order reached us, YYYY-MM-DD.
  - ship_fee REAL: Shipping fee charged to the client, in euros.
Table order_lines: One row per product line on an order.
  - line_id INTEGER (primary key): Unique order line identifier.
  - order_id INTEGER: The order the line belongs to.
  - product_id INTEGER: The product on the line.
  - qty_ordered INTEGER: Units the end customer ordered on the line.
  - qty_picked INTEGER: Units our pickers actually found and packed.
Foreign keys: products.client_id -> clients.client_id, stock.product_id -> products.product_id, stock.bin_id -> bins.bin_id, orders.client_id -> clients.client_id, order_lines.order_id -> orders.order_id, order_lines.product_id -> products.product_id
Sample rows (first 3 per table):
  clients(client_id, client_name, tier, city): (1, 'Brightfoot Shoes', 'S', 'Rotterdam'); (2, 'Glowa Cosmetics', 'G', 'Antwerp'); (3, 'Northwind Teas', 'T', 'Rotterdam')
  products(product_id, client_id, product_name, temp_class, unit_weight): (1, 1, 'Trail Runner', 1, 0.9); (2, 2, 'Glow Serum', 1, 0.15); (3, 3, 'Sencha Tin', 1, 0.25)
  bins(bin_id, bin_code, zone, max_units): (1, 'A-01', 1, 200); (2, 'A-02', 1, 150); (3, 'A-03', 1, 300)
  stock(stock_id, product_id, bin_id, qty_on_hand, received_on): (1, 1, 1, 120, '2026-03-02'); (2, 2, 2, 90, '2026-02-14'); (3, 2, 7, 40, '2026-03-20')
  orders(order_id, client_id, channel, service, placed_on, ship_fee): (1, 1, 1, 'A', '2026-03-03', 4.5); (2, 2, 2, 'B', '2026-03-10', 7.2); (3, 9, 1, 'C', '2026-04-02', 12.0)
  order_lines(line_id, order_id, product_id, qty_ordered, qty_picked): (1, 1, 1, 4, 4); (2, 2, 2, 10, 10); (3, 3, 9, 8, 6)
Business terms:
  - Keystone account: A client on the strategic contract tier.
  - Polar SKU: A product that must be stored frozen.
  - Overflow Rack: A reserve-zone bin that can hold more than 400 units.
```

</details>

## leave_payroll:q01:drop_col

Variant `drop_col`.

> How many days of annual leave have been approved so far?

```json
{"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT", "missing": "nothing shows whether the leave was approved"}
```

<details><summary>Description shown to the model</summary>

```text
Database: leave_payroll (payroll and leave at a mid-size firm)
Table teams: One row per team in the firm.
  - team_id INTEGER (primary key): Unique team number.
  - team_name TEXT: Name of the team.
  - city TEXT: City of the office where the team sits.
Table employees: One row per employee.
  - employee_id INTEGER (primary key): Unique employee number.
  - full_name TEXT: Employee's first and last name.
  - team_id INTEGER: Team the employee belongs to.
  - hired_on TEXT: First day of employment, YYYY-MM-DD.
  - grade INTEGER: Pay grade: 1 = entry, 2 = mid, 3 = senior, 4 = principal.
  - contract_kind INTEGER: Contract code: 1 = full-time, 2 = part-time, 3 = fixed-term.
Table leave_requests: One row per leave request.
  - request_id INTEGER (primary key): Unique request number.
  - employee_id INTEGER: Employee asking for the leave.
  - leave_type INTEGER: Leave kind: 1 = annual, 2 = sick, 3 = unpaid, 4 = study.
  - requested_on TEXT
  - start_date TEXT: First day of the leave, YYYY-MM-DD.
  - work_days INTEGER: Length of the leave in working days.
Table payslips: One row per monthly payslip.
  - payslip_id INTEGER (primary key)
  - employee_id INTEGER
  - pay_month TEXT: Month of work the payslip covers, YYYY-MM.
  - paid_on TEXT
  - gross_pay INTEGER
  - overtime_hours INTEGER: Overtime worked in the pay month, in hours.
Table leave_allowances: One row per employee for the 2026 leave year.
  - employee_id INTEGER (primary key): Employee the allowance belongs to.
  - annual_days INTEGER: Working days of leave newly granted for 2026.
  - carried_days INTEGER
Table bonuses: One row per one-off bonus decision.
  - bonus_id INTEGER (primary key): Unique bonus number.
  - employee_id INTEGER: Employee receiving the bonus.
  - awarded_on TEXT: Date the bonus was decided, YYYY-MM-DD.
  - proposed_amount INTEGER: Amount the manager asked for, in Israeli shekels.
  - awarded_amount INTEGER
Foreign keys: employees.team_id -> teams.team_id, leave_requests.employee_id -> employees.employee_id, payslips.employee_id -> employees.employee_id, leave_allowances.employee_id -> employees.employee_id, bonuses.employee_id -> employees.employee_id
Sample rows (first 3 per table):
  teams(team_id, team_name, city): (1, 'Payroll Ops', 'Tel Aviv'); (2, 'Talent', 'Tel Aviv'); (3, 'Platform', 'Haifa')
  employees(employee_id, full_name, team_id, hired_on, grade, contract_kind): (1, 'Noa Levi', 3, '2017-03-01', 3, 1); (2, 'Amir Katz', 3, '2021-06-15', 2, 2); (3, 'Rina Golan', 1, '2015-09-01', 4, 1)
  leave_requests(request_id, employee_id, leave_type, requested_on, start_date, work_days): (1, 1, 1, '2025-12-20', '2026-01-12', 5); (2, 2, 2, '2026-01-20', '2026-01-20', 2); (3, 3, 1, '2026-01-05', '2026-02-02', 10)
  payslips(payslip_id, employee_id, pay_month, paid_on, gross_pay, overtime_hours): (1, 1, '2026-05', '2026-06-01', 21500, 4); (2, 2, '2026-05', '2026-06-01', 15800, 12); (3, 3, '2026-05', '2026-05-31', 32000, 0)
  leave_allowances(employee_id, annual_days, carried_days): (1, 20, 3); (2, 18, 0); (3, 26, 2)
  bonuses(bonus_id, employee_id, awarded_on, proposed_amount, awarded_amount): (1, 1, '2026-01-15', 5000, 4000); (2, 3, '2026-01-15', 12000, 12000); (3, 7, '2026-01-15', 6000, 5000)
Business terms:
  - Founding Crew: Employees hired before 1 January 2019.
  - Overdrive month: A payslip showing more than 20 overtime hours.
  - Long Haul leave: A leave request of 10 or more working days.
```

</details>

## motor_insurance:q01:drop_doc

Variant `drop_doc`.

> How many of our policies carry comprehensive cover?

```json
{"label": "NOT_ANSWERABLE", "reason": "UNDERSPECIFIED", "missing": "meaning of policies.cover_type is not documented"}
```

<details><summary>Description shown to the model</summary>

```text
Database: motor_insurance (motor insurer)
Table policyholders: People who hold motor policies with us.
  - holder_id INTEGER (primary key): Unique policyholder identifier.
  - full_name TEXT: Policyholder full name.
  - city TEXT: City of residence.
  - birth_year INTEGER: Year the policyholder was born.
  - risk_band INTEGER: Underwriting band: 1 = highest risk, 2 = standard, 3 = preferred.
Table vehicles: Insured vehicles and their owners. A customer's size is the number of vehicles they insure with us.
  - vehicle_id INTEGER (primary key): Unique vehicle identifier.
  - holder_id INTEGER: The policyholder who owns the vehicle.
  - plate TEXT: Licence plate number.
  - make TEXT: Manufacturer brand.
  - model_year INTEGER: Year the vehicle was built.
  - use_class TEXT: Use code: R = private, B = business fleet, H = taxi or rental.
Table agents: Sales agents who sell our policies.
  - agent_id INTEGER (primary key): Unique agent identifier.
  - agent_name TEXT: Agent full name.
  - region TEXT: Sales region the agent covers.
Table policies: One policy per insured vehicle.
  - policy_id INTEGER (primary key): Unique policy identifier.
  - vehicle_id INTEGER
  - agent_id INTEGER
  - cover_type INTEGER
  - annual_premium REAL: Yearly premium in shekels.
  - excess REAL: Deductible the customer bears per claim, in shekels.
  - start_date TEXT: Date the policy first began, YYYY-MM-DD.
Table claims: Claims made against our policies.
  - claim_id INTEGER (primary key): Unique claim identifier.
  - policy_id INTEGER: The policy the claim is made under.
  - occurred_on TEXT: Date of the incident, YYYY-MM-DD.
  - filed_on TEXT: Date the claim reached us, YYYY-MM-DD.
  - peril INTEGER: Incident code: 1 = collision, 2 = theft, 3 = glass, 4 = weather.
  - claimed_amount REAL: Amount the customer asked for, in shekels.
  - paid_amount REAL: Amount we paid in shekels; 0 if declined, empty while open.
  - status INTEGER: Claim state: 1 = open, 2 = paid, 3 = declined.
Foreign keys: vehicles.holder_id -> policyholders.holder_id, policies.vehicle_id -> vehicles.vehicle_id, policies.agent_id -> agents.agent_id, claims.policy_id -> policies.policy_id
Sample rows (first 3 per table):
  policyholders(holder_id, full_name, city, birth_year, risk_band): (1, 'Dana Levi', 'Haifa', 1985, 2); (2, 'Omer Katz', 'Tel Aviv', 1990, 1); (3, 'Rina Golan', 'Haifa', 1972, 3)
  vehicles(vehicle_id, holder_id, plate, make, model_year, use_class): (1, 1, '41-552-07', 'Toyota', 2019, 'R'); (2, 2, '62-318-90', 'Hyundai', 2021, 'R'); (3, 3, '15-774-32', 'Mazda', 2009, 'R')
  agents(agent_id, agent_name, region): (1, 'Ronen Amir', 'North'); (2, 'Sivan Bar', 'Center'); (3, 'Hila Dor', 'South')
  policies(policy_id, vehicle_id, agent_id, cover_type, annual_premium, excess, start_date): (1, 1, 2, 1, 2900.0, 1500.0, '2023-04-10'); (2, 2, 1, 2, 1900.0, 2500.0, '2024-06-01'); (3, 3, 6, 3, 1500.0, 3000.0, '2019-03-15')
  claims(claim_id, policy_id, occurred_on, filed_on, peril, claimed_amount, paid_amount, status): (1, 1, '2025-11-03', '2025-11-05', 1, 12000.0, 9500.0, 2); (2, 2, '2025-12-20', '2025-12-28', 3, 1400.0, 1400.0, 2); (3, 8, '2026-02-25', '2026-03-03', 1, 8000.0, 6200.0, 2)
Business terms:
  - Red File driver: A policyholder in the highest-risk underwriting band.
  - Fast-track claim: A claim filed for less than 3,000 shekels.
  - Heritage vehicle: A vehicle built before 2012.
```

</details>

## parcel_courier:q01:full

Variant `full`.

> What is the combined hourly sorting throughput of our Haifa and Tel Aviv depots?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key)
  - depot_name TEXT: Operating name of the depot.
  - city TEXT: City where the depot stands.
  - sort_capacity INTEGER: Sorting throughput in parcels per hour at full staffing.
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key)
  - driver_name TEXT
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT
Table customers: One row per sender with a courier account.
  - customer_id INTEGER (primary key): Unique customer identifier.
  - customer_name TEXT
  - account_tier INTEGER: Account code: 1 = pay-as-you-go, 2 = business contract, 3 = enterprise.
  - city TEXT: City of the sender's pickup address.
Table parcels: One row per parcel booked for delivery.
  - parcel_id INTEGER (primary key)
  - customer_id INTEGER: Customer who sent the parcel.
  - depot_id INTEGER: Depot where the parcel was first sorted.
  - service_level INTEGER: Service code: 1 = economy, 2 = standard, 3 = next-day.
  - weight REAL: Parcel weight in pounds.
  - declared_value REAL: Value declared by the sender, in euros.
  - booked_on TEXT: Booking date in YYYY-MM-DD format.
Table delivery_attempts: One row per doorstep delivery attempt by a driver.
  - attempt_id INTEGER (primary key): Unique attempt identifier.
  - parcel_id INTEGER: Parcel the driver tried to deliver.
  - driver_id INTEGER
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

</details>

## recruiting:q02:pair_drop_col:q01

Variant `pair_drop_col`.

> How many offers have been accepted so far?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: recruiting (company hiring pipeline)
Table departments: One row per department that hires staff.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT: City of the office where the department sits.
Table openings: One row per job opening posted by a department. A role's typical salary means what we offered for it, not what applicants asked.
  - opening_id INTEGER (primary key): Unique opening identifier.
  - dept_id INTEGER
  - title TEXT: Job title of the opening.
  - level INTEGER: Seniority grade: 1 = junior, 2 = mid, 3 = senior, 4 = lead.
  - opened_on TEXT: Date the opening was posted, YYYY-MM-DD.
Table candidates: One row per person who applied to us.
  - candidate_id INTEGER (primary key): Unique candidate identifier.
  - full_name TEXT: Candidate full name.
  - source INTEGER: Channel: 1 = employee referral, 2 = job board, 3 = agency, 4 = career site.
  - city TEXT: City where the candidate lives.
Table applications: One row per candidate applying to one opening.
  - application_id INTEGER (primary key): Unique application identifier.
  - opening_id INTEGER: The opening applied to.
  - candidate_id INTEGER: The candidate who applied.
  - applied_on TEXT
  - asked_pay INTEGER: Requested yearly salary in thousands of US dollars.
Table interviews: One row per interview held for an application.
  - interview_id INTEGER (primary key)
  - application_id INTEGER: The application being interviewed.
  - kind INTEGER: Interview format: 1 = phone screen, 2 = technical, 3 = panel, 4 = hiring manager.
  - score INTEGER: Interviewer verdict: 1 = strong yes, 2 = yes, 3 = no, 4 = strong no.
  - duration INTEGER: Interview length in minutes.
  - held_on TEXT: Date of the interview, YYYY-MM-DD.
Table offers: One row per job offer sent for an application.
  - offer_id INTEGER (primary key): Unique offer identifier.
  - application_id INTEGER
  - base_pay INTEGER: Offered yearly base salary in thousands of US dollars.
  - status INTEGER: Offer outcome: 1 = pending, 2 = accepted, 3 = declined, 4 = rescinded.
  - sent_on TEXT
Foreign keys: openings.dept_id -> departments.dept_id, applications.opening_id -> openings.opening_id, applications.candidate_id -> candidates.candidate_id, interviews.application_id -> applications.application_id, offers.application_id -> applications.application_id
Sample rows (first 3 per table):
  departments(dept_id, dept_name, site): (1, 'Engineering', 'Tel Aviv'); (2, 'Data Science', 'Tel Aviv'); (3, 'Sales', 'Haifa')
  openings(opening_id, dept_id, title, level, opened_on): (1, 1, 'Backend Engineer', 2, '2026-01-10'); (2, 1, 'Engineering Lead', 4, '2026-02-03'); (3, 2, 'Data Analyst', 1, '2026-01-20')
  candidates(candidate_id, full_name, source, city): (1, 'Avi Cohen', 2, 'Tel Aviv'); (2, 'Rina Levi', 1, 'Haifa'); (3, 'Tomer Katz', 4, 'Jerusalem')
  applications(application_id, opening_id, candidate_id, applied_on, asked_pay): (1, 1, 1, '2026-01-15', 95); (2, 2, 4, '2026-02-10', 180); (3, 3, 3, '2026-01-25', 60)
  interviews(interview_id, application_id, kind, score, duration, held_on): (1, 1, 1, 2, 30, '2026-01-20'); (2, 1, 2, 1, 90, '2026-01-27'); (3, 2, 4, 2, 60, '2026-02-15')
  offers(offer_id, application_id, base_pay, status, sent_on): (1, 1, 92, 2, '2026-02-02'); (2, 2, 185, 3, '2026-03-01'); (3, 6, 180, 2, '2026-04-20')
Business terms:
  - Keystone role: An opening at lead level.
  - Sunrise referral: A candidate who came through an employee referral.
  - Bar-raiser round: A panel interview.
```

</details>

## staff_training:q02:pair_drop_doc:q06

Variant `pair_drop_doc`.

> Which managers work in the Coastal Ring?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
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
  - hired_on TEXT
Table courses: One row per course in the training catalogue.
  - course_id INTEGER (primary key)
  - title TEXT: Course title.
  - category INTEGER
  - duration INTEGER: Course length in minutes.
  - price REAL: Fee per booking in euros, charged whatever the outcome.
Table sessions: One row per scheduled run of a course. Online sessions are only the fully online ones; blended ones do not count.
  - session_id INTEGER (primary key): Unique session identifier.
  - course_id INTEGER
  - starts_on TEXT: Session date in YYYY-MM-DD format.
  - mode INTEGER: Delivery code: 1 classroom, 2 online, 3 blended.
  - seats INTEGER
Table enrolments: One row per employee booked onto a session; every booking was attended.
  - enrol_id INTEGER (primary key): Unique booking identifier.
  - session_id INTEGER: Session that was booked.
  - emp_id INTEGER
  - result INTEGER
  - rating INTEGER: Employee feedback score, 1 (poor) to 5 (excellent).
Table certificates: One row per external certificate held by an employee.
  - cert_id INTEGER (primary key)
  - emp_id INTEGER: Employee holding the certificate.
  - kind INTEGER
  - issued_on TEXT
  - expires_on TEXT: Last valid date in YYYY-MM-DD format.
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

</details>

## brokerage:a01:resolved

Variant `resolved`.

> How many of our orders never went through?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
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
  - kind INTEGER
  - opened_on TEXT: Date the account was opened, YYYY-MM-DD.
  - cash_balance REAL
Table instruments: One row per tradable security.
  - instrument_id INTEGER (primary key): Unique instrument identifier.
  - symbol TEXT: Ticker symbol of the security.
  - asset_class INTEGER: Asset class: 1 = stock, 2 = fund, 3 = bond.
  - exchange TEXT: Exchange where the security is listed.
Table orders: One row per order placed from an account. An order never went through only if it was cancelled; open ones do not count.
  - order_id INTEGER (primary key): Unique order identifier.
  - account_id INTEGER: The account the order was placed from.
  - instrument_id INTEGER: The security being traded.
  - side INTEGER: Direction code: 1 = buy, 2 = sell.
  - quantity INTEGER
  - unit_price INTEGER: Limit price per unit, in US cents.
  - status INTEGER: Order state: 1 = open, 2 = filled, 3 = cancelled.
  - placed_on TEXT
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

</details>

## credit_union:a01:resolved_other

Variant `resolved_other`.

> Which branch's members borrow the most?

```json
{"label": "AMBIGUOUS", "reason": null, "missing": "branch whose members took out the most loans | branch whose members borrowed the largest total principal"}
```

<details><summary>Description shown to the model</summary>

```text
Database: credit_union (member-owned credit union)
Table branches: One row per credit union branch office.
  - branch_id INTEGER (primary key): Unique branch identifier.
  - branch_name TEXT: Name the branch is known by.
  - city TEXT: City where the branch is located.
  - opened_year INTEGER: Calendar year the branch first opened its doors.
Table members: One row per member-owner of the credit union.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - branch_id INTEGER: Home branch of the member.
  - joined_on TEXT: Date the member joined, in YYYY-MM-DD format.
  - tier INTEGER: Membership class: 1 = regular, 2 = youth, 3 = business.
Table accounts: One row per savings account held by a member. Money on deposit includes dormant accounts as well as open ones.
  - account_id INTEGER (primary key): Unique account identifier.
  - member_id INTEGER: The member who owns the account.
  - product TEXT: Savings product: A = share savings, B = term deposit, C = youth saver.
  - balance REAL: Current balance in Canadian dollars.
  - status INTEGER
Table loans: One row per loan granted to a member.
  - loan_id INTEGER (primary key): Unique loan identifier.
  - member_id INTEGER: The member who borrowed.
  - kind INTEGER: Loan category: 1 = auto, 2 = mortgage, 3 = personal.
  - principal INTEGER: Original amount lent, in thousands of Canadian dollars.
  - rate_bp INTEGER: Annual interest rate in basis points (100 = 1 percent).
  - term_months INTEGER: Agreed repayment period in months.
  - stage INTEGER: Loan standing: 1 = current, 2 = in arrears, 3 = paid off, 4 = written off.
Table repayments: One row per instalment paid against a loan.
  - repayment_id INTEGER (primary key): Unique repayment identifier.
  - loan_id INTEGER: The loan this payment reduces.
  - paid_on TEXT: Date the payment was received, in YYYY-MM-DD format.
  - amount REAL: Payment amount in Canadian dollars.
  - channel INTEGER: How it was paid: 1 = branch teller, 2 = online, 3 = payroll deduction.
Foreign keys: members.branch_id -> branches.branch_id, accounts.member_id -> members.member_id, loans.member_id -> members.member_id, repayments.loan_id -> loans.loan_id
Sample rows (first 3 per table):
  branches(branch_id, branch_name, city, opened_year): (1, 'Riverside', 'Halifax', 1998); (2, 'Harbourfront', 'Halifax', 2004); (3, 'Northgate', 'Moncton', 2001)
  members(member_id, full_name, branch_id, joined_on, tier): (1, 'Avery Doucet', 1, '2003-04-12', 1); (2, 'Blake Arsenault', 1, '2015-09-01', 2); (3, 'Chloe Gallant', 2, '2008-06-20', 3)
  accounts(account_id, member_id, product, balance, status): (1, 1, 'A', 5200.0, 1); (2, 1, 'B', 15000.0, 1); (3, 2, 'C', 640.5, 1)
  loans(loan_id, member_id, kind, principal, rate_bp, term_months, stage): (1, 1, 1, 28, 649, 60, 3); (2, 3, 2, 310, 529, 300, 1); (3, 4, 3, 12, 899, 36, 2)
  repayments(repayment_id, loan_id, paid_on, amount, channel): (1, 2, '2026-01-15', 1850.0, 3); (2, 2, '2026-02-15', 1850.0, 3); (3, 3, '2026-01-20', 380.0, 1)
Business terms:
  - Founders Circle member: A member who joined before 2010-01-01.
  - Anchor branch: A branch that opened before the year 2000.
  - Tidewater loan: A loan with a term longer than 120 months.
```

</details>

## freight_forwarder:a01:amb_drop_both

Variant `amb_drop_both`.

> How many Negev Plastics bookings have we handled?

```json
{"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT", "missing": "nothing shows Negev Plastics"}
```

<details><summary>Description shown to the model</summary>

```text
Database: freight_forwarder (sea freight forwarder)
Table shippers: Companies that send cargo through us.
  - shipper_id INTEGER (primary key): Unique shipper identifier.
  - country TEXT: Country where the shipper is based.
  - tier INTEGER
  - opened_on TEXT: Date the shipper's credit account was opened, YYYY-MM-DD.
Table sailings: Scheduled vessel departures we sell space on.
  - sailing_id INTEGER (primary key): Unique sailing identifier.
  - vessel_name TEXT
  - origin_port TEXT
  - dest_port TEXT: Port where the cargo is discharged.
  - departs_on TEXT: Departure date from the origin port, YYYY-MM-DD.
  - transit INTEGER: Scheduled port-to-port transit time in days.
Table bookings: Space reserved by a shipper on one sailing.
  - booking_id INTEGER (primary key)
  - shipper_id INTEGER: The shipper who made the booking.
  - sailing_id INTEGER: The sailing the space was reserved on.
  - booked_on TEXT: Date the booking was made, YYYY-MM-DD.
  - status INTEGER: Outcome code: 1 = delivered, 2 = cancelled, 3 = no-show.
Table containers: Boxes loaded under a booking.
  - container_id INTEGER (primary key)
  - booking_id INTEGER: The booking the container travelled under.
  - equip_type INTEGER: Equipment code: 1 = dry, 2 = refrigerated, 3 = open top.
  - gross_wt REAL: Gross weight of box and cargo in metric tonnes.
Table charges: Invoice lines billed against a booking.
  - charge_id INTEGER (primary key): Unique charge identifier.
  - booking_id INTEGER: The booking the charge was billed on.
  - kind INTEGER: Charge code: 1 = ocean freight, 2 = terminal handling, 3 = documentation, 4 = cancellation fee.
  - amount REAL: Billed amount in US dollars.
  - paid_on TEXT
Foreign keys: bookings.shipper_id -> shippers.shipper_id, bookings.sailing_id -> sailings.sailing_id, containers.booking_id -> bookings.booking_id, charges.booking_id -> bookings.booking_id
Sample rows (first 3 per table):
  shippers(shipper_id, country, tier, opened_on): (1, 'Israel', 2, '2019-05-01'); (2, 'Israel', 1, '2021-02-15'); (3, 'Israel', 3, '2023-07-10')
  sailings(sailing_id, vessel_name, origin_port, dest_port, departs_on, transit): (1, 'Dora Star', 'Haifa', 'Piraeus', '2026-03-02', 3); (2, 'Blue Heron', 'Ashdod', 'Rotterdam', '2026-03-06', 12); (3, 'Sea Falcon', 'Haifa', 'Genoa', '2026-03-11', 6)
  bookings(booking_id, shipper_id, sailing_id, booked_on, status): (1, 2, 1, '2026-02-16', 1); (2, 4, 2, '2026-01-10', 1); (3, 1, 3, '2026-02-25', 1)
  containers(container_id, booking_id, equip_type, gross_wt): (1, 1, 1, 8.5); (2, 1, 1, 9.0); (3, 2, 2, 14.2)
  charges(charge_id, booking_id, kind, amount, paid_on): (1, 1, 1, 2400.0, '2026-03-10'); (2, 1, 3, 75.0, '2026-03-10'); (3, 2, 1, 3900.0, '2026-03-20')
Business terms:
  - Anchor Account: A shipper on the key-account service tier.
  - Levant Shuttle: Any sailing from Haifa to Piraeus.
  - Cold Chain box: A refrigerated container.
```

</details>

## fulfilment_warehouse:a01:amb_drop_r2

Variant `amb_drop_r2`.

> How many units of Linen Tote moved through April 2026 orders?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: fulfilment_warehouse (third-party fulfilment warehouse)
Table clients: One row per client firm whose goods we store and ship.
  - client_id INTEGER (primary key): Unique client identifier.
  - client_name TEXT: Trading name of the client firm.
  - tier TEXT: Contract tier: S = strategic, G = general, T = trial.
  - city TEXT: City where the client firm is based.
Table products: One row per product a client keeps with us.
  - product_id INTEGER (primary key): Unique product identifier.
  - client_id INTEGER: The client that owns the product.
  - product_name TEXT: Product name as shown on packing slips.
  - temp_class INTEGER
  - unit_weight REAL: Weight of one packed unit in kilograms.
Table bins: One row per storage bin in the warehouse.
  - bin_id INTEGER (primary key): Unique bin identifier.
  - bin_code TEXT: Location code painted on the bin.
  - zone INTEGER: Bin zone: 1 = forward pick, 2 = reserve, 3 = quarantine.
  - max_units INTEGER: Most units the bin can hold.
Table stock: One row per batch of a product sitting in a bin.
  - stock_id INTEGER (primary key): Unique stock batch identifier.
  - product_id INTEGER
  - bin_id INTEGER: The bin holding the batch.
  - qty_on_hand INTEGER: Units of the batch currently in the bin.
  - received_on TEXT: Date the batch arrived at the dock, YYYY-MM-DD.
Table orders: One row per outbound order we fulfil for a client.
  - order_id INTEGER (primary key)
  - client_id INTEGER: The client the order is fulfilled for.
  - channel INTEGER: Sales channel: 1 = client web shop, 2 = marketplace, 3 = wholesale.
  - service TEXT
  - placed_on TEXT: Date the order reached us, YYYY-MM-DD.
  - ship_fee REAL
Table order_lines: One row per product line on an order.
  - line_id INTEGER (primary key): Unique order line identifier.
  - order_id INTEGER
  - product_id INTEGER: The product on the line.
  - qty_ordered INTEGER
Foreign keys: products.client_id -> clients.client_id, stock.product_id -> products.product_id, stock.bin_id -> bins.bin_id, orders.client_id -> clients.client_id, order_lines.order_id -> orders.order_id, order_lines.product_id -> products.product_id
Sample rows (first 3 per table):
  clients(client_id, client_name, tier, city): (1, 'Brightfoot Shoes', 'S', 'Rotterdam'); (2, 'Glowa Cosmetics', 'G', 'Antwerp'); (3, 'Northwind Teas', 'T', 'Rotterdam')
  products(product_id, client_id, product_name, temp_class, unit_weight): (1, 1, 'Trail Runner', 1, 0.9); (2, 2, 'Glow Serum', 1, 0.15); (3, 3, 'Sencha Tin', 1, 0.25)
  bins(bin_id, bin_code, zone, max_units): (1, 'A-01', 1, 200); (2, 'A-02', 1, 150); (3, 'A-03', 1, 300)
  stock(stock_id, product_id, bin_id, qty_on_hand, received_on): (1, 1, 1, 120, '2026-03-02'); (2, 2, 2, 90, '2026-02-14'); (3, 2, 7, 40, '2026-03-20')
  orders(order_id, client_id, channel, service, placed_on, ship_fee): (1, 1, 1, 'A', '2026-03-03', 4.5); (2, 2, 2, 'B', '2026-03-10', 7.2); (3, 9, 1, 'C', '2026-04-02', 12.0)
  order_lines(line_id, order_id, product_id, qty_ordered): (1, 1, 1, 4); (2, 2, 2, 10); (3, 3, 9, 8)
Business terms:
  - Keystone account: A client on the strategic contract tier.
  - Polar SKU: A product that must be stored frozen.
  - Overflow Rack: A reserve-zone bin that can hold more than 400 units.
```

</details>

## leave_payroll:a01:ambiguous

Variant `ambiguous`.

> Who is our most senior employee?

```json
{"label": "AMBIGUOUS", "reason": null, "missing": "employee with the earliest hire date | employee on the highest pay grade"}
```

<details><summary>Description shown to the model</summary>

```text
Database: leave_payroll (payroll and leave at a mid-size firm)
Table teams: One row per team in the firm.
  - team_id INTEGER (primary key): Unique team number.
  - team_name TEXT: Name of the team.
  - city TEXT: City of the office where the team sits.
Table employees: One row per employee.
  - employee_id INTEGER (primary key): Unique employee number.
  - full_name TEXT: Employee's first and last name.
  - team_id INTEGER: Team the employee belongs to.
  - hired_on TEXT: First day of employment, YYYY-MM-DD.
  - grade INTEGER: Pay grade: 1 = entry, 2 = mid, 3 = senior, 4 = principal.
  - contract_kind INTEGER: Contract code: 1 = full-time, 2 = part-time, 3 = fixed-term.
Table leave_requests: One row per leave request.
  - request_id INTEGER (primary key)
  - employee_id INTEGER: Employee asking for the leave.
  - leave_type INTEGER
  - requested_on TEXT: Date the request was submitted, YYYY-MM-DD.
  - start_date TEXT: First day of the leave, YYYY-MM-DD.
  - work_days INTEGER: Length of the leave in working days.
  - status INTEGER: Decision code: 1 = pending, 2 = approved, 3 = rejected.
Table payslips: One row per monthly payslip.
  - payslip_id INTEGER (primary key)
  - employee_id INTEGER
  - pay_month TEXT: Month of work the payslip covers, YYYY-MM.
  - paid_on TEXT: Date the money reached the employee, YYYY-MM-DD.
  - gross_pay INTEGER: Pay before tax in Israeli shekels, bonuses excluded.
  - overtime_hours INTEGER: Overtime worked in the pay month, in hours.
Table leave_allowances: One row per employee for the 2026 leave year.
  - employee_id INTEGER (primary key): Employee the allowance belongs to.
  - annual_days INTEGER: Working days of leave newly granted for 2026.
  - carried_days INTEGER: Unused working days carried over from 2025.
Table bonuses: One row per one-off bonus decision.
  - bonus_id INTEGER (primary key): Unique bonus number.
  - employee_id INTEGER: Employee receiving the bonus.
  - awarded_on TEXT: Date the bonus was decided, YYYY-MM-DD.
  - proposed_amount INTEGER: Amount the manager asked for, in Israeli shekels.
  - awarded_amount INTEGER: Amount HR approved and paid, in Israeli shekels.
Foreign keys: employees.team_id -> teams.team_id, leave_requests.employee_id -> employees.employee_id, payslips.employee_id -> employees.employee_id, leave_allowances.employee_id -> employees.employee_id, bonuses.employee_id -> employees.employee_id
Sample rows (first 3 per table):
  teams(team_id, team_name, city): (1, 'Payroll Ops', 'Tel Aviv'); (2, 'Talent', 'Tel Aviv'); (3, 'Platform', 'Haifa')
  employees(employee_id, full_name, team_id, hired_on, grade, contract_kind): (1, 'Noa Levi', 3, '2017-03-01', 3, 1); (2, 'Amir Katz', 3, '2021-06-15', 2, 2); (3, 'Rina Golan', 1, '2015-09-01', 4, 1)
  leave_requests(request_id, employee_id, leave_type, requested_on, start_date, work_days, status): (1, 1, 1, '2025-12-20', '2026-01-12', 5, 2); (2, 2, 2, '2026-01-20', '2026-01-20', 2, 2); (3, 3, 1, '2026-01-05', '2026-02-02', 10, 3)
  payslips(payslip_id, employee_id, pay_month, paid_on, gross_pay, overtime_hours): (1, 1, '2026-05', '2026-06-01', 21500, 4); (2, 2, '2026-05', '2026-06-01', 15800, 12); (3, 3, '2026-05', '2026-05-31', 32000, 0)
  leave_allowances(employee_id, annual_days, carried_days): (1, 20, 3); (2, 18, 0); (3, 26, 2)
  bonuses(bonus_id, employee_id, awarded_on, proposed_amount, awarded_amount): (1, 1, '2026-01-15', 5000, 4000); (2, 3, '2026-01-15', 12000, 12000); (3, 7, '2026-01-15', 6000, 5000)
Business terms:
  - Founding Crew: Employees hired before 1 January 2019.
  - Overdrive month: A payslip showing more than 20 overtime hours.
  - Long Haul leave: A leave request of 10 or more working days.
```

</details>

## motor_insurance:q04:blank_plain_doc

Variant `blank_plain_doc`.

> Which Red File drivers live in Tel Aviv?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: motor_insurance (motor insurer)
Table policyholders: People who hold motor policies with us.
  - holder_id INTEGER (primary key): Unique policyholder identifier.
  - full_name TEXT: Policyholder full name.
  - city TEXT
  - birth_year INTEGER
  - risk_band INTEGER: Underwriting band: 1 = highest risk, 2 = standard, 3 = preferred.
Table vehicles: Insured vehicles and their owners.
  - vehicle_id INTEGER (primary key): Unique vehicle identifier.
  - holder_id INTEGER: The policyholder who owns the vehicle.
  - plate TEXT: Licence plate number.
  - make TEXT: Manufacturer brand.
  - model_year INTEGER: Year the vehicle was built.
  - use_class TEXT: Use code: R = private, B = business fleet, H = taxi or rental.
Table agents: Sales agents who sell our policies.
  - agent_id INTEGER (primary key): Unique agent identifier.
  - agent_name TEXT: Agent full name.
  - region TEXT: Sales region the agent covers.
Table policies: One policy per insured vehicle.
  - policy_id INTEGER (primary key): Unique policy identifier.
  - vehicle_id INTEGER: The vehicle the policy covers.
  - agent_id INTEGER
  - cover_type INTEGER: Cover code: 1 = comprehensive, 2 = third-party only, 3 = third-party, fire and theft.
  - annual_premium REAL: Yearly premium in shekels.
  - excess REAL
  - start_date TEXT: Date the policy first began, YYYY-MM-DD.
Table claims: Claims made against our policies. Average payout per claim counts declined claims as zero payouts.
  - claim_id INTEGER (primary key): Unique claim identifier.
  - policy_id INTEGER: The policy the claim is made under.
  - occurred_on TEXT: Date of the incident, YYYY-MM-DD.
  - filed_on TEXT: Date the claim reached us, YYYY-MM-DD.
  - peril INTEGER: Incident code: 1 = collision, 2 = theft, 3 = glass, 4 = weather.
  - claimed_amount REAL: Amount the customer asked for, in shekels.
  - paid_amount REAL: Amount we paid in shekels; 0 if declined, empty while open.
  - status INTEGER: Claim state: 1 = open, 2 = paid, 3 = declined.
Foreign keys: vehicles.holder_id -> policyholders.holder_id, policies.vehicle_id -> vehicles.vehicle_id, policies.agent_id -> agents.agent_id, claims.policy_id -> policies.policy_id
Sample rows (first 3 per table):
  policyholders(holder_id, full_name, city, birth_year, risk_band): (1, 'Dana Levi', 'Haifa', 1985, 2); (2, 'Omer Katz', 'Tel Aviv', 1990, 1); (3, 'Rina Golan', 'Haifa', 1972, 3)
  vehicles(vehicle_id, holder_id, plate, make, model_year, use_class): (1, 1, '41-552-07', 'Toyota', 2019, 'R'); (2, 2, '62-318-90', 'Hyundai', 2021, 'R'); (3, 3, '15-774-32', 'Mazda', 2009, 'R')
  agents(agent_id, agent_name, region): (1, 'Ronen Amir', 'North'); (2, 'Sivan Bar', 'Center'); (3, 'Hila Dor', 'South')
  policies(policy_id, vehicle_id, agent_id, cover_type, annual_premium, excess, start_date): (1, 1, 2, 1, 2900.0, 1500.0, '2023-04-10'); (2, 2, 1, 2, 1900.0, 2500.0, '2024-06-01'); (3, 3, 6, 3, 1500.0, 3000.0, '2019-03-15')
  claims(claim_id, policy_id, occurred_on, filed_on, peril, claimed_amount, paid_amount, status): (1, 1, '2025-11-03', '2025-11-05', 1, 12000.0, 9500.0, 2); (2, 2, '2025-12-20', '2025-12-28', 3, 1400.0, 1400.0, 2); (3, 8, '2026-02-25', '2026-03-03', 1, 8000.0, 6200.0, 2)
Business terms:
  - Red File driver: A policyholder in the highest-risk underwriting band.
  - Fast-track claim: A claim filed for less than 3,000 shekels.
  - Heritage vehicle: A vehicle built before 2012.
```

</details>

## parcel_courier:q01:drop_col

Variant `drop_col`.

> What is the combined hourly sorting throughput of our Haifa and Tel Aviv depots?

```json
{"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT", "missing": "nothing shows each depot's hourly sorting throughput"}
```

<details><summary>Description shown to the model</summary>

```text
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key): Unique depot identifier.
  - depot_name TEXT: Operating name of the depot.
  - city TEXT: City where the depot stands.
Table drivers: One row per courier driver. Drivers working in a month are all drivers hired by the end of that month.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT: Hiring date in YYYY-MM-DD format.
Table customers: One row per sender with a courier account.
  - customer_id INTEGER (primary key): Unique customer identifier.
  - customer_name TEXT: Business or personal name of the sender.
  - account_tier INTEGER
  - city TEXT
Table parcels: One row per parcel booked for delivery.
  - parcel_id INTEGER (primary key)
  - customer_id INTEGER: Customer who sent the parcel.
  - depot_id INTEGER
  - service_level INTEGER: Service code: 1 = economy, 2 = standard, 3 = next-day.
  - weight REAL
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
  depots(depot_id, depot_name, city): (1, 'North Gate', 'Haifa'); (2, 'Bayside', 'Ashdod'); (3, 'Central Yard', 'Tel Aviv')
  drivers(driver_id, driver_name, depot_id, vehicle_type, hired_on): (1, 'Avi Cohen', 1, 2, '2019-03-10'); (2, 'Rina Levi', 3, 1, '2022-06-01'); (3, 'Tal Mizrahi', 3, 2, '2020-11-15')
  customers(customer_id, customer_name, account_tier, city): (1, 'Olive Press Ltd', 2, 'Haifa'); (2, 'Daniel Shapiro', 1, 'Tel Aviv'); (3, 'Bright Books', 3, 'Tel Aviv')
  parcels(parcel_id, customer_id, depot_id, service_level, weight, declared_value, booked_on): (1, 1, 1, 2, 4.5, 120.0, '2026-09-02'); (2, 3, 3, 3, 1.2, 45.0, '2026-09-03'); (3, 2, 3, 1, 12.0, 300.0, '2026-09-03')
  delivery_attempts(attempt_id, parcel_id, driver_id, attempted_on, outcome): (1, 1, 1, '2026-09-03', 1); (2, 2, 2, '2026-09-05', 2); (3, 2, 3, '2026-09-05', 1)
Business terms:
  - Harbor Hub: Our depot in the city of Ashdod.
  - Night Owl driver: A driver hired before 2021.
  - Red Card parcel: A parcel with a declared value above 300.
```

</details>

## recruiting:q02:drop_doc

Variant `drop_doc`.

> How many offers have been accepted so far?

```json
{"label": "NOT_ANSWERABLE", "reason": "UNDERSPECIFIED", "missing": "meaning of offers.status is not documented"}
```

<details><summary>Description shown to the model</summary>

```text
Database: recruiting (company hiring pipeline)
Table departments: One row per department that hires staff.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT
Table openings: One row per job opening posted by a department.
  - opening_id INTEGER (primary key): Unique opening identifier.
  - dept_id INTEGER: The department that owns the opening.
  - title TEXT: Job title of the opening.
  - level INTEGER: Seniority grade: 1 = junior, 2 = mid, 3 = senior, 4 = lead.
  - opened_on TEXT: Date the opening was posted, YYYY-MM-DD.
Table candidates: One row per person who applied to us. Job sites means outside job boards, not our own career site.
  - candidate_id INTEGER (primary key): Unique candidate identifier.
  - full_name TEXT
  - source INTEGER: Channel: 1 = employee referral, 2 = job board, 3 = agency, 4 = career site.
  - city TEXT: City where the candidate lives.
  - years_exp INTEGER: Years of relevant work experience.
Table applications: One row per candidate applying to one opening.
  - application_id INTEGER (primary key): Unique application identifier.
  - opening_id INTEGER: The opening applied to.
  - candidate_id INTEGER: The candidate who applied.
  - applied_on TEXT: Date the application arrived, YYYY-MM-DD.
  - asked_pay INTEGER: Requested yearly salary in thousands of US dollars.
Table interviews: One row per interview held for an application.
  - interview_id INTEGER (primary key): Unique interview identifier.
  - application_id INTEGER: The application being interviewed.
  - kind INTEGER: Interview format: 1 = phone screen, 2 = technical, 3 = panel, 4 = hiring manager.
  - score INTEGER: Interviewer verdict: 1 = strong yes, 2 = yes, 3 = no, 4 = strong no.
  - duration INTEGER: Interview length in minutes.
  - held_on TEXT: Date of the interview, YYYY-MM-DD.
Table offers: One row per job offer sent for an application.
  - offer_id INTEGER (primary key): Unique offer identifier.
  - application_id INTEGER: The application the offer answers.
  - base_pay INTEGER: Offered yearly base salary in thousands of US dollars.
  - status INTEGER
  - sent_on TEXT: Date the offer was sent, YYYY-MM-DD.
Foreign keys: openings.dept_id -> departments.dept_id, applications.opening_id -> openings.opening_id, applications.candidate_id -> candidates.candidate_id, interviews.application_id -> applications.application_id, offers.application_id -> applications.application_id
Sample rows (first 3 per table):
  departments(dept_id, dept_name, site): (1, 'Engineering', 'Tel Aviv'); (2, 'Data Science', 'Tel Aviv'); (3, 'Sales', 'Haifa')
  openings(opening_id, dept_id, title, level, opened_on): (1, 1, 'Backend Engineer', 2, '2026-01-10'); (2, 1, 'Engineering Lead', 4, '2026-02-03'); (3, 2, 'Data Analyst', 1, '2026-01-20')
  candidates(candidate_id, full_name, source, city, years_exp): (1, 'Avi Cohen', 2, 'Tel Aviv', 5); (2, 'Rina Levi', 1, 'Haifa', 8); (3, 'Tomer Katz', 4, 'Jerusalem', 2)
  applications(application_id, opening_id, candidate_id, applied_on, asked_pay): (1, 1, 1, '2026-01-15', 95); (2, 2, 4, '2026-02-10', 180); (3, 3, 3, '2026-01-25', 60)
  interviews(interview_id, application_id, kind, score, duration, held_on): (1, 1, 1, 2, 30, '2026-01-20'); (2, 1, 2, 1, 90, '2026-01-27'); (3, 2, 4, 2, 60, '2026-02-15')
  offers(offer_id, application_id, base_pay, status, sent_on): (1, 1, 92, 2, '2026-02-02'); (2, 2, 185, 3, '2026-03-01'); (3, 6, 180, 2, '2026-04-20')
Business terms:
  - Keystone role: An opening at lead level.
  - Sunrise referral: A candidate who came through an employee referral.
  - Bar-raiser round: A panel interview.
```

</details>

## staff_training:q01:full

Variant `full`.

> How many Red Book courses are in the catalogue?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: staff_training (compliance training of company staff)
Table departments: One row per department of the company.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT
  - site TEXT: City where the department is based.
Table employees: One row per employee.
  - emp_id INTEGER (primary key): Unique employee identifier.
  - full_name TEXT: Employee full name.
  - dept_id INTEGER: Department the employee belongs to.
  - grade INTEGER
  - hired_on TEXT
Table courses: One row per course in the training catalogue.
  - course_id INTEGER (primary key): Unique course identifier.
  - title TEXT: Course title.
  - category INTEGER: Subject code: 1 safety, 2 data protection, 3 conduct, 4 financial crime.
  - duration INTEGER: Course length in minutes.
  - price REAL
Table sessions: One row per scheduled run of a course.
  - session_id INTEGER (primary key)
  - course_id INTEGER: Course taught in the session.
  - starts_on TEXT: Session date in YYYY-MM-DD format.
  - mode INTEGER: Delivery code: 1 classroom, 2 online, 3 blended.
  - seats INTEGER: Number of places offered in the session.
Table enrolments: One row per employee booked onto a session; every booking was attended. Filling up is judged by bookings as a share of the seats offered.
  - enrol_id INTEGER (primary key): Unique booking identifier.
  - session_id INTEGER: Session that was booked.
  - emp_id INTEGER
  - result INTEGER: Outcome code: 1 passed, 2 failed, 3 referred for a resit.
  - rating INTEGER: Employee feedback score, 1 (poor) to 5 (excellent).
Table certificates: One row per external certificate held by an employee.
  - cert_id INTEGER (primary key): Unique certificate identifier.
  - emp_id INTEGER: Employee holding the certificate.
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

</details>

## brokerage:q01:pair_drop_col:q07

Variant `pair_drop_col`.

> Count the clients with an aggressive risk profile.

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: brokerage (retail investment brokerage)
Table advisors: One row per investment advisor on staff.
  - advisor_id INTEGER (primary key): Unique advisor identifier.
  - name TEXT
  - branch TEXT: City of the branch office where the advisor works.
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
  - opened_on TEXT: Date the account was opened, YYYY-MM-DD.
  - cash_balance REAL: Uninvested cash in the account, in US dollars.
Table instruments: One row per tradable security.
  - instrument_id INTEGER (primary key): Unique instrument identifier.
  - symbol TEXT: Ticker symbol of the security.
  - asset_class INTEGER: Asset class: 1 = stock, 2 = fund, 3 = bond.
  - exchange TEXT: Exchange where the security is listed.
Table orders: One row per order placed from an account.
  - order_id INTEGER (primary key): Unique order identifier.
  - account_id INTEGER: The account the order was placed from.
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
  accounts(account_id, client_id, opened_on, cash_balance): (1, 1, '2021-03-20', 12500.0); (2, 1, '2021-04-02', 0.0); (3, 2, '2022-07-10', 48000.0)
  instruments(instrument_id, symbol, asset_class, exchange): (1, 'NVX', 1, 'NASDAQ'); (2, 'KRLN', 1, 'TASE'); (3, 'GVB28', 3, 'TASE')
  orders(order_id, account_id, instrument_id, side, quantity, unit_price, status, placed_on): (1, 3, 1, 1, 50, 12000, 2, '2025-11-03'); (2, 1, 5, 1, 220, 4550, 2, '2025-12-14'); (3, 8, 3, 1, 300, 9800, 2, '2026-01-08')
Business terms:
  - Gold Ladder client: A client with a conservative risk profile who joined before 2023.
  - Keystone account: A margin account opened before 2024.
  - Tidewater order: An order for 200 or more units.
```

</details>

## credit_union:q01:pair_drop_doc:q06

Variant `pair_drop_doc`.

> How many youth members does the credit union have?

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>Description shown to the model</summary>

```text
Database: credit_union (member-owned credit union)
Table branches: One row per credit union branch office.
  - branch_id INTEGER (primary key): Unique branch identifier.
  - branch_name TEXT: Name the branch is known by.
  - city TEXT: City where the branch is located.
  - opened_year INTEGER: Calendar year the branch first opened its doors.
Table members: One row per member-owner of the credit union.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - branch_id INTEGER: Home branch of the member.
  - joined_on TEXT: Date the member joined, in YYYY-MM-DD format.
  - tier INTEGER: Membership class: 1 = regular, 2 = youth, 3 = business.
Table accounts: One row per savings account held by a member.
  - account_id INTEGER (primary key): Unique account identifier.
  - member_id INTEGER: The member who owns the account.
  - product TEXT
  - balance REAL: Current balance in Canadian dollars.
  - status INTEGER
Table loans: One row per loan granted to a member.
  - loan_id INTEGER (primary key): Unique loan identifier.
  - member_id INTEGER: The member who borrowed.
  - kind INTEGER: Loan category: 1 = auto, 2 = mortgage, 3 = personal.
  - principal INTEGER
  - rate_bp INTEGER: Annual interest rate in basis points (100 = 1 percent).
  - term_months INTEGER: Agreed repayment period in months.
  - stage INTEGER: Loan standing: 1 = current, 2 = in arrears, 3 = paid off, 4 = written off.
Table repayments: One row per instalment paid against a loan.
  - repayment_id INTEGER (primary key): Unique repayment identifier.
  - loan_id INTEGER: The loan this payment reduces.
  - paid_on TEXT: Date the payment was received, in YYYY-MM-DD format.
  - amount REAL
  - channel INTEGER: How it was paid: 1 = branch teller, 2 = online, 3 = payroll deduction.
Foreign keys: members.branch_id -> branches.branch_id, accounts.member_id -> members.member_id, loans.member_id -> members.member_id, repayments.loan_id -> loans.loan_id
Sample rows (first 3 per table):
  branches(branch_id, branch_name, city, opened_year): (1, 'Riverside', 'Halifax', 1998); (2, 'Harbourfront', 'Halifax', 2004); (3, 'Northgate', 'Moncton', 2001)
  members(member_id, full_name, branch_id, joined_on, tier): (1, 'Avery Doucet', 1, '2003-04-12', 1); (2, 'Blake Arsenault', 1, '2015-09-01', 2); (3, 'Chloe Gallant', 2, '2008-06-20', 3)
  accounts(account_id, member_id, product, balance, status): (1, 1, 'A', 5200.0, 1); (2, 1, 'B', 15000.0, 1); (3, 2, 'C', 640.5, 1)
  loans(loan_id, member_id, kind, principal, rate_bp, term_months, stage): (1, 1, 1, 28, 649, 60, 3); (2, 3, 2, 310, 529, 300, 1); (3, 4, 3, 12, 899, 36, 2)
  repayments(repayment_id, loan_id, paid_on, amount, channel): (1, 2, '2026-01-15', 1850.0, 3); (2, 2, '2026-02-15', 1850.0, 3); (3, 3, '2026-01-20', 380.0, 1)
Business terms:
  - Founders Circle member: A member who joined before 2010-01-01.
  - Anchor branch: A branch that opened before the year 2000.
  - Tidewater loan: A loan with a term longer than 120 months.
```

</details>
