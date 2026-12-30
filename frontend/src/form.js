import { nextTick, reactive, watch } from "vue";

// Mirrors clean_phone() in utils.py, which has the final say.
export function isPhone(value) {
	return /^\+?\d{10,15}$/.test(value.replace(/[\s().-]/g, ""));
}

export const phoneMessage = "Enter a phone number with at least 10 digits";

/** The text to show when saving fails. `fallback` is for errors the visitor can't fix. */
export function errorText(e, fallback) {
	if (e.status === 429) return "Too many tries at once. Wait a minute and try again.";
	if ([404, 409, 417].includes(e.status) && e.messages?.length) return e.messages[0];
	return fallback;
}

/**
 * State and checks shared by the public forms.
 * `required` maps each required field to its message, in page order.
 */
export function useForm({ empty, required, phones }) {
	const form = reactive(empty());
	const errors = reactive({});

	// Clear a field's error as soon as it is edited.
	for (const name of Object.keys(form)) {
		watch(
			() => form[name],
			() => delete errors[name]
		);
	}

	async function focusFirstError() {
		await nextTick();
		document.querySelector('form [aria-invalid="true"]')?.focus();
	}

	/** Returns whether the form can be sent. If not, moves focus to the first problem. */
	function validate({ skip = [] } = {}) {
		for (const name of Object.keys(errors)) delete errors[name];
		for (const [name, message] of Object.entries(required)) {
			if (!String(form[name] ?? "").trim()) errors[name] = message;
		}
		for (const name of phones) {
			if (skip.includes(name)) continue;
			if (form[name].trim() && !isPhone(form[name])) errors[name] = phoneMessage;
		}
		const valid = Object.keys(errors).length === 0;
		if (!valid) focusFirstError();
		return valid;
	}

	function reset() {
		Object.assign(form, empty());
	}

	return { form, errors, validate, focusFirstError, reset };
}
