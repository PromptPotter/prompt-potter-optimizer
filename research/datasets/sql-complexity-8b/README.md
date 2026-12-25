# SQL query classification on llama-3.1-8b

Read a SQL statement and name its complexity class, one of eight.

**Use.** No `promptpotter-self` member seats it; kept for the runs [`benchmarks.md`](../../../docs/research/benchmarks.md) quotes on it (`sql-complexity-8b`).

## Data

- **Source.** `gretelai/synthetic_text_to_sql` on the Hugging Face hub, rev `740ab236`, split `test`: 5,851 synthetic
  records, Gretel (2024). Only `sql` and `sql_complexity` are read.
- **Labels.** `sql_complexity`, which the source gives with each record and describes in `sql_complexity_description`,
  quoted in part: basic SQL "basic SQL with a simple select statement"; aggregation "aggregation functions (COUNT, SUM,
  AVG, MIN, MAX, etc.), and HAVING clause"; single join "only one join"; multiple_joins "two or more joins"; subqueries
  "subqueries, including correlated and nested subqueries"; window functions "window functions (e.g., ROW_NUMBER, LEAD,
  LAG"; set operations "set operations such as UNION, INTERSECT, and EXCEPT"; CTEs "common table expressions".
  `origin.yaml` names the classes and does not describe them.
- **The cut.** At most 250 rows a class, drawn with the bank seed and shuffled together: **1,406 rows**. The
  constant-answer floor is 17.8%:

  | rows | classes |
  |---|---|
  | 250 | basic SQL, aggregation, single join, subqueries |
  | under 250 | window functions 196, multiple_joins 139, set operations 51, CTEs 20 |

- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** Apache-2.0, stated on the hub card. The tree holds no row of it.

## Departures

- The classes overlap and a statement has one label. A keyword rule (CTE, else window, set operation, joins, subquery,
  aggregate, basic) agrees with the label on 86% of a cut of these sizes; most of its misses hold an aggregate and are
  labelled basic SQL. The source's convention is therefore part of the task, and its noise caps the score.
- Two classes hold 51 and 20 rows, so a 100-row bench may read none of one.
- Scored by `em_match` on the class name, which drops an underscore: `multiple joins` for `multiple_joins` is a miss.
