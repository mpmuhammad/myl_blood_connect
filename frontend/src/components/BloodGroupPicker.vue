<template>
	<fieldset>
		<legend class="mb-2 text-base-medium text-ink-gray-8">
			{{ label }}
			<span v-if="required" class="text-ink-red-7" aria-hidden="true">*</span>
		</legend>
		<div class="grid grid-cols-4 gap-2 sm:grid-cols-8">
			<template v-if="options.bloodGroups.length">
				<label v-for="group in options.bloodGroups" :key="group" class="cursor-pointer">
					<input
						v-model="model"
						type="radio"
						:name="name"
						:value="group"
						:aria-invalid="Boolean(error)"
						:aria-describedby="error ? `${name}-error` : undefined"
						class="peer sr-only"
					/>
					<span
						class="flex h-14 items-center justify-center rounded-5 border bg-surface-base text-xl-semibold text-ink-gray-8 transition-colors hover:bg-surface-gray-2 peer-checked:border-transparent peer-checked:bg-surface-red-7 peer-checked:text-white peer-focus-visible:ring-2 peer-focus-visible:ring-outline-gray-4 peer-focus-visible:ring-offset-2"
						:class="error ? 'border-outline-red-3' : 'border-outline-gray-2'"
					>
						{{ group }}
					</span>
				</label>
			</template>
			<template v-else>
				<Skeleton v-for="n in 8" :key="n" class="h-14 rounded-5" />
			</template>
		</div>
		<ErrorMessage v-if="error" :id="`${name}-error`" class="mt-2" :message="error" />
	</fieldset>
</template>

<script setup>
import { ErrorMessage, Skeleton } from "frappe-ui";
import { options } from "@/options";

defineProps({
	label: { type: String, required: true },
	name: { type: String, required: true },
	required: Boolean,
	error: { type: String, default: "" },
});

const model = defineModel({ type: String, default: "" });
</script>
