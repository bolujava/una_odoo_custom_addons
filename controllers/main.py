# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
import json
from datetime import datetime, date
from dateutil.relativedelta import relativedelta


class PayrollReportController(http.Controller):

    @http.route('/payroll/dashboard', type='http', auth='user', website=True)
    def payroll_dashboard(self, **kwargs):
        """Web-based payroll dashboard"""
        company = request.env.user.company_id
        
        # Get dashboard data
        dashboard_data = {
            'total_employees': request.env['hr.employee'].search_count([
                ('company_id', '=', company.id),
                ('active', '=', True)
            ]),
            'active_payslips': 0,
            'total_payroll_cost': 0.0,
            'average_salary': 0.0,
        }
        
        # Current month payslips
        current_month_start = date.today().replace(day=1)
        current_month_end = (current_month_start + relativedelta(months=1)) - relativedelta(days=1)
        
        active_payslips = request.env['hr.payslip'].search([
            ('company_id', '=', company.id),
            ('date_from', '>=', current_month_start),
            ('date_to', '<=', current_month_end),
            ('state', 'in', ['draft', 'verify', 'done'])
        ])
        
        dashboard_data['active_payslips'] = len(active_payslips)
        dashboard_data['total_payroll_cost'] = sum(active_payslips.mapped('total_earnings'))
        
        if dashboard_data['total_employees'] > 0:
            dashboard_data['average_salary'] = dashboard_data['total_payroll_cost'] / dashboard_data['total_employees']
        
        return request.render('una_payroll.web_dashboard_template', {
            'dashboard_data': dashboard_data,
            'company': company
        })

    @http.route('/payroll/report/<int:report_id>', type='http', auth='user', website=True)
    def payroll_report_web(self, report_id, **kwargs):
        """Web-based payroll report viewer"""
        report = request.env['payroll.report'].browse(report_id)
        
        if not report.exists():
            return request.not_found()
        
        return request.render('una_payroll.web_report_template', {
            'report': report
        })

    @http.route('/payroll/api/dashboard-data', type='json', auth='user')
    def get_dashboard_data(self, **kwargs):
        """API endpoint for dashboard data"""
        company = request.env.user.company_id
        
        # Get current month data
        current_month_start = date.today().replace(day=1)
        current_month_end = (current_month_start + relativedelta(months=1)) - relativedelta(days=1)
        
        payslips = request.env['hr.payslip'].search([
            ('company_id', '=', company.id),
            ('date_from', '>=', current_month_start),
            ('date_to', '<=', current_month_end),
            ('state', 'in', ['draft', 'verify', 'done'])
        ])
        
        # Department breakdown
        departments = request.env['hr.department'].search([('company_id', '=', company.id)])
        dept_data = []
        
        for dept in departments:
            dept_payslips = payslips.filtered(lambda p: p.department_id == dept)
            dept_data.append({
                'name': dept.name,
                'employee_count': len(dept_payslips.mapped('employee_id')),
                'total_gross': sum(dept_payslips.mapped('total_earnings')),
                'total_net': sum(dept_payslips.mapped('net_pay')),
            })
        
        return {
            'total_employees': request.env['hr.employee'].search_count([
                ('company_id', '=', company.id),
                ('active', '=', True)
            ]),
            'active_payslips': len(payslips),
            'total_payroll_cost': sum(payslips.mapped('total_earnings')),
            'total_net_pay': sum(payslips.mapped('net_pay')),
            'total_tax': sum(payslips.mapped('line_ids').filtered(
                lambda l: l.category_id.code == 'TAX'
            ).mapped('total')),
            'departments': dept_data,
            'currency': company.currency_id.name,
        }

    @http.route('/payroll/api/report-data/<int:report_id>', type='json', auth='user')
    def get_report_data(self, report_id, **kwargs):
        """API endpoint for report data"""
        report = request.env['payroll.report'].browse(report_id)
        
        if not report.exists():
            return {'error': 'Report not found'}
        
        payslips = report.payslip_ids
        
        # Employee breakdown
        employee_data = []
        for payslip in payslips:
            employee_data.append({
                'name': payslip.employee_id.name,
                'department': payslip.department_id.name,
                'gross': payslip.total_earnings,
                'deductions': payslip.total_deductions,
                'net': payslip.net_pay,
                'status': payslip.state,
            })
        
        return {
            'report_name': report.name,
            'date_from': report.date_from.strftime('%Y-%m-%d'),
            'date_to': report.date_to.strftime('%Y-%m-%d'),
            'total_employees': report.total_employees,
            'total_gross': report.total_gross,
            'total_net': report.total_net,
            'total_tax': report.total_tax,
            'employees': employee_data,
            'currency': report.currency_id.name,
        }

