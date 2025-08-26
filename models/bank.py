from odoo import models, fields

class SchoolBank(models.Model):
    _name = 'school.bank'
    _description = 'Bank Details'

    name = fields.Char(string="Bank Name", required=True)
    account_number = fields.Char(string="Bank Account Number", required=True)
