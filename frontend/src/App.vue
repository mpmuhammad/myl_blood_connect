<template>
	<FrappeUIProvider>
		<div class="flex min-h-dvh flex-col bg-surface-base text-ink-gray-8">
			<header class="sticky top-0 z-10 border-b border-outline-gray-1 bg-surface-base">
				<div class="mx-auto flex h-14 max-w-4xl items-center justify-between gap-3 px-4">
					<RouterLink
						:to="{ name: 'Search' }"
						class="flex items-center gap-2 rounded-4 focus-visible:outline focus-visible:outline-2"
					>
						<img :src="logo" alt="" class="size-7" />
						<span class="text-lg-semibold text-ink-gray-9">MYL Blood Connect</span>
					</RouterLink>
					<Button
						v-if="route.name === 'Register'"
						size="md"
						icon-left="lucide-search"
						label="Find donor"
						:route="{ name: 'Search' }"
					/>
					<Button
						v-else
						size="md"
						theme="red"
						label="Be a donor"
						:route="{ name: 'Register' }"
					/>
				</div>
			</header>

			<main class="mx-auto w-full max-w-4xl flex-1 px-4 py-6 sm:py-10">
				<div
					v-if="options.error"
					class="flex flex-col items-center gap-3 py-16 text-center"
					role="alert"
				>
					<p class="text-base text-ink-gray-7">
						We couldn't load the page. Check your connection and try again.
					</p>
					<Button size="md" label="Try again" @click="loadOptions" />
				</div>
				<RouterView v-else />
			</main>

			<footer
				class="border-t border-outline-gray-1 px-4 py-6 text-center text-sm text-ink-gray-6"
			>
				Muslim Youth League, Thiruvallur Panchayath Committee
			</footer>
		</div>
	</FrappeUIProvider>
</template>

<script setup>
import { Button, FrappeUIProvider } from "frappe-ui";
import { RouterLink, RouterView, useRoute } from "vue-router";
import { loadOptions, options } from "@/options";

const logo = `${import.meta.env.BASE_URL}favicon.svg`;
const route = useRoute();

loadOptions();
</script>
