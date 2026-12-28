# Smart Charging Service

Smart Charging records when an electric vehicle plugs in, when it needs to leave and how much energy it needs. It also checks that two vehicles haven’t booked the same charger at the same time.

The goal is to give the site flexibility over when to charge. If a driver has 30 minutes before departure and needs only 15 minutes of charging, the [Optimization Service](https://github.com/rishitank1805/optimization-service#readme) can choose the cheaper of those two intervals.

## Local setup

You’ll need Git, Python 3.12 or newer and a terminal running Bash or Zsh. The default setup uses SQLite.

### 1. Get the code

If you already have the repository, open its directory and skip to step 2.

```bash
git clone https://github.com/rishitank1805/smart-charging-service.git
cd smart-charging-service
```

### 2. Install the dependencies and set up the database

Django and Django REST Framework serve the API. The packages are listed in [requirements.txt](requirements.txt).

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
```

### 3. Start the server

Run this from the repository directory each time you want to start the service.

```bash
source .venv/bin/activate
python manage.py runserver
```

### 4. Check that it’s running

Leave the server running and open a second terminal. You can check the service on port `8003` even when the other services are stopped.

```bash
BASE=http://127.0.0.1:8003
curl -sS "$BASE/health/"
```

You should see this response.

```json
{"service": "smart-charging"}
```

## Site access

Run [Fleet](https://github.com/rishitank1805/fleet-service#readme) on port 8000. Follow its README to register, get an access token and create a site. If Fleet runs elsewhere, set `FLEET_URL` before starting this service. Any member can read records. Only an `admin` or `operator` can write them.

In the terminal where you set `BASE`, replace both values with your own.

```bash
TOKEN='your-access-token'
SITE_ID='8351a63f-a269-4549-adbe-59dc43a349fb'
```

## Site records

Send an ISO 8601 timestamp with a time zone on a quarter-hour boundary. The site comes from the URL. Each combination of site, charger and arrival time must be unique.

### Add a charging session

`POST /sites/{site}/records/`

Use a stable charger name of up to 80 characters. The vehicle needs 1 kWh. At 4 kW it can get that in either of the two available 15-minute intervals.

```bash
curl -sS "$BASE/sites/$SITE_ID/records/" \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<'JSON'
{
  "timestamp": "2026-06-01T12:00:00Z",
  "charger": "bay-1",
  "departure": "2026-06-01T12:30:00Z",
  "required_kwh": 1,
  "max_kw": 4
}
JSON
```

**201 Created**

```json
{
  "id": "8d7153bf-7ba3-48fa-b3f7-37c4a1f0ebee",
  "site": "8351a63f-a269-4549-adbe-59dc43a349fb",
  "timestamp": "2026-06-01T07:00:00-05:00",
  "charger": "bay-1",
  "departure": "2026-06-01T07:30:00-05:00",
  "required_kwh": 1.0,
  "max_kw": 4.0
}
```

Departure must be later than arrival by a whole number of quarter hours. Sessions on the same charger can touch but cannot overlap. Check that `required_kwh` is nonnegative and fits within `max_kw × hours available` before scheduling. The minimum power limit is 0.001 kW. The optimizer checks whether the target is feasible.

### Read the site’s records

`GET /sites/{site}/records/`

Results are ordered by timestamp, then ID. An empty site returns `[]`. The example response shows `07:00-05:00`, the same instant as `12:00Z`.

```bash
curl -sS "$BASE/sites/$SITE_ID/records/" \
  -H "Authorization: Bearer $TOKEN"
```

**200 OK**

```json
[
  {
    "id": "8d7153bf-7ba3-48fa-b3f7-37c4a1f0ebee",
    "site": "8351a63f-a269-4549-adbe-59dc43a349fb",
    "timestamp": "2026-06-01T07:00:00-05:00",
    "charger": "bay-1",
    "departure": "2026-06-01T07:30:00-05:00",
    "required_kwh": 1.0,
    "max_kw": 4.0
  }
]
```

### Common errors

A timestamp such as `2026-06-01T12:01:00Z` returns **400 Bad Request**.

```json
{"non_field_errors": ["Use quarter-hour intervals"]}
```

For `403`, check the token and your role on this site. If you see `503` while reading records, check that Fleet is reachable at `FLEET_URL`.

## Local configuration and tests

SQLite stores local data in `local.sqlite3`. For PostgreSQL, set `DB_HOST` and `DB_PASSWORD` before migrating and starting the server. The [database settings](config/settings.py) expect a database and user both named `energy`. Give each service its own database instance when using those defaults.

Run the tests from the repository directory with the virtual environment active. No other server needs to be running.

```bash
python manage.py test
```

See [routes](config/urls.py), [request validation](api/serializers.py) and [service defaults](api/constants.py).
