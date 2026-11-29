import { Component, onWillStart, proxy, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_plugin";

export class SchoolDashboard extends Component {
    static template = "school_management.SchoolDashboard";
    props = useProps({
        ...standardActionServiceProps,
    });

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = proxy({
            loading: true,
            selectedYear: "",
            data: null,
        });
        onWillStart(() => this.loadData());
    }

    async loadData() {
        this.state.loading = true;
        try {
            this.state.data = await this.orm.call(
                "school.student",
                "get_dashboard_data",
                [this.state.selectedYear || false]
            );
        } finally {
            this.state.loading = false;
        }
    }

    async onYearChange(ev) {
        this.state.selectedYear = ev.target.value;
        await this.loadData();
    }

    async refreshData() {
        await this.loadData();
    }

    formatCurrency(amount) {
        return Number(amount || 0).toLocaleString(undefined, {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
        });
    }

    openStudents(stateFilter = null) {
        const domain = [];
        if (stateFilter) {
            domain.push(["state", "=", stateFilter]);
        }
        if (this.state.selectedYear) {
            domain.push(["academic_year", "=", this.state.selectedYear]);
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Students",
            res_model: "school.student",
            views: [
                [false, "list"],
                [false, "kanban"],
                [false, "form"],
            ],
            domain,
        });
    }

    openAdmissions(stateFilter = null) {
        const domain = [];
        if (stateFilter) {
            domain.push(["state", "=", stateFilter]);
        }
        if (this.state.selectedYear) {
            domain.push(["academic_year", "=", this.state.selectedYear]);
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Admissions",
            res_model: "school.admission",
            views: [
                [false, "list"],
                [false, "kanban"],
                [false, "form"],
            ],
            domain,
        });
    }

    openClassrooms() {
        const domain = this.state.selectedYear
            ? [["academic_year", "=", this.state.selectedYear]]
            : [];
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Classrooms",
            res_model: "school.classroom",
            views: [
                [false, "list"],
                [false, "form"],
            ],
            domain,
        });
    }

    openTeachers() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Teachers",
            res_model: "school.teacher",
            views: [
                [false, "list"],
                [false, "form"],
            ],
        });
    }

    openSubjects() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Subjects",
            res_model: "school.subject",
            views: [
                [false, "list"],
                [false, "form"],
            ],
        });
    }

    openRecord(resModel, resId) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: resModel,
            res_id: resId,
            views: [[false, "form"]],
            target: "current",
        });
    }

    createRecord(resModel, title) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: title,
            res_model: resModel,
            views: [[false, "form"]],
            target: "current",
        });
    }
}

registry.category("actions").add("school_management.dashboard", SchoolDashboard);
