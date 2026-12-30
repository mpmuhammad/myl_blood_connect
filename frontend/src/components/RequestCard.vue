<template>
	<li class="flex flex-col rounded-5 border border-outline-gray-2 p-4">
		<div class="flex items-start gap-3">
			<span
				class="flex size-12 shrink-0 items-center justify-center rounded-5 bg-surface-red-2 text-lg-semibold text-ink-red-7"
			>
				{{ request.blood_group }}
			</span>
			<div class="min-w-0 flex-1">
				<h2 class="break-words text-base-semibold text-ink-gray-9">
					{{ request.hospital }}
				</h2>
				<p class="mt-1 text-p-sm text-ink-gray-7">
					{{ request.units_needed }}
					{{ request.units_needed === 1 ? "unit" : "units" }} of blood needed
					{{ needed }}
				</p>
				<p v-if="request.unit" class="text-p-sm text-ink-gray-6">{{ request.unit }}</p>
			</div>
			<Badge
				v-if="request.priority !== 'Normal'"
				:theme="request.priority === 'Emergency' ? 'red' : 'amber'"
				:variant="request.priority === 'Emergency' ? 'solid' : 'subtle'"
				size="lg"
				:label="request.priority"
			/>
		</div>

		<p class="mt-3 break-words text-p-base text-ink-gray-8">
			Bystander: {{ request.bystander_name }},
			<span class="whitespace-nowrap tabular-nums">{{ request.bystander_mobile }}</span>
		</p>
		<p class="mt-1 text-p-sm text-ink-gray-6">{{ readyText }}</p>

		<div class="mt-auto flex gap-2 pt-4">
			<Button
				class="flex-1"
				size="lg"
				theme="red"
				variant="solid"
				label="I'm ready"
				:aria-label="`I'm ready to donate at ${request.hospital}`"
				@click="emit('ready')"
			/>
			<a
				:href="`tel:${dialNumber}`"
				:aria-label="`Call ${request.bystander_name}`"
				class="flex h-10 flex-1 items-center justify-center gap-2 rounded-5 bg-surface-gray-2 px-4 text-lg-medium text-ink-gray-8 hover:bg-surface-gray-3 focus-visible:ring-2 focus-visible:ring-outline-gray-4 focus-visible:ring-offset-2"
			>
				<span class="lucide-phone size-4" aria-hidden="true" />
				Call
			</a>
		</div>
	</li>
</template>

<script setup>
import { Badge, Button } from "frappe-ui";
import { computed } from "vue";
import { formatDate } from "@/dates";
import { options } from "@/options";

const props = defineProps({
	request: { type: Object, required: true },
});
const emit = defineEmits(["ready"]);

const dialNumber = computed(() => props.request.bystander_mobile.replace(/[^\d+]/g, ""));
const needed = computed(() =>
	props.request.required_date === options.today
		? "today"
		: `on ${formatDate(props.request.required_date)}`
);
const readyText = computed(() => {
	const count = props.request.ready_count;
	if (!count) return "No donors ready yet";
	return count === 1 ? "1 donor is ready" : `${count} donors are ready`;
});
</script>
