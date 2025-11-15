# Governance Monitor - Quick Start Guide

## 🎯 What You Have Now

A comprehensive **Streamlit in Snowflake** application for real-time monitoring of:
- Credit usage and cost tracking
- Resource monitor alerts
- Warehouse inventory and status
- Auto-suspend automation control
- Usage trends and forecasting

---

## 🚀 Deploy the App (5 Minutes)

### Method 1: Snowsight UI (Easiest)

1. **Open Snowsight** → Navigate to **Streamlit** in the left sidebar
2. Click **"+ Streamlit App"**
3. Fill in the form:
   - **App name**: `Account Governance Monitor`
   - **Warehouse**: `GOVERNANCE_WH`
   - **App location**: 
     - Database: `ACCOUNT_GOVERNANCE`
     - Schema: `APPS` (created for you)
4. **Copy & Paste** the contents of `streamlit_governance_monitor.py` into the editor
5. Click **"Create"**
6. Done! The app will open automatically

### Method 2: Snowflake CLI (if installed)

```bash
cd /Users/abannerjee/Documents/SnowGram

snow streamlit deploy \
  --connection svcUser \
  --database ACCOUNT_GOVERNANCE \
  --schema APPS \
  --name GOVERNANCE_MONITOR \
  --file streamlit_governance_monitor.py \
  --query-warehouse GOVERNANCE_WH
```

---

## 📊 App Features

### Tab 1: Overview
- **Resource Monitor Status**: Daily quota, current usage, % consumed
- **Recent Alerts (24h)**: Summary of critical alerts and auto-suspend actions
- **Warehouse Status**: Count of running vs. suspended warehouses

### Tab 2: Alerts
- **Alert History**: Filterable log of all alerts with timestamps
- **Status Indicators**: Shows which alerts will trigger auto-suspend
- **Export**: Download alert history as CSV

### Tab 3: Credit Usage
- **Cost Analysis**: Total credits, daily average, estimated dollar cost
- **Time Series Chart**: Daily credit usage by warehouse
- **Top Consumers**: Ranked list of warehouses by credit usage

### Tab 4: Warehouses
- **Inventory**: Complete list of all warehouses with status
- **Quick Actions**: 
  - Suspend all large warehouses
  - Resume specific warehouse
- **Visual Indicators**: Running large warehouses highlighted in yellow

### Tab 5: Trends
- **Usage Patterns**: Daily averages, peak/low days, 7-day trend
- **Hourly Analysis**: Average usage by hour of day
- **Forecasting**: Visual trend line with average usage marker

---

## 🎛️ Sidebar Controls

### Manual Actions
- **🚨 Log Critical Alert**: Manually trigger an alert (for testing)
- **🔍 Check for Auto-Suspend**: Run the auto-suspend check immediately
- **🧹 Clear All Alerts**: Reset the alert log

### Task Control
- **▶️ Enable Task**: Start automated monitoring (runs every 5 minutes)
- **⏸️ Disable Task**: Stop automated monitoring

### Settings
- **Grace Period Slider**: Adjust how long to wait before auto-suspending (5-60 minutes)

---

## 🔧 Configuration

### Current Settings
- **Grace Period**: 30 minutes (adjustable via slider)
- **Check Frequency**: Every 5 minutes (when task is enabled)
- **Target Warehouses**: All Large, X-Large, 2X-Large, 3X-Large, 4X-Large
- **Excluded**: `CORTEX_REFRESH_WH`, `SNOWGRAM_MONITORING_WH`, `GOVERNANCE_WH`

### Cost
- **Infrastructure**: `GOVERNANCE_WH` (XSMALL, 60s auto-suspend)
- **Estimated**: < $0.10/day for the monitoring app

---

## 📝 Typical Workflows

### Workflow 1: Enable Auto-Suspend Automation

1. Open the app
2. Review current warehouse status (Tab 4)
3. Verify grace period setting in sidebar (default: 30 min)
4. Click **▶️ Enable Task** in sidebar
5. Monitor the **Overview** tab for alerts

**Result**: System will now check every 5 minutes for critical alerts and auto-suspend large warehouses after the grace period.

### Workflow 2: Investigate High Credit Usage

1. Go to **Tab 3: Credit Usage**
2. Adjust the date range slider (default: 7 days)
3. Review the time series chart to identify spikes
4. Check the **Top Consumers** table
5. Cross-reference with **Tab 4: Warehouses** to see status
6. Use **Quick Actions** to suspend idle large warehouses

### Workflow 3: Test Auto-Suspend (Before Enabling)

1. Click **🚨 Log Critical Alert** in sidebar
2. Go to **Tab 2: Alerts** to see the logged alert
3. Wait for grace period (or click **🔍 Check for Auto-Suspend**)
4. Verify large warehouses were suspended (Tab 4)
5. Go back to Tab 2 to see `AUTO_SUSPEND_TRIGGERED` entry
6. Click **🧹 Clear All Alerts** to reset

### Workflow 4: Analyze Usage Patterns for Optimization

1. Go to **Tab 5: Trends**
2. Set analysis period to 30 days
3. Review:
   - **7-Day Trend**: Are credits increasing or decreasing?
   - **Hourly Patterns**: When is usage highest?
4. Use insights to:
   - Adjust warehouse auto-suspend times
   - Schedule batch jobs during low-usage hours
   - Right-size warehouses based on actual load

