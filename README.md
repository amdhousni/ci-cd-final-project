# ci-cd-final-project — Hit Counter Service

[![CI/CD Pipeline](https://github.com/amdhousni/ci-cd-final-project/actions/workflows/workflow.yml/badge.svg?branch=main)](https://github.com/amdhousni/ci-cd-final-project/actions/workflows/workflow.yml)

## Project name

**ci-cd-final-project** — CI/CD pipeline for the *Counter API* (Hit Counter Service).

This project is the final project of the Coursera course **CI/CD Tools and Practices**
(IBM Skills Network). It takes a small Python/Flask REST microservice and builds a
complete delivery pipeline around it: linting and unit testing with **GitHub Actions**,
then building and deploying the container image with **Tekton / OpenShift Pipelines**
on an OpenShift cluster.

## Application

The service is a simple hit-counter REST API written with Flask:

| Method | Route             | Description                          |
| ------ | ----------------- | ------------------------------------ |
| GET    | `/`               | Service information                  |
| GET    | `/health`         | Health check (`{"status": "OK"}`)    |
| GET    | `/counters`       | List all counters                    |
| POST   | `/counters/<name>`| Create a counter                     |
| GET    | `/counters/<name>`| Read one counter                     |
| PUT    | `/counters/<name>`| Increment a counter                  |
| DELETE | `/counters/<name>`| Delete a counter                     |

The application listens on port **8000**.

## Continuous Integration — GitHub Actions

The workflow `.github/workflows/workflow.yml` runs on every push and pull request to
`main` and performs:

1. **Checkout** of the repository
2. **Set up Python 3.9**
3. **Install dependencies** from `requirements.txt`
4. **Lint with flake8** (`flake8 service tests`)
5. **Run unit tests with nose** (`nosetests -v --with-spec --spec-color`)

## Continuous Deployment — OpenShift Pipelines (Tekton)

The tasks in `.tekton/tasks.yml` are wired into the OpenShift Pipeline
`oc-pipelines-oc-final`, which runs the following steps in order:

`cleanup` → `git-clone` → `flake8` → `nose` → `buildah` → `openshift-client (deploy)`

- **cleanup** — clears the shared workspace before a new run
- **git-clone** — clones this repository into the pipeline workspace
- **flake8** — static analysis of the service and test code
- **nose** — unit tests of the REST API
- **buildah** — builds the container image and pushes it to the internal registry
- **openshift-client** — applies the Kubernetes/OpenShift manifests and rolls out the
  new image to the cluster

## Project structure

```
.
├── .github/workflows/workflow.yml   # GitHub Actions CI pipeline
├── .tekton/pipeline.yml             # OpenShift Pipeline oc-pipelines-oc-final
├── .tekton/tasks.yml                # Tekton tasks for the OpenShift CD pipeline
├── deploy/                          # PVC, Deployment, Service and Route manifests
├── bin/setup.sh                     # Lab environment bootstrap
├── service/                         # Flask counter API
│   ├── __init__.py
│   ├── routes.py
│   └── common/
├── tests/test_routes.py             # Unit tests run by nose
├── Dockerfile
├── Procfile
├── requirements.txt
└── setup.cfg                        # nose, coverage and flake8 configuration
```

## Run locally

```bash
python3 -m venv ~/venv
source ~/venv/bin/activate
pip install -r requirements.txt

# lint and test
flake8 service tests
nosetests -v --with-spec --spec-color

# run the service on port 8000
honcho start
```

## License

Licensed under the Apache License. See [LICENSE](/LICENSE).
