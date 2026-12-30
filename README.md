### MYL Blood Connect

Frappe App for collecting members blood group information

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench install-app myl_blood_connect
```

### Pages

| URL | What it does |
| --- | --- |
| `/blood-connect` | Find donors by blood group and unit |
| `/blood-connect/register` | Register as a donor. Each mobile number can register once |
| `/blood-connect/requests` | Approved blood requests. Donors mark themselves ready with their mobile number |
| `/blood-connect/requests/new` | Request blood. No login needed |

The old addresses, `/blood-donor-search` and `/blood-donor`, redirect to these pages.

### For System Managers

Open **MYL Blood Connect** from the Desk home screen.

- **Blood Request**: approve or reject new requests, and see which donors are ready. You get a Desk notification for each new request, and an email if the site has an outgoing Email Account.
- **Blood Donation**: record a donation. The donor's next donation date is set for you. Add a photo and select **Appreciation Poster** to download a poster.
- **Unit Wise Donor List**: a report of donors in each unit. Filter it by unit, blood group or who can donate now, then print or export it.
- **Unit Wise Donor Summary**: a report that counts the donors in each unit, by blood group.
- **Blood Connect Settings**: change the number of months between donations (4 by default).

### Frontend

The pages are a Vue 3 app built with [Frappe UI](https://ui.frappe.io), in `frontend/`. They need Node 20.19 or later.

After you pull changes, install the packages, build the app, migrate and clear the cache:

```bash
bench setup requirements --node myl_blood_connect
bench build --app myl_blood_connect
bench --site $SITE migrate
bench --site $SITE clear-cache
```

To work on the pages with live reload, set `"ignore_csrf": 1` in your development site's `site_config.json`, start `bench start`, then run the command below and open `http://$SITE:8080/blood-connect`:

```bash
cd apps/myl_blood_connect
yarn dev
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/myl_blood_connect
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
