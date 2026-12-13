"""The 24 skills. Each one is a short procedure the model gets in its prompt.

Every skill hides one rule that the model can't guess from the task alone.
The convention field sums up that rule for our analysis and is never shown
to the model. DATA.md describes every field.
"""

HOLIDAYS = [
    "2026-01-01", "2026-01-19", "2026-05-25", "2026-07-03", "2026-09-07",
    "2026-11-26", "2026-11-27", "2026-12-25",
]

SKILLS = [
    # Date and time skills
    {
        "skill_id": "D01",
        "domain": "date_time",
        "category": "day counting",
        "title": "Counting business days between two dates",
        "convention": "Start date excluded, end date included, weekends and listed company holidays skipped.",
        "text": (
            "Skill: Counting business days between two dates\n\n"
            "Use this skill when a request asks how many business days or working days "
            "fall between two dates, for example to check a service level or to plan a "
            "delivery window.\n\n"
            "Steps\n"
            "1. Read the start date and the end date. Dates are written as YYYY-MM-DD.\n"
            "2. Walk through the calendar one day at a time. Do not count the start date "
            "itself. Do count the end date.\n"
            "3. Skip every Saturday and every Sunday.\n"
            "4. Skip company holidays. The company observes these holidays in 2026: "
            + ", ".join(HOLIDAYS) + ". "
            "No other days are holidays, even if they are public holidays somewhere else.\n"
            "5. The number of days left is the answer.\n\n"
            "Notes\n"
            "Our support team promises replies within a number of business days, and "
            "customers often ask whether a deadline was met. Counting the start date by "
            "mistake makes every answer one day too high, which is why the start date is "
            "always left out. If the end date is a weekend or holiday it simply adds "
            "nothing to the count.\n\n"
            "Output\n"
            "Return only the count as a whole number, with no words or explanation."
        ),
    },
    {
        "skill_id": "D02",
        "domain": "date_time",
        "category": "calendar periods",
        "title": "Finding the fiscal quarter of a date",
        "convention": "Fiscal year starts July 1 and is named after the calendar year in which it ends.",
        "text": (
            "Skill: Finding the fiscal quarter of a date\n\n"
            "Use this skill when a request asks which fiscal year or fiscal quarter a "
            "transaction, invoice, or event belongs to. Finance reports, budget reviews, "
            "and sales targets are all organised by fiscal quarter, so getting the label "
            "right matters for every downstream report.\n\n"
            "Steps\n"
            "1. Read the date. Dates are written as YYYY-MM-DD.\n"
            "2. Our fiscal year begins on July 1 and ends on June 30 of the next calendar "
            "year. A fiscal year is named after the calendar year in which it ends. For "
            "example, the fiscal year that runs from July 1, 2026 to June 30, 2027 is "
            "FY2027.\n"
            "3. Quarters follow the fiscal year. Q1 is July to September, Q2 is October to "
            "December, Q3 is January to March, and Q4 is April to June.\n"
            "4. Combine the fiscal year and quarter into one label.\n\n"
            "Notes\n"
            "Do not use calendar quarters. A date in February is in Q3, not Q1. People "
            "outside finance often make this mistake, so double check the month before "
            "writing the label.\n\n"
            "Output\n"
            "Return only the label in the form FY<year> Q<number>, for example FY2027 Q2. "
            "Do not add any other text."
        ),
    },
    {
        "skill_id": "D03",
        "domain": "date_time",
        "category": "calendar periods",
        "title": "Assigning a week number to a date",
        "convention": "Weeks start on Sunday and week 1 is the week that contains January 1.",
        "text": (
            "Skill: Assigning a week number to a date\n\n"
            "Use this skill when a request asks for the week number of a date, for example "
            "to group store sales into weekly buckets or to label a weekly report.\n\n"
            "Steps\n"
            "1. Read the date. Dates are written as YYYY-MM-DD.\n"
            "2. Our weeks run from Sunday to Saturday. A new week always begins on a "
            "Sunday.\n"
            "3. Week 1 is the week that contains January 1, even if that week has only one "
            "or two days in the new year. The next Sunday starts week 2, and so on.\n"
            "4. Count how many weeks have started from the beginning of the year up to and "
            "including the given date. That count is the week number.\n\n"
            "Notes\n"
            "This is not the ISO week system. ISO weeks start on Monday and can put early "
            "January dates into the last week of the previous year. Our stores close their "
            "books on Saturday night, which is why the retail calendar uses Sunday starts. "
            "Never return week 0 and never return a week from the previous year.\n\n"
            "Output\n"
            "Return only the week label as W followed by two digits, for example W07 or "
            "W23. Do not add any other text."
        ),
    },
    {
        "skill_id": "D04",
        "domain": "date_time",
        "category": "parsing and formatting",
        "title": "Reading dates from partner invoices",
        "convention": "Partner dates written with slashes are day first (DD/MM/YYYY).",
        "text": (
            "Skill: Reading dates from partner invoices\n\n"
            "Use this skill when a request asks about a date that appears in a partner "
            "invoice or shipping record written with slashes, such as 04/07/2026.\n\n"
            "Steps\n"
            "1. Find the date in the record.\n"
            "2. All of our partners are based in Europe and write dates day first. The "
            "format is DD/MM/YYYY. The first number is the day, the second number is the "
            "month, and the last number is the year. So 04/07/2026 means 4 July 2026.\n"
            "3. Convert the date to a real calendar date using that reading.\n"
            "4. Answer the question about it. If the request wants the date itself, write it "
            "as YYYY-MM-DD. If the request wants the weekday, give the full English weekday "
            "name of the converted date.\n\n"
            "Notes\n"
            "Do not read these dates month first, even though many software tools do that "
            "by default. A date such as 03/11/2026 looks valid either way, so the only safe "
            "rule is to always treat the first number as the day. Partner records never use "
            "a month first format.\n\n"
            "Output\n"
            "Return only the answer, either a date in YYYY-MM-DD form or a weekday name such "
            "as Tuesday. Do not add any other text."
        ),
    },
    {
        "skill_id": "D05",
        "domain": "date_time",
        "category": "day counting",
        "title": "Counting days late for a payment",
        "convention": "Three day grace period, and days late are counted from the end of the grace period.",
        "text": (
            "Skill: Counting days late for a payment\n\n"
            "Use this skill when a request asks how many days late a customer paid an "
            "invoice. Collections staff use this number to decide whether to charge a "
            "late fee.\n\n"
            "Steps\n"
            "1. Read the due date and the payment date. Dates are written as YYYY-MM-DD.\n"
            "2. Every invoice has a grace period of 3 calendar days after the due date. A "
            "payment made on the due date or during the grace period is on time, and the "
            "answer is 0.\n"
            "3. If the payment arrives after the grace period, count days late starting from "
            "the last day of the grace period, not from the due date. In other words, "
            "subtract the due date from the payment date and then subtract 3 more days.\n"
            "4. Calendar days are used. Weekends and holidays are counted like any other "
            "day.\n\n"
            "Notes\n"
            "Customers were unhappy when a payment one day after the grace period was "
            "billed as four days late, which is why the count starts after the grace "
            "period ends. Never return a negative number.\n\n"
            "Output\n"
            "Return only the number of days late as a whole number, with no words."
        ),
    },
    {
        "skill_id": "D06",
        "domain": "date_time",
        "category": "parsing and formatting",
        "title": "Totalling billable session time",
        "convention": "Each session is rounded up to the next 15 minutes before the sessions are added.",
        "text": (
            "Skill: Totalling billable session time\n\n"
            "Use this skill when a request asks for the total billable time across a list "
            "of consulting or tutoring sessions. Each session has a start time and an end "
            "time on the same day, written in 24 hour HH:MM form.\n\n"
            "Steps\n"
            "1. For each session, find its length in minutes by subtracting the start time "
            "from the end time.\n"
            "2. Round each session up to the next multiple of 15 minutes. A 50 minute "
            "session becomes 60 minutes. A session that is already a multiple of 15 minutes "
            "stays the same. Round every session separately before adding anything.\n"
            "3. Add the rounded lengths together.\n"
            "4. Convert the total into hours and minutes.\n\n"
            "Notes\n"
            "Our contracts bill in quarter hour blocks, and clients have agreed to this. "
            "Rounding only the final total gives a smaller number and undercharges the "
            "client, so always round each session on its own. Ignore any session marked "
            "as a note with no times.\n\n"
            "Output\n"
            "Return only the total in the form <hours>h <minutes>m, where minutes always "
            "has two digits. For example 3h 05m or 4h 30m. Do not add any other text."
        ),
    },
    {
        "skill_id": "D07",
        "domain": "date_time",
        "category": "parsing and formatting",
        "title": "Converting log times to New York office time",
        "convention": "The office uses a fixed UTC-05:00 offset all year with no daylight saving.",
        "text": (
            "Skill: Converting log times to New York office time\n\n"
            "Use this skill when a request asks what time an event happened in the New "
            "York office, given server log timestamps.\n\n"
            "Steps\n"
            "1. Read the timestamp. All server logs are written in UTC using the form "
            "YYYY-MM-DD HH:MM.\n"
            "2. Office time for reporting is always UTC minus 5 hours. Subtract exactly 5 "
            "hours from the UTC time.\n"
            "3. Do not apply daylight saving time, even in summer. Our reporting system was "
            "set up with a fixed offset so that hourly charts line up across the whole year, "
            "and every internal report uses that fixed offset.\n"
            "4. If subtracting 5 hours moves the time before midnight, move the date back by "
            "one day as well.\n\n"
            "Notes\n"
            "Many tools convert to America/New_York automatically and switch to UTC minus 4 "
            "hours between March and November. That is wrong for our reports. Always use "
            "the fixed offset of minus 5 hours, whatever the month.\n\n"
            "Output\n"
            "Return only the office time in the form YYYY-MM-DD HH:MM. Do not add a time "
            "zone label or any other text."
        ),
    },
    {
        "skill_id": "D08",
        "domain": "date_time",
        "category": "date arithmetic",
        "title": "Adding months to a contract date",
        "convention": "If the day does not exist in the target month, roll forward to the 1st of the following month.",
        "text": (
            "Skill: Adding months to a contract date\n\n"
            "Use this skill when a request asks for a renewal date, an end date, or a "
            "review date that is a whole number of months after a contract start date.\n\n"
            "Steps\n"
            "1. Read the start date (YYYY-MM-DD) and the number of months to add.\n"
            "2. Move forward that many calendar months and keep the same day of the month. "
            "For example, 2026-03-10 plus 2 months is 2026-05-10.\n"
            "3. Sometimes the target month is too short for that day, for example adding one "
            "month to January 31. In that case the result is the first day of the month "
            "after the target month. So 2026-01-31 plus 1 month is 2026-03-01, and "
            "2026-03-31 plus 1 month is 2026-05-01.\n"
            "4. Remember that February 2026 has 28 days and February 2028 has 29 days.\n\n"
            "Notes\n"
            "Do not pull the date back to the last day of the short month. Our legal team "
            "requires that a contract never ends early, so we always roll forward.\n\n"
            "Output\n"
            "Return only the resulting date in the form YYYY-MM-DD, with no other text."
        ),
    },
    {
        "skill_id": "D09",
        "domain": "date_time",
        "category": "calendar periods",
        "title": "Finding the billing cycle of a charge",
        "convention": "Cycles run from the 15th to the 14th and are labelled by the month in which they end.",
        "text": (
            "Skill: Finding the billing cycle of a charge\n\n"
            "Use this skill when a request asks which billing cycle or statement a charge "
            "appears on.\n\n"
            "Steps\n"
            "1. Read the charge date. Dates are written as YYYY-MM-DD.\n"
            "2. Billing cycles do not follow calendar months. Each cycle starts on the 15th "
            "day of a month and ends on the 14th day of the next month.\n"
            "3. A cycle is labelled by the month in which it ends. For example, the cycle "
            "from 2026-03-15 to 2026-04-14 is the 2026-04 cycle.\n"
            "4. So a charge on the 1st to the 14th of a month belongs to that month's cycle, "
            "and a charge on the 15th or later belongs to the next month's cycle. A charge on "
            "2026-12-20 belongs to the 2027-01 cycle.\n\n"
            "Notes\n"
            "Customers see the cycle label on their statement, so a wrong label sends them "
            "looking in the wrong place. Card networks settle in the middle of the month, "
            "which is why our cycles start on the 15th.\n\n"
            "Output\n"
            "Return only the cycle label in the form YYYY-MM, with no other text."
        ),
    },
    {
        "skill_id": "D10",
        "domain": "date_time",
        "category": "date arithmetic",
        "title": "Counting hours worked on a date",
        "convention": "A whole shift counts toward the date on which it started, even if it ends after midnight.",
        "text": (
            "Skill: Counting hours worked on a date\n\n"
            "Use this skill when a request asks how many hours a worker worked on a given "
            "date, using a list of shifts with start and end times.\n\n"
            "Steps\n"
            "1. Read each shift. Shift times are written as YYYY-MM-DD HH:MM.\n"
            "2. Keep only the shifts of the worker named in the request.\n"
            "3. A shift belongs entirely to the date on which it started. A night shift from "
            "22:00 on March 5 to 06:00 on March 6 counts as 8 hours on March 5 and 0 hours "
            "on March 6. Do not split a shift across two dates.\n"
            "4. Add up the full lengths of the shifts that started on the requested date.\n\n"
            "Notes\n"
            "Payroll and overtime rules are applied per shift, so splitting at midnight "
            "creates mismatches with the payroll system. Shifts never overlap, and a single "
            "shift is never longer than 12 hours.\n\n"
            "Output\n"
            "Return only the number of hours with exactly one decimal place, for example "
            "8.0 or 7.5. Do not add the word hours or any other text."
        ),
    },
    {
        "skill_id": "D11",
        "domain": "date_time",
        "category": "date arithmetic",
        "title": "Setting an invoice due date",
        "convention": "A due date that falls on a weekend moves back to the Friday before it.",
        "text": (
            "Skill: Setting an invoice due date\n\n"
            "Use this skill when a request asks for the due date of an invoice, given the "
            "invoice date and the payment terms in days, such as Net 30.\n\n"
            "Steps\n"
            "1. Read the invoice date (YYYY-MM-DD) and the number of days in the terms.\n"
            "2. Add that many calendar days to the invoice date. The invoice date itself is "
            "day 0.\n"
            "3. Check the weekday of the result. If it is a Saturday or a Sunday, move the "
            "due date back to the Friday just before it. Do not move it forward to Monday.\n"
            "4. Holidays do not change the due date. Only weekends do.\n\n"
            "Notes\n"
            "Our bank processes incoming payments only on weekdays. Moving the date back to "
            "Friday makes sure that money arrives before the weekend and gives the finance "
            "team time to close the books. Many accounting tools move due dates forward to "
            "Monday instead, so be careful not to copy that habit.\n\n"
            "Output\n"
            "Return only the due date in the form YYYY-MM-DD, with no other text."
        ),
    },
    {
        "skill_id": "D12",
        "domain": "date_time",
        "category": "calendar periods",
        "title": "Assigning a date to a reporting month",
        "convention": "Monday to Sunday weeks belong to the month that contains the week's Thursday.",
        "text": (
            "Skill: Assigning a date to a reporting month\n\n"
            "Use this skill when a request asks which reporting month a date falls in for "
            "the monthly operations report.\n\n"
            "Steps\n"
            "1. Read the date. Dates are written as YYYY-MM-DD.\n"
            "2. Find the reporting week that contains the date. Reporting weeks run from "
            "Monday to Sunday.\n"
            "3. Find the Thursday of that week.\n"
            "4. The whole week, and so the date, belongs to the calendar month that contains "
            "that Thursday. For example, 2026-04-30 is a Thursday, so its week belongs to "
            "April. But 2026-06-01 is a Monday and the Thursday of its week is 2026-06-04, "
            "so it belongs to June.\n\n"
            "Notes\n"
            "The operations report only works with whole weeks so that weekly charts are "
            "never cut in half at a month boundary. As a result, a date near the start or "
            "end of a month can belong to the neighbouring month. Always find the Thursday "
            "first and never rely on the month in the date itself.\n\n"
            "Output\n"
            "Return only the reporting month in the form YYYY-MM, with no other text."
        ),
    },
    # Table skills
    {
        "skill_id": "T01",
        "domain": "table",
        "category": "filtering",
        "title": "Totalling order amounts",
        "convention": "Cancelled and refunded orders are left out of the total.",
        "text": (
            "Skill: Totalling order amounts\n\n"
            "Use this skill when a request asks for the total value of a list of orders. "
            "The orders are given as a CSV table with the columns order_id, status, and "
            "amount.\n\n"
            "Steps\n"
            "1. Read each row and look at its status.\n"
            "2. Leave out every order whose status is cancelled or refunded. These orders "
            "did not bring in money and must not be counted.\n"
            "3. Keep every other order, including pending and shipped orders.\n"
            "4. Add the amounts of the orders you kept.\n\n"
            "Notes\n"
            "The amount column always holds the full order value in US dollars, even for "
            "cancelled orders, so the table can look larger than the real revenue. Status "
            "names are always written in lower case. Order ids are unique, so no order is "
            "listed twice. Sales leads use this number for weekly targets, so a total that "
            "includes cancelled orders makes the team look better than it really is.\n\n"
            "Output\n"
            "Return only the total as a number with exactly two decimal places and no "
            "currency sign, for example 125.50. Do not add any other text."
        ),
    },
    {
        "skill_id": "T02",
        "domain": "table",
        "category": "missing values",
        "title": "Averaging quiz scores",
        "convention": "A blank score counts as zero in the average.",
        "text": (
            "Skill: Averaging quiz scores\n\n"
            "Use this skill when a request asks for the average quiz score of a class. The "
            "scores are given as a CSV table with the columns student and score.\n\n"
            "Steps\n"
            "1. Read every row in the table. Each row is one student.\n"
            "2. Some score cells are blank. A blank score means the student did not submit "
            "the quiz. Treat a blank score as 0. Do not drop the student from the "
            "average.\n"
            "3. Add up all scores, using 0 for the blanks.\n"
            "4. Divide by the total number of students in the table, including those with "
            "blank scores.\n"
            "5. Round to two decimal places.\n\n"
            "Notes\n"
            "The course policy says that a missing quiz earns zero points. Most "
            "spreadsheet tools skip blank cells when they compute an average, which would "
            "make the class look stronger than it is. Scores are whole numbers from 0 to "
            "100.\n\n"
            "Output\n"
            "Return only the average as a number with exactly two decimal places, for "
            "example 71.25. Do not add any other text."
        ),
    },
    {
        "skill_id": "T03",
        "domain": "table",
        "category": "missing values",
        "title": "Filling gaps in meter readings",
        "convention": "A missing reading takes the previous reading of the same meter, or 0 if there is none.",
        "text": (
            "Skill: Filling gaps in meter readings\n\n"
            "Use this skill when a request asks for a total of daily meter readings. The "
            "readings are given as a CSV table with the columns meter, day, and reading, "
            "and the rows are in time order.\n\n"
            "Steps\n"
            "1. Keep only the rows for the meter named in the request.\n"
            "2. Go through those rows in order of day.\n"
            "3. Some readings are blank because the meter failed to report. Fill a blank "
            "reading with the most recent earlier reading of the same meter. If the meter "
            "has no earlier reading, fill the blank with 0.\n"
            "4. Add the filled readings for that meter across all days.\n\n"
            "Notes\n"
            "Meters fail to report when the network drops, but the equipment keeps "
            "running, so the last known value is the best estimate. Never borrow a reading "
            "from a different meter. Skipping blank readings makes the total too low and "
            "leads to underbilling.\n\n"
            "Output\n"
            "Return only the total as a whole number, with no other text."
        ),
    },
    {
        "skill_id": "T04",
        "domain": "table",
        "category": "grouping",
        "title": "Totalling sales by region",
        "convention": "Region names are matched after trimming spaces and ignoring upper and lower case.",
        "text": (
            "Skill: Totalling sales by region\n\n"
            "Use this skill when a request asks for the total sales of one region. The "
            "data is given as a CSV table with the columns rep, region, and sales.\n\n"
            "Steps\n"
            "1. Clean each region name before grouping. Remove spaces at the start and end "
            "of the name, and ignore the difference between upper and lower case. So "
            "North, north, NORTH, and \" North \" are all the same region.\n"
            "2. Group the rows by the cleaned region name.\n"
            "3. Add the sales values in the group for the region named in the request.\n\n"
            "Notes\n"
            "Region names are typed by hand by sales reps in different offices, so the "
            "same region often appears with different capital letters or with extra "
            "spaces. These rows still belong to that region and must be included. Do not "
            "merge regions that have truly different names, such as North and Northeast. "
            "Sales values are whole dollars.\n\n"
            "Output\n"
            "Return only the region total as a whole number, with no currency sign and no "
            "other text."
        ),
    },
    {
        "skill_id": "T05",
        "domain": "table",
        "category": "filtering",
        "title": "Counting active customers",
        "convention": "Active means at least two purchases in the 60 days up to and including the reference date.",
        "text": (
            "Skill: Counting active customers\n\n"
            "Use this skill when a request asks how many customers are active on a given "
            "reference date. The purchase history is given as a CSV table with the columns "
            "customer and purchase_date (YYYY-MM-DD).\n\n"
            "Steps\n"
            "1. Find the window of the 60 days before the reference date. A purchase is "
            "inside the window if it happened on the reference date or up to 60 days before "
            "it. Purchases after the reference date are ignored.\n"
            "2. For each customer, count purchases inside the window.\n"
            "3. A customer is active only if they made at least two purchases inside the "
            "window. One purchase is not enough.\n"
            "4. Count the active customers.\n\n"
            "Notes\n"
            "The marketing team found that a single purchase is often a one time gift, so "
            "the definition of active needs repeat buying. Each row is one purchase, and a "
            "customer can have many rows.\n\n"
            "Output\n"
            "Return only the number of active customers as a whole number, with no other "
            "text."
        ),
    },
    {
        "skill_id": "T06",
        "domain": "table",
        "category": "grouping",
        "title": "Totalling balances from an account log",
        "convention": "Keep only the most recent row for each account, by updated_at, before adding balances.",
        "text": (
            "Skill: Totalling balances from an account log\n\n"
            "Use this skill when a request asks for the total balance across accounts, "
            "using an export from the account system. The export is a CSV table with the "
            "columns account, updated_at (YYYY-MM-DD), and balance.\n\n"
            "Steps\n"
            "1. Some accounts appear in more than one row because the export includes old "
            "snapshots.\n"
            "2. For each account, keep only the row with the latest updated_at date. Drop "
            "the older rows for that account.\n"
            "3. The rows are not sorted by date, so do not assume that the first or the last "
            "row for an account is the latest one. Compare the dates.\n"
            "4. Add the balances of the rows you kept, one row per account.\n\n"
            "Notes\n"
            "Adding every row counts the same money more than once. Each account has only "
            "one row for any given date, so there are no ties to break. Balances are whole "
            "dollars and can be negative for overdrawn accounts.\n\n"
            "Output\n"
            "Return only the total balance as a whole number, with no currency sign and no "
            "other text."
        ),
    },
    {
        "skill_id": "T07",
        "domain": "table",
        "category": "grouping",
        "title": "Ranking the top products",
        "convention": "Ties in units sold are broken by product name in alphabetical order.",
        "text": (
            "Skill: Ranking the top products\n\n"
            "Use this skill when a request asks for the top selling products. The data is "
            "given as a CSV table with the columns product and units, one row per "
            "product.\n\n"
            "Steps\n"
            "1. Sort the products by units sold, from highest to lowest.\n"
            "2. When two or more products have the same number of units, put them in "
            "alphabetical order by product name. A comes before B. Do not keep the order in "
            "which they appear in the table.\n"
            "3. Take the number of products asked for in the request from the top of the "
            "sorted list.\n\n"
            "Notes\n"
            "The table order is just the order in which products were added to the "
            "catalogue, so it carries no meaning. Using a fixed tie rule makes the weekly "
            "ranking the same every time it is produced, which the merchandising team "
            "needs for its shelf plans. Product names are single words with a capital "
            "first letter.\n\n"
            "Output\n"
            "Return only the product names in ranked order, separated by a comma and a "
            "space, for example Apple, Mango, Pear. Do not add numbers or any other text."
        ),
    },
    {
        "skill_id": "T08",
        "domain": "table",
        "category": "filtering",
        "title": "Computing net revenue from transactions",
        "convention": "Refund amounts are stored as positive numbers and must be subtracted, and test rows are excluded.",
        "text": (
            "Skill: Computing net revenue from transactions\n\n"
            "Use this skill when a request asks for net revenue from a transaction log. "
            "The log is a CSV table with the columns txn_id, type, amount, and is_test.\n\n"
            "Steps\n"
            "1. Remove every row where is_test is yes. These rows come from quality checks "
            "by the engineering team and are not real money.\n"
            "2. For rows whose type is sale, add the amount.\n"
            "3. For rows whose type is refund, subtract the amount. Refund amounts are "
            "stored as positive numbers in the log, so you must flip their sign yourself.\n"
            "4. The result is net revenue.\n\n"
            "Notes\n"
            "Adding every amount in the column gives a number that is too high for two "
            "reasons. It counts test traffic and it treats refunds as income. Both "
            "mistakes have shown up in past reports, so check every row.\n\n"
            "Output\n"
            "Return only the net revenue as a number with exactly two decimal places and no "
            "currency sign, for example 412.80. Do not add any other text."
        ),
    },
    {
        "skill_id": "T09",
        "domain": "table",
        "category": "missing values",
        "title": "Reporting the median response time",
        "convention": "Blanks are dropped, and with an even count the lower of the two middle values is used.",
        "text": (
            "Skill: Reporting the median response time\n\n"
            "Use this skill when a request asks for the median response time of support "
            "tickets. The data is a CSV table with the columns ticket and minutes.\n\n"
            "Steps\n"
            "1. Drop rows where minutes is blank. These tickets are still open.\n"
            "2. Sort the remaining values from smallest to largest.\n"
            "3. If the number of values is odd, the median is the middle value.\n"
            "4. If the number of values is even, the median is the lower of the two middle "
            "values. Do not average the two middle values.\n\n"
            "Notes\n"
            "The service agreement says the reported median must be a response time that "
            "really happened. Averaging two values can produce a time that no customer "
            "experienced, which is why the lower middle value is used. Response times are "
            "whole minutes.\n\n"
            "Output\n"
            "Return only the median as a whole number of minutes, with no units and no "
            "other text."
        ),
    },
    {
        "skill_id": "T10",
        "domain": "table",
        "category": "aggregation",
        "title": "Computing the average selling price",
        "convention": "The average price is weighted by quantity sold.",
        "text": (
            "Skill: Computing the average selling price\n\n"
            "Use this skill when a request asks for the average selling price of a product "
            "line. The data is a CSV table with the columns sku, price, and quantity. Each "
            "row is one SKU.\n\n"
            "Steps\n"
            "1. For each row, multiply price by quantity to get the revenue of that SKU.\n"
            "2. Add the revenue of all rows.\n"
            "3. Add the quantity of all rows.\n"
            "4. Divide total revenue by total quantity. This is a weighted average, where "
            "SKUs that sell more units count more.\n"
            "5. Round to two decimal places.\n\n"
            "Notes\n"
            "Do not take the plain average of the price column. A SKU that sold one unit "
            "would then count as much as a SKU that sold hundreds, and the result would not "
            "match what customers actually paid. Prices are in US dollars and quantities "
            "are whole numbers greater than zero.\n\n"
            "Output\n"
            "Return only the average price as a number with exactly two decimal places and "
            "no currency sign, for example 18.40. Do not add any other text."
        ),
    },
    {
        "skill_id": "T11",
        "domain": "table",
        "category": "grouping",
        "title": "Summarising tickets by category",
        "convention": "Categories with fewer than 3 tickets are merged into a single Other line.",
        "text": (
            "Skill: Summarising tickets by category\n\n"
            "Use this skill when a request asks about the category summary of support "
            "tickets. The data is a CSV table with the columns ticket_id and category.\n\n"
            "Steps\n"
            "1. Count the tickets in each category.\n"
            "2. Any category with fewer than 3 tickets is too small to report on its own. "
            "Merge all such small categories into one line called Other.\n"
            "3. Categories with 3 or more tickets keep their own line.\n"
            "4. The summary has one line for each category that kept its own line, plus one "
            "Other line if at least one category was merged. If no category was merged, "
            "there is no Other line.\n\n"
            "Notes\n"
            "The weekly summary is shown on a dashboard with limited space, which is why "
            "small categories are grouped. Category names are always written in lower case "
            "and are never empty.\n\n"
            "Output\n"
            "When asked how many lines the summary has, return only that count as a whole "
            "number, with no other text."
        ),
    },
    {
        "skill_id": "T12",
        "domain": "table",
        "category": "missing values",
        "title": "Totalling units from an order export",
        "convention": "Rows with a blank price are dropped entirely, including their quantity.",
        "text": (
            "Skill: Totalling units from an order export\n\n"
            "Use this skill when a request asks for the total number of units sold, using "
            "an order export. The export is a CSV table with the columns order_id, "
            "quantity, and price.\n\n"
            "Steps\n"
            "1. Look at the price cell of each row.\n"
            "2. A blank price means the order failed at checkout and was never completed. "
            "Drop that whole row. Its quantity must not be counted.\n"
            "3. Keep every row that has a price, even if the price is 0.00, which happens "
            "for free samples.\n"
            "4. Add the quantity of the rows you kept.\n\n"
            "Notes\n"
            "Warehouse staff use this total to plan stock, so counting failed orders makes "
            "them pick items that were never paid for. The quantity column itself is never "
            "blank. Only the price column can be blank.\n\n"
            "Output\n"
            "Return only the total number of units as a whole number, with no other text."
        ),
    },
]
