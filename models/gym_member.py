from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class GymMember(models.Model):
    _name = 'gym.member'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Gym Member'
    _rec_name = 'partner_id'

    partner_id = fields.Many2one('res.partner', string="Member Name", required=True, ondelete='cascade')
    membership_ID = fields.Char(string="Member ID", readonly=True, copy=False, default=lambda self: _('New'))
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female')
    ], string="Gender", tracking=True)
    
    birth_date = fields.Date(string="Date of Birth")
    age = fields.Integer(string="Age", compute="_compute_age", store=True)
    height = fields.Float(string="Height (cm)")
    weight = fields.Float(string="Weight (kg)")
    medical_history = fields.Text(string="Medical Notes")

    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired')
    ], string="Status", default='draft', tracking=True)


    @api.constrains('height','weight')
    def _check_physical_stats(self):
        for rec in self:
            if rec.height <= 0 or rec.height > 250:
                raise ValidationError(_("Height must be between 1 and 250 cm"))
            if rec.weight <=0 or rec.weight > 400 :
                raise ValidationError(_("Weight Must Be Between 1 and 400"))    

    @api.constrains('birth_date')
    def _check_birth_date_stats(self):
        for rec in self:
            if rec.birth_date > fields.Date.today():
                raise ValidationError(_("Birth date cannot be in the future!"))
            if rec.age < 12 :
                raise ValidationError(_("The member must be at least 12 years old."))    


    @api.depends('birth_date')
    def _compute_age(self):
        for rec in self:
            if rec.birth_date:
                today = fields.Date.today()
                rec.age = today.year - rec.birth_date.year - ((today.month, today.day) < (rec.birth_date.month, rec.birth_date.day))
            else:
                rec.age = 0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('membership_ID', _('New')) == _('New'):
                vals['membership_ID'] = self.env['ir.sequence'].next_by_code('gym.member.sequence') or _('New')
        return super(GymMember, self).create(vals_list)

    def action_activate(self):
        for rec in self:
            rec.state = 'active'