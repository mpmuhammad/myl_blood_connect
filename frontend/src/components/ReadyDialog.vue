<template>
	<Dialog v-model:open="open" title="I'm ready to donate" size="sm">
		<form v-if="request" novalidate class="space-y-4" @submit.prevent="submit">
			<p class="text-p-base text-ink-gray-7">
				{{ request.blood_group }} blood is needed at {{ request.hospital }}. Enter the
				mobile number you registered with.
			</p>
			<TextInput
				v-model="mobile"
				label="Mobile number"
				type="tel"
				autocomplete="tel"
				size="lg"
				variant="outline"
				required
				:error="error"
			/>
			<p v-if="notRegistered" class="text-p-sm text-ink-gray-7">
				New here?
				<RouterLink :to="{ name: 'Register' }" class="font-medium underline"
					>Register as a donor</RouterLink
				>
				first, then come back.
			</p>
			<Button
				class="w-full"
				size="lg"
				theme="red"
				variant="solid"
				type="submit"
				label="Confirm"
				:loading="saving"
				loading-text="Confirming"
			/>
		</form>
	</Dialog>
</template>

<script setup>
import { Button, Dialog, TextInput, call, toast } from "frappe-ui";
import { ref, watch } from "vue";
import { RouterLink } from "vue-router";
import { errorText, isPhone, phoneMessage } from "@/form";

const props = defineProps({
	request: { type: Object, default: null },
});
const emit = defineEmits(["ready"]);
const open = defineModel("open", { type: Boolean });

const mobile = ref("");
const error = ref("");
const notRegistered = ref(false);
const saving = ref(false);

function clearError() {
	error.value = "";
	notRegistered.value = false;
}
watch([mobile, open], clearError);

async function submit() {
	if (saving.value) return;
	clearError();
	if (!isPhone(mobile.value)) {
		error.value = phoneMessage;
		return;
	}
	saving.value = true;
	try {
		const { ready_count } = await call("myl_blood_connect.api.mark_ready", {
			request: props.request.name,
			mobile_number: mobile.value,
		});
		emit("ready", ready_count);
		open.value = false;
		toast.success("Thank you. The committee can now see that you're ready.");
	} catch (e) {
		notRegistered.value = e.status === 404;
		error.value = errorText(e, "We couldn't save this. Check your connection and try again.");
	} finally {
		saving.value = false;
	}
}
</script>
