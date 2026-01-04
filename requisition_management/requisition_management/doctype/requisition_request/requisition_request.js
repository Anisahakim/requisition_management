frappe.ui.form.on('Requisition Request', {
	refresh: function (frm) {

		frm.set_df_property('rejection_remarks', 'read_only', 1);


		if (!frappe.user.has_role('System Manager') && frm.doc.owner !== frappe.session.user) {
			frm.disable_form();
		}

		const actions = {
			"Pending Branch Manager Approval": [
				{ label: "Reject", newState: "Rejected", field: "rejection_remarks" },
			],
			"Pending Finance Manager Approval": [
				{ label: "Reject", newState: "Rejected", field: "rejection_remarks" },
			]
		};

		if (actions[frm.doc.status]) {
			actions[frm.doc.status].forEach(action => {
				handleAction(frm, action.label, frm.doc.status, action.newState, action.field);
			});
		}
	},
});

function handleAction(frm, buttonLabel, requiredState, newState, field) {
	setTimeout(() => {
		frm.page.wrapper.find(`.dropdown-item:contains('${buttonLabel}')`).off('click').on('click', function (e) {
			e.preventDefault();

			if (frm.doc.status === requiredState) {
				frappe.prompt(
					{
						fieldname: 'reason',
						fieldtype: 'Small Text',
						label: buttonLabel + ' Reason',
						reqd: 1
					},
					function (values) {
						saveAndUpdateState(frm, values.reason, newState, field);
					},
					buttonLabel + ' Reason',
					'Submit'
				);
			}
		});
	}, 500);
}

function saveAndUpdateState(frm, reason, newState, field) {
	frappe.db.set_value(frm.doctype, frm.doc.name, field, reason).then(response => {
		if (!response.exc) {
			updateWorkflowState(frm, newState);
		}
	});
}

function updateWorkflowState(frm, newState) {
	frappe.db.set_value(frm.doctype, frm.doc.name, "status", newState).then(response => {
		if (!response.exc) {
			frm.reload_doc();
		}
	});
}
