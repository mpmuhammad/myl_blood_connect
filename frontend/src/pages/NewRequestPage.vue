<template>
	<div class="mx-auto max-w-xl">
		<FormSuccess v-if="submitted" title="Request sent">
			The committee will check your request. Once it is approved, donors can see it on the
			requests page. If you need blood urgently, call donors directly too.
			<template #actions>
				<Button
					size="lg"
					theme="red"
					variant="solid"
					label="Find donors to call"
					:route="{ name: 'Search', query: { group: sentGroup } }"
				/>
				<Button size="lg" label="See requests" :route="{ name: 'Requests' }" />
			</template>
		</FormSuccess>

		<form v-else novalidate @submit.prevent="submit">
			<h1 class="text-3xl-semibold text-ink-gray-9">Request blood</h1>
			<p class="mt-2 text-p-base text-ink-gray-6">
				Tell us what is needed. The committee approves each request before donors see it.
			</p>

			<BloodGroupPicker
				v-model="form.blood_group"
				class="mt-6"
				label="Blood group needed"
				name="blood_group"
				required
				:error="errors.blood_group"
			/>

			<div class="mt-6 space-y-5">
				<div>
					<p id="priority-label" class="mb-2 text-base-medium text-ink-gray-8">
						Priority
					</p>
					<TabButtons
						v-model="form.priority"
						aria-labelledby="priority-label"
						size="lg"
						fluid
						:options="options.priorities.map((p) => ({ label: p, value: p }))"
					/>
				</div>
				<div class="grid gap-5 sm:grid-cols-2">
					<TextInput
						v-model="form.required_date"
						label="Date needed"
						type="date"
						name="required_date"
						:min="options.today"
						v-bind="field"
						required
						:error="errors.required_date"
					/>
					<TextInput
						v-model="form.units_needed"
						label="Units of blood needed"
						type="number"
						name="units_needed"
						min="1"
						inputmode="numeric"
						v-bind="field"
						required
						:error="errors.units_needed"
					/>
				</div>
				<TextInput
					v-model="form.hospital"
					label="Hospital"
					name="hospital"
					v-bind="field"
					required
					:error="errors.hospital"
				/>
				<TextInput
					v-model="form.bystander_name"
					label="Bystander's name"
					description="The person donors should contact"
					name="bystander_name"
					autocomplete="name"
					v-bind="field"
					required
					:error="errors.bystander_name"
				/>
				<TextInput
					v-model="form.bystander_mobile"
					label="Bystander's mobile number"
					type="tel"
					name="bystander_mobile"
					autocomplete="tel"
					v-bind="field"
					required
					:error="errors.bystander_mobile"
				/>
				<Combobox
					v-model="form.unit"
					label="MYL unit (optional)"
					placeholder="Choose the patient's unit"
					open-on-click
					v-bind="field"
					:options="options.units"
				/>
			</div>

			<p class="mt-6 rounded-5 bg-surface-gray-1 p-3 text-p-sm text-ink-gray-7">
				Once approved, everything on this form can be seen by anyone who opens the requests
				page.
			</p>

			<ErrorMessage v-if="submitError" class="mt-4" role="alert" :message="submitError" />

			<Button
				class="mt-4 w-full"
				size="lg"
				theme="red"
				variant="solid"
				type="submit"
				label="Send request"
				:loading="submitting"
				loading-text="Sending"
			/>
		</form>
	</div>
</template>

<script setup>
import { Button, Combobox, ErrorMessage, TabButtons, TextInput, call } from "frappe-ui";
import { ref } from "vue";
import BloodGroupPicker from "@/components/BloodGroupPicker.vue";
import FormSuccess from "@/components/FormSuccess.vue";
import { errorText, useForm } from "@/form";
import { options } from "@/options";

const field = { size: "lg", variant: "outline" };

const { form, errors, validate, focusFirstError } = useForm({
	empty: () => ({
		blood_group: "",
		priority: "Normal",
		required_date: "",
		units_needed: "1",
		hospital: "",
		bystander_name: "",
		bystander_mobile: "",
		unit: null,
	}),
	required: {
		blood_group: "Choose the blood group",
		required_date: "Choose the date",
		units_needed: "Enter how many units",
		hospital: "Enter the hospital",
		bystander_name: "Enter the bystander's name",
		bystander_mobile: "Enter the bystander's mobile number",
	},
	phones: ["bystander_mobile"],
});

const submitting = ref(false);
const submitted = ref(false);
const submitError = ref("");
const sentGroup = ref("");

async function submit() {
	if (submitting.value) return;
	submitError.value = "";
	if (!validate()) return;
	if (form.required_date < options.today) {
		errors.required_date = "Choose today or a later date";
		return focusFirstError();
	}
	if (!/^[1-9]\d*$/.test(form.units_needed)) {
		errors.units_needed = "Enter a whole number, 1 or more";
		return focusFirstError();
	}

	submitting.value = true;
	try {
		await call("myl_blood_connect.api.create_blood_request", { ...form });
		sentGroup.value = form.blood_group;
		submitted.value = true;
	} catch (e) {
		submitError.value = errorText(
			e,
			"We couldn't send your request. Check your connection and try again."
		);
	} finally {
		submitting.value = false;
	}
}
</script>
