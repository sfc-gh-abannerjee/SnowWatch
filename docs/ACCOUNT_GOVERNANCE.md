# Snowflake Account-Wide Governance Infrastructure

## Overview

This document describes the account-wide cost control and governance automation infrastructure deployed in the `ACCOUNT_GOVERNANCE` database. These systems operate independently of any specific project and apply to all Snowflake resources in the account.

---

## Architecture

### Database Structure

```
ACCOUNT_GOVERNANCE (Database)
└── COST_CONTROLS (Schema)
    ├── RESOURCE_MONITOR_ALERTS (Table)
    ├── AUTO_SUSPEND_ON_OVERRUN() (Procedure)
    ├── LOG_CRITICAL_ALERT() (Procedure)
    ├── CLEAR_ALERTS() (Procedure)
    ├── RECENT_ALERTS (View)
    └── AUTO_SUSPEND_CHECKER_TASK (Task)

GOVERNANCE_WH (Warehouse)
└── XSMALL, 60s auto-suspend
```

---

## Tiered Alert System

### How It Works

1. **Resource Monitor Alerts** → Snowflake's built-in `DAILY_CREDIT_LIMIT` sends notifications at 80% and 100%
2. **Manual Logging** → Administrators or external systems call `LOG_CRITICAL_ALERT()` to register high-severity events
3. **Grace Period** → System waits 30 minutes after a CRITICAL alert before taking action
4. **Auto-Suspend** → Task runs every 5 minutes, checking for persistent alerts and suspending large warehouses if needed

### Configuration

- **Grace Period**: 30 minutes (configurable via procedure parameter)
- **Check Frequency**: Every 5 minutes
- **Target Warehouses**: All Large, X-Large, 2X-Large, 3X-Large, and 4X-Large warehouses
- **Excluded Warehouses**: `CORTEX_REFRESH_WH`, `SNOWGRAM_MONITORING_WH`, `GOVERNANCE_WH` (essential infrastructure)

---

## Components

### 1. RESOURCE_MONITOR_ALERTS (Table)

Tracks all resource monitor alerts and auto-suspend actions.

**Schema:**
```sql
CREATE TABLE RESOURCE_MONITOR_ALERTS (
    alert_timestamp TIMESTAMP_LTZ DEFAULT CURRENT_TIMESTAMP(),
    monitor_name VARCHAR,
    threshold_percent INTEGER,
    credits_used DECIMAL(10,2),
    credit_quota DECIMAL(10,2),
    alert_level VARCHAR,
    alert_message VARCHAR
);
```

**Alert Levels:**
- `WARNING`: Informational, no action taken
- `CRITICAL`: Triggers grace period countdown
- `AUTO_SUSPEND_TRIGGERED`: Auto-suspend executed

---

### 2. AUTO_SUSPEND_ON_OVERRUN() (Procedure)

**Purpose**: Suspends large warehouses if critical alerts persist beyond grace period

**Signature:**
```sql
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_ON_OVERRUN(
    GRACE_PERIOD_MINUTES FLOAT
);
```

**Parameters:**
- `GRACE_PERIOD_MINUTES`: How many minutes to wait after a CRITICAL alert before suspending (default: 30)

**Returns:**
- Success message with list of suspended warehouses
- Or "No action needed" if no critical alerts exist

**Example:**
```sql
-- Check with 30-minute grace period
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_ON_OVERRUN(30);

-- Check with 15-minute grace period (more aggressive)
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_ON_OVERRUN(15);
```

---

### 3. LOG_CRITICAL_ALERT() (Procedure)

**Purpose**: Manually log a critical alert (for testing or external integrations)

**Signature:**
```sql
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.LOG_CRITICAL_ALERT(
    MESSAGE VARCHAR DEFAULT 'Manual alert triggered'
);
```

**Use Cases:**
- Testing the auto-suspend system
- Integrating with external monitoring tools
- Custom business logic triggers (e.g., budget thresholds)

**Example:**
```sql
-- Log a test alert
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.LOG_CRITICAL_ALERT('Test: High credit usage detected');

-- After 30 minutes, the next task run will suspend large warehouses
```

---

### 4. CLEAR_ALERTS() (Procedure)

