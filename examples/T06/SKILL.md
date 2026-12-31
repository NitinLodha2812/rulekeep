Skill: Totalling costs for a team

Use this skill when a request asks how much one team spent. The data is a CSV table with the columns item, team, and cost. The team column is Ops, Sales, or shared.

Steps
1. Add the cost of every row whose team is the team named in the request.
2. Rows whose team is shared are split between the two teams. Ops is charged 60 percent of each shared row and Sales is charged 40 percent.
3. Add the team's part of the shared rows to the total from step 1.
4. Round to two decimal places.

Notes
Finance agreed on this split because Ops uses most of the shared tools and office space. Shared rows must not be left out and must not be split evenly. Both mistakes have caused budget reports to be sent back. Costs are in US dollars.

Output
Return only the total as a number with exactly two decimal places and no currency sign, for example 845.20. Do not add any other text.
