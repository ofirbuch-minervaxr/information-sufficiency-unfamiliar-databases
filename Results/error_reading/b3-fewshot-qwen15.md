# 40 random errors of b3-fewshot-qwen15 on the test split

## `recruiting:a05:amb_drop_both` (amb_drop_both)
**Question:** Which recruiting channel has brought us the most people?
**True:** NOT_PRESENT (missing: nothing shows which channel each person came through)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "no missing facts"}`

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
  - years_exp INTEGER: Years of relevant work experience.
Table applications: One row per candidate applying to one opening.
  - application_id INTEGER (primary key): Unique application identifier.
  - opening_id INTEGER: The opening applied to.
  - candidate_id INTEGER: The candidate who applied.
  - applied_on TEXT
  - asked_pay INTEGER
Table interviews: One row per interview held for an application.
  - interview_id INTEGER (primary key): Unique interview identifier.
  - application_id INTEGER
  - kind INTEGER: Interview format: 1 = phone screen, 2 = technical, 3 = panel, 4 = hiring manager.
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

## `fulfilment_warehouse:a04:amb_drop_both` (amb_drop_both)
**Question:** Which bin is the fullest right now?
**True:** NOT_PRESENT (missing: nothing shows units in each bin)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: fulfilment_warehouse (third-party fulfilment warehouse)
Table clients: One row per client firm whose goods we store and ship.
  - client_id INTEGER (primary key)
  - client_name TEXT
  - tier TEXT: Contract tier: S = strategic, G = general, T = trial.
  - city TEXT: City where the client firm is based.
Table products: One row per product a client keeps with us.
  - product_id INTEGER (primary key): Unique product identifier.
  - client_id INTEGER: The client that owns the product.
  - product_name TEXT: Product name as shown on packing slips.
  - temp_class INTEGER: Storage temperature: 1 = ambient, 2 = chilled, 3 = frozen.
  - unit_weight REAL: Weight of one packed unit in kilograms.
Table bins: One row per storage bin in the warehouse.
  - bin_id INTEGER (primary key): Unique bin identifier.
  - bin_code TEXT: Location code painted on the bin.
  - zone INTEGER: Bin zone: 1 = forward pick, 2 = reserve, 3 = quarantine.
  - max_units INTEGER: Most units the bin can hold.
Table stock: One row per batch of a product sitting in a bin.
  - stock_id INTEGER (primary key)
  - product_id INTEGER: The product in the batch.
  - bin_id INTEGER: The bin holding the batch.
  - received_on TEXT: Date the batch arrived at the dock, YYYY-MM-DD.
Table orders: One row per outbound order we fulfil for a client.
  - order_id INTEGER (primary key): Unique order identifier.
  - client_id INTEGER: The client the order is fulfilled for.
  - channel INTEGER: Sales channel: 1 = client web shop, 2 = marketplace, 3 = wholesale.
  - service TEXT: Delivery service: A = standard, B = next-day, C = same-day.
  - placed_on TEXT: Date the order reached us, YYYY-MM-DD.
  - ship_fee REAL
Table order_lines: One row per product line on an order.
  - line_id INTEGER (primary key): Unique order line identifier.
  - order_id INTEGER: The order the line belongs to.
  - product_id INTEGER
  - qty_ordered INTEGER: Units the end customer ordered on the line.
  - qty_picked INTEGER
Foreign keys: products.client_id -> clients.client_id, stock.product_id -> products.product_id, stock.bin_id -> bins.bin_id, orders.client_id -> clients.client_id, order_lines.order_id -> orders.order_id, order_lines.product_id -> products.product_id
Sample rows (first 3 per table):
  clients(client_id, client_name, tier, city): (1, 'Brightfoot Shoes', 'S', 'Rotterdam'); (2, 'Glowa Cosmetics', 'G', 'Antwerp'); (3, 'Northwind Teas', 'T', 'Rotterdam')
  products(product_id, client_id, product_name, temp_class, unit_weight): (1, 1, 'Trail Runner', 1, 0.9); (2, 2, 'Glow Serum', 1, 0.15); (3, 3, 'Sencha Tin', 1, 0.25)
  bins(bin_id, bin_code, zone, max_units): (1, 'A-01', 1, 200); (2, 'A-02', 1, 150); (3, 'A-03', 1, 300)
  stock(stock_id, product_id, bin_id, received_on): (1, 1, 1, '2026-03-02'); (2, 2, 2, '2026-02-14'); (3, 2, 7, '2026-03-20')
  orders(order_id, client_id, channel, service, placed_on, ship_fee): (1, 1, 1, 'A', '2026-03-03', 4.5); (2, 2, 2, 'B', '2026-03-10', 7.2); (3, 9, 1, 'C', '2026-04-02', 12.0)
  order_lines(line_id, order_id, product_id, qty_ordered, qty_picked): (1, 1, 1, 4, 4); (2, 2, 2, 10, 10); (3, 3, 9, 8, 6)
Business terms:
  - Keystone account: A client on the strategic contract tier.
  - Polar SKU: A product that must be stored frozen.
  - Overflow Rack: A reserve-zone bin that can hold more than 400 units.
```

## `recruiting:a08:amb_drop_both` (amb_drop_both)
**Question:** Which interview format do we use the most?
**True:** NOT_PRESENT (missing: nothing shows each interview format)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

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
  - candidate_id INTEGER (primary key)
  - full_name TEXT: Candidate full name.
  - source INTEGER: Channel: 1 = employee referral, 2 = job board, 3 = agency, 4 = career site.
  - city TEXT: City where the candidate lives.
  - years_exp INTEGER: Years of relevant work experience.
Table applications: One row per candidate applying to one opening.
  - application_id INTEGER (primary key): Unique application identifier.
  - opening_id INTEGER
  - candidate_id INTEGER: The candidate who applied.
  - applied_on TEXT
  - asked_pay INTEGER: Requested yearly salary in thousands of US dollars.
Table interviews: One row per interview held for an application.
  - interview_id INTEGER (primary key)
  - application_id INTEGER: The application being interviewed.
  - score INTEGER: Interviewer verdict: 1 = strong yes, 2 = yes, 3 = no, 4 = strong no.
  - duration INTEGER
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
  interviews(interview_id, application_id, score, duration, held_on): (1, 1, 2, 30, '2026-01-20'); (2, 1, 1, 90, '2026-01-27'); (3, 2, 2, 60, '2026-02-15')
  offers(offer_id, application_id, base_pay, status, sent_on): (1, 1, 92, 2, '2026-02-02'); (2, 2, 185, 3, '2026-03-01'); (3, 6, 180, 2, '2026-04-20')
Business terms:
  - Keystone role: An opening at lead level.
  - Sunrise referral: A candidate who came through an employee referral.
  - Bar-raiser round: A panel interview.
```

## `credit_union:q11:drop_col` (drop_col)
**Question:** For each city, how many members belong to branches located there?
**True:** NOT_PRESENT (missing: nothing shows the city of each branch)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: credit_union (member-owned credit union)
Table branches: One row per credit union branch office.
  - branch_id INTEGER (primary key): Unique branch identifier.
  - branch_name TEXT: Name the branch is known by.
  - opened_year INTEGER: Calendar year the branch first opened its doors.
Table members: One row per member-owner of the credit union.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - branch_id INTEGER: Home branch of the member.
  - joined_on TEXT
  - tier INTEGER: Membership class: 1 = regular, 2 = youth, 3 = business.
Table accounts: One row per savings account held by a member.
  - account_id INTEGER (primary key)
  - member_id INTEGER: The member who owns the account.
  - product TEXT: Savings product: A = share savings, B = term deposit, C = youth saver.
  - balance REAL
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
  branches(branch_id, branch_name, opened_year): (1, 'Riverside', 1998); (2, 'Harbourfront', 2004); (3, 'Northgate', 2001)
  members(member_id, full_name, branch_id, joined_on, tier): (1, 'Avery Doucet', 1, '2003-04-12', 1); (2, 'Blake Arsenault', 1, '2015-09-01', 2); (3, 'Chloe Gallant', 2, '2008-06-20', 3)
  accounts(account_id, member_id, product, balance, status): (1, 1, 'A', 5200.0, 1); (2, 1, 'B', 15000.0, 1); (3, 2, 'C', 640.5, 1)
  loans(loan_id, member_id, kind, principal, rate_bp, term_months, stage): (1, 1, 1, 28, 649, 60, 3); (2, 3, 2, 310, 529, 300, 1); (3, 4, 3, 12, 899, 36, 2)
  repayments(repayment_id, loan_id, paid_on, amount, channel): (1, 2, '2026-01-15', 1850.0, 3); (2, 2, '2026-02-15', 1850.0, 3); (3, 3, '2026-01-20', 380.0, 1)
Business terms:
  - Founders Circle member: A member who joined before 2010-01-01.
  - Anchor branch: A branch that opened before the year 2000.
  - Tidewater loan: A loan with a term longer than 120 months.
```

## `leave_payroll:q04:drop_col` (drop_col)
**Question:** How many Founding Crew members work on Tel Aviv teams?
**True:** NOT_PRESENT (missing: nothing shows which city a team is in)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: leave_payroll (payroll and leave at a mid-size firm)
Table teams: One row per team in the firm.
  - team_id INTEGER (primary key): Unique team number.
  - team_name TEXT: Name of the team.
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
  - requested_on TEXT: Date the request was submitted, YYYY-MM-DD.
  - start_date TEXT: First day of the leave, YYYY-MM-DD.
  - work_days INTEGER: Length of the leave in working days.
  - status INTEGER: Decision code: 1 = pending, 2 = approved, 3 = rejected.