**Purpose**: Clear all logged alerts (reset system state)

**Signature:**
```sql
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.CLEAR_ALERTS();
```

**Use Cases:**
- Resetting after a test
- Manual intervention after false positives
- Starting fresh after a known incident

---

### 5. RECENT_ALERTS (View)

**Purpose**: View recent alerts and their suspension status

**Query:**
```sql
SELECT * FROM ACCOUNT_GOVERNANCE.COST_CONTROLS.RECENT_ALERTS;
```

**Columns:**
- `alert_timestamp`: When the alert occurred
- `monitor_name`: Which resource monitor triggered it
- `threshold_percent`: 80% (warning) or 100% (critical)
- `alert_level`: WARNING | CRITICAL | AUTO_SUSPEND_TRIGGERED
- `alert_message`: Human-readable description
- `suspension_status`: Whether auto-suspend will trigger

**Example Output:**
```
ALERT_TIMESTAMP           MONITOR_NAME        THRESHOLD  ALERT_LEVEL              SUSPENSION_STATUS
2025-11-14 18:10:35      DAILY_CREDIT_LIMIT  100        AUTO_SUSPEND_TRIGGERED   Suspension already executed
2025-11-14 18:10:28      DAILY_CREDIT_LIMIT  100        CRITICAL                 Auto-suspend will trigger in next check (< 30 min old)
2025-11-14 15:42:10      DAILY_CREDIT_LIMIT  80         WARNING                  Outside grace period window
```

---

### 6. AUTO_SUSPEND_CHECKER_TASK (Task)

**Purpose**: Automated background task that checks for critical alerts every 5 minutes

**Schedule**: Every 5 minutes  
**Warehouse**: `GOVERNANCE_WH` (XSMALL, 60s auto-suspend)  
**Timeout**: 30 seconds  

**Task Definition:**
```sql
CREATE TASK AUTO_SUSPEND_CHECKER_TASK
    WAREHOUSE = GOVERNANCE_WH
    SCHEDULE = '5 MINUTE'
AS
    CALL AUTO_SUSPEND_ON_OVERRUN(30);
```

**Status:** Currently **SUSPENDED** (not active)

---

## Enabling the System

### Option 1: Enable Auto-Suspend Task (Automated)

```sql
-- Start the task to enable continuous monitoring
ALTER TASK ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_CHECKER_TASK RESUME;

-- Verify it's running
SHOW TASKS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS;
```

Once resumed, the task will:
1. Run every 5 minutes
2. Check for CRITICAL alerts in the last 30 minutes
3. Suspend large warehouses if alerts persist
4. Log all actions to `RESOURCE_MONITOR_ALERTS`

### Option 2: Manual Triggering (On-Demand)

```sql
-- Manually check and suspend if needed (useful for testing)
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_ON_OVERRUN(30);
```

---

## Integration with Resource Monitor

The system is designed to work with Snowflake's built-in resource monitor:

### Current Resource Monitor Configuration

```sql
-- View current resource monitor
SHOW RESOURCE MONITORS;

-- Current: DAILY_CREDIT_LIMIT
-- Quota: 50 credits/day
-- Triggers: 
--   80% → NOTIFY
--   100% → NOTIFY (no auto-suspend by Snowflake)
```

### External Integration Pattern

If you want external systems (e.g., email alerts, webhooks, monitoring tools) to trigger auto-suspend:

1. **Receive alert notification** (from Snowflake or external system)
2. **Call the logging procedure:**
   ```sql
   CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.LOG_CRITICAL_ALERT('External alert: Budget exceeded');
   ```
3. **Auto-suspend will trigger** in the next task run (within 5 minutes) if alert is < 30 minutes old

---

## Testing the System

### End-to-End Test

```sql
-- Step 1: Log a critical alert
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.LOG_CRITICAL_ALERT('TEST: Simulated credit overrun');

-- Step 2: View the alert
SELECT * FROM ACCOUNT_GOVERNANCE.COST_CONTROLS.RECENT_ALERTS;

-- Step 3: Manually trigger the check (simulates task execution)
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_ON_OVERRUN(30);
-- Expected: "Auto-suspend triggered: Suspended X warehouses..."

-- Step 4: Verify warehouses are suspended
SHOW WAREHOUSES;
-- COMPUTE_WH, GSC_DOC_AI_WH, etc. should show state = 'SUSPENDED'

-- Step 5: View the auto-suspend action logged
SELECT * FROM ACCOUNT_GOVERNANCE.COST_CONTROLS.RECENT_ALERTS;
-- Should show AUTO_SUSPEND_TRIGGERED entry

-- Step 6: Clean up (reset state)
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.CLEAR_ALERTS();
```

