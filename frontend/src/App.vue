<template>
	<FrappeUIProvider>
		<div class="flex min-h-dvh flex-col bg-surface-base text-ink-gray-8">
			<header class="sticky top-0 z-10 border-b border-outline-gray-1 bg-surface-base">
				<div class="mx-auto flex max-w-4xl flex-wrap items-center justify-between px-4">
					<RouterLink
						:to="{ name: 'Search' }"
						class="flex h-12 items-center gap-2 rounded-4 focus-visible:outline focus-visible:outline-2 sm:h-14"
					>
						<img :src="logo" alt="" class="size-7" />
						<span class="text-lg-semibold text-ink-gray-9">MYL Blood Connect</span>
					</RouterLink>
					<nav class="flex w-full gap-1 pb-2 sm:w-auto sm:pb-0" aria-label="Main">
						<RouterLink
							v-for="link in links"
							:key="link.name"
							:to="{ name: link.name }"
							class="flex h-10 flex-1 items-center justify-center whitespace-nowrap rounded-5 px-3 text-base-medium focus-visible:outline focus-visible:outline-2"
							:class="
								link.active.includes(route.name)
									? 'bg-surface-red-2 text-ink-red-7'
									: 'text-ink-gray-7 hover:bg-surface-gray-2'
							"
							:aria-current="route.name === link.name ? 'page' : undefined"
						>
							{{ link.label }}
						</RouterLink>
					</nav>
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
const links = [
	{ name: "Search", label: "Find donors", active: ["Search"] },
	{ name: "Requests", label: "Requests", active: ["Requests", "NewRequest"] },
	{ name: "Register", label: "Be a donor", active: ["Register"] },
];

loadOptions();
</script>