---

## 👥 Sharing the App

Grant access to other users or roles:

```sql
-- Grant app access
GRANT USAGE ON DATABASE ACCOUNT_GOVERNANCE TO ROLE <USER_ROLE>;
GRANT USAGE ON SCHEMA ACCOUNT_GOVERNANCE.APPS TO ROLE <USER_ROLE>;
GRANT USAGE ON STREAMLIT ACCOUNT_GOVERNANCE.APPS.GOVERNANCE_MONITOR TO ROLE <USER_ROLE>;

-- Grant data access (for read-only monitoring)
GRANT USAGE ON SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <USER_ROLE>;
GRANT SELECT ON ALL TABLES IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <USER_ROLE>;
GRANT SELECT ON ALL VIEWS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <USER_ROLE>;

-- Grant warehouse access
GRANT USAGE ON WAREHOUSE GOVERNANCE_WH TO ROLE <USER_ROLE>;
```

For read-only access (can view but not control):
- Omit the `USAGE ON ALL PROCEDURES` grant
- Users can view metrics but cannot log alerts or control the task

---

## 🔗 Access URL

Your app will be available at:

```
https://<your-account>.snowflakecomputing.com/streamlit/ACCOUNT_GOVERNANCE.APPS.GOVERNANCE_MONITOR
```

Or find it in Snowsight → **Streamlit** → **GOVERNANCE_MONITOR**

---

## 📊 Sample Dashboard

### Overview Tab (What You'll See)
```
┌─────────────────────────────────────────────────┐
│ Account Overview                                │
├─────────────────────────────────────────────────┤
│                                                 │
│  Daily Credit Quota    Monitoring Frequency     │
│      50 credits            DAILY                │
│                                                 │
│           Today's Usage                         │
│         3.2 credits (6.4% of quota)             │
│                                                 │
├─────────────────────────────────────────────────┤
│ 🚨 Recent Alerts (Last 24h)  │ 🏭 Warehouse Status│
│                               │                  │
│ ✅ No alerts in last 24 hours│ 🟢 Running: 2    │
│                               │ ⚪ Suspended: 6  │
└─────────────────────────────────────────────────┘
```

### Alerts Tab
```
┌─────────────────────────────────────────────────────────────────┐
│ Alert Management                                                 │
├─────────────────────────────────────────────────────────────────┤
│ Filter: [All Alerts ▼]  Hours: [24]                            │
│                                                                  │
│ TIMESTAMP            LEVEL           MESSAGE          STATUS    │
│ 2025-11-14 18:10:35  AUTO_SUSPEND..  Suspended 2...  Executed  │
│ 2025-11-14 18:10:28  CRITICAL        Manual alert...  Pending   │
│ 2025-11-14 15:42:10  WARNING         80% threshold   No action │
│                                                                  │
│ [📥 Download Alert History (CSV)]                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🆘 Troubleshooting

### App shows "No data available"
- **Cause**: Account Usage views have ~45 minute latency
- **Solution**: Wait a few minutes and refresh the page

### Cannot enable task
- **Cause**: Insufficient privileges
- **Solution**: Run as `SYSADMIN` or `ACCOUNTADMIN`

### Charts not loading
- **Cause**: Browser compatibility or data formatting issue
- **Solution**: Try Chrome/Firefox, clear browser cache, or check browser console

### "Function not found" error
- **Cause**: Governance infrastructure not deployed
- **Solution**: Run the setup scripts from `ACCOUNT_GOVERNANCE.md` first

---

## 📚 Additional Resources

- **Full Documentation**: `/docs/ACCOUNT_GOVERNANCE.md`
- **Deployment Script**: `/deploy_governance_monitor.sql`
- **App Source Code**: `/streamlit_governance_monitor.py`

---

## ✅ Quick Health Check

Run this query to verify everything is set up:

```sql
-- Check infrastructure
SELECT 
    'Database' as object_type, 
    COUNT(*) as exists 
FROM INFORMATION_SCHEMA.DATABASES 
WHERE database_name = 'ACCOUNT_GOVERNANCE'
UNION ALL
SELECT 
    'Schema', 
    COUNT(*) 
FROM INFORMATION_SCHEMA.SCHEMATA 
WHERE schema_name IN ('COST_CONTROLS', 'APPS')
  AND catalog_name = 'ACCOUNT_GOVERNANCE'
UNION ALL
SELECT 
    'Warehouse', 
    COUNT(*) 
FROM (SHOW WAREHOUSES)
WHERE name = 'GOVERNANCE_WH'
UNION ALL
SELECT 
    'Task', 
    COUNT(*) 
FROM (SHOW TASKS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS)
WHERE name = 'AUTO_SUSPEND_CHECKER_TASK';

-- Expected output: All counts should be 1 or 2
```

---

## 🎉 You're All Set!

Your account now has:
- ✅ Automated cost protection
- ✅ Real-time monitoring dashboard
- ✅ Manual override controls
- ✅ Historical trend analysis
- ✅ Alert logging and tracking

**Next Steps:**
1. Deploy the Streamlit app (5 minutes)
2. Review the Overview tab to understand current state
3. Test the alert system (Workflow 3 above)
4. Enable the auto-suspend task when ready
5. Share the app with your team

**Questions?** Check the full documentation in `/docs/ACCOUNT_GOVERNANCE.md`

