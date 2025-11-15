-- SnowWatch Deployment Script
-- Real-time Snowflake account monitoring and cost governance
-- Built following Snowflake brand guidelines

USE ROLE SYSADMIN;

-- Ensure APPS schema exists
CREATE SCHEMA IF NOT EXISTS ACCOUNT_GOVERNANCE.APPS
    COMMENT = 'SnowWatch and other governance monitoring applications';

-- Grant necessary privileges
GRANT USAGE ON SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE SYSADMIN;
GRANT SELECT ON ALL TABLES IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE SYSADMIN;
GRANT SELECT ON ALL VIEWS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE SYSADMIN;
GRANT USAGE ON ALL PROCEDURES IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE SYSADMIN;
GRANT USAGE ON WAREHOUSE GOVERNANCE_WH TO ROLE SYSADMIN;

/*
===========================================
DEPLOYMENT INSTRUCTIONS - SnowWatch
===========================================

Method 1: Snowsight UI (Recommended - 5 minutes)
-------------------------------------------------
1. Open Snowsight → Navigate to "Streamlit" in left sidebar
2. Click "+ Streamlit App"
3. Configure:
   • Name: SnowWatch
   • Warehouse: GOVERNANCE_WH
   • App location: 
     - Database: ACCOUNT_GOVERNANCE
     - Schema: APPS
4. Copy the entire contents of snowwatch_app.py into the code editor
5. Click "Create"
6. Access your app!

Method 2: Snowflake CLI
-----------------------
cd ~/Documents/SnowWatch

snow streamlit deploy \
  --connection svcUser \
  --database ACCOUNT_GOVERNANCE \
  --schema APPS \
  --name SNOWWATCH \
  --file streamlit/snowwatch_app.py \
  --query-warehouse GOVERNANCE_WH

===========================================
BRANDING
===========================================

SnowWatch follows official Snowflake brand guidelines:
https://www.snowflake.com/brand-guidelines/

Colors Used:
• Snowflake Blue (#29B5E8) - Primary brand color
• Mid Blue (#11567F) - Contrasting blue
• Valencia Orange (#FF9F36) - Accent color
• Star Blue (#71D3DC) - Chart highlights

Typography:
• Texta Heavy - Headers and buttons (brand standard)
• Lato - Body text (brand standard)

Button Styling:
• Rounded corners (80px radius per brand spec)
• Uppercase text
• Snowflake Blue primary actions

===========================================
SHARING THE APP
===========================================

Grant access to other users/roles:

-- Basic read-only access
GRANT USAGE ON DATABASE ACCOUNT_GOVERNANCE TO ROLE <USER_ROLE>;
GRANT USAGE ON SCHEMA ACCOUNT_GOVERNANCE.APPS TO ROLE <USER_ROLE>;
GRANT USAGE ON STREAMLIT ACCOUNT_GOVERNANCE.APPS.SNOWWATCH TO ROLE <USER_ROLE>;

-- Data access (view metrics)
GRANT USAGE ON SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <USER_ROLE>;
GRANT SELECT ON ALL TABLES IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <USER_ROLE>;
GRANT SELECT ON ALL VIEWS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <USER_ROLE>;

-- Warehouse access
GRANT USAGE ON WAREHOUSE GOVERNANCE_WH TO ROLE <USER_ROLE>;

-- Optional: Allow users to control automation
GRANT USAGE ON ALL PROCEDURES IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS TO ROLE <USER_ROLE>;

===========================================
ACCESS URL
===========================================

After deployment, access at:
https://<account>.snowflakecomputing.com/streamlit/ACCOUNT_GOVERNANCE.APPS.SNOWWATCH

Or find in: Snowsight → Streamlit → SNOWWATCH

===========================================
FEATURES
===========================================

📊 Dashboard Tab:
   • Resource monitor status
   • Today's credit usage vs. quota
   • 24-hour alert summary
   • Warehouse state overview
   • 7-day trend analysis

🚨 Alerts Tab:
   • Filterable alert history
   • Status indicators (pending/executed/expired)
   • CSV export functionality
   • Color-coded severity levels

💰 Credits Tab:
   • Total credit consumption
   • Daily averages and trends
   • Cost estimation (Business Critical pricing)
   • Top warehouse consumers
   • Time-series visualization

🏭 Warehouses Tab:
   • Complete warehouse inventory
   • Real-time state monitoring
   • Highlighted large active warehouses
   • Quick suspend/resume controls
   • Bulk actions for cost control

📈 Insights Tab:
   • Daily usage trends with forecasting
   • Hourly usage patterns (7-day)
   • Peak/average/low analysis
   • Optimization recommendations

Sidebar Controls:
   • Manual alert logging
   • Immediate auto-suspend check
   • Alert history cleanup
   • Task enable/disable toggle
   • Grace period adjustment

===========================================
COST
===========================================

Infrastructure: ~$0.10/day
• GOVERNANCE_WH (XSMALL, 60s auto-suspend)
• Task runs every 5 minutes (minimal compute)

ROI: Pays for itself in < 1 minute of prevented overrun

===========================================
MAINTENANCE
===========================================

The app requires no ongoing maintenance. It automatically:
• Pulls latest data from Account Usage views
• Adapts to new warehouses
• Logs all automation actions
• Self-scales based on usage patterns

Recommended: Review weekly for first month, then monthly.

*/

SELECT 'SnowWatch deployment prepared. Follow instructions above to deploy via Snowsight UI.' AS status;

