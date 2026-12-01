# -*- coding: utf-8 -*-
from odoo import api, models


class ContactsDashboard(models.Model):
    _inherit = 'res.partner'

    @api.model
    def get_contacts_dashboard_data(self, contact_type=None):
        """Return aggregated Contacts Pro KPIs, lifecycle, geographic, and interaction metrics."""
        Interaction = self.env['contact.interaction']

        selected_type = contact_type or ''
        partner_domain = [('contact_type', '=', selected_type)] if selected_type else []
        interaction_domain = [('partner_id.contact_type', '=', selected_type)] if selected_type else []

        partners = self.search(partner_domain)
        interactions = Interaction.search(interaction_domain)

        total_contacts = len(partners)
        companies_count = len(partners.filtered(lambda p: p.is_company))
        individuals_count = total_contacts - companies_count
        vip_count = len(partners.filtered(lambda p: p.contact_tier in ('vip', 'gold')))

        total_interactions = len(interactions)
        followup_count = len(interactions.filtered(lambda i: i.outcome == 'follow_up'))

        avg_completeness = (
            round(sum(partners.mapped('profile_completeness')) / total_contacts, 1)
            if total_contacts else 0.0
        )

        new_count = len(partners.filtered(lambda p: p.lifecycle_stage == 'new'))
        active_count = len(partners.filtered(lambda p: p.lifecycle_stage == 'active'))
        inactive_count = len(partners.filtered(lambda p: p.lifecycle_stage == 'inactive'))
        blacklisted_count = len(partners.filtered(lambda p: p.lifecycle_stage == 'blacklisted'))
        active_rate = round((active_count / total_contacts) * 100.0, 1) if total_contacts else 0.0

        # Top countries
        country_map = {}
        for partner in partners:
            if partner.country_id:
                cid = partner.country_id.id
                if cid not in country_map:
                    country_map[cid] = {'id': cid, 'name': partner.country_id.name, 'count': 0}
                country_map[cid]['count'] += 1
        top_countries = sorted(country_map.values(), key=lambda c: c['count'], reverse=True)[:6]
        for row in top_countries:
            row['percent'] = round((row['count'] / total_contacts) * 100.0, 1) if total_contacts else 0.0

        type_defs = [
            ('customer', 'Customer', 'type-customer'),
            ('vendor', 'Vendor', 'type-vendor'),
            ('partner', 'Partner', 'type-partner'),
            ('lead', 'Prospect / Lead', 'type-lead'),
            ('other', 'Other', 'type-other'),
        ]
        type_breakdown = []
        for key, label, color_cls in type_defs:
            cnt = len(partners.filtered(lambda p, k=key: p.contact_type == k))
            type_breakdown.append({
                'key': key,
                'label': label,
                'count': cnt,
                'percent': round((cnt / total_contacts) * 100.0, 1) if total_contacts else 0.0,
                'color_class': color_cls,
            })

        tier_defs = [
            ('vip', 'VIP', 'tier-vip'),
            ('gold', 'Gold', 'tier-gold'),
            ('silver', 'Silver', 'tier-silver'),
            ('standard', 'Standard', 'tier-standard'),
        ]
        tier_breakdown = []
        for key, label, color_cls in tier_defs:
            cnt = len(partners.filtered(lambda p, k=key: p.contact_tier == k))
            tier_breakdown.append({
                'key': key,
                'label': label,
                'count': cnt,
                'percent': round((cnt / total_contacts) * 100.0, 1) if total_contacts else 0.0,
                'color_class': color_cls,
            })

        tier_labels = dict(self._fields['contact_tier'].selection)
        stage_labels = dict(self._fields['lifecycle_stage'].selection)
        recent_contacts = [
            {
                'id': p.id,
                'contact_code': p.contact_code or '-',
                'name': p.name or p.display_name,
                'is_company': p.is_company,
                'email': p.email or '-',
                'country_name': p.country_id.name or '-',
                'contact_tier': p.contact_tier or 'standard',
                'tier_label': tier_labels.get(p.contact_tier, 'Standard'),
                'lifecycle_stage': p.lifecycle_stage or 'active',
                'stage_label': stage_labels.get(p.lifecycle_stage, 'Active'),
                'profile_completeness': p.profile_completeness,
            }
            for p in self.search(partner_domain, order='id desc', limit=6)
        ]

        channel_labels = dict(Interaction._fields['channel'].selection)
        outcome_labels = dict(Interaction._fields['outcome'].selection)
        recent_interactions = [
            {
                'id': it.id,
                'name': it.name,
                'partner_id': it.partner_id.id,
                'partner_name': it.partner_id.name or '',
                'channel': it.channel,
                'channel_label': channel_labels.get(it.channel, it.channel),
                'outcome': it.outcome or 'neutral',
                'outcome_label': outcome_labels.get(it.outcome, 'Neutral'),
                'interaction_date': str(it.interaction_date or '')[:16],
            }
            for it in Interaction.search(interaction_domain, order='interaction_date desc, id desc', limit=6)
        ]

        return {
            'selected_type': selected_type,
            'kpis': {
                'total_contacts': total_contacts,
                'companies_count': companies_count,
                'individuals_count': individuals_count,
                'vip_count': vip_count,
                'total_interactions': total_interactions,
                'followup_count': followup_count,
                'avg_completeness': avg_completeness,
                'active_count': active_count,
            },
            'lifecycle': {
                'new': new_count,
                'active': active_count,
                'inactive': inactive_count,
                'blacklisted': blacklisted_count,
                'active_rate': active_rate,
            },
            'top_countries': top_countries,
            'type_breakdown': type_breakdown,
            'tier_breakdown': tier_breakdown,
            'recent_contacts': recent_contacts,
            'recent_interactions': recent_interactions,
        }