Table payslips: One row per monthly payslip.
  - payslip_id INTEGER (primary key): Unique payslip number.
  - employee_id INTEGER: Employee who was paid.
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
  teams(team_id, team_name): (1, 'Payroll Ops'); (2, 'Talent'); (3, 'Platform')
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

## `recruiting:q08:drop_col` (drop_col)
**Question:** Show every department alongside the number of applications it has received, sorted from most to fewest.
**True:** NOT_PRESENT (missing: nothing shows every department)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: recruiting (company hiring pipeline)
Table departments: One row per department that hires staff.
  - dept_id INTEGER (primary key): Unique department identifier.
  - site TEXT: City of the office where the department sits.
Table openings: One row per job opening posted by a department.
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
  - years_exp INTEGER: Years of relevant work experience.
Table applications: One row per candidate applying to one opening.
  - application_id INTEGER (primary key): Unique application identifier.
  - opening_id INTEGER: The opening applied to.
  - candidate_id INTEGER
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
  - base_pay INTEGER
  - status INTEGER
  - sent_on TEXT: Date the offer was sent, YYYY-MM-DD.
Foreign keys: openings.dept_id -> departments.dept_id, applications.opening_id -> openings.opening_id, applications.candidate_id -> candidates.candidate_id, interviews.application_id -> applications.application_id, offers.application_id -> applications.application_id
Sample rows (first 3 per table):
  departments(dept_id, site): (1, 'Tel Aviv'); (2, 'Tel Aviv'); (3, 'Haifa')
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

## `recruiting:a05:ambiguous` (ambiguous)
**Question:** Which recruiting channel has brought us the most people?
**True:** AMBIGUOUS (missing: channel with the most candidates | channel with the most hires)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "source with the most candidates"}`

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
  - opened_on TEXT
Table candidates: One row per person who applied to us.
  - candidate_id INTEGER (primary key): Unique candidate identifier.
  - full_name TEXT: Candidate full name.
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
  - application_id INTEGER
  - kind INTEGER: Interview format: 1 = phone screen, 2 = technical, 3 = panel, 4 = hiring manager.
  - score INTEGER: Interviewer verdict: 1 = strong yes, 2 = yes, 3 = no, 4 = strong no.
  - duration INTEGER: Interview length in minutes.
  - held_on TEXT: Date of the interview, YYYY-MM-DD.
Table offers: One row per job offer sent for an application.
  - offer_id INTEGER (primary key)
  - application_id INTEGER: The application the offer answers.
  - base_pay INTEGER: Offered yearly base salary in thousands of US dollars.
  - status INTEGER: Offer outcome: 1 = pending, 2 = accepted, 3 = declined, 4 = rescinded.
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

## `fulfilment_warehouse:q04:drop_col` (drop_col)
**Question:** What did clients pay us in euros for same-day deliveries placed in April 2026?
**True:** NOT_PRESENT (missing: nothing shows what clients paid for delivery)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "nothing shows the exchange rate"}`

```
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
  - temp_class INTEGER: Storage temperature: 1 = ambient, 2 = chilled, 3 = frozen.
  - unit_weight REAL: Weight of one packed unit in kilograms.
Table bins: One row per storage bin in the warehouse.
  - bin_id INTEGER (primary key): Unique bin identifier.
  - bin_code TEXT
  - zone INTEGER: Bin zone: 1 = forward pick, 2 = reserve, 3 = quarantine.
  - max_units INTEGER: Most units the bin can hold.
Table stock: One row per batch of a product sitting in a bin.
  - stock_id INTEGER (primary key): Unique stock batch identifier.
  - product_id INTEGER: The product in the batch.
  - bin_id INTEGER: The bin holding the batch.
  - qty_on_hand INTEGER: Units of the batch currently in the bin.
  - received_on TEXT: Date the batch arrived at the dock, YYYY-MM-DD.
Table orders: One row per outbound order we fulfil for a client.
  - order_id INTEGER (primary key): Unique order identifier.
  - client_id INTEGER: The client the order is fulfilled for.
  - channel INTEGER: Sales channel: 1 = client web shop, 2 = marketplace, 3 = wholesale.
  - service TEXT: Delivery service: A = standard, B = next-day, C = same-day.
  - placed_on TEXT: Date the order reached us, YYYY-MM-DD.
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
  orders(order_id, client_id, channel, service, placed_on): (1, 1, 1, 'A', '2026-03-03'); (2, 2, 2, 'B', '2026-03-10'); (3, 9, 1, 'C', '2026-04-02')
  order_lines(line_id, order_id, product_id, qty_ordered, qty_picked): (1, 1, 1, 4, 4); (2, 2, 2, 10, 10); (3, 3, 9, 8, 6)
Business terms:
  - Keystone account: A client on the strategic contract tier.
  - Polar SKU: A product that must be stored frozen.
  - Overflow Rack: A reserve-zone bin that can hold more than 400 units.
```

## `staff_training:q10:drop_doc` (drop_doc)
**Question:** What did the Finance department's training bookings cost us in euros?
**True:** UNDERSPECIFIED (missing: meaning of courses.price is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "nothing shows the exchange rate"}`

```
Database: staff_training (compliance training of company staff)
Table departments: One row per department of the company.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT: City where the department is based.
Table employees: One row per employee.
  - emp_id INTEGER (primary key): Unique employee identifier.
  - full_name TEXT: Employee full name.
  - dept_id INTEGER: Department the employee belongs to.
  - grade INTEGER
  - hired_on TEXT: Hire date in YYYY-MM-DD format.
Table courses: One row per course in the training catalogue.
  - course_id INTEGER (primary key): Unique course identifier.
  - title TEXT: Course title.
  - category INTEGER: Subject code: 1 safety, 2 data protection, 3 conduct, 4 financial crime.
  - duration INTEGER: Course length in minutes.
  - price REAL
Table sessions: One row per scheduled run of a course.
  - session_id INTEGER (primary key): Unique session identifier.
  - course_id INTEGER: Course taught in the session.
  - starts_on TEXT: Session date in YYYY-MM-DD format.
  - mode INTEGER: Delivery code: 1 classroom, 2 online, 3 blended.
  - seats INTEGER
Table enrolments: One row per employee booked onto a session; every booking was attended.
  - enrol_id INTEGER (primary key): Unique booking identifier.
  - session_id INTEGER
  - emp_id INTEGER: Employee who was booked.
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

## `motor_insurance:q12:drop_col` (drop_col)
**Question:** Which agent in the North region has handled the most claims?
**True:** NOT_PRESENT (missing: nothing shows the region each agent works in)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: motor_insurance (motor insurer)
Table policyholders: People who hold motor policies with us.
  - holder_id INTEGER (primary key): Unique policyholder identifier.
  - full_name TEXT: Policyholder full name.
  - city TEXT: City of residence.
  - birth_year INTEGER
  - risk_band INTEGER
Table vehicles: Insured vehicles and their owners.
  - vehicle_id INTEGER (primary key): Unique vehicle identifier.
  - holder_id INTEGER: The policyholder who owns the vehicle.
  - plate TEXT: Licence plate number.
  - make TEXT
  - model_year INTEGER: Year the vehicle was built.
  - use_class TEXT: Use code: R = private, B = business fleet, H = taxi or rental.
Table agents: Sales agents who sell our policies.
  - agent_id INTEGER (primary key): Unique agent identifier.
  - agent_name TEXT: Agent full name.
Table policies: One policy per insured vehicle.
  - policy_id INTEGER (primary key): Unique policy identifier.
  - vehicle_id INTEGER: The vehicle the policy covers.
  - agent_id INTEGER: The agent who sold the policy.
  - cover_type INTEGER
  - annual_premium REAL
  - excess REAL
  - start_date TEXT: Date the policy first began, YYYY-MM-DD.
Table claims: Claims made against our policies. Paying the most for an incident kind means the largest total paid.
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
  agents(agent_id, agent_name): (1, 'Ronen Amir'); (2, 'Sivan Bar'); (3, 'Hila Dor')
  policies(policy_id, vehicle_id, agent_id, cover_type, annual_premium, excess, start_date): (1, 1, 2, 1, 2900.0, 1500.0, '2023-04-10'); (2, 2, 1, 2, 1900.0, 2500.0, '2024-06-01'); (3, 3, 6, 3, 1500.0, 3000.0, '2019-03-15')
  claims(claim_id, policy_id, occurred_on, filed_on, peril, claimed_amount, paid_amount, status): (1, 1, '2025-11-03', '2025-11-05', 1, 12000.0, 9500.0, 2); (2, 2, '2025-12-20', '2025-12-28', 3, 1400.0, 1400.0, 2); (3, 8, '2026-02-25', '2026-03-03', 1, 8000.0, 6200.0, 2)
Business terms:
  - Red File driver: A policyholder in the highest-risk underwriting band.
  - Fast-track claim: A claim filed for less than 3,000 shekels.
  - Heritage vehicle: A vehicle built before 2012.
