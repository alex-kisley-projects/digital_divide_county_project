# Policy brief: where to start closing the digital divide

*For state and federal broadband and digital-equity offices. Based on county data for 2022 (3,144 counties).*

## The short version
- **367 counties are worst on two counts at once:** among the most socially vulnerable counties (top quarter of the CDC vulnerability index) and among the lowest in home broadband subscriptions (bottom quarter).
- **Inside these counties, 27% of households have no broadband subscription.** Elsewhere the figure is 11%. A household here is about 2.4 times as likely to be unconnected as a household in the other counties (2.35 times the national rate).
- **In most of these counties, the adoption model links low adoption more to income and education than to missing wires.** On average the model links low income and education to 6.0 points lower adoption here, and weaker access (infrastructure and rurality) to 1.3 points. In 323 of the 367 (88%) it links low adoption mainly to income and education. This is a pattern in the model, not a measured cause.
- **A county list alone will miss most people.** These counties hold 6.1% of the nation's unconnected households. 78% of all unconnected households live in metro counties.

## What we recommend
1. **Put affordability first in the 323 counties where the model links low adoption to income and education.** In 117 of them it does not also link it to access; there, on average 74% of locations can get 100/20 Mbps service (81% at 25/3), against 75% at 100/20 in counties outside the list. Fund income-based low-cost plans, devices and digital-skills help, run through libraries, schools and local groups. About 802,682 households here have no subscription. Start with Cameron County, TX (74% connected, $47k income), San Juan County, NM (67% connected, $51k income).
2. **In the 206 counties where the model links low adoption to both income and access, pair every new build with an affordable plan.** Most are rural (90%). A new line that people cannot pay for will not close the gap. Examples: Apache County, AZ (47% connected, $37k income), Washington Parish, LA (70% connected, $42k income).
3. **Pilot a combined package in the 26 counties of the multiple-barrier tier, and measure it.** Here the model links low adoption to income, access and needs (age, disability or housing) together. The group is small enough to test a bundle and compare results before spreading it. Examples: Claiborne Parish, LA (47% connected, $32k income), Clarke County, AL (71% connected, $48k income).
4. **Aim new construction funds narrowly.** In only 10 priority counties does the model tie low adoption mainly to infrastructure. Service is also thinner in priority counties: the average county has 57% of locations able to get 100/20 Mbps service, against 75% in other counties. Both gaps matter, but the model ties the larger share of the adoption gap to income and education.
5. **Reach households in big cities too.** Los Angeles County, CA alone has about 329,000 households without a subscription, equal to 37% of all the unconnected households in the 367 priority counties. Use the county list for place-based work and income-based eligibility for city households.
6. **Start with the firm list and keep it fresh.** 255 of the 367 counties stay on the list under other reasonable cut-offs, so begin there. 99 more counties are near misses worth watching. Re-run the list when new census survey data arrive.

![Map of priority counties by tier](priority_tier_map.png)

*Figure: the 367 priority counties, colored by their model-based tier, with Alaska and Hawaii in insets; hatched counties are watch counties. A tier name says what the model links low adoption to. SHAP values (each factor's share of a county's predicted adoption) describe model associations, not causal effects.*

## How sure are we?
- **The list is a starting point, not a verdict.** The counts rest on survey estimates with margins of error, and a county just outside the cut-off is not very different from one just inside.
- **The tiers describe patterns, not causes.** The model links low adoption to low income; it does not show that raising income would change adoption by a set amount. Tier names label the model's pattern; they are not measured barriers.
- **Which factors come first depends on how adoption is measured.** With the census survey (ACS), which also counts phone-only plans, income and education lead. With either FCC Form 477 measure of subscriptions, infrastructure moves to the top. So the advice to put affordability first rests on measuring adoption with the ACS.
- **County averages hide neighborhoods.** A rich county can contain poor blocks that this list cannot see.
- **Some data are older or thin.** One source dates from 2020, Connecticut lacks availability data, and speed tests are few in some rural counties.

*Method and data: `model_card.md`, `priority_matrix.md` and the technical report. Model check: the model finds priority counties well (AUC 0.94, where AUC is the chance that a priority county is ranked above a non-priority one and 1 is perfect; 95% interval 0.91 to 0.97; income alone scores 0.89) on regions it had not seen. That check is optimistic: the priority label is partly built from the vulnerability index, which the model's inputs largely rebuild, and a simple logistic model does as well.*
