import os
from dotenv import load_dotenv
from datapizza.tracing import DatapizzaMonitoringInstrumentor

load_dotenv()

API_KEY = os.getenv("DATAPIZZA_MONITORING_API_KEY")
PROJECT_ID = os.getenv("DATAPIZZA_MONITORING_PROJECT_ID")
DATAPIZZA_OTLP_ENDPOINT = "https://datapizza-monitoring.datapizza.tech/gateway/v1/traces"

instrumentor = DatapizzaMonitoringInstrumentor(
    api_key=API_KEY,
    project_id=PROJECT_ID,
    endpoint=DATAPIZZA_OTLP_ENDPOINT,
    service_name="hackapizza-bot",
    service_version="1.0.0",
)
instrumentor.instrument()
tracer = instrumentor.get_tracer("hackapizza")