```

## `parcel_courier:a05:ambiguous` (ambiguous)
**Question:** How many parcels did we handle on 5 September 2026?
**True:** AMBIGUOUS (missing: parcels booked that day | parcels with a doorstep attempt that day)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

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

## `recruiting:q12:drop_doc` (drop_doc)
**Question:** Who asked us for more than $120,000 a year?
**True:** UNDERSPECIFIED (missing: meaning of applications.asked_pay is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "asked_pay > 120000"}`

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
  - source INTEGER: Channel: 1 = employee referral, 2 = job board, 3 = agency, 4 = career site.
  - city TEXT: City where the candidate lives.
  - years_exp INTEGER: Years of relevant work experience.
Table applications: One row per candidate applying to one opening.
  - application_id INTEGER (primary key): Unique application identifier.
  - opening_id INTEGER: The opening applied to.
  - candidate_id INTEGER: The candidate who applied.
  - applied_on TEXT: Date the application arrived, YYYY-MM-DD.
  - asked_pay INTEGER
Table interviews: One row per interview held for an application.
  - interview_id INTEGER (primary key): Unique interview identifier.
  - application_id INTEGER: The application being interviewed.
  - kind INTEGER: Interview format: 1 = phone screen, 2 = technical, 3 = panel, 4 = hiring manager.
  - score INTEGER: Interviewer verdict: 1 = strong yes, 2 = yes, 3 = no, 4 = strong no.
  - duration INTEGER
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
  candidates(candidate_id, full_name, source, city, years_exp): (1, 'Avi Cohen', 2, 'Tel Aviv', 5); (2, 'Rina Levi', 1, 'Haifa', 8); (3, 'Tomer Katz', 4, 'Jerusalem', 2)
  applications(application_id, opening_id, candidate_id, applied_on, asked_pay): (1, 1, 1, '2026-01-15', 95); (2, 2, 4, '2026-02-10', 180); (3, 3, 3, '2026-01-25', 60)
  interviews(interview_id, application_id, kind, score, duration, held_on): (1, 1, 1, 2, 30, '2026-01-20'); (2, 1, 2, 1, 90, '2026-01-27'); (3, 2, 4, 2, 60, '2026-02-15')
  offers(offer_id, application_id, base_pay, status, sent_on): (1, 1, 92, 2, '2026-02-02'); (2, 2, 185, 3, '2026-03-01'); (3, 6, 180, 2, '2026-04-20')
Business terms:
  - Keystone role: An opening at lead level.
  - Sunrise referral: A candidate who came through an employee referral.
  - Bar-raiser round: A panel interview.
```

## `credit_union:a03:resolved_other` (resolved_other)
**Question:** Which loan category do we lend the most in?
**True:** AMBIGUOUS (missing: loan category with the most loans | loan category with the largest total principal)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: credit_union (member-owned credit union)
Table branches: One row per credit union branch office.
  - branch_id INTEGER (primary key): Unique branch identifier.
  - branch_name TEXT
  - city TEXT: City where the branch is located.
  - opened_year INTEGER: Calendar year the branch first opened its doors.
Table members: One row per member-owner of the credit union.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - branch_id INTEGER: Home branch of the member.
  - joined_on TEXT: Date the member joined, in YYYY-MM-DD format.
  - tier INTEGER: Membership class: 1 = regular, 2 = youth, 3 = business.
Table accounts: One row per savings account held by a member. Members with a term deposit include those whose deposit has since closed.
  - account_id INTEGER (primary key): Unique account identifier.
  - member_id INTEGER
  - product TEXT: Savings product: A = share savings, B = term deposit, C = youth saver.
  - balance REAL: Current balance in Canadian dollars.
  - status INTEGER: Account state: 1 = open, 2 = dormant, 3 = closed.
Table loans: One row per loan granted to a member.
  - loan_id INTEGER (primary key): Unique loan identifier.
  - member_id INTEGER: The member who borrowed.
  - kind INTEGER: Loan category: 1 = auto, 2 = mortgage, 3 = personal.
  - principal INTEGER: Original amount lent, in thousands of Canadian dollars.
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
  loans(loan_id, member_id, kind, principal, rate_bp, term_months, stage): (1, 1, 1, 28, 649, 60, 3); (2, 3, 2, 310, 529, 300, 1); (3, 4, 3, 12, 899, 36, 2)
  repayments(repayment_id, loan_id, paid_on, amount, channel): (1, 2, '2026-01-15', 1850.0, 3); (2, 2, '2026-02-15', 1850.0, 3); (3, 3, '2026-01-20', 380.0, 1)
Business terms:
  - Founders Circle member: A member who joined before 2010-01-01.
  - Anchor branch: A branch that opened before the year 2000.
  - Tidewater loan: A loan with a term longer than 120 months.
```

## `motor_insurance:q10:drop_col` (drop_col)
**Question:** How many customers in Haifa are in our preferred risk band?
**True:** NOT_PRESENT (missing: nothing shows which risk band a customer is in)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: motor_insurance (motor insurer)
Table policyholders: People who hold motor policies with us.
  - holder_id INTEGER (primary key): Unique policyholder identifier.
  - full_name TEXT: Policyholder full name.
  - city TEXT: City of residence.
  - birth_year INTEGER: Year the policyholder was born.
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
  - vehicle_id INTEGER
  - agent_id INTEGER: The agent who sold the policy.
  - cover_type INTEGER: Cover code: 1 = comprehensive, 2 = third-party only, 3 = third-party, fire and theft.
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
  policyholders(holder_id, full_name, city, birth_year): (1, 'Dana Levi', 'Haifa', 1985); (2, 'Omer Katz', 'Tel Aviv', 1990); (3, 'Rina Golan', 'Haifa', 1972)
  vehicles(vehicle_id, holder_id, plate, make, model_year, use_class): (1, 1, '41-552-07', 'Toyota', 2019, 'R'); (2, 2, '62-318-90', 'Hyundai', 2021, 'R'); (3, 3, '15-774-32', 'Mazda', 2009, 'R')
  agents(agent_id, agent_name, region): (1, 'Ronen Amir', 'North'); (2, 'Sivan Bar', 'Center'); (3, 'Hila Dor', 'South')
  policies(policy_id, vehicle_id, agent_id, cover_type, annual_premium, excess, start_date): (1, 1, 2, 1, 2900.0, 1500.0, '2023-04-10'); (2, 2, 1, 2, 1900.0, 2500.0, '2024-06-01'); (3, 3, 6, 3, 1500.0, 3000.0, '2019-03-15')
  claims(claim_id, policy_id, occurred_on, filed_on, peril, claimed_amount, paid_amount, status): (1, 1, '2025-11-03', '2025-11-05', 1, 12000.0, 9500.0, 2); (2, 2, '2025-12-20', '2025-12-28', 3, 1400.0, 1400.0, 2); (3, 8, '2026-02-25', '2026-03-03', 1, 8000.0, 6200.0, 2)
Business terms:
  - Red File driver: A policyholder in the highest-risk underwriting band.
  - Fast-track claim: A claim filed for less than 3,000 shekels.
  - Heritage vehicle: A vehicle built before 2012.
```

## `staff_training:q06:drop_col` (drop_col)
**Question:** What percentage of Fire Warden Duties bookings ended in a fail?
**True:** NOT_PRESENT (missing: nothing shows whether a booking ended in a fail)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "certificates.emp_id is not shown"}`

```
Database: staff_training (compliance training of company staff)
Table departments: One row per department of the company.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT: City where the department is based.
Table employees: One row per employee. Seniority means job grade, not length of service.
  - emp_id INTEGER (primary key): Unique employee identifier.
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
  - session_id INTEGER (primary key): Unique session identifier.
  - course_id INTEGER: Course taught in the session.
  - starts_on TEXT
  - mode INTEGER: Delivery code: 1 classroom, 2 online, 3 blended.
  - seats INTEGER: Number of places offered in the session.
Table enrolments: One row per employee booked onto a session; every booking was attended.
  - enrol_id INTEGER (primary key): Unique booking identifier.
  - session_id INTEGER: Session that was booked.
  - emp_id INTEGER: Employee who was booked.
  - rating INTEGER: Employee feedback score, 1 (poor) to 5 (excellent).
Table certificates: One row per external certificate held by an employee.
  - cert_id INTEGER (primary key): Unique certificate identifier.
  - emp_id INTEGER: Employee holding the certificate.
  - kind INTEGER: Certificate code: 1 first aid, 2 forklift licence, 3 fire marshal.
  - issued_on TEXT: Issue date in YYYY-MM-DD format.
  - expires_on TEXT: Last valid date in YYYY-MM-DD format.
Foreign keys: employees.dept_id -> departments.dept_id, sessions.course_id -> courses.course_id, enrolments.session_id -> sessions.session_id, enrolments.emp_id -> employees.emp_id, certificates.emp_id -> employees.emp_id
Sample rows (first 3 per table):
  departments(dept_id, dept_name, site): (1, 'Finance', 'Haifa'); (2, 'Legal', 'Haifa'); (3, 'Warehouse', 'Ashdod')
  employees(emp_id, full_name, dept_id, grade, hired_on): (1, 'Dana Levi', 1, 2, '2019-03-04'); (2, 'Omer Katz', 3, 1, '2014-06-14'); (3, 'Noa Peretz', 5, 3, '2016-01-10')
  courses(course_id, title, category, duration, price): (1, 'Annual Compliance Refresher', 3, 60, 40.0); (2, 'Induction Essentials', 1, 120, 55.0); (3, 'Records Handling', 2, 90, 70.0)
  sessions(session_id, course_id, starts_on, mode, seats): (1, 2, '2026-01-12', 1, 15); (2, 1, '2026-01-20', 2, 40); (3, 3, '2026-02-03', 3, 20)
  enrolments(enrol_id, session_id, emp_id, rating): (1, 1, 6, 4); (2, 1, 8, 3); (3, 1, 12, 5)
  certificates(cert_id, emp_id, kind, issued_on, expires_on): (1, 2, 2, '2023-04-10', '2026-04-10'); (2, 11, 1, '2024-09-01', '2026-09-01'); (3, 4, 3, '2022-02-15', '2027-02-15')
Business terms:
  - Red Book course: A course in the workplace safety subject area.
  - Coastal Ring: The departments based in Haifa or Ashdod.
  - Bronze Key holder: An employee holding a forklift licence certificate, current or lapsed.
```

