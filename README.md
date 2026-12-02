# DevOps Capstone — Account REST API Service

[![CI/CD Pipeline](https://github.com/amdhousni/ci-cd-final-project/actions/workflows/workflow.yml/badge.svg?branch=main)](https://github.com/amdhousni/ci-cd-final-project/actions/workflows/workflow.yml)

**Build status: passing** — the latest GitHub Actions run on `main` is green
(`CI/CD Pipeline`, run [46861608628](https://github.com/amdhousni/ci-cd-final-project/actions/runs/46861608628)).

## Project name

**DevOps Capstone** — CI/CD pipeline for the **Account REST API Service**.

This project is the final project of the Coursera course **CI/CD Tools and Practices**
(IBM Skills Network). It takes a Python/Flask REST microservice and builds a complete
delivery pipeline around it: linting and unit testing with **GitHub Actions**, then
building, pushing and deploying the container image with **Tekton / OpenShift Pipelines**
on Kubernetes.

## Application

The service is an accounts REST API written with Flask. It stores accounts in memory and
exposes the following routes:

| Method | Route            | Description                                       |
| ------ | ---------------- | ------------------------------------------------- |
| GET    | `/`              | Service information (`Account REST API Service`)  |
| GET    | `/health`        | Health check (`{"status": "OK"}`)                 |
| GET    | `/accounts`      | List all accounts                                 |
| POST   | `/accounts`      | Create an account                                 |
| GET    | `/accounts/<id>` | Read one account                                  |
| PUT    | `/accounts/<id>` | Update one account                                |
| DELETE | `/accounts/<id>` | Delete one account                                |

Security headers (CSP, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`)
are added by **Flask-Talisman**, and **Flask-CORS** enables the storefront origin.

The application listens on port **8000** (`PORT` environment variable).

## Continuous Integration — GitHub Actions

The workflow `.github/workflows/workflow.yml` runs on every push and pull request to
`main`:

1. **Checkout** of the repository
2. **Set up Python 3.9**
3. **Install dependencies** from `requirements.txt`
4. **Lint with flake8** (`flake8 service tests`)
5. **Run unit tests with nose** (`nosetests -v --with-spec --spec-color`)

## Continuous Deployment — Tekton Pipelines

`.tekton/pipeline.yml` defines the pipeline `oc-pipelines-oc-final`; the tasks live in
`.tekton/tasks.yml`:

`cleanup` → `git-clone` → `flake8` → `nose` → `buildah` → `openshift-client (deploy)`

A runnable variant for a local Kubernetes cluster is provided in `.tekton/kind/`
(`pipeline-kind.yml`, `tasks-kind.yml`, `pipelinerun-kind.yml`, `deployment-kind.yml`,
`rbac.yml`); its pipeline run log is stored in `docs/pipelinerun.txt`.

## Evidence

The `docs/` folder holds the pipeline evidence captured from real runs: REST calls,
container build, deployment, security tests and the Tekton pipeline run log.

## Project structure

```
.
├── .github/workflows/workflow.yml   # GitHub Actions CI pipeline
├── .tekton/pipeline.yml             # OpenShift Pipeline oc-pipelines-oc-final
├── .tekton/tasks.yml                # Tekton tasks for the CD pipeline
├── .tekton/kind/                    # Runnable pipeline for a local cluster
├── deploy/                          # PVC, Deployment, Service and Route manifests
├── bin/setup.sh                     # Lab environment bootstrap
├── service/
│   ├── __init__.py                  # Flask app, Talisman, CORS
│   ├── models.py                    # Account model and collection
│   ├── routes.py                    # REST API routes
│   └── common/                      # status codes and logging
├── tests/test_routes.py             # Model and REST API tests run by nose
├── Dockerfile
├── Procfile
├── requirements.txt
└── setup.cfg                        # nose, coverage, flake8 and pylint configuration
```

## Run locally

```bash
python3 -m venv ~/venv
source ~/venv/bin/activate
pip install -r requirements.txt

# lint and test
flake8 service tests
nosetests -v --with-spec --spec-color

# run the service
gunicorn service:app --bind 0.0.0.0:8000
```

## License

Licensed under the Apache License. See [LICENSE](/LICENSE).
