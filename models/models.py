# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from datetime import datetime, date
from dateutil.relativedelta import relativedelta


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    # Additional computed fields for reporting
    total_earnings = fields.Monetary(
        string='Total Earnings',
        compute='_compute_payroll_totals',
        store=True,
        currency_field='currency_id'
    )
    total_deductions = fields.Monetary(
        string='Total Deductions',
        compute='_compute_payroll_totals',
        store=True,
        currency_field='currency_id'
    )
    net_pay = fields.Monetary(
        string='Net Pay',
        compute='_compute_payroll_totals',
        store=True,
        currency_field='currency_id'
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        related='company_id.currency_id',
        readonly=True
    )

    @api.depends('line_ids.total', 'line_ids.category_id')
    def _compute_payroll_totals(self):
        for payslip in self:
            total_earnings = 0.0
            total_deductions = 0.0
            
            for line in payslip.line_ids:
                if line.category_id.code == 'BASIC':
                    total_earnings += line.total
                elif line.category_id.code in ['DED', 'TAX']:
                    total_deductions += abs(line.total)
                elif line.total > 0:
                    total_earnings += line.total
                else:
                    total_deductions += abs(line.total)
            
            payslip.total_earnings = total_earnings
            payslip.total_deductions = total_deductions
            payslip.net_pay = total_earnings - total_deductions


class PayrollReport(models.Model):
    _name = 'payroll.report'
    _description = 'Payroll Report'
    _order = 'date_from desc'

    name = fields.Char(
        string='Report Name',
        required=True,
        default=lambda self: _('Payroll Report')
    )
    date_from = fields.Date(
        string='From Date',
        required=True,
        default=lambda self: date.today().replace(day=1)
    )
    date_to = fields.Date(
        string='To Date',
        required=True,
        default=lambda self: date.today()
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company
    )
    department_ids = fields.Many2many(
        'hr.department',
        string='Departments',
        help='Leave empty to include all departments'
    )
    employee_ids = fields.Many2many(
        'hr.employee',
        string='Employees',
        help='Leave empty to include all employees'
    )
    report_type = fields.Selection([
        ('summary', 'Summary Report'),
        ('detailed', 'Detailed Report'),
        ('department', 'Department Report'),
        ('tax', 'Tax Report')
    ], string='Report Type', required=True, default='summary')
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('generated', 'Generated')
    ], string='Status', default='draft', readonly=True)
    
    payslip_ids = fields.Many2many(
        'hr.payslip',
        string='Payslips',
        compute='_compute_payslip_ids',
        store=True
    )
    
    total_employees = fields.Integer(
        string='Total Employees',
        compute='_compute_report_totals',
        store=True
    )
    total_gross = fields.Monetary(
        string='Total Gross',
        compute='_compute_report_totals',
        store=True,
        currency_field='currency_id'
    )
    total_net = fields.Monetary(
        string='Total Net',
        compute='_compute_report_totals',
        store=True,
        currency_field='currency_id'
    )
    total_tax = fields.Monetary(
        string='Total Tax',
        compute='_compute_report_totals',
        store=True,
        currency_field='currency_id'
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        related='company_id.currency_id',
        readonly=True
    )

    @api.depends('date_from', 'date_to', 'company_id', 'department_ids', 'employee_ids')
    def _compute_payslip_ids(self):
        for report in self:
            domain = [
                ('date_from', '>=', report.date_from),
                ('date_to', '<=', report.date_to),
                ('company_id', '=', report.company_id.id),
                ('state', 'in', ['done', 'paid'])
            ]
            
            if report.department_ids:
                domain.append(('department_id', 'in', report.department_ids.ids))
            
            if report.employee_ids:
                domain.append(('employee_id', 'in', report.employee_ids.ids))
            
            report.payslip_ids = self.env['hr.payslip'].search(domain)

    @api.depends('payslip_ids')
    def _compute_report_totals(self):
        for report in self:
            report.total_employees = len(report.payslip_ids.mapped('employee_id'))
            report.total_gross = sum(report.payslip_ids.mapped('total_earnings'))
            report.total_net = sum(report.payslip_ids.mapped('net_pay'))
            
            # Calculate total tax from payslip lines
            tax_lines = report.payslip_ids.mapped('line_ids').filtered(
                lambda l: l.category_id.code == 'TAX'
            )
            report.total_tax = sum(tax_lines.mapped('total'))

    def action_generate_report(self):
        self.ensure_one()
        self.state = 'generated'
        return {
            'type': 'ir.actions.act_window',
            'name': _('Payroll Report'),
            'res_model': 'payroll.report.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_report_id': self.id,
            }
        }

    def action_view_payslips(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Payslips'),
            'res_model': 'hr.payslip',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.payslip_ids.ids)],
            'context': {'default_company_id': self.company_id.id}
        }


class PayrollReportWizard(models.TransientModel):
    _name = 'payroll.report.wizard'
    _description = 'Payroll Report Wizard'

    report_id = fields.Many2one(
        'payroll.report',
        string='Report',
        required=True
    )
    report_format = fields.Selection([
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('html', 'HTML')
    ], string='Format', default='pdf', required=True)

    def action_generate_report(self):
        self.ensure_one()
        
        if self.report_format == 'pdf':
            return self._generate_pdf_report()
        elif self.report_format == 'excel':
            return self._generate_excel_report()
        else:
            return self._generate_html_report()

    def _generate_pdf_report(self):
        return self.env.ref('una_payroll.action_payroll_report_pdf').report_action(self.report_id)

    def _generate_excel_report(self):
        # Placeholder for Excel generation
        raise UserError(_('Excel report generation not yet implemented'))

    def _generate_html_report(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/payroll/report/{self.report_id.id}',
            'target': 'new',
        }


class PayrollDashboard(models.Model):
    _name = 'payroll.dashboard'
    _description = 'Payroll Dashboard'

    name = fields.Char(string='Name', required=True)
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company
    )
    
    # Dashboard metrics
    total_employees = fields.Integer(
        string='Total Employees',
        compute='_compute_dashboard_metrics'
    )
    active_payslips = fields.Integer(
        string='Active Payslips',
        compute='_compute_dashboard_metrics'
    )
    total_payroll_cost = fields.Monetary(
        string='Total Payroll Cost',
        compute='_compute_dashboard_metrics',
        currency_field='currency_id'
    )
    average_salary = fields.Monetary(
        string='Average Salary',
        compute='_compute_dashboard_metrics',
        currency_field='currency_id'
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        related='company_id.currency_id',
        readonly=True
    )

    @api.depends('company_id')
    def _compute_dashboard_metrics(self):
        for dashboard in self:
            # Total employees
            dashboard.total_employees = self.env['hr.employee'].search_count([
                ('company_id', '=', dashboard.company_id.id),
                ('active', '=', True)
            ])
            
            # Active payslips (current month)
            current_month_start = date.today().replace(day=1)
            current_month_end = (current_month_start + relativedelta(months=1)) - relativedelta(days=1)
            
            active_payslips = self.env['hr.payslip'].search([
                ('company_id', '=', dashboard.company_id.id),
                ('date_from', '>=', current_month_start),
                ('date_to', '<=', current_month_end),
                ('state', 'in', ['draft', 'verify', 'done'])
            ])
            
            dashboard.active_payslips = len(active_payslips)
            dashboard.total_payroll_cost = sum(active_payslips.mapped('total_earnings'))
            
            # Average salary
            if dashboard.total_employees > 0:
                dashboard.average_salary = dashboard.total_payroll_cost / dashboard.total_employees
            else:
                dashboard.average_salary = 0.0
 
