from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Risk Engine API", version="0.1.0")


class DataQuery(BaseModel):
    regionCodes: List[str] = Field(default_factory=list)
    startTime: Optional[str] = None
    endTime: Optional[str] = None


class TaskRequest(BaseModel):
    algorithmId: str
    domain: str
    dataQuery: DataQuery
    params: Dict[str, Any] = Field(default_factory=dict)


class TaskResultPoint(BaseModel):
    timestamp: str
    regionCode: str
    riskScore: float
    warningLevel: str


ALGORITHMS = [
    {
        "algorithmId": "epidemic_baseline_v1",
        "name": "Epidemic Baseline",
        "domain": "epidemic",
        "runtime": "pytorch",
        "params": {"horizon": "int", "useGpu": "bool"},
    },
    {
        "algorithmId": "finance_volatility_v1",
        "name": "Finance Volatility",
        "domain": "finance",
        "runtime": "pytorch",
        "params": {"window": "int", "useGpu": "bool"},
    },
]

TASKS: Dict[str, Dict[str, Any]] = {}


def score_to_level(score: float) -> str:
    if score >= 0.85:
        return "RED"
    if score >= 0.65:
        return "ORANGE"
    if score >= 0.45:
        return "YELLOW"
    return "BLUE"


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/algorithms")
def list_algorithms() -> Dict[str, Any]:
    return {"items": ALGORITHMS}


@app.post("/run")
def run_algorithm(req: TaskRequest) -> Dict[str, str]:
    alg = next((a for a in ALGORITHMS if a["algorithmId"] == req.algorithmId), None)
    if not alg:
        raise HTTPException(status_code=404, detail="algorithm not found")

    task_id = f"task_{uuid.uuid4().hex[:12]}"
    now = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    regions = req.dataQuery.regionCodes or ["000000"]
    base = 0.5 if req.domain == "epidemic" else 0.4
    points: List[TaskResultPoint] = []
    for i, region in enumerate(regions):
        score = min(0.95, base + 0.12 * i)
        points.append(
            TaskResultPoint(
                timestamp=now,
                regionCode=region,
                riskScore=round(score, 3),
                warningLevel=score_to_level(score),
            )
        )

    TASKS[task_id] = {
        "taskId": task_id,
        "status": "SUCCEEDED",
        "algorithmId": req.algorithmId,
        "domain": req.domain,
        "params": req.params,
        "series": [p.model_dump() for p in points],
        "explain": {"topFeatures": ["mobility_index", "volatility"]},
    }

    return {"taskId": task_id}


@app.get("/tasks/{task_id}/result")
def get_result(task_id: str) -> Dict[str, Any]:
    result = TASKS.get(task_id)
    if not result:
        raise HTTPException(status_code=404, detail="task not found")
    return result
