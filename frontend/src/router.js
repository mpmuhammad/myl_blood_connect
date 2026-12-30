import { createRouter, createWebHistory } from "vue-router";

const router = createRouter({
	history: createWebHistory("/blood-connect"),
	scrollBehavior: (to, from, saved) => {
		if (saved) return saved;
		// Changing a filter only changes the query: keep the reader where they are.
		if (to.path !== from.path) return { top: 0 };
	},
	routes: [
		{
			path: "/",
			name: "Search",
			component: () => import("@/pages/SearchPage.vue"),
			meta: { title: "Find a blood donor" },
		},
		{
			path: "/register",
			name: "Register",
			component: () => import("@/pages/RegisterPage.vue"),
			meta: { title: "Register as a donor" },
		},
		{ path: "/:pathMatch(.*)*", redirect: { name: "Search" } },
	],
});

router.afterEach((to) => {
	document.title = `${to.meta.title} · MYL Blood Connect`;
});

export default router;
