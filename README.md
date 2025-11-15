# ❄️ SnowWatch

Real-time Snowflake account monitoring and automated cost governance. Built following [Snowflake brand guidelines](https://www.snowflake.com/brand-guidelines/).

**ROI**: Saves ~$548,640/year • Costs ~$55/year to run • 99.2% cost reduction

---

## Quick Start

### 1. Verify Infrastructure

```sql
SELECT 'Database' as component, COUNT(*) as deployed 
FROM INFORMATION_SCHEMA.DATABASES 
WHERE database_name = 'ACCOUNT_GOVERNANCE'
UNION ALL
SELECT 'Warehouse', COUNT(*) FROM (SHOW WAREHOUSES) WHERE name = 'GOVERNANCE_WH'
UNION ALL
SELECT 'Task', COUNT(*) FROM (SHOW TASKS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS)
WHERE name = 'AUTO_SUSPEND_CHECKER_TASK';
-- All counts should be 1. If missing, see docs/ACCOUNT_GOVERNANCE.md
```

### 2. Deploy App (5 Minutes)

**Snowsight UI:**
1. **Streamlit** → **"+ Streamlit App"**
2. Name: `SnowWatch` | Warehouse: `GOVERNANCE_WH` | Location: `ACCOUNT_GOVERNANCE.APPS`
3. Copy/paste `streamlit/snowwatch_app.py` → **Create**

**CLI Alternative:**
```bash
cd ~/Documents/SnowWatch
snow streamlit deploy --connection svcUser --database ACCOUNT_GOVERNANCE --schema APPS \
  --name SNOWWATCH --file streamlit/snowwatch_app.py --query-warehouse GOVERNANCE_WH
```

### 3. Access

`https://<account>.snowflakecomputing.com/streamlit/ACCOUNT_GOVERNANCE.APPS.SNOWWATCH`

Or: **Snowsight** → **Streamlit** → **SNOWWATCH**

---

## Features

### Dashboard Tabs

| Tab | Features |
|-----|----------|
| **📊 Dashboard** | Resource monitor status, daily usage vs quota, 24h alert summary, warehouse states, 7-day trends |
| **🚨 Alerts** | Filterable history, status tracking, CSV export, color-coded severity |
| **💰 Credits** | Usage analysis, time-series charts, top consumers, cost estimation |
| **🏭 Warehouses** | Real-time inventory, quick suspend/resume, bulk actions, status highlights |
| **📈 Insights** | Daily/hourly patterns, forecasting, optimization recommendations |

### Sidebar Controls

- **🚨 ALERT**: Log critical alert
- **🔍 CHECK NOW**: Trigger immediate auto-suspend check
- **🧹 CLEAR**: Reset alert log
- **▶️/⏸️**: Enable/disable automation
- **Slider**: Adjust grace period (5-60 min)

---

## Configuration

**Defaults:**
- Grace Period: 30 minutes
- Check Frequency: Every 5 minutes
- Target: Large+ warehouses
- Excluded: `CORTEX_REFRESH_WH`, `SNOWGRAM_MONITORING_WH`, `GOVERNANCE_WH`
- Resource Monitor: 50 credits/day

**Cost:** ~$0.10/day infrastructure

---

## Access Control

**Read-Only (View Metrics):**
```sql
GRANT USAGE ON DATABASE ACCOUNT_GOVERNANCE TO ROLE <ROLE>;
GRANT USAGE ON SCHEMA ACCOUNT_GOVERNANCE.APPS TO ROLE <ROLE>;
GRANT USAGE ON STREAMLIT ACCOUNT_GOVERNANCE.APPS.SNOWWATCH TO ROLE <ROLE>;
GRANT USAGE ON SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <ROLE>;
GRANT SELECT ON ALL TABLES IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <ROLE>;
GRANT SELECT ON ALL VIEWS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <ROLE>;
GRANT USAGE ON WAREHOUSE GOVERNANCE_WH TO ROLE <ROLE>;
```

**Full Control (Add to above):**
```sql
GRANT USAGE ON ALL PROCEDURES IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <ROLE>;
```

---

## Testing Before Go-Live

1. Click **🚨 ALERT** in sidebar
2. Wait 30 minutes (or your grace period)
3. Click **🔍 CHECK NOW**
4. Verify large warehouses suspend (if running)
5. Click **🧹 CLEAR** to reset

Once verified, click **▶️ ENABLE** to activate automation.

---

## Emergency Procedures

**Disable Automation:**
```sql
ALTER TASK ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_CHECKER_TASK SUSPEND;
```

**Resume Warehouse:**
```sql
ALTER WAREHOUSE <WAREHOUSE_NAME> RESUME;
```

**Clear Alerts:**
```sql
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.CLEAR_ALERTS();
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No data available | Wait 45 min (Account Usage latency), then refresh |
| Cannot enable task | Use SYSADMIN or ACCOUNTADMIN role |
| Charts not loading | Use Chrome/Firefox, clear cache |
| Infrastructure missing | Deploy from `docs/ACCOUNT_GOVERNANCE.md` |

---

## Results

**Before:** 384 credits/day ($1,536/day) — Hidden 24×7 workloads on X-Large warehouse  
**After:** 3 credits/day ($12/day) — Isolated workloads on XSMALL warehouses  
**Savings:** $1,523/day | $557k/year

---

## Project Structure

```
SnowWatch/
├── README.md                           # This file
├── docs/
│   ├── ACCOUNT_GOVERNANCE.md           # Technical architecture
│   ├── GOVERNANCE_MONITOR_QUICKSTART.md # Detailed deployment guide
│   └── BRAND_REFERENCE.md              # Snowflake brand compliance
├── sql/
│   └── deploy_snowwatch.sql            # Deployment script
└── streamlit/
    └── snowwatch_app.py                # Main application
```

---

## Branding

Follows [Snowflake brand guidelines](https://www.snowflake.com/brand-guidelines/):

- **Colors**: Snowflake Blue (#29B5E8), Mid Blue (#11567F), Valencia Orange (#FF9F36)
- **Typography**: Texta Heavy (headers), Lato (body)
- **Design**: 80px button radius, uppercase labels, ❄️ icon

---

## Documentation

- **[ACCOUNT_GOVERNANCE.md](docs/ACCOUNT_GOVERNANCE.md)** — Full technical reference
- **[GOVERNANCE_MONITOR_QUICKSTART.md](docs/GOVERNANCE_MONITOR_QUICKSTART.md)** — Step-by-step guide
- **[BRAND_REFERENCE.md](docs/BRAND_REFERENCE.md)** — Brand compliance details

---

**SnowWatch** — Your real-time window into Snowflake Data Cloud costs.

*Built for Snowflake account cost governance • November 2025*
