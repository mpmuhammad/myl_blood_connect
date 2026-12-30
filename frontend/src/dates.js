const format = new Intl.DateTimeFormat("en-GB", {
	day: "numeric",
	month: "short",
	year: "numeric",
});

/** "2027-04-30" as "30 Apr 2027" */
export function formatDate(value) {
	return format.format(new Date(`${value}T00:00:00`));
}
