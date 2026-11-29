# -*- coding: utf-8 -*-
from odoo import _, api, fields, models


class SchoolTeacher(models.Model):
    _name = 'school.teacher'
    _description = 'School Teacher'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(string='Full Name', required=True, tracking=True)
    employee_code = fields.Char(string='Teacher Code', tracking=True, copy=False)
    email = fields.Char(string='Email')
    phone = fields.Char(string='Phone')
    specialization = fields.Char(string='Specialization')
    hire_date = fields.Date(string='Hire Date', default=fields.Date.context_today)
    image_1920 = fields.Image(string='Photo', max_width=1920, max_height=1920)
    active = fields.Boolean(default=True)

    subject_ids = fields.Many2many(
        'school.subject',
        string='Subjects Taught',
        groups='school_management.group_school_manager',
    )
    classroom_ids = fields.One2many(
        'school.classroom',
        'teacher_id',
        string='Assigned Classrooms',
    )
    classroom_count = fields.Integer(
        string='Classroom Count',
        compute='_compute_classroom_count',
    )
    notes = fields.Text(string='Notes')

    _employee_code_unique = models.Constraint(
        'unique(employee_code)',
        'Teacher code must be unique!',
    )

    @api.depends('classroom_ids')
    def _compute_classroom_count(self):
        for teacher in self:
            teacher.classroom_count = len(teacher.classroom_ids)

    def action_view_classrooms(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Classrooms'),
            'res_model': 'school.classroom',
            'view_mode': 'list,form',
            'domain': [('teacher_id', '=', self.id)],
            'context': {'default_teacher_id': self.id},
        }
