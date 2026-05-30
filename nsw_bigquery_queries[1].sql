-- ============================================================
-- NSW Electricity Market Analysis — BigQuery SQL Queries
-- Author: Karma Yangden
-- Dataset: netflix-497014.energy_data.nsw_electricity
-- Data Source: AEMO Aggregated Price and Demand Data
-- ============================================================


-- ============================================================
-- QUERY 1: Monthly Average Price Comparison 2022 vs 2023
-- Purpose: See how prices changed month by month across
--          the crisis and recovery periods
-- ============================================================
SELECT
  EXTRACT(YEAR FROM SETTLEMENTDATE) AS year,
  EXTRACT(MONTH FROM SETTLEMENTDATE) AS month,
  FORMAT_DATE('%B', DATE(SETTLEMENTDATE)) AS month_name,
  ROUND(AVG(RRP), 2) AS avg_price,
  ROUND(MIN(RRP), 2) AS min_price,
  ROUND(MAX(RRP), 2) AS max_price,
  ROUND(AVG(TOTALDEMAND), 0) AS avg_demand_mw
FROM `netflix-497014.energy_data.nsw_electricity`
GROUP BY year, month, month_name
ORDER BY year, month;


-- ============================================================
-- QUERY 2: June 2022 Crisis — How Bad Was It?
-- Purpose: Quantify the severity of the June 2022 crisis
--          including % of time above the $300 price cap
-- ============================================================
SELECT
  ROUND(AVG(RRP), 2) AS avg_price,
  ROUND(MAX(RRP), 2) AS max_price,
  ROUND(MIN(RRP), 2) AS min_price,
  COUNTIF(RRP > 300) AS intervals_above_300,
  COUNTIF(RRP > 1000) AS intervals_above_1000,
  COUNTIF(RRP > 5000) AS intervals_above_5000,
  COUNT(*) AS total_intervals,
  ROUND(COUNTIF(RRP > 300) * 100.0 / COUNT(*), 1) AS pct_above_300
FROM `netflix-497014.energy_data.nsw_electricity`
WHERE EXTRACT(YEAR FROM SETTLEMENTDATE) = 2022
  AND EXTRACT(MONTH FROM SETTLEMENTDATE) = 6;


-- ============================================================
-- QUERY 3: Negative Prices — Renewable Energy Surplus
-- Purpose: Track how often prices go negative (too much
--          solar/wind) by month — measures renewable growth
-- ============================================================
SELECT
  EXTRACT(YEAR FROM SETTLEMENTDATE) AS year,
  EXTRACT(MONTH FROM SETTLEMENTDATE) AS month,
  FORMAT_DATE('%b %Y', DATE(SETTLEMENTDATE)) AS period,
  COUNTIF(RRP < 0) AS negative_intervals,
  COUNT(*) AS total_intervals,
  ROUND(COUNTIF(RRP < 0) * 100.0 / COUNT(*), 2) AS pct_negative
FROM `netflix-497014.energy_data.nsw_electricity`
GROUP BY year, month, period
ORDER BY year, month;


-- ============================================================
-- QUERY 4: Peak vs Off-Peak vs Shoulder Pricing
-- Purpose: Compare average prices across different
--          times of day to understand pricing patterns
-- ============================================================
SELECT
  CASE
    WHEN EXTRACT(HOUR FROM SETTLEMENTDATE) BETWEEN 7 AND 9
      THEN '1. Morning Peak (7-9am)'
    WHEN EXTRACT(HOUR FROM SETTLEMENTDATE) BETWEEN 17 AND 20
      THEN '2. Evening Peak (5-8pm)'
    WHEN EXTRACT(HOUR FROM SETTLEMENTDATE) BETWEEN 10 AND 16
      THEN '3. Daytime Shoulder (10am-4pm)'
    WHEN EXTRACT(HOUR FROM SETTLEMENTDATE) BETWEEN 21 AND 23
      OR EXTRACT(HOUR FROM SETTLEMENTDATE) BETWEEN 0 AND 6
      THEN '4. Off-Peak (9pm-7am)'
  END AS period,
  EXTRACT(YEAR FROM SETTLEMENTDATE) AS year,
  ROUND(AVG(RRP), 2) AS avg_price,
  ROUND(AVG(TOTALDEMAND), 0) AS avg_demand_mw
FROM `netflix-497014.energy_data.nsw_electricity`
GROUP BY period, year
ORDER BY period, year;


-- ============================================================
-- QUERY 5: Price Volatility by Month
-- Purpose: Measure price stability — higher std deviation
--          means more unpredictable, risky market conditions
-- ============================================================
SELECT
  EXTRACT(YEAR FROM SETTLEMENTDATE) AS year,
  EXTRACT(MONTH FROM SETTLEMENTDATE) AS month,
  FORMAT_DATE('%b', DATE(SETTLEMENTDATE)) AS month_name,
  ROUND(STDDEV(RRP), 2) AS price_volatility,
  ROUND(AVG(RRP), 2) AS avg_price,
  ROUND(MAX(RRP), 2) AS max_price
FROM `netflix-497014.energy_data.nsw_electricity`
GROUP BY year, month, month_name
ORDER BY year, month;


-- ============================================================
-- QUERY 6: Hourly Average Price Pattern
-- Purpose: Find the most and least expensive hours of the
--          day for electricity across both years
-- ============================================================
SELECT
  EXTRACT(HOUR FROM SETTLEMENTDATE) AS hour_of_day,
  ROUND(AVG(CASE WHEN EXTRACT(YEAR FROM SETTLEMENTDATE) = 2022
    THEN RRP END), 2) AS avg_price_2022,
  ROUND(AVG(CASE WHEN EXTRACT(YEAR FROM SETTLEMENTDATE) = 2023
    THEN RRP END), 2) AS avg_price_2023,
  ROUND(AVG(TOTALDEMAND), 0) AS avg_demand_mw
FROM `netflix-497014.energy_data.nsw_electricity`
GROUP BY hour_of_day
ORDER BY hour_of_day;


-- ============================================================
-- QUERY 7: Top 10 Most Extreme Price Spikes
-- Purpose: Identify the worst individual price events
--          and when they occurred
-- ============================================================
SELECT
  SETTLEMENTDATE,
  ROUND(RRP, 2) AS price,
  ROUND(TOTALDEMAND, 0) AS demand_mw,
  EXTRACT(YEAR FROM SETTLEMENTDATE) AS year,
  EXTRACT(MONTH FROM SETTLEMENTDATE) AS month,
  EXTRACT(HOUR FROM SETTLEMENTDATE) AS hour
FROM `netflix-497014.energy_data.nsw_electricity`
ORDER BY RRP DESC
LIMIT 10;


-- ============================================================
-- QUERY 8: Annual Summary — Crisis vs Recovery
-- Purpose: High-level comparison of both years
-- ============================================================
SELECT
  EXTRACT(YEAR FROM SETTLEMENTDATE) AS year,
  COUNT(*) AS total_intervals,
  ROUND(AVG(RRP), 2) AS avg_price,
  ROUND(STDDEV(RRP), 2) AS price_volatility,
  ROUND(MAX(RRP), 2) AS max_price,
  ROUND(MIN(RRP), 2) AS min_price,
  COUNTIF(RRP < 0) AS negative_price_intervals,
  COUNTIF(RRP > 300) AS high_price_intervals,
  ROUND(AVG(TOTALDEMAND), 0) AS avg_demand_mw
FROM `netflix-497014.energy_data.nsw_electricity`
GROUP BY year
ORDER BY year;
