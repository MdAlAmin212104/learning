import { Component, onWillStart, proxy, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_plugin";

export class ContactsDashboard extends Component {
    static template = "contacts_pro.ContactsDashboard";
    props = useProps({
        ...standardActionServiceProps,
    });

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = proxy({
            loading: true,
            selectedType: "",
            data: null,
        });
        onWillStart(() => this.loadData());
    }

    async loadData() {
        this.state.loading = true;
        try {
            this.state.data = await this.orm.call(
                "res.partner",
                "get_contacts_dashboard_data",
                [this.state.selectedType || false]
            );
        } finally {
            this.state.loading = false;
        }
    }

    async onTypeChange(ev) {
        this.state.selectedType = ev.target.value;
        await this.loadData();
    }

    async refreshData() {
        await this.loadData();
    }

    openContacts(extraDomain = []) {
        const domain = [...extraDomain];
        if (this.state.selectedType) {
            domain.push(["contact_type", "=", this.state.selectedType]);
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Contacts",
            res_model: "res.partner",
            views: [
                [false, "list"],
                [false, "kanban"],
                [false, "form"],
            ],
            domain,
        });
    }

    openInteractions(outcomeFilter = null) {
        const domain = [];
        if (outcomeFilter) {
            domain.push(["outcome", "=", outcomeFilter]);
        }
        if (this.state.selectedType) {
            domain.push(["partner_id.contact_type", "=", this.state.selectedType]);
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Interaction Logs",
            res_model: "contact.interaction",
            views: [
                [false, "list"],
                [false, "form"],
            ],
            domain,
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

    createContact() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "New Contact",
            res_model: "res.partner",
            views: [[false, "form"]],
            target: "current",
        });
    }

    openLogInteraction() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Log Interaction",
            res_model: "contact.log.interaction.wizard",
            views: [[false, "form"]],
            target: "new",
        });
    }
}

registry.category("actions").add("contacts_pro.dashboard", ContactsDashboard);