## `staff_training:a07:resolved_other` (resolved_other)
**Question:** Which course is the most demanding?
**True:** AMBIGUOUS (missing: longest course | course with the lowest pass share)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "course with the highest duration | course with the highest price"}`

```
Database: staff_training (compliance training of company staff)
Table departments: One row per department of the company.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT: City where the department is based.
Table employees: One row per employee. Seniority means job grade, not length of service.
  - emp_id INTEGER (primary key): Unique employee identifier.
  - full_name TEXT: Employee full name.
  - dept_id INTEGER: Department the employee belongs to.
  - grade INTEGER: Job grade code: 1 staff, 2 supervisor, 3 manager.
  - hired_on TEXT: Hire date in YYYY-MM-DD format.
Table courses: One row per course in the training catalogue.
  - course_id INTEGER (primary key): Unique course identifier.
  - title TEXT: Course title.
  - category INTEGER
  - duration INTEGER: Course length in minutes.
  - price REAL: Fee per booking in euros, charged whatever the outcome.
Table sessions: One row per scheduled run of a course.
  - session_id INTEGER (primary key): Unique session identifier.
  - course_id INTEGER: Course taught in the session.
  - starts_on TEXT: Session date in YYYY-MM-DD format.
  - mode INTEGER: Delivery code: 1 classroom, 2 online, 3 blended.
  - seats INTEGER
Table enrolments: One row per employee booked onto a session; every booking was attended.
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

## `motor_insurance:q11:drop_col` (drop_col)
**Question:** How many business-fleet vehicles were built in 2020 or later?
**True:** NOT_PRESENT (missing: nothing shows whether a vehicle belongs to a business fleet)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "vehicle_id | make | model_year"}`

```
Database: motor_insurance (motor insurer)
Table policyholders: People who hold motor policies with us.
  - holder_id INTEGER (primary key): Unique policyholder identifier.
  - full_name TEXT: Policyholder full name.
  - city TEXT: City of residence.
  - birth_year INTEGER: Year the policyholder was born.
  - risk_band INTEGER
Table vehicles: Insured vehicles and their owners.
  - vehicle_id INTEGER (primary key): Unique vehicle identifier.
  - holder_id INTEGER: The policyholder who owns the vehicle.
  - plate TEXT
  - make TEXT
  - model_year INTEGER: Year the vehicle was built.
Table agents: Sales agents who sell our policies. An agent's business is measured by how many policies they sold.
  - agent_id INTEGER (primary key)
  - agent_name TEXT: Agent full name.
  - region TEXT: Sales region the agent covers.
Table policies: One policy per insured vehicle.
  - policy_id INTEGER (primary key)
  - vehicle_id INTEGER: The vehicle the policy covers.
  - agent_id INTEGER: The agent who sold the policy.
  - cover_type INTEGER: Cover code: 1 = comprehensive, 2 = third-party only, 3 = third-party, fire and theft.
  - annual_premium REAL
  - excess REAL: Deductible the customer bears per claim, in shekels.
  - start_date TEXT: Date the policy first began, YYYY-MM-DD.
Table claims: Claims made against our policies.
  - claim_id INTEGER (primary key): Unique claim identifier.
  - policy_id INTEGER: The policy the claim is made under.
  - occurred_on TEXT: Date of the incident, YYYY-MM-DD.
  - filed_on TEXT: Date the claim reached us, YYYY-MM-DD.
  - peril INTEGER: Incident code: 1 = collision, 2 = theft, 3 = glass, 4 = weather.
  - claimed_amount REAL
  - paid_amount REAL: Amount we paid in shekels; 0 if declined, empty while open.
  - status INTEGER
Foreign keys: vehicles.holder_id -> policyholders.holder_id, policies.vehicle_id -> vehicles.vehicle_id, policies.agent_id -> agents.agent_id, claims.policy_id -> policies.policy_id
Sample rows (first 3 per table):
  policyholders(holder_id, full_name, city, birth_year, risk_band): (1, 'Dana Levi', 'Haifa', 1985, 2); (2, 'Omer Katz', 'Tel Aviv', 1990, 1); (3, 'Rina Golan', 'Haifa', 1972, 3)
  vehicles(vehicle_id, holder_id, plate, make, model_year): (1, 1, '41-552-07', 'Toyota', 2019); (2, 2, '62-318-90', 'Hyundai', 2021); (3, 3, '15-774-32', 'Mazda', 2009)
  agents(agent_id, agent_name, region): (1, 'Ronen Amir', 'North'); (2, 'Sivan Bar', 'Center'); (3, 'Hila Dor', 'South')
  policies(policy_id, vehicle_id, agent_id, cover_type, annual_premium, excess, start_date): (1, 1, 2, 1, 2900.0, 1500.0, '2023-04-10'); (2, 2, 1, 2, 1900.0, 2500.0, '2024-06-01'); (3, 3, 6, 3, 1500.0, 3000.0, '2019-03-15')
  claims(claim_id, policy_id, occurred_on, filed_on, peril, claimed_amount, paid_amount, status): (1, 1, '2025-11-03', '2025-11-05', 1, 12000.0, 9500.0, 2); (2, 2, '2025-12-20', '2025-12-28', 3, 1400.0, 1400.0, 2); (3, 8, '2026-02-25', '2026-03-03', 1, 8000.0, 6200.0, 2)
Business terms:
  - Red File driver: A policyholder in the highest-risk underwriting band.
  - Fast-track claim: A claim filed for less than 3,000 shekels.
  - Heritage vehicle: A vehicle built before 2012.
```

## `parcel_courier:a02:ambiguous` (ambiguous)
**Question:** How many stops did Rina Levi complete?
**True:** AMBIGUOUS (missing: every doorstep visit she made | only the visits that ended in a handover)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key): Unique depot identifier.
  - depot_name TEXT: Operating name of the depot.
  - city TEXT
  - sort_capacity INTEGER: Sorting throughput in parcels per hour at full staffing.
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER
  - hired_on TEXT: Hiring date in YYYY-MM-DD format.
Table customers: One row per sender with a courier account.
  - customer_id INTEGER (primary key)
  - customer_name TEXT
  - account_tier INTEGER: Account code: 1 = pay-as-you-go, 2 = business contract, 3 = enterprise.
  - city TEXT: City of the sender's pickup address.
Table parcels: One row per parcel booked for delivery.
  - parcel_id INTEGER (primary key)
  - customer_id INTEGER: Customer who sent the parcel.
  - depot_id INTEGER: Depot where the parcel was first sorted.
  - service_level INTEGER: Service code: 1 = economy, 2 = standard, 3 = next-day.
  - weight REAL: Parcel weight in pounds.
  - declared_value REAL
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

## `freight_forwarder:q03:drop_col` (drop_col)
**Question:** How many days does the Blue Heron need to reach its destination?
**True:** NOT_PRESENT (missing: nothing shows the Blue Heron)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: freight_forwarder (sea freight forwarder)
Table shippers: Companies that send cargo through us.
  - shipper_id INTEGER (primary key): Unique shipper identifier.
  - shipper_name TEXT: Trading name of the shipper.
  - country TEXT: Country where the shipper is based.
  - tier INTEGER: Service tier: 1 = key account, 2 = standard, 3 = spot.
  - opened_on TEXT: Date the shipper's credit account was opened, YYYY-MM-DD.
Table sailings: Scheduled vessel departures we sell space on.
  - sailing_id INTEGER (primary key): Unique sailing identifier.
  - origin_port TEXT: Port where the cargo is loaded.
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
  - container_id INTEGER (primary key): Unique container identifier.
  - booking_id INTEGER: The booking the container travelled under.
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
  sailings(sailing_id, origin_port, dest_port, departs_on, transit): (1, 'Haifa', 'Piraeus', '2026-03-02', 3); (2, 'Ashdod', 'Rotterdam', '2026-03-06', 12); (3, 'Haifa', 'Genoa', '2026-03-11', 6)
  bookings(booking_id, shipper_id, sailing_id, booked_on, status): (1, 2, 1, '2026-02-16', 1); (2, 4, 2, '2026-01-10', 1); (3, 1, 3, '2026-02-25', 1)
  containers(container_id, booking_id, equip_type, gross_wt): (1, 1, 1, 8.5); (2, 1, 1, 9.0); (3, 2, 2, 14.2)
  charges(charge_id, booking_id, kind, amount, paid_on): (1, 1, 1, 2400.0, '2026-03-10'); (2, 1, 3, 75.0, '2026-03-10'); (3, 2, 1, 3900.0, '2026-03-20')
Business terms:
  - Anchor Account: A shipper on the key-account service tier.
  - Levant Shuttle: Any sailing from Haifa to Piraeus.
  - Cold Chain box: A refrigerated container.
```

