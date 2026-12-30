<template>
	<div>
		<div class="flex flex-wrap items-center justify-between gap-3">
			<div>
				<h1 class="text-3xl-semibold text-ink-gray-9">Blood needed now</h1>
				<p class="mt-2 text-p-base text-ink-gray-6">
					Can you donate? Tap "I'm ready" or call the bystander.
				</p>
			</div>
			<Button
				size="lg"
				theme="red"
				icon-left="lucide-plus"
				label="Request blood"
				:route="{ name: 'NewRequest' }"
			/>
		</div>

		<section class="mt-6" aria-label="Blood requests">
			<div v-if="loading" class="grid gap-3 sm:grid-cols-2" aria-label="Loading requests">
				<Skeleton v-for="n in 4" :key="n" class="h-44 rounded-5" />
			</div>
			<div
				v-else-if="error"
				class="flex flex-col items-center gap-3 rounded-5 bg-surface-gray-1 px-4 py-10 text-center"
				role="alert"
			>
				<p class="text-p-base text-ink-gray-7">
					We couldn't load the requests. Check your connection and try again.
				</p>
				<Button size="lg" label="Try again" @click="load" />
			</div>
			<ul v-else-if="requests.length" class="grid gap-3 sm:grid-cols-2">
				<RequestCard
					v-for="request in requests"
					:key="request.name"
					:request="request"
					@ready="openDialog(request)"
				/>
			</ul>
			<div v-else class="rounded-5 bg-surface-gray-1 px-4 py-10 text-center">
				<p class="text-p-base text-ink-gray-6">No blood is needed right now.</p>
			</div>
		</section>

		<ReadyDialog
			v-model:open="dialogOpen"
			:request="selected"
			@ready="(count) => (selected.ready_count = count)"
		/>
	</div>
</template>

<script setup>
import { Button, Skeleton, call } from "frappe-ui";
import { ref } from "vue";
import ReadyDialog from "@/components/ReadyDialog.vue";
import RequestCard from "@/components/RequestCard.vue";

const requests = ref([]);
const loading = ref(false);
const error = ref(false);
const selected = ref(null);
const dialogOpen = ref(false);

function openDialog(request) {
	selected.value = request;
	dialogOpen.value = true;
}

async function load() {
	loading.value = true;
	error.value = false;
	try {
		requests.value = await call("myl_blood_connect.api.get_blood_requests");
	} catch {
		error.value = true;
	} finally {
		loading.value = false;
	}
}

load();
</script>
