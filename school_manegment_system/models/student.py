from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging
import traceback

_logger = logging.getLogger(__name__)

class Student(models.Model):
    _name = 'school.student'
    _description = 'Student'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Name', required=True, tracking=True)
    roll_number = fields.Char(string="Roll Number",  tracking=True, copy=False)
    admission_number = fields.Char(string="Admission Number", tracking=True, readonly=True, copy=False)
    date_of_birth = fields.Date(string='Date of Birth', required=True, tracking=True)
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string='Gender', required=True, tracking=True)
    blood_group = fields.Selection([
        ('a+', 'A+'), ('a-', 'A-'), ('b+', 'B+'), ('b-', 'B-'),
        ('ab+', 'AB+'), ('ab-', 'AB-'), ('o+', 'O+'), ('o-', 'O-')
    ], string='Blood Group', tracking=True)
    address = fields.Text(string='Address', tracking=True)
    phone = fields.Char(string='Phone', tracking=True)
    email = fields.Char(string='Email', tracking=True)
    parent_name = fields.Char(string='Parent/Guardian Name', required=True, tracking=True)
    parent_phone = fields.Char(string='Parent/Guardian Phone', tracking=True)
    parent_email = fields.Char(string='Parent/Guardian Email', tracking=True)
    class_id = fields.Many2one('school.class', string='Class', tracking=True)
    subject_ids = fields.Many2many('school.subject', string="Subjects", help="Auto assigned based on class")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('admitted', 'Admitted'),
        ('left', 'Left')
    ], string='Status', default='draft', tracking=True)
    admission_date = fields.Date(string='Admission Date', tracking=True)
    leaving_date = fields.Date(string='Leaving Date', tracking=True)
    attendance_ids = fields.One2many('school.attendance', 'student_id', string='Attendance History')
    fee_ids = fields.One2many('school.fee', 'student_id', string='Fee History')
    attendance_count = fields.Integer(compute='_compute_attendance_count', string='Attendance Count')
    fee_count = fields.Integer(compute='_compute_fee_count', string='Fee Count')
    total_fee_amount = fields.Float(compute='_compute_fee_amounts', string='Total Fee Amount')
    paid_fee_amount = fields.Float(compute='_compute_fee_amounts', string='Paid Fee Amount')
    pending_fee_amount = fields.Float(compute='_compute_fee_amounts', string='Pending Fee Amount')

    partner_id = fields.Many2one(
        'res.partner',
        string='Student Partner',
        ondelete='restrict',
        help="Related partner for invoicing. Auto-created if not set."
    )

    # -----------------------
    # Automatic Partner Creation
    # -----------------------
    @api.model_create_multi
    def create(self, vals_list):
        IrSequence = self.env['ir.sequence'].sudo()
        for vals in vals_list:
            # Create partner if not exists
            if not vals.get('partner_id') and vals.get('name'):
                partner = self.env['res.partner'].create({
                    'name': vals['name'],
                    'is_company': False,
                })
                vals['partner_id'] = partner.id

            # Generate roll number if not provided
            if not vals.get('roll_number'):
                vals['roll_number'] = IrSequence.next_by_code('school.student.roll')

            # Generate admission number if not provided
            if not vals.get('admission_number'):
                vals['admission_number'] = IrSequence.next_by_code('school.student')
        return super().create(vals_list)

    # Update partner name if student name changes
    def write(self, vals):
        if 'name' in vals:
            for rec in self:
                if rec.partner_id and not rec.partner_id.is_company:
                    rec.partner_id.write({'name': vals['name']})
        return super().write(vals)

    # -----------------------
    # Computed Fields
    # -----------------------
    @api.depends('attendance_ids')
    def _compute_attendance_count(self):
        for record in self:
            record.attendance_count = len(record.attendance_ids)

    @api.depends('fee_ids')
    def _compute_fee_count(self):
        for record in self:
            record.fee_count = len(record.fee_ids)

    @api.depends('fee_ids', 'fee_ids.amount', 'fee_ids.state')
    def _compute_fee_amounts(self):
        for record in self:
            record.total_fee_amount = sum(record.fee_ids.mapped('amount'))
            record.paid_fee_amount = sum(record.fee_ids.filtered(lambda f: f.state == 'paid').mapped('amount'))
            record.pending_fee_amount = sum(record.fee_ids.filtered(lambda f: f.state in ['pending', 'overdue']).mapped('amount'))

    # -----------------------
    # Actions
    # -----------------------
    def action_admit(self):
        for record in self:
            if record.state != 'draft':
                raise ValidationError(_("Only draft students can be admitted."))
            record.state = 'admitted'
            record.admission_date = fields.Date.today()

    def action_leave(self):
        for record in self:
            if record.state != 'admitted':
                raise ValidationError(_("Only admitted students can leave."))
            record.state = 'left'
            record.leaving_date = fields.Date.today()

    def action_test(self):
        """Button method to test the action"""
        for record in self:
            _logger.info("Test button clicked for student: %s", record.name)
    @api.onchange('class_id')
    def _onchange_class_id(self):
        if self.class_id:
            self.subject_ids = self.class_id.subject_ids
        else:
            self.subject_ids = [(5, 0, 0)]
