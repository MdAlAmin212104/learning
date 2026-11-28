# -*- coding: utf-8 -*-
from random import randint

from odoo import fields, models


class SchoolSubject(models.Model):
    _name = 'school.subject'
    _description = 'School Subject'
    _order = 'name'

    def _default_color(self):
        return randint(1, 11)

    name = fields.Char(string='Subject Name', required=True)
    code = fields.Char(string='Subject Code', required=True)
    credit_hours = fields.Float(string='Credit Hours', default=3.0)
    color = fields.Integer(string='Color', default=_default_color)
    active = fields.Boolean(default=True)
    description = fields.Text(string='Description')

    _code_unique = models.Constraint(
        'unique(code)',
        'Subject code must be unique!',
    )
