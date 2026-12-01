# -*- coding: utf-8 -*-
from markupsafe import escape

from odoo import fields, models


class LogInteractionWizard(models.TransientModel):
    _name = 'contact.log.interaction.wizard'
    _description = 'Log Contact Interaction Wizard'

    partner_id = fields.Many2one('res.partner', string='Contact', required=True)
    name = fields.Char(string='Subject', required=True)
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
        required=True,
    )
    next_followup_date = fields.Date(string='Next Follow-up Date')
    summary = fields.Text(string='Summary / Notes')

    def action_save_interaction(self):
        self.ensure_one()
        Interaction = self.env['contact.interaction']
        interaction = Interaction.create({
            'partner_id': self.partner_id.id,
            'name': self.name,
            'channel': self.channel,
            'outcome': self.outcome,
            'next_followup_date': self.next_followup_date,
            'summary': self.summary,
        })
        channel_label = dict(Interaction._fields['channel'].selection).get(self.channel, self.channel)
        outcome_label = dict(Interaction._fields['outcome'].selection).get(self.outcome, self.outcome)
        body = (
            f"<b>[{escape(channel_label)}] {escape(interaction.name)}</b> "
            f"(Outcome: {escape(outcome_label)})"
        )
        if self.summary:
            body += f"<br/>{escape(self.summary)}"
        self.partner_id.message_post(body=body)
        return {'type': 'ir.actions.act_window_close'}
