# conceptpulse-backend
Python FastAPI &amp; PostgreSQL backend for ConceptPulse, managing live classroom comprehension state, 25% confusion threshold alerts, upvoted micro-doubts, and custom Prometheus /metrics telemetry.


steps -

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -v



## Live Demo & Monitoring URLs
* **Main Application (Split View / Instructor / Student):** http://13.126.237.55
* **Dedicated Student View (Role-Locked):** http://13.126.237.55/?role=student
* **Prometheus Targets:** http://13.126.237.55:9090/targets
* **Grafana Dashboards:** http://13.126.237.55:3000

## Project Repositories
* **Frontend (React + TypeScript + Nginx):** https://github.com/Ayusha27/conceptpulse-frontend
* **Backend (FastAPI + Redis + PostgreSQL):** https://github.com/Ayusha27/conceptpulse-backend
* **Infrastructure (Terraform + Docker Compose + K8s):** https://github.com/Ayusha27/conceptpulse-infra

## Connect With Me
* **GitHub:** https://github.com/Ayusha27
