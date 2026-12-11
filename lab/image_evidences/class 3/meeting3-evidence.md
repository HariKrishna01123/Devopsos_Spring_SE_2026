# Meeting 3 Evidence: Docker Image vs Container (Flask)

Student: Hari | Course: DevOps, Spring SE 2026 | Date: 10 Dec 2026

Images: `epita-flask:v1` (ID `c3ac9b5ff8d6`) and `epita-flask:v2` (ID `89e65f2d64e6`)

## Step 1: Prediction (what `docker build` creates)

`docker build` creates an **image**: a read-only, layered template (base `python:3.12-slim`, then the working directory, dependencies, user and app code). It does not start anything. A **container** is only created when I run `docker run` on that image.

## Failure diagnosed first (empty app.py)

**Command:** `docker logs epita-flask-v1`

**Expected:** gunicorn boots 2 workers and listens on 8000.

**Actual:** `Failed to find attribute 'app' in 'app'.` Both workers exited with code 4, and the master stopped with `App failed to load`.

**Next discriminating check:** opened `lab/app.py` in the editor. It did not define the Flask object `app`, so gunicorn's `app:app` had nothing to load.

**Fix:** restored `app.py` with `app = Flask(__name__)` and the routes, filled `.dockerignore`, confirmed `requirements.txt` has Flask, gunicorn and PyMySQL, removed the broken container, rebuilt. Logs then showed both workers booting with no errors.

![Failed docker logs](step0-failed-logs.png)

## Step 2: Build and run v1 on host port 8000

```
docker rm -f epita-flask-v1
docker build -t epita-flask:v1 .
docker run -d --name epita-flask-v1 -p 8000:8000 epita-flask:v1
```

Result: build finished; container ID `16e9bc9ef4791b36a8e77144c7a07d00d63366e253e910e84d82d19f0093dca9`. Logs: `Starting gunicorn 23.0.0`, `Listening at: http://0.0.0.0:8000 (1)`, workers 7 and 8 booted.

![v1 build and run](step2-v1-build-run.png)

## Step 3: Requests, logs and runtime UID (v1)

```
curl localhost:8000/
{"greeting":"Hello from the original Flask release","version":"v1"}

curl localhost:8000/version
{"version":"v1"}

curl localhost:8000/health
{"status":"ok"}

docker exec epita-flask-v1 id -u
10001

docker images epita-flask:v1
epita-flask:v1   c3ac9b5ff8d6
```

The access log shows `GET /`, `GET /version` and `GET /health` each returning 200.

**UID interpretation:** the process runs as UID `10001` (`appuser`, created in the Dockerfile and set with `USER 10001`), not root. This limits what a compromised app could do inside the container.

**Port interpretation:** `-p 8000:8000` maps host port 8000 to container port 8000.

![v1 curl, logs, UID, image ID](step3-v1-curl-uid-id.png)

## Step 4: Edit to v2, build, and run on a separate host port

Changed two constants in `app.py`:

```python
CODE_VERSION = "v2"
GREETING = "Hello from the SECOND Flask release"
```

```
docker build -t epita-flask:v2 .
docker run -d --name epita-flask-v2 -p 8001:8000 epita-flask:v2
```

**Port interpretation:** `-p 8001:8000` maps host port 8001 to container port 8000. The container still listens on 8000 inside; only the host port differs, which is why v1 and v2 do not clash.

![v2 build and run](step4-v2-build-run.png)

## Step 5: Both responses and image IDs

```
curl localhost:8001/
{"greeting":"Hello from the SECOND Flask release","version":"v2"}

curl localhost:8001/version
{"version":"v2"}

curl localhost:8000/
{"greeting":"Hello from the original Flask release","version":"v1"}
```

| Image | Image ID | Host port | Greeting |
|---|---|---|---|
| epita-flask:v1 | c3ac9b5ff8d6 | 8000 | Hello from the original Flask release |
| epita-flask:v2 | 89e65f2d64e6 | 8001 | Hello from the SECOND Flask release |

The two images have different IDs and the two containers return different responses at the same time (see the screenshot in Step 4).

## Step 6a: Cache observation

In the v2 build output, `[2/5] WORKDIR /app`, `[3/5] COPY requirements.txt .` and `[4/5] RUN pip install ...` were marked **CACHED**, because `requirements.txt` had not changed, so Docker reused those layers. `[5/5] COPY app.py .` was **not** cached and re-ran, because `app.py` changed, so only that layer and the ones after it were rebuilt.

(Proof: the CACHED lines in the Step 4 screenshot above.)

## Step 6b: Cleanup

```
docker rm -f epita-flask-v1 epita-flask-v2
epita-flask-v1
epita-flask-v2

docker ps -a
```

Only the two classroom containers were removed. `docker ps -a` no longer lists them. Containers from earlier labs (`validcontainer`, `adv-js-postgresdb-1`, `mongo-lab`, `nest-students-db-1`) were left untouched, and the images were kept.

![Cleanup and docker ps -a](step6-cleanup.png)

## Evidence checklist

| Required item | Where |
|---|---|
| Correct v1 build/run | Step 2 and Step 3 |
| Different v2 response and ID | Step 4 and Step 5 |
| UID and port interpretation | Step 3 and Step 4 |
| Cache explanation | Step 6a |
| Safe cleanup | Step 6b |