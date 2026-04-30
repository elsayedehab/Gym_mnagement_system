from odoo import fields, models, api, _
from dateutil.relativedelta import relativedelta

class GymSubscription(models.Model):
    _name = "gym.subscription"
    _description = "Gym Subscription"
    _inherit = ['mail.thread', 'mail.activity.mixin']


    invoice_id=fields.Many2one('account.move',string="Related Invoice", readonly=True)
    member_id = fields.Many2one('gym.member', string="Member Name", required=True, tracking=True)
    start_date = fields.Date(string="Start Date", required=True, default=fields.Date.today())
    
    duration = fields.Selection([
        ('1', '1 Month'),
        ('3', '3 Months'),
        ('6', '6 Months'),
        ('12', '12 Months'),
    ], default="1", required=True, string="Duration")
    
    price = fields.Float(string="Price", compute="_compute_price", store=True, readonly=True)
    end_date = fields.Date(string="End Date", compute="_compute_end_date", store=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired')
    ], string="Status", default='draft', tracking=True)

    payment_status=fields.Selection([        
        ('paid','Paid'),
        ('not_paid','Not_Paid'),       
    ],string='Payment Status', compute='_compute_payment_state', readonly=True,store=True)

    @api.depends('invoice_id.payment_state')
    def _compute_payment_state(self):
        for rec in self:
            if rec.invoice_id and rec.invoice_id.payment_state in ['paid', 'in_payment']:
                rec.payment_status = 'paid'
            else:
                rec.payment_status = 'not_paid'   

    def action_create_invoice(self):
        for rec in self:
            if not rec.invoice_id:
                if not rec.member_id.partner_id:
                    continue 
                
                invoice = self.env['account.move'].create({
                    'move_type': 'out_invoice',
                    'partner_id': rec.member_id.partner_id.id,
                    'invoice_date': fields.Date.today(),
                    'invoice_line_ids': [(0, 0, {
                        'name': _('Gym Subscription: %s months') % rec.duration,
                        'quantity': 1,
                        'price_unit': rec.price,
                    })],
                })
                rec.invoice_id = invoice


    @api.depends('duration')
    def _compute_price(self):
        prices_map = {
            '1': 300.0,
            '3': 800.0,
            '6': 1500.0,
            '12': 2500.0,
        }
        for rec in self:
            rec.price = prices_map.get(rec.duration, 0.0)

    @api.depends('start_date', 'duration')
    def _compute_end_date(self):
        for rec in self:
            if rec.start_date and rec.duration:
                rec.end_date = rec.start_date + relativedelta(months=int(rec.duration))
            else:
                rec.end_date = False

    def _check_subscription_expiry(self):
        expired_subscriptions = self.env['gym.subscription'].search([
            ('state', '=', 'active'),
            ('end_date', '<', fields.Date.today())
        ])
        if expired_subscriptions:
            expired_subscriptions.write({'state': 'expired'})

    def action_confirm(self):
        for rec in self:
            if rec.state == 'draft':
                rec.state = 'active'

    def action_draft(self):
        for rec in self:
            rec.state = 'draft'