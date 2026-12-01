# -*- coding: utf-8 -*-
from odoo import fields, models


class ContactInteraction(models.Model):
    _name = 'contact.interaction'
    _description = 'Contact Interaction Log'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'interaction_date desc, id desc'

    name = fields.Char(string='Subject', required=True, tracking=True)
    partner_id = fields.Many2one(
        'res.partner',
        string='Contact',
        required=True,
        ondelete='cascade',
        tracking=True,
    )
    channel = fields.Selection(
        [
            ('call', 'Phone Call'),
            ('email', 'Email'),
            ('meeting', 'Meeting'),
            ('whatsapp', 'WhatsApp / Chat'),
            ('note', 'Internal Note'),
        ],
        string='Channel',
        default='call',
        required=True,
        tracking=True,
    )
    interaction_date = fields.Datetime(
        string='Date & Time',
        default=fields.Datetime.now,
        required=True,
        tracking=True,
    )
    user_id = fields.Many2one(
        'res.users',
        string='Handled By',
        default=lambda self: self.env.user,
        required=True,
    )
    outcome = fields.Selection(
        [
            ('positive', 'Positive'),
            ('neutral', 'Neutral'),
            ('follow_up', 'Follow-up Needed'),
            ('issue', 'Issue / Escalation'),
        ],
        string='Outcome',
        default='neutral',
        tracking=True,
    )
    next_followup_date = fields.Date(string='Next Follow-up Date', tracking=True)
    summary = fields.Text(string='Summary / Notes')
