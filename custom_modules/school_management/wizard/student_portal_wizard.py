# -*- coding: utf-8 -*-
from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class StudentPortalWizard(models.TransientModel):
    _name = 'school.student.portal.wizard'
    _description = 'Create Student Portal Login Wizard'

    student_id = fields.Many2one(
        'school.student',
        string='Student',
        required=True,
        readonly=True,
    )
    login = fields.Char(
        string='Login Email / Username',
        required=True,
        help='Username or email the student will use to sign in.',
    )
    password = fields.Char(
        string='Initial Password',
        required=True,
        help='Initial password for the student login account (minimum 4 characters).',
    )

    def action_create_portal_user(self):
        self.ensure_one()
        if not self.env.user.has_group('school_management.group_school_manager'):
            raise AccessError(_('Only School Management Administrators can create student login accounts.'))
        if self.student_id.user_id:
            raise UserError(_(
                'Student "%s" already has a linked login account (%s).',
                self.student_id.name,
                self.student_id.user_id.login,
            ))

        login = (self.login or '').strip()
        password = (self.password or '').strip()
        if not login:
            raise ValidationError(_('Please provide a valid login username or email.'))
        if len(password) < 4:
            raise ValidationError(_('Initial password must be at least 4 characters long.'))

        Users = self.env['res.users'].sudo().with_context(active_test=False)
        if Users.search([('login', '=ilike', login)], limit=1):
            raise ValidationError(_('A user with login "%s" already exists. Please choose another login.', login))

        portal_group = self.env.ref('base.group_portal')
        user = self.env['res.users'].sudo().with_context(no_reset_password=True).create({
            'name': self.student_id.name,
            'login': login,
            'email': self.student_id.email or login,
            'password': password,
            'group_ids': [(6, 0, [portal_group.id])],
        })

        self.student_id.write({'user_id': user.id})
        self.student_id.message_post(
            body=_('Portal login account "%s" created and linked by %s.', user.login, self.env.user.name)
        )
        return {'type': 'ir.actions.act_window_close'}
