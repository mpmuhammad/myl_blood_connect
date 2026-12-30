import { call } from "frappe-ui";
import { reactive } from "vue";

// Blood groups and units, shared by both pages and fetched once.
export const options = reactive({
	bloodGroups: [],
	units: [],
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
		loaded = true;
	} catch {
		options.error = true;
	} finally {
		options.loading = false;
	}
}
