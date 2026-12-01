# -*- coding: utf-8 -*-
from odoo import _, api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    contact_code = fields.Char(
        string='Contact ID',
        copy=False,
        readonly=True,
    )
    contact_type = fields.Selection(
        [
            ('customer', 'Customer'),
            ('vendor', 'Vendor'),
            ('partner', 'Partner'),
            ('lead', 'Prospect / Lead'),
            ('other', 'Other'),
        ],
        string='Contact Type',
        default='customer',
        tracking=True,
    )
    contact_tier = fields.Selection(
        [
            ('standard', 'Standard'),
            ('silver', 'Silver'),
            ('gold', 'Gold'),
            ('vip', 'VIP'),
        ],
        string='Tier',
        default='standard',
        tracking=True,
    )
    lifecycle_stage = fields.Selection(
        [
            ('new', 'New'),
            ('active', 'Active'),
            ('inactive', 'Inactive'),
            ('blacklisted', 'Blacklisted'),
        ],
        string='Lifecycle Stage',
        default='active',
        tracking=True,
    )
    lead_source = fields.Selection(
        [
            ('website', 'Website'),
            ('referral', 'Referral'),
            ('social', 'Social Media'),
            ('event', 'Event'),
            ('direct', 'Direct'),
        ],
        string='Source',
    )
    birthday = fields.Date(string='Birthday / Anniversary')
    linkedin_url = fields.Char(string='LinkedIn')
    twitter_url = fields.Char(string='X / Twitter')
    facebook_url = fields.Char(string='Facebook')

    interaction_ids = fields.One2many(
        'contact.interaction',
        'partner_id',
        string='Interactions',
    )
    interaction_count = fields.Integer(
        string='Interactions',
        compute='_compute_interaction_stats',
        store=True,
    )
    last_contacted_date = fields.Datetime(
        string='Last Contacted',
        compute='_compute_interaction_stats',
        store=True,
    )
    profile_completeness = fields.Integer(
        string='Profile Score (%)',
        compute='_compute_profile_completeness',
        store=True,
    )

    _contact_code_unique = models.Constraint(
        'unique(contact_code)',
        'Contact ID must be unique!',
    )

    @api.depends('interaction_ids.interaction_date')
    def _compute_interaction_stats(self):
        for partner in self:
            partner.interaction_count = len(partner.interaction_ids)
            dates = [d for d in partner.interaction_ids.mapped('interaction_date') if d]
            partner.last_contacted_date = max(dates) if dates else False

    @api.depends('name', 'email', 'phone', 'street', 'city', 'country_id', 'image_1920', 'category_id')
    def _compute_profile_completeness(self):
        tracked_fields = ('name', 'email', 'phone', 'street', 'city', 'country_id', 'image_1920', 'category_id')
        total = len(tracked_fields)
        for partner in self:
            filled = sum(1 for fname in tracked_fields if partner[fname])
            partner.profile_completeness = int(round((filled / total) * 100.0))

    @api.model_create_multi
    def create(self, vals_list):
        Sequence = self.env['ir.sequence']
        for vals in vals_list:
            if not vals.get('contact_code'):
                vals['contact_code'] = Sequence.next_by_code('contacts_pro.partner') or False
        return super().create(vals_list)

    def action_view_interactions(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Interactions'),
            'res_model': 'contact.interaction',
            'view_mode': 'list,form',
            'domain': [('partner_id', '=', self.id)],
            'context': {'default_partner_id': self.id},
        }

    def action_open_log_interaction(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Log Interaction'),
            'res_model': 'contact.log.interaction.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_partner_id': self.id},
        }

    def action_mark_vip(self):
        self.write({'contact_tier': 'vip'})

    def action_set_active(self):
        self.write({'lifecycle_stage': 'active'})

    def action_set_inactive(self):
        self.write({'lifecycle_stage': 'inactive'})
