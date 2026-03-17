# engine-python（可运行示例）

这是一个可直接运行的 Python 算法后端示例（FastAPI + PyTorch 兼容）。

## 启动

```bash
cd platform/engine-python
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

## 接口
- `GET /health`
- `GET /algorithms`
- `POST /run`
- `GET /tasks/{taskId}/result`

## 试运行

```bash
curl http://127.0.0.1:8001/algorithms

curl -X POST http://127.0.0.1:8001/run \
  -H 'Content-Type: application/json' \
  -d '{
    "algorithmId": "epidemic_baseline_v1",
    "domain": "epidemic",
    "dataQuery": {"regionCodes": ["110000", "310000"]},
    "params": {"horizon": 14, "useGpu": false}
  }'
```
