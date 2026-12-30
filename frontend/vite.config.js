import path from "node:path";
import vue from "@vitejs/plugin-vue";
import frappeui from "frappe-ui/vite";
import { defineConfig } from "vite";

export default defineConfig({
	plugins: [
		frappeui({
			frontendRoute: "/blood-connect",
			buildConfig: {
				outDir: "../myl_blood_connect/public/frontend",
				baseUrl: "/assets/myl_blood_connect/frontend/",
				indexHtmlPath: "../myl_blood_connect/www/blood-connect.html",
			},
		}),
		vue(),
	],
	resolve: {
		alias: { "@": path.resolve(import.meta.dirname, "src") },
	},
});
