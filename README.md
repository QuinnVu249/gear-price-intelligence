# Gear Price Intelligence – Deal Detection Pipeline

An end-to-end data engineering project that crawls product prices from GearVN,
processes them through an ETL pipeline, and generates analytics-ready tables
to identify the best current deals.

This project focuses on snapshot-based deal detection, suitable for cases
where historical price data is not publicly available.

---

## Project Objective

- Crawl gaming mouse prices from GearVN
- Store raw product and price snapshot data
- Transform data into analytics marts
- Score and rank products by deal quality
- Serve data for BI / dashboarding

---

## Architecture Overview

Crawler (Playwright)
→ Raw Layer (PostgreSQL)
→ Transform Layer (SQL marts)
→ BI / Analytics (Power BI – WIP)

---

## Data Layers

Raw
- raw.products – product metadata
- raw.price_snapshots – price, list price, discount %, stock status

Marts
- marts.deals_now – latest snapshot deal scoring
- marts.deals_today
- marts.daily_price

---

## Deal Scoring Logic

Each product is scored using:
- Discount percentage
- Stock availability bonus
- Absolute price saving bonus (capped)

Deal labels:
- Hot Deal
- Good Deal
- Normal

---

## Example Query

select name, last_price, list_price, discount_pct, deal_score
from marts.deals_now
order by deal_score desc
limit 5;

---

## How to Run

python -m src.run

Pipeline steps:
1. Extract product URLs (Playwright)
2. Fetch product detail snapshots
3. Load raw tables
4. Build marts
5. Run data quality checks

---

## Tech Stack

- Python 3.10
- Playwright
- PostgreSQL
- SQL (ETL / marts)
- Power BI (dashboard in progress)

---

## Project Status

- End-to-end pipeline working
- Raw & mart tables created
- Power BI dashboard in progress

---

## Author

Vu Minh Quan
Data Engineer (AI / Data Science background, transitioning to Data Engineering)
