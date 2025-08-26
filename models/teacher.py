from odoo import models, fields

class SchoolTeacher(models.Model):
    _name = "school.teacher"
    _description = "Teacher"

    name = fields.Char(string="Full Name", required=True)
    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")
    subject_ids = fields.Many2many("school.subject", string="Subjects")
    hire_date = fields.Date(string="Hire Date")
    active = fields.Boolean(default=True)
