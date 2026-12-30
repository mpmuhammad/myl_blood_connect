<template>
	<div class="mx-auto max-w-xl">
		<FormSuccess v-if="submitted" title="Thank you for registering">
			Your details have been submitted to the Muslim Youth League, Thiruvallur Panchayath
			Committee. Your registration may help save a life in an emergency.
			<template #actions>
				<Button
					size="lg"
					theme="red"
					variant="solid"
					label="See who needs blood"
					:route="{ name: 'Requests' }"
				/>
				<Button size="lg" label="Register another donor" @click="startAgain" />
			</template>
		</FormSuccess>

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
import { ref } from "vue";
import BloodGroupPicker from "@/components/BloodGroupPicker.vue";
import FormSuccess from "@/components/FormSuccess.vue";
import { errorText, useForm } from "@/form";
import { options } from "@/options";

const field = { size: "lg", variant: "outline" };

const { form, errors, validate, focusFirstError, reset } = useForm({
	empty: () => ({
		blood_group: "",
		full_name: "",
		house_name: "",
		unit: null,
		present_location: "",
		mobile_number: "",
		whats_app_number: "",
		alternative_number: "",
	}),
	required: {
		blood_group: "Choose your blood group",
		full_name: "Enter your full name",
		house_name: "Enter your house name",
		unit: "Choose your unit",
		mobile_number: "Enter your mobile number",
	},
	phones: ["mobile_number", "whats_app_number", "alternative_number"],
});

const sameWhatsApp = ref(false);
const submitting = ref(false);
const submitted = ref(false);
const submitError = ref("");

async function submit() {
	if (submitting.value) return;
	submitError.value = "";
	if (!validate({ skip: sameWhatsApp.value ? ["whats_app_number"] : [] })) return;

	submitting.value = true;
	try {
		await call("myl_blood_connect.api.register_donor", {
			...form,
			whats_app_number: sameWhatsApp.value ? form.mobile_number : form.whats_app_number,
		});
		submitted.value = true;
	} catch (e) {
		const message = errorText(
			e,
			"We couldn't save your details. Check your connection and try again."
		);
		if (e.status === 409) {
			// The mobile number is already registered.
			errors.mobile_number = message;
			focusFirstError();
		} else {
			submitError.value = message;
		}
	} finally {
		submitting.value = false;
	}
}

function startAgain() {
	reset();
	sameWhatsApp.value = false;
	submitted.value = false;
	window.scrollTo({ top: 0 });
}
</script>
