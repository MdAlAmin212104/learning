# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SchoolStudent(models.Model):
    _name = 'school.student'
    _description = 'School Student'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'avatar.mixin']
    _order = 'student_code desc, id desc'

    student_code = fields.Char(
        string='Student ID',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
    )
    name = fields.Char(string='Full Name', required=True, tracking=True)
    gender = fields.Selection(
        [
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
        ],
        string='Gender',
        default='male',
        tracking=True,
    )
    birth_date = fields.Date(string='Date of Birth', tracking=True)
    age = fields.Integer(string='Age', compute='_compute_age', store=True)
    admission_date = fields.Date(
        string='Admission Date',
        default=fields.Date.context_today,
        tracking=True,
    )
    email = fields.Char(string='Email')
    phone = fields.Char(string='Phone')
    guardian_name = fields.Char(string='Guardian Name', tracking=True)
    guardian_phone = fields.Char(string='Guardian Phone')
    address = fields.Text(string='Address')

    classroom_id = fields.Many2one(
        'school.classroom',
        string='Classroom',
        tracking=True,
    )
    teacher_id = fields.Many2one(
        'school.teacher',
        string='Class Teacher',
        related='classroom_id.teacher_id',
        store=True,
        readonly=True,
    )
    academic_year = fields.Char(
        string='Academic Year',
        related='classroom_id.academic_year',
        store=True,
        readonly=True,
    )
    admission_id = fields.Many2one(
        'school.admission',
        string='Admission Application',
        readonly=True,
        copy=False,
        tracking=True,
    )
    user_id = fields.Many2one(
        'res.users',
        string='Student Login Account',
        copy=False,
        tracking=True,
        help='Portal user account linked to this student for individual login.',
    )
    subject_ids = fields.Many2many(
        'school.subject',
        string='Enrolled Subjects',
        groups='school_management.group_school_manager,base.group_portal',
    )
    tuition_fee = fields.Float(
        string='Monthly Tuition Fee',
        default=0.0,
        tracking=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('enrolled', 'Enrolled'),
            ('graduated', 'Graduated'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True,
    )
    active = fields.Boolean(default=True)
    notes = fields.Html(string='Notes')

    _student_code_unique = models.Constraint(
        'unique(student_code)',
        'Student ID must be unique!',
    )
    _user_id_unique = models.Constraint(
        'unique(user_id)',
        'This login account is already linked to another student!',
    )

    @api.depends('birth_date')
    def _compute_age(self):
        today = fields.Date.today()
        for student in self:
            if student.birth_date:
                born = student.birth_date
                student.age = today.year - born.year - (
                    (today.month, today.day) < (born.month, born.day)
                )
            else:
                student.age = 0

    @api.onchange('classroom_id')
    def _onchange_classroom_id(self):
        if self.classroom_id:
            self.tuition_fee = self.classroom_id.tuition_fee
            if self.env.user.has_group('school_management.group_school_manager'):
                self.subject_ids = self.classroom_id.subject_ids

    @api.constrains('birth_date')
    def _check_birth_date(self):
        today = fields.Date.today()
        for student in self:
            if student.birth_date and student.birth_date > today:
                raise ValidationError(_('Date of Birth cannot be in the future.'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('student_code') or vals.get('student_code') == _('New'):
                vals['student_code'] = self.env['ir.sequence'].next_by_code('school.student') or _('New')
        return super().create(vals_list)

    def unlink(self):
        if any(student.state == 'enrolled' for student in self):
            raise UserError(_('You cannot delete an enrolled student. Cancel or graduate the student first.'))
        return super().unlink()

    def action_enroll(self):
        for student in self:
            if student.classroom_id:
                enrolled_count = self.search_count([
                    ('classroom_id', '=', student.classroom_id.id),
                    ('state', '=', 'enrolled'),
                    ('id', '!=', student.id),
                ])
                if enrolled_count >= student.classroom_id.capacity:
                    raise UserError(_(
                        'Classroom "%s" has reached its maximum capacity (%s).',
                        student.classroom_id.name,
                        student.classroom_id.capacity,
                    ))
            student.state = 'enrolled'

    def action_graduate(self):
        self.write({'state': 'graduated'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_open_enroll_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Enroll Student'),
            'res_model': 'school.student.enroll.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_student_id': self.id,
                'default_classroom_id': self.classroom_id.id,
            },
        }

    def action_open_portal_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Create Student Login'),
            'res_model': 'school.student.portal.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_student_id': self.id,
                'default_login': self.email or '',
            },
        }

    def action_view_admission(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Admission Application'),
            'res_model': 'school.admission',
            'view_mode': 'form',
            'res_id': self.admission_id.id,
        }
