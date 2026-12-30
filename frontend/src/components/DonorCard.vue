<template>
	<li class="flex items-center gap-3 rounded-5 border border-outline-gray-2 p-3">
		<span
			class="flex size-12 shrink-0 items-center justify-center rounded-5 bg-surface-red-2 text-lg-semibold text-ink-red-7"
		>
			{{ donor.blood_group }}
		</span>
		<div class="min-w-0 flex-1">
			<h3 class="break-words text-base-semibold text-ink-gray-9">{{ donor.full_name }}</h3>
			<p class="mt-1 break-words text-p-sm text-ink-gray-6">
				{{ donor.house_name }}<br />
				{{ donor.unit }}
			</p>
			<p class="mt-1 text-base tabular-nums text-ink-gray-8">{{ donor.mobile_number }}</p>
			<Badge
				v-if="waiting"
				class="mt-2"
				theme="amber"
				:label="`Can donate from ${formatDate(donor.next_donation_date)}`"
			/>
		</div>
		<div class="flex shrink-0 flex-col gap-2">
			<a
				:href="`tel:${dialNumber}`"
				:aria-label="`Call ${donor.full_name}`"
				class="flex h-10 items-center justify-center gap-2 rounded-4 bg-surface-red-7 px-4 text-lg-medium text-white hover:bg-surface-red-8 focus-visible:ring-2 focus-visible:ring-outline-gray-4 focus-visible:ring-offset-2"
			>
				<span class="lucide-phone size-4" aria-hidden="true" />
				Call
			</a>
			<Button
				size="lg"
				variant="subtle"
				icon-left="lucide-copy"
				label="Copy"
				:aria-label="`Copy ${donor.full_name}'s number`"
				@click="copyNumber"
			/>
		</div>
	</li>
</template>

<script setup>
import { Badge, Button, toast } from "frappe-ui";
import { computed } from "vue";
import { formatDate } from "@/dates";
import { options } from "@/options";

const props = defineProps({
	donor: { type: Object, required: true },
});

const dialNumber = computed(() => props.donor.mobile_number.replace(/[^\d+]/g, ""));
const waiting = computed(
	() => props.donor.next_donation_date && props.donor.next_donation_date > options.today
);

async function copyNumber() {
	try {
		await navigator.clipboard.writeText(props.donor.mobile_number);
		toast.success("Number copied");
	} catch {
		// The clipboard is blocked on plain http and by some in-app browsers.
		toast.error("Couldn't copy. Press and hold the number to copy it.");
	}
}
</script>
