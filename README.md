# UNA Payroll Reports

A comprehensive and sleek payroll reporting system for Odoo 17, designed to provide clean, modern, and insightful payroll analytics.

## Features

### 🎯 Core Features
- **Payroll Reports**: Generate detailed payroll reports with multiple formats
- **Dashboard Analytics**: Real-time payroll metrics and insights
- **Enhanced Payslips**: Beautiful payslip templates with detailed breakdowns
- **Department Analysis**: Department-wise payroll reporting
- **Tax Reporting**: Comprehensive tax analysis and reporting
- **Multi-format Export**: PDF, Excel, and HTML report formats

### 📊 Dashboard Features
- Real-time employee count
- Active payslips tracking
- Total payroll cost monitoring
- Average salary calculations
- Interactive charts and graphs
- Department distribution analysis

### 📋 Report Types
1. **Summary Reports**: High-level payroll overview
2. **Detailed Reports**: Comprehensive payslip analysis
3. **Department Reports**: Department-wise breakdown
4. **Tax Reports**: Tax-specific analysis and reporting

## Installation

1. Copy the `una_payroll` module to your Odoo addons directory
2. Update the addons list in Odoo
3. Install the "UNA Payroll Reports" module
4. Configure user access rights as needed

## Configuration

### User Access Rights
The module automatically creates access rights for:
- **HR Users**: Can view and create reports
- **HR Managers**: Full access to all features including deletion

### Menu Structure
```
UNA Payroll
├── Dashboard
├── Reports
│   └── Payroll Reports
├── Enhanced Payslips
└── Configuration
```

## Usage

### Creating Payroll Reports

1. Navigate to **UNA Payroll > Reports > Payroll Reports**
2. Click **Create** to create a new report
3. Fill in the required information:
   - Report Name
   - Date Range
   - Report Type
   - Department/Employee filters (optional)
4. Click **Generate Report** to process the data
5. Use the **View Payslips** button to see included payslips

### Using the Dashboard

1. Navigate to **UNA Payroll > Dashboard**
2. View real-time metrics and analytics
3. Access interactive charts for trends
4. Monitor department distribution

### Generating Reports

1. From a payroll report record, click **Generate Report**
2. Choose your preferred format (PDF, Excel, HTML)
3. The report will be generated and downloaded

### Web Access

- **Dashboard**: Visit `/payroll/dashboard` for web-based dashboard
- **Reports**: Visit `/payroll/report/{report_id}` for web-based report viewing

## API Endpoints

### Dashboard Data
```
POST /payroll/api/dashboard-data
```
Returns current payroll metrics and department breakdown.

### Report Data
```
POST /payroll/api/report-data/{report_id}
```
Returns detailed report data for a specific report.

## Customization

### Adding Custom Report Types

1. Extend the `payroll.report` model
2. Add new report types to the `report_type` selection field
3. Create corresponding report templates
4. Update the report generation logic

### Customizing Templates

The module includes several QWeb templates that can be customized:
- `payroll_report_template`: Main payroll report template
- `payroll_summary_template`: Summary report template
- `enhanced_payslip_template`: Enhanced payslip template
- `web_dashboard_template`: Web dashboard template

### Adding Custom Metrics

1. Extend the `payroll.dashboard` model
2. Add new computed fields for your metrics
3. Update the dashboard views to display the new metrics

## Technical Details

### Models

- **payroll.report**: Main report model with filtering and computation
- **payroll.report.wizard**: Report generation wizard
- **payroll.dashboard**: Dashboard metrics and analytics
- **hr.payslip**: Enhanced with additional computed fields

### Dependencies

- `base`: Core Odoo functionality
- `hr`: Human resources module
- `hr_payroll`: Payroll functionality
- `account`: Accounting features
- `web`: Web interface components

### Security

The module includes comprehensive security access rights:
- User-level access for viewing and creating reports
- Manager-level access for full control including deletion
- Company-specific data isolation

## Troubleshooting

### Common Issues

1. **Reports not generating**: Ensure payslips are in 'done' or 'paid' state
2. **Dashboard not loading**: Check user access rights and company settings
3. **PDF generation errors**: Verify report template syntax and data availability

### Debug Mode

Enable debug mode to see detailed error messages and trace information.

## Support

For support and customization requests, please contact the development team.

## License

This module is licensed under LGPL-3.

## Version History

- **v1.0.0**: Initial release with core payroll reporting features
  - Payroll report generation
  - Dashboard analytics
  - Enhanced payslip templates
  - Web-based reporting interface
  - Multi-format export capabilities

