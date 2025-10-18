from odoo import models, fields, api

class SchoolTeacher(models.Model):
    _name = "school.teacher"
    _description = "Teacher"

    name = fields.Char(string="Full Name", required=True)
    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")
    subject_ids = fields.Many2many("school.subject", string="Subjects")
    hire_date = fields.Date(string="Hire Date")
    active = fields.Boolean(default=True)

    partner_id = fields.Many2one(
        'res.partner',
        string='Teacher Partner',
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

        return super().create(vals_list)

    # Update partner name if teacher name changes
    def write(self, vals):
        if 'name' in vals:
            for rec in self:
                if rec.partner_id and not rec.partner_id.is_company:
                    rec.partner_id.write({'name': vals['name']})
        return super().write(vals)