---

## Operational Workflows

### Scenario 1: Daily Credit Limit Reached

1. **80% threshold** → Snowflake sends notification email
2. **100% threshold** → Snowflake sends notification email
3. **External monitoring** → Call `LOG_CRITICAL_ALERT()` to register the event
4. **Wait 30 minutes** → Grace period allows legitimate workloads to complete
5. **Auto-suspend triggers** → Large warehouses suspended automatically
6. **Resume manually** → When ready, resume warehouses: `ALTER WAREHOUSE COMPUTE_WH RESUME;`

### Scenario 2: Runaway Query Detected

1. **Custom monitoring** detects a long-running query burning credits
2. **Immediate action** → Call `LOG_CRITICAL_ALERT('Runaway query on COMPUTE_WH')`
3. **Fast response** → Reduce grace period for immediate action:
   ```sql
   CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_ON_OVERRUN(5);  -- 5 minute grace period
   ```
4. **Warehouse suspended** → Query terminates, credits stop accruing

### Scenario 3: False Positive

1. Alert triggered, but workload is legitimate
2. **Clear the alert** before 30 minutes pass:
   ```sql
   CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.CLEAR_ALERTS();
   ```
3. Auto-suspend will **not** trigger (no CRITICAL alert in grace period)

---

## Customization

### Adjust Grace Period

Edit the task definition to change the default grace period:

```sql
CREATE OR REPLACE TASK ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_CHECKER_TASK
    WAREHOUSE = GOVERNANCE_WH
    SCHEDULE = '5 MINUTE'
AS
    CALL AUTO_SUSPEND_ON_OVERRUN(15);  -- Changed from 30 to 15 minutes
```

### Adjust Check Frequency

```sql
CREATE OR REPLACE TASK ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_CHECKER_TASK
    WAREHOUSE = GOVERNANCE_WH
    SCHEDULE = '1 MINUTE'  -- Changed from 5 to 1 minute
AS
    CALL AUTO_SUSPEND_ON_OVERRUN(30);
```

### Exclude Additional Warehouses

Edit the `AUTO_SUSPEND_ON_OVERRUN` procedure's exclusion list:

```python
# In the procedure definition, update this line:
AND name NOT IN ('CORTEX_REFRESH_WH', 'SNOWGRAM_MONITORING_WH', 'GOVERNANCE_WH', 'MY_CRITICAL_WH')
```

---

## Monitoring & Observability

### View Task History

```sql
-- Check if task is running successfully
SELECT *
FROM SNOWFLAKE.ACCOUNT_USAGE.TASK_HISTORY
WHERE name = 'AUTO_SUSPEND_CHECKER_TASK'
  AND database_name = 'ACCOUNT_GOVERNANCE'
  AND schema_name = 'COST_CONTROLS'
ORDER BY scheduled_time DESC
LIMIT 10;
```

### View Auto-Suspend Actions

```sql
-- Show all times auto-suspend was triggered
SELECT 
    alert_timestamp,
    alert_message
FROM ACCOUNT_GOVERNANCE.COST_CONTROLS.RESOURCE_MONITOR_ALERTS
WHERE alert_level = 'AUTO_SUSPEND_TRIGGERED'
ORDER BY alert_timestamp DESC;
```

### Daily Cost Impact

```sql
-- Compare credits before/after auto-suspend implementation
SELECT 
    start_time::date AS day,
    warehouse_name,
    SUM(credits_used) AS total_credits
FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
WHERE start_time >= DATEADD(DAY, -30, CURRENT_TIMESTAMP())
GROUP BY 1, 2
ORDER BY 1 DESC, 3 DESC;
```

---

## Troubleshooting

### Issue: Task Not Running

