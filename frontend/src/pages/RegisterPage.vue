<template>
	<div class="mx-auto max-w-xl">
		<div v-if="submitted" class="flex flex-col items-center py-8 text-center">
			<span class="flex size-14 items-center justify-center rounded-full bg-surface-green-2">
				<span class="lucide-check size-7 text-ink-green-7" aria-hidden="true" />
			</span>
			<h1
				ref="successHeading"
				tabindex="-1"
				class="mt-4 text-3xl-semibold text-ink-gray-9 outline-none"
			>
				Thank you for registering
			</h1>
			<p class="mt-2 text-p-base text-ink-gray-6">
				Your details have been submitted to the Muslim Youth League, Thiruvallur Panchayath
				Committee. Your registration may help save a life in an emergency.
			</p>
			<div class="mt-6 flex w-full flex-col gap-2 sm:w-auto sm:flex-row">
				<Button
					size="lg"
					theme="red"
					variant="solid"
					label="Register another donor"
					@click="reset"
				/>
				<Button size="lg" label="Find a donor" :route="{ name: 'Search' }" />
			</div>
		</div>

		<form v-else novalidate @submit.prevent="submit">
			<h1 class="text-3xl-semibold text-ink-gray-9">Register as a donor</h1>
			<p class="mt-2 text-p-base text-ink-gray-6">
				Help people find a donor quickly in an emergency. It takes about a minute.
			</p>

			<BloodGroupPicker
				v-model="form.blood_group"
				class="mt-6"
				label="Your blood group"
				name="blood_group"
				required
				:error="errors.blood_group"
			/>

			<div class="mt-6 space-y-5">
				<TextInput
					v-model="form.full_name"
					label="Full name"
					description="In English"
					name="full_name"
					autocomplete="name"
					v-bind="field"
					required
					:error="errors.full_name"
				/>
				<TextInput
					v-model="form.house_name"
					label="House name"
					name="house_name"
					v-bind="field"
					required
					:error="errors.house_name"
				/>
				<Combobox
					v-model="form.unit"
					label="Unit"
					placeholder="Choose your unit"
					open-on-click
					v-bind="field"
					required
					:options="options.units"
					:error="errors.unit"
				/>
				<TextInput
					v-model="form.present_location"
					label="Present location (optional)"
					description="Where you live now, if you are away from home"
					name="present_location"
					v-bind="field"
				/>
				<TextInput
					v-model="form.mobile_number"
					label="Mobile number"
					type="tel"
					name="mobile_number"
					autocomplete="tel"
					v-bind="field"
					required
					:error="errors.mobile_number"
				/>
				<div class="space-y-2">
					<TextInput
						v-if="!sameWhatsApp"
						v-model="form.whats_app_number"
						label="WhatsApp number (optional)"
						type="tel"
						name="whats_app_number"
						v-bind="field"
						:error="errors.whats_app_number"
					/>
					<Checkbox
						v-model="sameWhatsApp"
						size="md"
						label="My WhatsApp is on my mobile number"
					/>
				</div>
				<TextInput
					v-model="form.alternative_number"
					label="Alternative number (optional)"
					type="tel"
					name="alternative_number"
					v-bind="field"
					:error="errors.alternative_number"
				/>
			</div>

			<p class="mt-6 rounded-5 bg-surface-gray-1 p-3 text-p-sm text-ink-gray-7">
				Anyone searching for a donor on this site can see your name, house name, unit,
				blood group and mobile number.
			</p>

			<ErrorMessage v-if="submitError" class="mt-4" role="alert" :message="submitError" />

			<Button
				class="mt-4 w-full"
				size="lg"
				theme="red"
				variant="solid"
				type="submit"
				label="Register"
				:loading="submitting"
				loading-text="Registering"
			/>
		</form>
	</div>
</template>

<script setup>
import { Button, Checkbox, Combobox, ErrorMessage, TextInput, call } from "frappe-ui";
import { nextTick, reactive, ref, watch } from "vue";
import BloodGroupPicker from "@/components/BloodGroupPicker.vue";
import { options } from "@/options";

const field = { size: "lg", variant: "outline" };

const emptyForm = () => ({
	blood_group: "",
	full_name: "",
	house_name: "",
	unit: null,
	present_location: "",
	mobile_number: "",
	whats_app_number: "",
	alternative_number: "",
});

const form = reactive(emptyForm());
const errors = reactive({});
const sameWhatsApp = ref(false);
const submitting = ref(false);
const submitted = ref(false);
const submitError = ref("");
const successHeading = ref(null);

// In page order, so the first error found is the first one on screen.
const requiredMessages = {
	blood_group: "Choose your blood group",
	full_name: "Enter your full name",
	house_name: "Enter your house name",
	unit: "Choose your unit",
	mobile_number: "Enter your mobile number",
};
const phoneFields = ["mobile_number", "whats_app_number", "alternative_number"];

// Clear a field's error as soon as it is edited.
for (const name of Object.keys(form)) {
	watch(
		() => form[name],
		() => delete errors[name]
	);
}

// Mirrors clean_phone() in api.py, which has the final say.
function isPhone(value) {
	return /^\+?\d{10,15}$/.test(value.replace(/[\s().-]/g, ""));
}

function validate() {
	for (const name of Object.keys(errors)) delete errors[name];
	for (const [name, message] of Object.entries(requiredMessages)) {
		if (!form[name]?.trim()) errors[name] = message;
	}
	for (const name of phoneFields) {
		if (name === "whats_app_number" && sameWhatsApp.value) continue;
		if (form[name].trim() && !isPhone(form[name])) {
			errors[name] = "Enter a phone number with at least 10 digits";
		}
	}
	return Object.keys(errors).length === 0;
}

async function focusFirstError() {
	await nextTick();
	document.querySelector('form [aria-invalid="true"]')?.focus();
}

async function submit() {
	if (submitting.value) return;
	submitError.value = "";
	if (!validate()) return focusFirstError();

	submitting.value = true;
	try {
		await call("myl_blood_connect.api.register_donor", {
			...form,
			whats_app_number: sameWhatsApp.value ? form.mobile_number : form.whats_app_number,
		});
		submitted.value = true;
		window.scrollTo({ top: 0 });
		await nextTick();
		successHeading.value?.focus();
	} catch (e) {
		submitError.value =
			e.status === 417 && e.messages?.length
				? e.messages
				: e.status === 429
				? "Too many registrations at once. Wait a minute and try again."
				: "We couldn't save your details. Check your connection and try again.";
	} finally {
		submitting.value = false;
	}
}

function reset() {
	Object.assign(form, emptyForm());
	sameWhatsApp.value = false;
	submitted.value = false;
	window.scrollTo({ top: 0 });
}
</script>
