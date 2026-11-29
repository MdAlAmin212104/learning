# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

from odoo.addons.portal.controllers.portal import CustomerPortal


class SchoolStudentPortal(CustomerPortal):

    def _prepare_portal_layout_values(self):
        values = super()._prepare_portal_layout_values()
        values['student_profile'] = request.env['school.student'].search(
            [('user_id', '=', request.env.user.id)],
            limit=1,
        )
        return values

    @http.route(['/my/student'], type='http', auth='user', website=True)
    def portal_my_student_profile(self, **kwargs):
        values = self._prepare_portal_layout_values()
        student = values.get('student_profile')
        state_labels = dict(request.env['school.student']._fields['state'].selection)
        gender_labels = dict(request.env['school.student']._fields['gender'].selection)
        values.update({
            'student': student,
            'page_name': 'student_profile',
            'state_label': state_labels.get(student.state, '') if student else '',
            'gender_label': gender_labels.get(student.gender, '') if student else '',
        })
        return request.render('school_management.portal_my_student_profile', values)

    @http.route(['/my/student/card'], type='http', auth='user', website=True)
    def portal_my_student_card(self, **kwargs):
        student = request.env['school.student'].search(
            [('user_id', '=', request.env.user.id)],
            limit=1,
        )
        if not student:
            return request.redirect('/my/student')

        pdf_content, _ = request.env['ir.actions.report'].sudo()._render_qweb_pdf(
            'school_management.action_report_school_student_card',
            [student.id],
        )
        safe_code = (student.student_code or 'student').replace('/', '_')
        headers = [
            ('Content-Type', 'application/pdf'),
            ('Content-Length', str(len(pdf_content))),
            ('Content-Disposition', f'attachment; filename="Student_Card_{safe_code}.pdf"'),
        ]
        return request.make_response(pdf_content, headers=headers)
