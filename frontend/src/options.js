import { call } from "frappe-ui";
import { reactive } from "vue";

// Choices for the forms, shared by every page and fetched once.
export const options = reactive({
	bloodGroups: [],
	units: [],
	priorities: [],
	today: "",
	loading: false,
	error: false,
});

let loaded = false;

export async function loadOptions() {
	if (loaded || options.loading) return;
	options.loading = true;
	options.error = false;
	try {
		const data = await call("myl_blood_connect.api.get_options");
		options.bloodGroups = data.blood_groups;
		options.units = data.units;
		options.priorities = data.priorities;
		options.today = data.today;
		loaded = true;
	} catch {
		options.error = true;
	} finally {
		options.loading = false;
	}
}
