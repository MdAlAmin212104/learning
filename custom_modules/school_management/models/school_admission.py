# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class SchoolAdmission(models.Model):
    _name = 'school.admission'
    _description = 'Student Admission Application'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'avatar.mixin']
    _order = 'application_date desc, id desc'
    _avatar_name_field = 'applicant_name'

    application_number = fields.Char(
        string='Application Number',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
    )
    applicant_name = fields.Char(string='Applicant Name', required=True, tracking=True)
    gender = fields.Selection(
        [
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
        ],
        string='Gender',
        default='male',
        required=True,
        tracking=True,
    )
    birth_date = fields.Date(string='Date of Birth', required=True, tracking=True)
    age = fields.Integer(string='Age', compute='_compute_age', store=True)
    email = fields.Char(string='Email', tracking=True)
    phone = fields.Char(string='Phone')
    address = fields.Text(string='Address')

    guardian_name = fields.Char(string='Guardian Name', required=True, tracking=True)
    guardian_phone = fields.Char(string='Guardian Phone', required=True)
    previous_school = fields.Char(string='Previous School')

    academic_year = fields.Char(
        string='Academic Year',
        required=True,
        default='2026',
        tracking=True,
    )
    application_date = fields.Date(
        string='Application Date',
        default=fields.Date.context_today,
        required=True,
        tracking=True,
    )
    classroom_id = fields.Many2one(
        'school.classroom',
        string='Applied Classroom',
        required=True,
        tracking=True,
    )
    subject_ids = fields.Many2many(
        'school.subject',
        string='Subjects',
        groups='school_management.group_school_manager',
    )
    tuition_fee = fields.Float(
        string='Monthly Tuition Fee',
        default=0.0,
        tracking=True,
    )

    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('submitted', 'Submitted'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        string='Status',
        default='draft',
        required=True,
        copy=False,
        tracking=True,
    )
    student_id = fields.Many2one(
        'school.student',
        string='Created Student',
        readonly=True,
        copy=False,
        tracking=True,
    )
    approved_by_id = fields.Many2one(
        'res.users',
        string='Reviewed By',
        readonly=True,
        copy=False,
    )
    approval_date = fields.Date(string='Decision Date', readonly=True, copy=False)
    rejection_reason = fields.Text(string='Rejection Reason', tracking=True)
    notes = fields.Html(string='Notes')
    active = fields.Boolean(default=True)

    _application_number_unique = models.Constraint(
        'unique(application_number)',
        'Admission application number must be unique!',
    )

    @api.depends('application_number', 'applicant_name')
    def _compute_display_name(self):
        for rec in self:
            if rec.applicant_name:
                rec.display_name = f"[{rec.application_number}] {rec.applicant_name}"
            else:
                rec.display_name = rec.application_number or _('New')

    @api.depends('birth_date')
    def _compute_age(self):
        today = fields.Date.today()
        for rec in self:
            if rec.birth_date:
                born = rec.birth_date
                rec.age = today.year - born.year - (
                    (today.month, today.day) < (born.month, born.day)
                )
            else:
                rec.age = 0

    @api.onchange('classroom_id')
    def _onchange_classroom_id(self):
        if self.classroom_id:
            if self.classroom_id.academic_year:
                self.academic_year = self.classroom_id.academic_year
            self.tuition_fee = self.classroom_id.tuition_fee
            if self.env.user.has_group('school_management.group_school_manager'):
                self.subject_ids = self.classroom_id.subject_ids

    @api.constrains('birth_date')
    def _check_birth_date(self):
        today = fields.Date.today()
        for rec in self:
            if rec.birth_date and rec.birth_date > today:
                raise ValidationError(_('Date of Birth cannot be in the future.'))

    @api.constrains('applicant_name', 'birth_date', 'academic_year', 'email', 'state')
    def _check_duplicate_application(self):
        for rec in self:
            if rec.state == 'rejected':
                continue
            base_domain = [
                ('id', '!=', rec.id),
                ('state', '!=', 'rejected'),
                ('active', '=', True),
                ('academic_year', '=', rec.academic_year),
            ]
            if rec.applicant_name and rec.birth_date:
                duplicate_person = self.search(base_domain + [
                    ('applicant_name', '=ilike', rec.applicant_name.strip()),
                    ('birth_date', '=', rec.birth_date),
                ], limit=1)
                if duplicate_person:
                    raise ValidationError(_(
                        'A duplicate admission application (%s) already exists for "%s" (DOB: %s) in academic year %s.',
                        duplicate_person.application_number,
                        rec.applicant_name,
                        rec.birth_date,
                        rec.academic_year,
                    ))
            if rec.email:
                duplicate_email = self.search(base_domain + [
                    ('email', '=ilike', rec.email.strip()),
                ], limit=1)
                if duplicate_email:
                    raise ValidationError(_(
                        'An admission application (%s) with email "%s" already exists for academic year %s.',
                        duplicate_email.application_number,
                        rec.email,
                        rec.academic_year,
                    ))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('application_number') or vals.get('application_number') == _('New'):
                vals['application_number'] = self.env['ir.sequence'].next_by_code('school.admission') or _('New')
        return super().create(vals_list)

    def unlink(self):
        if any(rec.state == 'approved' for rec in self):
            raise UserError(_('You cannot delete an approved admission application.'))
        return super().unlink()

    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only draft applications can be submitted.'))
            rec.state = 'submitted'
            rec.message_post(body=_('Admission application %s submitted for review.', rec.application_number))

    def action_approve(self):
        if not self.env.user.has_group('school_management.group_school_manager'):
            raise AccessError(_('Only School Management Administrators can approve admission applications.'))
        Student = self.env['school.student']
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.state != 'submitted':
                raise UserError(_('Only submitted applications can be approved.'))
            enrolled_count = Student.search_count([
                ('classroom_id', '=', rec.classroom_id.id),
                ('state', '=', 'enrolled'),
            ])
            if enrolled_count >= rec.classroom_id.capacity:
                raise UserError(_(
                    'Classroom "%s" has reached its maximum capacity (%s).',
                    rec.classroom_id.name,
                    rec.classroom_id.capacity,
                ))
            student = rec.student_id
            if not student:
                student = Student.create({
                    'name': rec.applicant_name,
                    'image_1920': rec.image_1920,
                    'gender': rec.gender,
                    'birth_date': rec.birth_date,
                    'admission_date': today,
                    'email': rec.email,
                    'phone': rec.phone,
                    'guardian_name': rec.guardian_name,
                    'guardian_phone': rec.guardian_phone,
                    'address': rec.address,
                    'classroom_id': rec.classroom_id.id,
                    'subject_ids': [(6, 0, rec.subject_ids.ids)],
                    'tuition_fee': rec.tuition_fee,
                    'state': 'enrolled',
                    'admission_id': rec.id,
                    'notes': rec.notes,
                })
            rec.write({
                'state': 'approved',
                'student_id': student.id,
                'approved_by_id': self.env.user.id,
                'approval_date': today,
                'rejection_reason': False,
            })
            rec.message_post(
                body=_(
                    'Admission approved by %s. Student record %s (%s) created and enrolled.',
                    self.env.user.name,
                    student.name,
                    student.student_code,
                )
            )

    def action_reject(self):
        if not self.env.user.has_group('school_management.group_school_manager'):
            raise AccessError(_('Only School Management Administrators can reject admission applications.'))
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.state != 'submitted':
                raise UserError(_('Only submitted applications can be rejected.'))
            if not rec.rejection_reason or not rec.rejection_reason.strip():
                raise ValidationError(_('Please provide a Rejection Reason before rejecting this application.'))
            rec.write({
                'state': 'rejected',
                'approved_by_id': self.env.user.id,
                'approval_date': today,
            })
            rec.message_post(
                body=_('Admission application rejected by %s. Reason: %s', self.env.user.name, rec.rejection_reason)
            )

    def action_reset_draft(self):
        for rec in self:
            if rec.state == 'approved':
                raise UserError(_('Approved applications cannot be reset to draft.'))
            rec.write({
                'state': 'draft',
                'approved_by_id': False,
                'approval_date': False,
            })

    def action_view_student(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Student'),
            'res_model': 'school.student',
            'view_mode': 'form',
            'res_id': self.student_id.id,
        }
