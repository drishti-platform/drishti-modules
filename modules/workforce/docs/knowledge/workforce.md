<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# Workforce

Headcount, organisation, joiners and leavers, absence and pay bands as aggregations of supplied counts; synthetic data only, no personal details.

The data it holds, kind by kind, is in the [data guide](../DATA_GUIDE.md); how to install and use it is in the [guide](../GUIDE.md).

## Glossary

- **Headcount**: The number of people on the month-end snapshot, counted from the supplied rows.
- **FTE**: Full-time equivalent: the sum of the supplied FTE values.
- **Attrition**: Leavers in a period over the average of opening and closing headcount: a ratio of supplied counts.
- **Pay band**: A grade limits table (a minimum and maximum), a policy and not a person pay.
- **Absence rate**: Absence days over working days of headcount, from supplied counts.
- **Minimum group size**: Groups smaller than this are shown as "fewer than N" (planned, with masks).
