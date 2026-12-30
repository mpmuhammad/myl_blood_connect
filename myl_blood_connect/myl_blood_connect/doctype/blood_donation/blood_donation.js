// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Blood Donation", {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Appreciation Poster"), () => show_poster(frm));
	},
});

async function show_poster(frm) {
	if (frm.is_dirty()) {
		frappe.msgprint(__("Save the donation first, so the poster shows your latest changes."));
		return;
	}
	await frappe.require("/assets/myl_blood_connect/js/donation_poster.js");

	let canvas;
	try {
		canvas = await myl_blood_connect.draw_donation_poster({
			name: frm.doc.donor_name,
			blood_group: frm.doc.blood_group,
			unit: frm.doc.unit,
			date: moment(frm.doc.donation_date).format("D MMMM YYYY"),
			photo: frm.doc.photo,
		});
	} catch {
		frappe.msgprint(
			__("The donor photo couldn't be opened. Upload a JPG or PNG photo and try again.")
		);
		return;
	}

	const dialog = new frappe.ui.Dialog({
		title: __("Appreciation Poster"),
		fields: [{ fieldname: "preview", fieldtype: "HTML" }],
		primary_action_label: __("Download"),
		primary_action() {
			canvas.toBlob((blob) => {
				const link = document.createElement("a");
				link.href = URL.createObjectURL(blob);
				link.download = `${frm.doc.donor_name} - ${frm.doc.donation_date}.png`;
				link.click();
				setTimeout(() => URL.revokeObjectURL(link.href), 1000);
			}, "image/png");
		},
	});
	$(canvas).css({ width: "100%", height: "auto", display: "block" });
	dialog.fields_dict.preview.$wrapper.append(canvas);
	dialog.show();
}
