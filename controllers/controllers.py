# -*- coding: utf-8 -*-
# from odoo import http


# class UnaPayroll(http.Controller):
#     @http.route('/una_payroll/una_payroll', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/una_payroll/una_payroll/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('una_payroll.listing', {
#             'root': '/una_payroll/una_payroll',
#             'objects': http.request.env['una_payroll.una_payroll'].search([]),
#         })

#     @http.route('/una_payroll/una_payroll/objects/<model("una_payroll.una_payroll"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('una_payroll.object', {
#             'object': obj
#         })

