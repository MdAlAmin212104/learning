# -*- coding: utf-8 -*-
from odoo import fields, models


class StudentEnrollWizard(models.TransientModel):
    _name = 'school.student.enroll.wizard'
    _description = 'Student Enrollment Wizard'

    student_id = fields.Many2one('school.student', string='Student', required=True)
    classroom_id = fields.Many2one('school.classroom', string='Classroom', required=True)
    admission_date = fields.Date(
        string='Admission Date',
        default=fields.Date.context_today,
        required=True,
    )
    note = fields.Text(string='Enrollment Note')

    def action_confirm_enroll(self):
        self.ensure_one()
        self.student_id.write({
            'classroom_id': self.classroom_id.id,
            'admission_date': self.admission_date,
            'tuition_fee': self.classroom_id.tuition_fee,
        })
        self.student_id.sudo().write({
            'subject_ids': [(6, 0, self.classroom_id.sudo().subject_ids.ids)],
        })
        self.student_id.action_enroll()
        if self.note:
            self.student_id.message_post(body=self.note)
        return {'type': 'ir.actions.act_window_close'}
