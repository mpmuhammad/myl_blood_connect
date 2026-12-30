<template>
	<div class="flex flex-col items-center py-8 text-center">
		<span class="flex size-14 items-center justify-center rounded-full bg-surface-green-2">
			<span class="lucide-check size-7 text-ink-green-7" aria-hidden="true" />
		</span>
		<h1
			ref="heading"
			tabindex="-1"
			class="mt-4 text-3xl-semibold text-ink-gray-9 outline-none"
		>
			{{ title }}
		</h1>
		<p class="mt-2 text-p-base text-ink-gray-6"><slot /></p>
		<div class="mt-6 flex w-full flex-col gap-2 sm:w-auto sm:flex-row">
			<slot name="actions" />
		</div>
	</div>
</template>

<script setup>
import { onMounted, ref } from "vue";

defineProps({ title: { type: String, required: true } });

const heading = ref(null);

onMounted(() => {
	window.scrollTo({ top: 0 });
	heading.value.focus();
});
</script>
