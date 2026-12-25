---
domain: SQL reading (Gretel synthetic text-to-SQL)
pipeline_purpose: 'Classify a SQL statement by its complexity.'
data_characteristics: 'One SQL statement, a query or a data change. The gold is one of eight classes: basic SQL,
  aggregation, single join, multiple_joins, subqueries, window functions, set operations, CTEs.'
optimization_goals: 'Maximize exact match of the class name.'
key_challenges: 'A statement often holds several of the constructs and has one label, so the classes have an order of
  precedence that only the labels show.'
upstream_context: ''
downstream_context: ''
---
# SQL query complexity

Read a SQL statement and name its complexity class, as Gretel's synthetic text-to-SQL set labels it.