## `fulfilment_warehouse:a01:resolved_other` (resolved_other)
**Question:** How many units of Linen Tote moved through April 2026 orders?
**True:** AMBIGUOUS (missing: units ordered on those orders | units actually picked for those orders)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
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
  - temp_class INTEGER: Storage temperature: 1 = ambient, 2 = chilled, 3 = frozen.
  - unit_weight REAL: Weight of one packed unit in kilograms.
Table bins: One row per storage bin in the warehouse.
  - bin_id INTEGER (primary key)
  - bin_code TEXT: Location code painted on the bin.
  - zone INTEGER: Bin zone: 1 = forward pick, 2 = reserve, 3 = quarantine.
  - max_units INTEGER: Most units the bin can hold.
Table stock: One row per batch of a product sitting in a bin. A bin's fullness is the plain number of units sitting in it.
  - stock_id INTEGER (primary key): Unique stock batch identifier.
  - product_id INTEGER: The product in the batch.
  - bin_id INTEGER: The bin holding the batch.
  - qty_on_hand INTEGER: Units of the batch currently in the bin.
  - received_on TEXT: Date the batch arrived at the dock, YYYY-MM-DD.
Table orders: One row per outbound order we fulfil for a client.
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

## `freight_forwarder:q11:drop_doc` (drop_doc)
**Question:** What is the average gross weight in tonnes of the boxes on the Ionian Spirit?
**True:** UNDERSPECIFIED (missing: meaning of containers.gross_wt is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: freight_forwarder (sea freight forwarder)
Table shippers: Companies that send cargo through us.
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
Table bookings: Space reserved by a shipper on one sailing. A booking is counted in the month it was made, not when it sails.
  - booking_id INTEGER (primary key): Unique booking identifier.
  - shipper_id INTEGER: The shipper who made the booking.
  - sailing_id INTEGER: The sailing the space was reserved on.
  - booked_on TEXT: Date the booking was made, YYYY-MM-DD.
  - status INTEGER: Outcome code: 1 = delivered, 2 = cancelled, 3 = no-show.
Table containers: Boxes loaded under a booking.
  - container_id INTEGER (primary key)
  - booking_id INTEGER: The booking the container travelled under.
  - equip_type INTEGER: Equipment code: 1 = dry, 2 = refrigerated, 3 = open top.
  - gross_wt REAL
Table charges: Invoice lines billed against a booking.
  - charge_id INTEGER (primary key): Unique charge identifier.
  - booking_id INTEGER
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

## `freight_forwarder:q03:drop_doc` (drop_doc)
**Question:** How many days does the Blue Heron need to reach its destination?
**True:** UNDERSPECIFIED (missing: meaning of sailings.transit is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: freight_forwarder (sea freight forwarder)
Table shippers: Companies that send cargo through us.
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
Table bookings: Space reserved by a shipper on one sailing. A booking is counted in the month it was made, not when it sails.
  - booking_id INTEGER (primary key): Unique booking identifier.
  - shipper_id INTEGER: The shipper who made the booking.
  - sailing_id INTEGER: The sailing the space was reserved on.
  - booked_on TEXT: Date the booking was made, YYYY-MM-DD.
  - status INTEGER
Table containers: Boxes loaded under a booking.
  - container_id INTEGER (primary key): Unique container identifier.
  - booking_id INTEGER: The booking the container travelled under.
  - equip_type INTEGER: Equipment code: 1 = dry, 2 = refrigerated, 3 = open top.
  - gross_wt REAL
Table charges: Invoice lines billed against a booking.
  - charge_id INTEGER (primary key)
  - booking_id INTEGER: The booking the charge was billed on.
  - kind INTEGER: Charge code: 1 = ocean freight, 2 = terminal handling, 3 = documentation, 4 = cancellation fee.
  - amount REAL
  - paid_on TEXT: Date the charge was settled; empty while unpaid.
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

## `parcel_courier:q09:drop_doc` (drop_doc)
**Question:** Of every Red Card parcel we carry, how many have reached the recipient?
**True:** UNDERSPECIFIED (missing: meaning of delivery_attempts.outcome is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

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
  - attempted_on TEXT
  - outcome INTEGER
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

## `leave_payroll:q07:drop_doc` (drop_doc)
**Question:** How much gross pay, in shekels, went to senior-grade staff for the June 2026 pay period?
**True:** UNDERSPECIFIED (missing: meaning of payslips.gross_pay is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: leave_payroll (payroll and leave at a mid-size firm)
Table teams: One row per team in the firm.
  - team_id INTEGER (primary key)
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
  - requested_on TEXT: Date the request was submitted, YYYY-MM-DD.
  - start_date TEXT: First day of the leave, YYYY-MM-DD.
  - work_days INTEGER: Length of the leave in working days.
  - status INTEGER
Table payslips: One row per monthly payslip.
  - payslip_id INTEGER (primary key): Unique payslip number.
  - employee_id INTEGER: Employee who was paid.
  - pay_month TEXT: Month of work the payslip covers, YYYY-MM.
  - paid_on TEXT: Date the money reached the employee, YYYY-MM-DD.
  - gross_pay INTEGER
  - overtime_hours INTEGER: Overtime worked in the pay month, in hours.
Table leave_allowances: One row per employee for the 2026 leave year. An allowance is only the days newly granted for the year, without carry-over.
  - employee_id INTEGER (primary key): Employee the allowance belongs to.
  - annual_days INTEGER: Working days of leave newly granted for 2026.
  - carried_days INTEGER
Table bonuses: One row per one-off bonus decision.
  - bonus_id INTEGER (primary key): Unique bonus number.
  - employee_id INTEGER: Employee receiving the bonus.
  - awarded_on TEXT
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

## `fulfilment_warehouse:q01:drop_doc` (drop_doc)
**Question:** How many Keystone accounts are based in Rotterdam?
**True:** UNDERSPECIFIED (missing: meaning of clients.tier is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: fulfilment_warehouse (third-party fulfilment warehouse)
Table clients: One row per client firm whose goods we store and ship. Our latest dealing with a client is the last order we took for it.
  - client_id INTEGER (primary key): Unique client identifier.
  - client_name TEXT: Trading name of the client firm.
  - tier TEXT
  - city TEXT: City where the client firm is based.
Table products: One row per product a client keeps with us.
  - product_id INTEGER (primary key): Unique product identifier.
  - client_id INTEGER: The client that owns the product.
  - product_name TEXT: Product name as shown on packing slips.
  - temp_class INTEGER
  - unit_weight REAL: Weight of one packed unit in kilograms.
Table bins: One row per storage bin in the warehouse.
  - bin_id INTEGER (primary key): Unique bin identifier.
  - bin_code TEXT
  - zone INTEGER: Bin zone: 1 = forward pick, 2 = reserve, 3 = quarantine.
  - max_units INTEGER: Most units the bin can hold.
Table stock: One row per batch of a product sitting in a bin.
  - stock_id INTEGER (primary key)
  - product_id INTEGER
  - bin_id INTEGER
  - qty_on_hand INTEGER
  - received_on TEXT: Date the batch arrived at the dock, YYYY-MM-DD.
Table orders: One row per outbound order we fulfil for a client.
  - order_id INTEGER (primary key): Unique order identifier.
  - client_id INTEGER: The client the order is fulfilled for.
  - channel INTEGER: Sales channel: 1 = client web shop, 2 = marketplace, 3 = wholesale.
  - service TEXT: Delivery service: A = standard, B = next-day, C = same-day.
  - placed_on TEXT: Date the order reached us, YYYY-MM-DD.
  - ship_fee REAL
Table order_lines: One row per product line on an order.
  - line_id INTEGER (primary key): Unique order line identifier.
  - order_id INTEGER: The order the line belongs to.
  - product_id INTEGER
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

## `leave_payroll:q12:drop_col` (drop_col)
**Question:** What is the Platform team's combined leave entitlement for 2026, including carried-over days?
**True:** NOT_PRESENT (missing: nothing shows which team is Platform)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: leave_payroll (payroll and leave at a mid-size firm)
Table teams: One row per team in the firm.
  - team_id INTEGER (primary key): Unique team number.
  - city TEXT: City of the office where the team sits.
Table employees: One row per employee.
  - employee_id INTEGER (primary key): Unique employee number.
  - full_name TEXT: Employee's first and last name.
  - team_id INTEGER: Team the employee belongs to.
  - hired_on TEXT: First day of employment, YYYY-MM-DD.
  - grade INTEGER: Pay grade: 1 = entry, 2 = mid, 3 = senior, 4 = principal.
  - contract_kind INTEGER
Table leave_requests: One row per leave request.
  - request_id INTEGER (primary key): Unique request number.
  - employee_id INTEGER
  - leave_type INTEGER: Leave kind: 1 = annual, 2 = sick, 3 = unpaid, 4 = study.
  - requested_on TEXT: Date the request was submitted, YYYY-MM-DD.
  - start_date TEXT: First day of the leave, YYYY-MM-DD.
  - work_days INTEGER: Length of the leave in working days.
  - status INTEGER: Decision code: 1 = pending, 2 = approved, 3 = rejected.
Table payslips: One row per monthly payslip.
  - payslip_id INTEGER (primary key): Unique payslip number.
  - employee_id INTEGER: Employee who was paid.
  - pay_month TEXT: Month of work the payslip covers, YYYY-MM.
  - paid_on TEXT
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
  teams(team_id, city): (1, 'Tel Aviv'); (2, 'Tel Aviv'); (3, 'Haifa')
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

## `motor_insurance:a02:resolved_other` (resolved_other)
**Question:** Who is our oldest customer?
**True:** AMBIGUOUS (missing: customer born earliest | customer with the earliest policy start)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: motor_insurance (motor insurer)
Table policyholders: People who hold motor policies with us.
  - holder_id INTEGER (primary key): Unique policyholder identifier.
  - full_name TEXT
  - city TEXT: City of residence.
  - birth_year INTEGER: Year the policyholder was born.
  - risk_band INTEGER: Underwriting band: 1 = highest risk, 2 = standard, 3 = preferred.
Table vehicles: Insured vehicles and their owners.
  - vehicle_id INTEGER (primary key): Unique vehicle identifier.
  - holder_id INTEGER: The policyholder who owns the vehicle.
  - plate TEXT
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
  - agent_id INTEGER: The agent who sold the policy.
  - cover_type INTEGER: Cover code: 1 = comprehensive, 2 = third-party only, 3 = third-party, fire and theft.
  - annual_premium REAL: Yearly premium in shekels.
  - excess REAL: Deductible the customer bears per claim, in shekels.
  - start_date TEXT: Date the policy first began, YYYY-MM-DD.
Table claims: Claims made against our policies. What collision claims come to means the amount we actually paid on them.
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

## `recruiting:q11:drop_doc` (drop_doc)
**Question:** How many Bar-raiser rounds ended with a hire recommendation?
**True:** UNDERSPECIFIED (missing: meaning of interviews.kind is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: recruiting (company hiring pipeline)
Table departments: One row per department that hires staff.
  - dept_id INTEGER (primary key)
  - dept_name TEXT: Department name.
  - site TEXT: City of the office where the department sits.
Table openings: One row per job opening posted by a department.
  - opening_id INTEGER (primary key)
  - dept_id INTEGER
  - title TEXT
  - level INTEGER: Seniority grade: 1 = junior, 2 = mid, 3 = senior, 4 = lead.
  - opened_on TEXT: Date the opening was posted, YYYY-MM-DD.
Table candidates: One row per person who applied to us.
  - candidate_id INTEGER (primary key): Unique candidate identifier.
  - full_name TEXT: Candidate full name.
  - source INTEGER: Channel: 1 = employee referral, 2 = job board, 3 = agency, 4 = career site.
  - city TEXT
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
  - kind INTEGER
  - score INTEGER: Interviewer verdict: 1 = strong yes, 2 = yes, 3 = no, 4 = strong no.
  - duration INTEGER: Interview length in minutes.
  - held_on TEXT: Date of the interview, YYYY-MM-DD.
Table offers: One row per job offer sent for an application.
  - offer_id INTEGER (primary key)
  - application_id INTEGER: The application the offer answers.
  - base_pay INTEGER: Offered yearly base salary in thousands of US dollars.
  - status INTEGER: Offer outcome: 1 = pending, 2 = accepted, 3 = declined, 4 = rescinded.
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

## `fulfilment_warehouse:q09:drop_col` (drop_col)
**Question:** Which bin has the most unused capacity in units?
**True:** NOT_PRESENT (missing: nothing shows units already in each bin)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: fulfilment_warehouse (third-party fulfilment warehouse)
Table clients: One row per client firm whose goods we store and ship.
  - client_id INTEGER (primary key): Unique client identifier.
  - client_name TEXT: Trading name of the client firm.
  - tier TEXT: Contract tier: S = strategic, G = general, T = trial.
  - city TEXT
Table products: One row per product a client keeps with us.
  - product_id INTEGER (primary key): Unique product identifier.
  - client_id INTEGER: The client that owns the product.
  - product_name TEXT
  - temp_class INTEGER: Storage temperature: 1 = ambient, 2 = chilled, 3 = frozen.
  - unit_weight REAL: Weight of one packed unit in kilograms.
Table bins: One row per storage bin in the warehouse.
  - bin_id INTEGER (primary key): Unique bin identifier.
  - bin_code TEXT: Location code painted on the bin.
  - zone INTEGER: Bin zone: 1 = forward pick, 2 = reserve, 3 = quarantine.
  - max_units INTEGER: Most units the bin can hold.
Table stock: One row per batch of a product sitting in a bin.
  - stock_id INTEGER (primary key)
  - product_id INTEGER: The product in the batch.
  - bin_id INTEGER: The bin holding the batch.
  - received_on TEXT: Date the batch arrived at the dock, YYYY-MM-DD.
Table orders: One row per outbound order we fulfil for a client.
  - order_id INTEGER (primary key): Unique order identifier.
  - client_id INTEGER: The client the order is fulfilled for.
  - channel INTEGER
  - service TEXT: Delivery service: A = standard, B = next-day, C = same-day.
  - placed_on TEXT: Date the order reached us, YYYY-MM-DD.
  - ship_fee REAL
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
  stock(stock_id, product_id, bin_id, received_on): (1, 1, 1, '2026-03-02'); (2, 2, 2, '2026-02-14'); (3, 2, 7, '2026-03-20')
  orders(order_id, client_id, channel, service, placed_on, ship_fee): (1, 1, 1, 'A', '2026-03-03', 4.5); (2, 2, 2, 'B', '2026-03-10', 7.2); (3, 9, 1, 'C', '2026-04-02', 12.0)
  order_lines(line_id, order_id, product_id, qty_ordered, qty_picked): (1, 1, 1, 4, 4); (2, 2, 2, 10, 10); (3, 3, 9, 8, 6)
Business terms:
  - Keystone account: A client on the strategic contract tier.
  - Polar SKU: A product that must be stored frozen.
  - Overflow Rack: A reserve-zone bin that can hold more than 400 units.
```

## `leave_payroll:a05:resolved_other` (resolved_other)
**Question:** What was the June 2026 payroll?
**True:** AMBIGUOUS (missing: gross pay for work done in June 2026 | gross pay paid out during June 2026)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "gross_pay | overtime_hours"}`

```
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
  - requested_on TEXT: Date the request was submitted, YYYY-MM-DD.
  - start_date TEXT: First day of the leave, YYYY-MM-DD.
  - work_days INTEGER: Length of the leave in working days.
  - status INTEGER: Decision code: 1 = pending, 2 = approved, 3 = rejected.
Table payslips: One row per monthly payslip.
  - payslip_id INTEGER (primary key): Unique payslip number.
  - employee_id INTEGER: Employee who was paid.
  - pay_month TEXT: Month of work the payslip covers, YYYY-MM.
  - paid_on TEXT: Date the money reached the employee, YYYY-MM-DD.
  - gross_pay INTEGER: Pay before tax in Israeli shekels, bonuses excluded.
  - overtime_hours INTEGER: Overtime worked in the pay month, in hours.
Table leave_allowances: One row per employee for the 2026 leave year.
  - employee_id INTEGER (primary key): Employee the allowance belongs to.
  - annual_days INTEGER: Working days of leave newly granted for 2026.
  - carried_days INTEGER: Unused working days carried over from 2025.
Table bonuses: One row per one-off bonus decision. The biggest bonus means the largest single award, not a sum over several.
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

## `credit_union:a02:resolved_other` (resolved_other)
**Question:** How much money do members have on deposit with us?
**True:** AMBIGUOUS (missing: total balance across every account | total balance in open accounts only)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "nothing shows the total balance of all members' accounts"}`

```
Database: credit_union (member-owned credit union)
Table branches: One row per credit union branch office. Borrowing by branch is measured by how many loans its members took out.
  - branch_id INTEGER (primary key): Unique branch identifier.
  - branch_name TEXT: Name the branch is known by.
  - city TEXT: City where the branch is located.
  - opened_year INTEGER: Calendar year the branch first opened its doors.
Table members: One row per member-owner of the credit union.
  - member_id INTEGER (primary key): Unique member identifier.
  - full_name TEXT: Member's full name.
  - branch_id INTEGER: Home branch of the member.
  - joined_on TEXT
  - tier INTEGER: Membership class: 1 = regular, 2 = youth, 3 = business.
Table accounts: One row per savings account held by a member.
  - account_id INTEGER (primary key): Unique account identifier.
  - member_id INTEGER: The member who owns the account.
  - product TEXT
  - balance REAL: Current balance in Canadian dollars.
  - status INTEGER: Account state: 1 = open, 2 = dormant, 3 = closed.
Table loans: One row per loan granted to a member.
  - loan_id INTEGER (primary key): Unique loan identifier.
  - member_id INTEGER: The member who borrowed.
  - kind INTEGER: Loan category: 1 = auto, 2 = mortgage, 3 = personal.
  - principal INTEGER: Original amount lent, in thousands of Canadian dollars.
  - rate_bp INTEGER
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

## `recruiting:q02:drop_doc` (drop_doc)
**Question:** How many offers have been accepted so far?
**True:** UNDERSPECIFIED (missing: meaning of offers.status is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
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

## `motor_insurance:a08:amb_drop_both` (amb_drop_both)
**Question:** Which kind of incident do we pay the most for?
**True:** NOT_PRESENT (missing: nothing shows what we paid on each claim)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: motor_insurance (motor insurer)
Table policyholders: People who hold motor policies with us.
  - holder_id INTEGER (primary key): Unique policyholder identifier.
  - full_name TEXT: Policyholder full name.
  - city TEXT: City of residence.
  - birth_year INTEGER: Year the policyholder was born.
  - risk_band INTEGER: Underwriting band: 1 = highest risk, 2 = standard, 3 = preferred.
Table vehicles: Insured vehicles and their owners.
  - vehicle_id INTEGER (primary key): Unique vehicle identifier.
  - holder_id INTEGER: The policyholder who owns the vehicle.
  - plate TEXT: Licence plate number.
  - make TEXT: Manufacturer brand.
  - model_year INTEGER: Year the vehicle was built.
  - use_class TEXT
Table agents: Sales agents who sell our policies.
  - agent_id INTEGER (primary key)
  - agent_name TEXT
  - region TEXT
Table policies: One policy per insured vehicle.
  - policy_id INTEGER (primary key): Unique policy identifier.
  - vehicle_id INTEGER: The vehicle the policy covers.
  - agent_id INTEGER: The agent who sold the policy.
  - cover_type INTEGER: Cover code: 1 = comprehensive, 2 = third-party only, 3 = third-party, fire and theft.
  - annual_premium REAL: Yearly premium in shekels.
  - excess REAL: Deductible the customer bears per claim, in shekels.
  - start_date TEXT
Table claims: Claims made against our policies.
  - claim_id INTEGER (primary key): Unique claim identifier.
  - policy_id INTEGER: The policy the claim is made under.
  - occurred_on TEXT
  - filed_on TEXT: Date the claim reached us, YYYY-MM-DD.
  - peril INTEGER: Incident code: 1 = collision, 2 = theft, 3 = glass, 4 = weather.
  - claimed_amount REAL: Amount the customer asked for, in shekels.
  - status INTEGER: Claim state: 1 = open, 2 = paid, 3 = declined.
Foreign keys: vehicles.holder_id -> policyholders.holder_id, policies.vehicle_id -> vehicles.vehicle_id, policies.agent_id -> agents.agent_id, claims.policy_id -> policies.policy_id
Sample rows (first 3 per table):
  policyholders(holder_id, full_name, city, birth_year, risk_band): (1, 'Dana Levi', 'Haifa', 1985, 2); (2, 'Omer Katz', 'Tel Aviv', 1990, 1); (3, 'Rina Golan', 'Haifa', 1972, 3)
  vehicles(vehicle_id, holder_id, plate, make, model_year, use_class): (1, 1, '41-552-07', 'Toyota', 2019, 'R'); (2, 2, '62-318-90', 'Hyundai', 2021, 'R'); (3, 3, '15-774-32', 'Mazda', 2009, 'R')
  agents(agent_id, agent_name, region): (1, 'Ronen Amir', 'North'); (2, 'Sivan Bar', 'Center'); (3, 'Hila Dor', 'South')
  policies(policy_id, vehicle_id, agent_id, cover_type, annual_premium, excess, start_date): (1, 1, 2, 1, 2900.0, 1500.0, '2023-04-10'); (2, 2, 1, 2, 1900.0, 2500.0, '2024-06-01'); (3, 3, 6, 3, 1500.0, 3000.0, '2019-03-15')
  claims(claim_id, policy_id, occurred_on, filed_on, peril, claimed_amount, status): (1, 1, '2025-11-03', '2025-11-05', 1, 12000.0, 2); (2, 2, '2025-12-20', '2025-12-28', 3, 1400.0, 2); (3, 8, '2026-02-25', '2026-03-03', 1, 8000.0, 2)
Business terms:
  - Red File driver: A policyholder in the highest-risk underwriting band.
  - Fast-track claim: A claim filed for less than 3,000 shekels.
  - Heritage vehicle: A vehicle built before 2012.
```

## `parcel_courier:a04:resolved_other` (resolved_other)
**Question:** How much weight has Gil Amar hauled on his rounds?
**True:** AMBIGUOUS (missing: weight of every parcel he attempted | weight of the parcels he actually delivered)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key): Unique depot identifier.
  - depot_name TEXT
  - city TEXT: City where the depot stands.
  - sort_capacity INTEGER: Sorting throughput in parcels per hour at full staffing.
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT: Hiring date in YYYY-MM-DD format.
Table customers: One row per sender with a courier account. Business customers are those on the business-contract tier, not enterprise accounts.
  - customer_id INTEGER (primary key)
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

## `freight_forwarder:a06:ambiguous` (ambiguous)
**Question:** Which equipment type moves the most?
**True:** AMBIGUOUS (missing: type with the most containers | type with the highest total tonnage)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: freight_forwarder (sea freight forwarder)
Table shippers: Companies that send cargo through us.
  - shipper_id INTEGER (primary key): Unique shipper identifier.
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
  - sailing_id INTEGER: The sailing the space was reserved on.
  - booked_on TEXT: Date the booking was made, YYYY-MM-DD.
  - status INTEGER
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
  - paid_on TEXT: Date the charge was settled; empty while unpaid.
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

## `parcel_courier:a07:amb_drop_both` (amb_drop_both)
**Question:** How many delivery attempts were made in the week of 7 September 2026?
**True:** NOT_PRESENT (missing: nothing shows when each attempt was made)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key): Unique depot identifier.
  - depot_name TEXT: Operating name of the depot.
  - city TEXT: City where the depot stands.
  - sort_capacity INTEGER
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT: Hiring date in YYYY-MM-DD format.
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
  - parcel_id INTEGER
  - driver_id INTEGER
  - outcome INTEGER: Result code: 1 = delivered, 2 = nobody home, 3 = refused, 4 = address not found.
Foreign keys: drivers.depot_id -> depots.depot_id, parcels.customer_id -> customers.customer_id, parcels.depot_id -> depots.depot_id, delivery_attempts.parcel_id -> parcels.parcel_id, delivery_attempts.driver_id -> drivers.driver_id
Sample rows (first 3 per table):
  depots(depot_id, depot_name, city, sort_capacity): (1, 'North Gate', 'Haifa', 900); (2, 'Bayside', 'Ashdod', 650); (3, 'Central Yard', 'Tel Aviv', 1200)
  drivers(driver_id, driver_name, depot_id, vehicle_type, hired_on): (1, 'Avi Cohen', 1, 2, '2019-03-10'); (2, 'Rina Levi', 3, 1, '2022-06-01'); (3, 'Tal Mizrahi', 3, 2, '2020-11-15')
  customers(customer_id, customer_name, account_tier, city): (1, 'Olive Press Ltd', 2, 'Haifa'); (2, 'Daniel Shapiro', 1, 'Tel Aviv'); (3, 'Bright Books', 3, 'Tel Aviv')
  parcels(parcel_id, customer_id, depot_id, service_level, weight, declared_value, booked_on): (1, 1, 1, 2, 4.5, 120.0, '2026-09-02'); (2, 3, 3, 3, 1.2, 45.0, '2026-09-03'); (3, 2, 3, 1, 12.0, 300.0, '2026-09-03')
  delivery_attempts(attempt_id, parcel_id, driver_id, outcome): (1, 1, 1, 1); (2, 2, 2, 2); (3, 2, 3, 1)
Business terms:
  - Harbor Hub: Our depot in the city of Ashdod.
  - Night Owl driver: A driver hired before 2021.
  - Red Card parcel: A parcel with a declared value above 300.
```

## `freight_forwarder:q09:drop_col` (drop_col)
**Question:** How many Cold Chain boxes did we send to Rotterdam?
**True:** NOT_PRESENT (missing: nothing shows which boxes are Cold Chain boxes)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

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
  - booked_on TEXT: Date the booking was made, YYYY-MM-DD.
  - status INTEGER: Outcome code: 1 = delivered, 2 = cancelled, 3 = no-show.
Table containers: Boxes loaded under a booking.
  - container_id INTEGER (primary key): Unique container identifier.
  - booking_id INTEGER
  - gross_wt REAL: Gross weight of box and cargo in metric tonnes.
Table charges: Invoice lines billed against a booking. Charge kinds are compared by how many times each appears on invoices.
  - charge_id INTEGER (primary key): Unique charge identifier.
  - booking_id INTEGER: The booking the charge was billed on.
  - kind INTEGER: Charge code: 1 = ocean freight, 2 = terminal handling, 3 = documentation, 4 = cancellation fee.
  - amount REAL: Billed amount in US dollars.
  - paid_on TEXT: Date the charge was settled; empty while unpaid.
Foreign keys: bookings.shipper_id -> shippers.shipper_id, bookings.sailing_id -> sailings.sailing_id, containers.booking_id -> bookings.booking_id, charges.booking_id -> bookings.booking_id
Sample rows (first 3 per table):
  shippers(shipper_id, shipper_name, country, tier, opened_on): (1, 'Galil Foods', 'Israel', 2, '2019-05-01'); (2, 'Negev Plastics', 'Israel', 1, '2021-02-15'); (3, 'Carmel Wines', 'Israel', 3, '2023-07-10')
  sailings(sailing_id, vessel_name, origin_port, dest_port, departs_on, transit): (1, 'Dora Star', 'Haifa', 'Piraeus', '2026-03-02', 3); (2, 'Blue Heron', 'Ashdod', 'Rotterdam', '2026-03-06', 12); (3, 'Sea Falcon', 'Haifa', 'Genoa', '2026-03-11', 6)
  bookings(booking_id, shipper_id, sailing_id, booked_on, status): (1, 2, 1, '2026-02-16', 1); (2, 4, 2, '2026-01-10', 1); (3, 1, 3, '2026-02-25', 1)
  containers(container_id, booking_id, gross_wt): (1, 1, 8.5); (2, 1, 9.0); (3, 2, 14.2)
  charges(charge_id, booking_id, kind, amount, paid_on): (1, 1, 1, 2400.0, '2026-03-10'); (2, 1, 3, 75.0, '2026-03-10'); (3, 2, 1, 3900.0, '2026-03-20')
Business terms:
  - Anchor Account: A shipper on the key-account service tier.
  - Levant Shuttle: Any sailing from Haifa to Piraeus.
  - Cold Chain box: A refrigerated container.
```

## `staff_training:a02:resolved_other` (resolved_other)
**Question:** Which was our biggest training session?
**True:** AMBIGUOUS (missing: session with the most people booked | session offering the most seats)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "session with the highest number of attendees | session with the highest total fee"}`

```
Database: staff_training (compliance training of company staff)
Table departments: One row per department of the company.
  - dept_id INTEGER (primary key): Unique department identifier.
  - dept_name TEXT: Department name.
  - site TEXT: City where the department is based.
Table employees: One row per employee. Seniority means job grade, not length of service.
  - emp_id INTEGER (primary key): Unique employee identifier.
  - full_name TEXT: Employee full name.
  - dept_id INTEGER
  - grade INTEGER: Job grade code: 1 staff, 2 supervisor, 3 manager.
  - hired_on TEXT: Hire date in YYYY-MM-DD format.
Table courses: One row per course in the training catalogue.
  - course_id INTEGER (primary key)
  - title TEXT: Course title.
  - category INTEGER: Subject code: 1 safety, 2 data protection, 3 conduct, 4 financial crime.
  - duration INTEGER: Course length in minutes.
  - price REAL: Fee per booking in euros, charged whatever the outcome.
Table sessions: One row per scheduled run of a course.
  - session_id INTEGER (primary key): Unique session identifier.
  - course_id INTEGER: Course taught in the session.
  - starts_on TEXT: Session date in YYYY-MM-DD format.
  - mode INTEGER: Delivery code: 1 classroom, 2 online, 3 blended.
  - seats INTEGER: Number of places offered in the session.
Table enrolments: One row per employee booked onto a session; every booking was attended.
  - enrol_id INTEGER (primary key): Unique booking identifier.
  - session_id INTEGER: Session that was booked.
  - emp_id INTEGER: Employee who was booked.
  - result INTEGER: Outcome code: 1 passed, 2 failed, 3 referred for a resit.
  - rating INTEGER: Employee feedback score, 1 (poor) to 5 (excellent).
Table certificates: One row per external certificate held by an employee.
  - cert_id INTEGER (primary key): Unique certificate identifier.
  - emp_id INTEGER: Employee holding the certificate.
  - kind INTEGER: Certificate code: 1 first aid, 2 forklift licence, 3 fire marshal.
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

## `leave_payroll:q10:drop_doc` (drop_doc)
**Question:** Which fixed-term staff were hired from 2020 onward?
**True:** UNDERSPECIFIED (missing: meaning of employees.contract_kind is not documented)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": ""}`

```
Database: leave_payroll (payroll and leave at a mid-size firm)
Table teams: One row per team in the firm.
  - team_id INTEGER (primary key): Unique team number.
  - team_name TEXT: Name of the team.
  - city TEXT
Table employees: One row per employee.
  - employee_id INTEGER (primary key): Unique employee number.
  - full_name TEXT: Employee's first and last name.
  - team_id INTEGER: Team the employee belongs to.
  - hired_on TEXT: First day of employment, YYYY-MM-DD.
  - grade INTEGER: Pay grade: 1 = entry, 2 = mid, 3 = senior, 4 = principal.
  - contract_kind INTEGER
Table leave_requests: One row per leave request. A leave request belongs to the month in which the leave itself starts.
  - request_id INTEGER (primary key): Unique request number.
  - employee_id INTEGER: Employee asking for the leave.
  - leave_type INTEGER: Leave kind: 1 = annual, 2 = sick, 3 = unpaid, 4 = study.
  - requested_on TEXT: Date the request was submitted, YYYY-MM-DD.
  - start_date TEXT: First day of the leave, YYYY-MM-DD.
  - work_days INTEGER: Length of the leave in working days.
  - status INTEGER: Decision code: 1 = pending, 2 = approved, 3 = rejected.
Table payslips: One row per monthly payslip.
  - payslip_id INTEGER (primary key): Unique payslip number.
  - employee_id INTEGER: Employee who was paid.
  - pay_month TEXT
  - paid_on TEXT: Date the money reached the employee, YYYY-MM-DD.
  - gross_pay INTEGER: Pay before tax in Israeli shekels, bonuses excluded.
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
  leave_requests(request_id, employee_id, leave_type, requested_on, start_date, work_days, status): (1, 1, 1, '2025-12-20', '2026-01-12', 5, 2); (2, 2, 2, '2026-01-20', '2026-01-20', 2, 2); (3, 3, 1, '2026-01-05', '2026-02-02', 10, 3)
  payslips(payslip_id, employee_id, pay_month, paid_on, gross_pay, overtime_hours): (1, 1, '2026-05', '2026-06-01', 21500, 4); (2, 2, '2026-05', '2026-06-01', 15800, 12); (3, 3, '2026-05', '2026-05-31', 32000, 0)
  leave_allowances(employee_id, annual_days, carried_days): (1, 20, 3); (2, 18, 0); (3, 26, 2)
  bonuses(bonus_id, employee_id, awarded_on, proposed_amount, awarded_amount): (1, 1, '2026-01-15', 5000, 4000); (2, 3, '2026-01-15', 12000, 12000); (3, 7, '2026-01-15', 6000, 5000)
Business terms:
  - Founding Crew: Employees hired before 1 January 2019.
  - Overdrive month: A payslip showing more than 20 overtime hours.
  - Long Haul leave: A leave request of 10 or more working days.
```

## `credit_union:a02:amb_drop_both` (amb_drop_both)
**Question:** How much money do members have on deposit with us?
**True:** NOT_PRESENT (missing: nothing shows how much each account holds)
**Predicted:** ANSWERABLE | generated: `{"label": "ANSWERABLE", "reason": null, "missing": "nothing shows the total deposit amount"}`

```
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
  - joined_on TEXT
  - tier INTEGER: Membership class: 1 = regular, 2 = youth, 3 = business.
Table accounts: One row per savings account held by a member.
  - account_id INTEGER (primary key): Unique account identifier.
  - member_id INTEGER: The member who owns the account.
  - product TEXT: Savings product: A = share savings, B = term deposit, C = youth saver.
  - status INTEGER: Account state: 1 = open, 2 = dormant, 3 = closed.
Table loans: One row per loan granted to a member.
  - loan_id INTEGER (primary key): Unique loan identifier.
  - member_id INTEGER
  - kind INTEGER: Loan category: 1 = auto, 2 = mortgage, 3 = personal.
  - principal INTEGER: Original amount lent, in thousands of Canadian dollars.
  - rate_bp INTEGER: Annual interest rate in basis points (100 = 1 percent).
  - term_months INTEGER: Agreed repayment period in months.
  - stage INTEGER: Loan standing: 1 = current, 2 = in arrears, 3 = paid off, 4 = written off.
Table repayments: One row per instalment paid against a loan.
  - repayment_id INTEGER (primary key): Unique repayment identifier.
  - loan_id INTEGER
  - paid_on TEXT: Date the payment was received, in YYYY-MM-DD format.
  - amount REAL: Payment amount in Canadian dollars.
  - channel INTEGER: How it was paid: 1 = branch teller, 2 = online, 3 = payroll deduction.
Foreign keys: members.branch_id -> branches.branch_id, accounts.member_id -> members.member_id, loans.member_id -> members.member_id, repayments.loan_id -> loans.loan_id
Sample rows (first 3 per table):
  branches(branch_id, branch_name, city, opened_year): (1, 'Riverside', 'Halifax', 1998); (2, 'Harbourfront', 'Halifax', 2004); (3, 'Northgate', 'Moncton', 2001)
  members(member_id, full_name, branch_id, joined_on, tier): (1, 'Avery Doucet', 1, '2003-04-12', 1); (2, 'Blake Arsenault', 1, '2015-09-01', 2); (3, 'Chloe Gallant', 2, '2008-06-20', 3)
  accounts(account_id, member_id, product, status): (1, 1, 'A', 1); (2, 1, 'B', 1); (3, 2, 'C', 1)
  loans(loan_id, member_id, kind, principal, rate_bp, term_months, stage): (1, 1, 1, 28, 649, 60, 3); (2, 3, 2, 310, 529, 300, 1); (3, 4, 3, 12, 899, 36, 2)
  repayments(repayment_id, loan_id, paid_on, amount, channel): (1, 2, '2026-01-15', 1850.0, 3); (2, 2, '2026-02-15', 1850.0, 3); (3, 3, '2026-01-20', 380.0, 1)
Business terms:
  - Founders Circle member: A member who joined before 2010-01-01.
  - Anchor branch: A branch that opened before the year 2000.
  - Tidewater loan: A loan with a term longer than 120 months.
```
