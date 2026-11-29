# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolClassroom(models.Model):
    _name = 'school.classroom'
    _description = 'School Classroom'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(string='Classroom Name', required=True, tracking=True)
    code = fields.Char(string='Classroom Code', required=True, tracking=True)
    academic_year = fields.Char(string='Academic Year', default='2026')
    capacity = fields.Integer(string='Capacity', default=30, required=True)
    tuition_fee = fields.Float(
        string='Monthly Tuition Fee',
        default=500.0,
        help='Default monthly tuition fee for students in this class',
    )
    teacher_id = fields.Many2one(
        'school.teacher',
        string='Class Teacher',
        tracking=True,
    )
    subject_ids = fields.Many2many(
        'school.subject',
        string='Subjects',
        groups='school_management.group_school_manager',
    )
    student_ids = fields.One2many(
        'school.student',
        'classroom_id',
        string='Students',
    )
    student_count = fields.Integer(
        string='Student Count',
        compute='_compute_student_stats',
        store=True,
    )
    occupancy_rate = fields.Float(
        string='Occupancy (%)',
        compute='_compute_student_stats',
    )
    active = fields.Boolean(default=True)

    _code_unique = models.Constraint(
        'unique(code)',
        'Classroom code must be unique!',
    )

    @api.depends('student_ids.state', 'capacity')
    def _compute_student_stats(self):
        for classroom in self:
            active_students = classroom.student_ids.filtered(lambda s: s.state != 'cancelled')
            classroom.student_count = len(active_students)
            classroom.occupancy_rate = (
                (classroom.student_count / classroom.capacity) * 100.0
                if classroom.capacity > 0
                else 0.0
            )

    @api.constrains('capacity')
    def _check_capacity(self):
        for classroom in self:
            if classroom.capacity <= 0:
                raise ValidationError(_('Classroom capacity must be greater than zero.'))

    def action_view_students(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Students'),
            'res_model': 'school.student',
            'view_mode': 'list,kanban,form',
            'domain': [('classroom_id', '=', self.id)],
            'context': {'default_classroom_id': self.id},
        }
