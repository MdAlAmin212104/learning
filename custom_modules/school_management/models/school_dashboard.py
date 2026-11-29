# -*- coding: utf-8 -*-
from odoo import api, models


class SchoolDashboard(models.Model):
    _inherit = 'school.student'

    @api.model
    def get_dashboard_data(self, academic_year=None):
        """Return aggregated KPIs, pipeline metrics, breakdowns, and recent activity."""
        Classroom = self.env['school.classroom']
        Teacher = self.env['school.teacher']
        Subject = self.env['school.subject']
        Admission = self.env['school.admission']

        classroom_years = set(Classroom.search([('academic_year', '!=', False)]).mapped('academic_year'))
        admission_years = set(Admission.search([('academic_year', '!=', False)]).mapped('academic_year'))
        academic_years = sorted(classroom_years | admission_years, reverse=True)

        selected_year = academic_year or ''
        student_domain = [('academic_year', '=', selected_year)] if selected_year else []
        classroom_domain = [('academic_year', '=', selected_year)] if selected_year else []
        admission_domain = [('academic_year', '=', selected_year)] if selected_year else []

        students = self.search(student_domain)
        classrooms = Classroom.search(classroom_domain)
        admissions = Admission.search(admission_domain)

        total_students = len(students)
        enrolled_students = students.filtered(lambda s: s.state == 'enrolled')
        draft_students = students.filtered(lambda s: s.state == 'draft')
        graduated_students = students.filtered(lambda s: s.state == 'graduated')
        cancelled_students = students.filtered(lambda s: s.state == 'cancelled')

        enrolled_count = len(enrolled_students)
        draft_count = len(draft_students)
        graduated_count = len(graduated_students)
        cancelled_count = len(cancelled_students)

        enrolled_rate = round((enrolled_count / total_students) * 100.0, 1) if total_students else 0.0

        is_manager = self.env.user.has_group('school_management.group_school_manager')
        total_teachers = Teacher.search_count([])
        total_classrooms = len(classrooms)
        total_subjects = Subject.search_count([]) if is_manager else 0

        total_capacity = sum(classrooms.mapped('capacity'))
        total_occupied = sum(classrooms.mapped('student_count'))
        overall_occupancy = round((total_occupied / total_capacity) * 100.0, 1) if total_capacity else 0.0
        expected_monthly_tuition = round(sum(enrolled_students.mapped('tuition_fee')), 2)

        adm_total = len(admissions)
        adm_draft = len(admissions.filtered(lambda a: a.state == 'draft'))
        adm_submitted = len(admissions.filtered(lambda a: a.state == 'submitted'))
        adm_approved = len(admissions.filtered(lambda a: a.state == 'approved'))
        adm_rejected = len(admissions.filtered(lambda a: a.state == 'rejected'))
        decided = adm_approved + adm_rejected
        approval_rate = round((adm_approved / decided) * 100.0, 1) if decided else (
            round((adm_approved / adm_total) * 100.0, 1) if adm_total else 0.0
        )

        classroom_rows = []
        for cls in classrooms:
            rate = round(cls.occupancy_rate, 1)
            level = 'high' if rate >= 90 else ('medium' if rate >= 75 else 'normal')
            classroom_rows.append({
                'id': cls.id,
                'name': cls.name,
                'code': cls.code,
                'academic_year': cls.academic_year or '',
                'teacher_name': cls.teacher_id.name or 'Unassigned',
                'student_count': cls.student_count,
                'capacity': cls.capacity,
                'occupancy_rate': rate,
                'bar_width': min(rate, 100.0),
                'level': level,
            })
        classroom_rows.sort(key=lambda r: r['occupancy_rate'], reverse=True)
        classroom_rows = classroom_rows[:8]

        status_defs = [
            ('enrolled', 'Enrolled', enrolled_count, 'status-enrolled'),
            ('draft', 'Draft', draft_count, 'status-draft'),
            ('graduated', 'Graduated', graduated_count, 'status-graduated'),
            ('cancelled', 'Cancelled', cancelled_count, 'status-cancelled'),
        ]
        student_status_breakdown = [
            {
                'key': key,
                'label': label,
                'count': count,
                'percent': round((count / total_students) * 100.0, 1) if total_students else 0.0,
                'color_class': color_cls,
            }
            for key, label, count, color_cls in status_defs
        ]

        gender_defs = [
            ('male', 'Male', len(students.filtered(lambda s: s.gender == 'male')), 'gender-male'),
            ('female', 'Female', len(students.filtered(lambda s: s.gender == 'female')), 'gender-female'),
            ('other', 'Other', len(students.filtered(lambda s: s.gender == 'other')), 'gender-other'),
        ]
        gender_breakdown = [
            {
                'key': key,
                'label': label,
                'count': count,
                'percent': round((count / total_students) * 100.0, 1) if total_students else 0.0,
                'color_class': color_cls,
            }
            for key, label, count, color_cls in gender_defs
        ]

        adm_state_labels = dict(Admission._fields['state'].selection)
        recent_admissions = [
            {
                'id': adm.id,
                'application_number': adm.application_number,
                'applicant_name': adm.applicant_name,
                'classroom_name': adm.classroom_id.name or '',
                'application_date': str(adm.application_date or ''),
                'state': adm.state,
                'state_label': adm_state_labels.get(adm.state, adm.state),
            }
            for adm in Admission.search(admission_domain, order='application_date desc, id desc', limit=5)
        ]

        stu_state_labels = dict(self._fields['state'].selection)
        recent_students = [
            {
                'id': stu.id,
                'student_code': stu.student_code,
                'name': stu.name,
                'classroom_name': stu.classroom_id.name or 'Unassigned',
                'tuition_fee': round(stu.tuition_fee, 2),
                'state': stu.state,
                'state_label': stu_state_labels.get(stu.state, stu.state),
            }
            for stu in self.search(student_domain, order='id desc', limit=5)
        ]

        return {
            'is_manager': self.env.user.has_group('school_management.group_school_manager'),
            'academic_years': academic_years,
            'selected_year': selected_year,
            'kpis': {
                'total_students': total_students,
                'enrolled_students': enrolled_count,
                'draft_students': draft_count,
                'graduated_students': graduated_count,
                'cancelled_students': cancelled_count,
                'enrolled_rate': enrolled_rate,
                'total_teachers': total_teachers,
                'total_classrooms': total_classrooms,
                'total_subjects': total_subjects,
                'total_capacity': total_capacity,
                'overall_occupancy': overall_occupancy,
                'expected_monthly_tuition': expected_monthly_tuition,
            },
            'admissions': {
                'total': adm_total,
                'draft': adm_draft,
                'submitted': adm_submitted,
                'approved': adm_approved,
                'rejected': adm_rejected,
                'approval_rate': approval_rate,
            },
            'classrooms': classroom_rows,
            'student_status_breakdown': student_status_breakdown,
            'gender_breakdown': gender_breakdown,
            'recent_admissions': recent_admissions,
            'recent_students': recent_students,
        }
