# -*- coding: utf-8 -*-
from markupsafe import escape

from odoo import http
from odoo.http import request


class SchoolController(http.Controller):

    @http.route('/school/students', type='http', auth='user', website=False)
    def list_students_html(self, **kwargs):
        if not request.env.user.has_group('school_management.group_school_user'):
            return request.redirect('/my/student')
        students = request.env['school.student'].search([('state', '=', 'enrolled')])
        rows = ''.join(
            f'<tr>'
            f'<td>{escape(s.student_code)}</td>'
            f'<td>{escape(s.name)}</td>'
            f'<td>{escape(s.classroom_id.name or "")}</td>'
            f'<td>{escape(s.state)}</td>'
            f'</tr>'
            for s in students
        )
        html = f"""
        <html>
            <head><title>Enrolled Students</title></head>
            <body style="font-family: sans-serif; margin: 24px;">
                <h2>Enrolled Students</h2>
                <table border="1" cellpadding="8" cellspacing="0">
                    <thead>
                        <tr><th>Student ID</th><th>Name</th><th>Classroom</th><th>Status</th></tr>
                    </thead>
                    <tbody>{rows or '<tr><td colspan="4">No enrolled students found.</td></tr>'}</tbody>
                </table>
            </body>
        </html>
        """
        return request.make_response(html, headers=[('Content-Type', 'text/html; charset=utf-8')])

    @http.route('/school/api/students', type='http', auth='user', methods=['GET'], website=False)
    def list_students_json(self, **kwargs):
        if not request.env.user.has_group('school_management.group_school_user'):
            return request.make_json_response({'error': 'Access denied'}, status=403)
        students = request.env['school.student'].search([])
        payload = [
            {
                'id': s.id,
                'student_code': s.student_code,
                'name': s.name,
                'classroom': s.classroom_id.name or None,
                'state': s.state,
            }
            for s in students
        ]
        return request.make_json_response({'count': len(payload), 'students': payload})