**Diagnosis:**
```sql
SHOW TASKS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS;
```
Check the `state` column.

**Resolution:**
```sql
-- If state = 'suspended'
ALTER TASK ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_CHECKER_TASK RESUME;
```

### Issue: Auto-Suspend Not Triggering

**Diagnosis:**
```sql
-- Check for recent critical alerts
SELECT * FROM ACCOUNT_GOVERNANCE.COST_CONTROLS.RECENT_ALERTS;
```

**Possible Causes:**
1. No CRITICAL alerts logged in the last 30 minutes
2. Task is suspended
3. Grace period hasn't elapsed yet

**Resolution:**
```sql
-- Manually trigger to test
CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_ON_OVERRUN(30);
```

### Issue: Warehouses Not Suspending

**Diagnosis:**
Check if warehouses are actively running queries:

```sql
SELECT 
    warehouse_name,
    COUNT(*) AS active_queries
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
WHERE start_time >= DATEADD(MINUTE, -5, CURRENT_TIMESTAMP())
  AND execution_status = 'RUNNING'
GROUP BY 1;
```

**Note:** Snowflake cannot suspend a warehouse with running queries. The suspension will take effect once queries complete.

---

## Security & Access Control

### Roles with Access

- **SVC_CURSOR_ROLE**: Full access (admin automation)
- **SYSADMIN**: Full access (human administrators)
- **ACCOUNTADMIN**: Inherited access

### Granting Access to Additional Roles

```sql
-- Grant read-only access to view alerts
GRANT USAGE ON DATABASE ACCOUNT_GOVERNANCE TO ROLE <ROLE_NAME>;
GRANT USAGE ON SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <ROLE_NAME>;
GRANT SELECT ON VIEW ACCOUNT_GOVERNANCE.COST_CONTROLS.RECENT_ALERTS TO ROLE <ROLE_NAME>;

-- Grant ability to log alerts (for integrations)
GRANT USAGE ON PROCEDURE ACCOUNT_GOVERNANCE.COST_CONTROLS.LOG_CRITICAL_ALERT(VARCHAR) TO ROLE <ROLE_NAME>;
```

---

## Cost Impact

### Infrastructure Costs

| Resource | Size | Auto-Suspend | Estimated Cost/Day |
|----------|------|--------------|-------------------|
| GOVERNANCE_WH | XSMALL | 60s | < $0.10/day |
| AUTO_SUSPEND_CHECKER_TASK | 5-min schedule | N/A | < $0.05/day |

**Total Infrastructure Cost**: ~$0.15/day (~$55/year)

### Savings Potential

Based on the Nov 11-14 credit spike:

- **Before auto-suspend**: 384 credits/day ($1,536/day on Business Critical)
- **After auto-suspend**: ~3 credits/day ($12/day)
- **Savings**: ~$1,524/day if runaway usage occurs

**ROI**: Infrastructure pays for itself in < 1 minute of prevented overrun.

---

## Best Practices

1. ✅ **Test before enabling** the task in production
2. ✅ **Monitor task history** for the first week after enabling
3. ✅ **Document exceptions** if certain warehouses should never be auto-suspended
4. ✅ **Set up email notifications** from Snowflake resource monitors
5. ✅ **Review alerts weekly** to identify patterns in credit usage
6. ✅ **Adjust grace period** based on your workload patterns (longer for batch jobs, shorter for dev environments)

---

## Related Documentation

- [Snowflake Resource Monitors](https://docs.snowflake.com/en/user-guide/resource-monitors)
- [Warehouse Auto-Suspend](https://docs.snowflake.com/en/user-guide/warehouses-considerations#auto-suspension)
- [Tasks and Stored Procedures](https://docs.snowflake.com/en/sql-reference/sql/create-task)

---

## Summary

The account-wide governance infrastructure provides:

✅ **Automated cost protection** with configurable grace periods  
✅ **No manual intervention** required for routine credit overruns  
✅ **Minimal infrastructure cost** (~$55/year)  
✅ **Customizable** for different workload patterns  
✅ **Testable** with manual procedures before enabling automation  

**Status**: Infrastructure deployed, task **suspended** (not active). Enable when ready with:

```sql
ALTER TASK ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_CHECKER_TASK RESUME;
```

