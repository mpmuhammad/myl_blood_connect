<template>
	<div>
		<h1 class="text-3xl-semibold text-ink-gray-9">Find a blood donor</h1>
		<p class="mt-2 text-p-base text-ink-gray-6">
			Tap the blood group you need, then call a donor.
		</p>

		<BloodGroupPicker
			v-model="bloodGroup"
			class="mt-6"
			label="Blood group"
			name="search-blood-group"
		/>

		<div class="mt-4 flex flex-wrap items-end gap-2">
			<Combobox
				v-model="unit"
				class="min-w-0 flex-1 sm:max-w-xs"
				label="Unit (optional)"
				placeholder="All units"
				size="lg"
				variant="outline"
				open-on-click
				:options="options.units"
			/>
			<Button v-if="hasSearch" size="lg" variant="ghost" label="Clear" @click="clear" />
			<Button v-else size="lg" label="Show all donors" @click="showAll" />
		</div>

		<section class="mt-8" aria-label="Donors">
			<div v-if="!hasSearch" class="rounded-5 bg-surface-gray-1 px-4 py-10 text-center">
				<p class="text-p-base text-ink-gray-6">Choose a blood group to see donors.</p>
			</div>

			<div
				v-else-if="error"
				class="flex flex-col items-center gap-3 rounded-5 bg-surface-gray-1 px-4 py-10 text-center"
				role="alert"
			>
				<p class="text-p-base text-ink-gray-7">
					We couldn't load donors. Check your connection and try again.
				</p>
				<Button size="lg" label="Try again" @click="search()" />
			</div>

			<div v-else-if="loading" class="grid gap-3 sm:grid-cols-2" aria-label="Loading donors">
				<Skeleton v-for="n in 4" :key="n" class="h-28 rounded-5" />
			</div>

			<template v-else>
				<p class="mb-3 text-base text-ink-gray-7" role="status">{{ summary }}</p>
				<ul v-if="donors.length" class="grid gap-3 sm:grid-cols-2">
					<DonorCard v-for="donor in donors" :key="donor.name" :donor="donor" />
				</ul>
				<div
					v-else
					class="flex flex-col items-center gap-3 rounded-5 bg-surface-gray-1 px-4 py-10 text-center"
				>
					<p class="text-p-base text-ink-gray-6">
						{{
							unit
								? "Donors in other units may be able to help."
								: "Know someone who can donate? Ask them to register."
						}}
					</p>
					<Button v-if="unit" size="lg" label="Search all units" @click="unit = null" />
					<Button
						v-else
						size="lg"
						label="Register a donor"
						:route="{ name: 'Register' }"
					/>
				</div>
				<div v-if="donors.length < total" class="mt-6 flex justify-center">
					<Button size="lg" label="Show more" :loading="loadingMore" @click="loadMore" />
				</div>
			</template>
		</section>
	</div>
</template>

<script setup>
import { Button, Combobox, Skeleton, call, toast } from "frappe-ui";
import { computed, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import BloodGroupPicker from "@/components/BloodGroupPicker.vue";
import DonorCard from "@/components/DonorCard.vue";
import { options } from "@/options";

const route = useRoute();
const router = useRouter();

const donors = ref([]);
const total = ref(0);
const loading = ref(false);
const loadingMore = ref(false);
const error = ref(false);

// The filters live in the URL, so a search can be shared and Back works.
const bloodGroup = computed({
	get: () => route.query.group || "",
	set: (group) => setQuery({ ...route.query, group: group || undefined, all: undefined }),
});
const unit = computed({
	get: () => route.query.unit || null,
	set: (value) => {
		// Dropping the unit on its own widens the search instead of closing it.
		const all = !value && !bloodGroup.value ? "1" : undefined;
		setQuery({ ...route.query, unit: value || undefined, all });
	},
});
const hasSearch = computed(() => Boolean(bloodGroup.value || unit.value || route.query.all));

const summary = computed(() => {
	const count = total.value === 0 ? "No" : total.value;
	const group = bloodGroup.value ? ` ${bloodGroup.value}` : "";
	const noun = total.value === 1 ? "donor" : "donors";
	const place = unit.value ? ` in ${unit.value}` : "";
	return `${count}${group} ${noun}${place}`;
});

function setQuery(query) {
	router.replace({ name: "Search", query });
}

function clear() {
	setQuery({});
}

function showAll() {
	setQuery({ all: "1" });
}

function fetchDonors(start) {
	return call("myl_blood_connect.api.search_donors", {
		blood_group: bloodGroup.value || undefined,
		unit: unit.value || undefined,
		start,
	});
}

// Only the newest search may update the page, whichever answer arrives last.
let latest = 0;

async function search() {
	const id = ++latest;
	error.value = false;
	loadingMore.value = false;
	if (!hasSearch.value) return;
	loading.value = true;
	try {
		const result = await fetchDonors(0);
		if (id !== latest) return;
		donors.value = result.donors;
		total.value = result.total;
	} catch {
		if (id === latest) error.value = true;
	} finally {
		if (id === latest) loading.value = false;
	}
}

async function loadMore() {
	const id = latest;
	loadingMore.value = true;
	try {
		const result = await fetchDonors(donors.value.length);
		if (id !== latest) return;
		donors.value.push(...result.donors);
		total.value = result.total;
	} catch {
		if (id === latest) toast.error("Couldn't load more donors. Try again.");
	} finally {
		if (id === latest) loadingMore.value = false;
	}
}

watch(
	() => [route.name, bloodGroup.value, unit.value, hasSearch.value],
	([name]) => {
		if (name === "Search") search();
	},
	{ immediate: true }
);
</script>
