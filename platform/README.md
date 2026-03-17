# 代码在哪里？怎么使用？

你要的代码骨架在这里：

- `platform/engine-python`：Python 算法后端（FastAPI，支持接入 PyTorch）
- `platform/gateway-java`：Java 中端网关（Spring Boot）

> 说明：本次先给出“可运行最小骨架”，用于把链路打通（中端调后端 + 任务执行 + 结果返回）。

## 一、先启动 Python 后端

```bash
cd platform/engine-python
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

## 二、再启动 Java 中端

```bash
cd platform/gateway-java
mvn spring-boot:run
```

## 三、调用示例

### 1）查看算法库列表

```bash
curl http://127.0.0.1:8080/api/algorithms
```

### 2）提交任务

```bash
curl -X POST http://127.0.0.1:8080/api/tasks \
  -H 'Content-Type: application/json' \
  -d '{
    "algorithmId": "epidemic_baseline_v1",
    "domain": "epidemic",
    "dataQuery": {"regionCodes": ["110000", "310000"]},
    "params": {"horizon": 14, "useGpu": false}
  }'
```

返回 `taskId` 后，查询结果：

```bash
curl http://127.0.0.1:8080/api/tasks/<taskId>/result
```

## 四、下一步建议

1. 前端（Vue）按 `docs/risk-forecast-platform-architecture.md` 中页面模块逐步实现。
2. Python `ALGORITHMS` 列表替换为真实模型注册中心。
3. Java 中端增加鉴权、任务持久化、WebSocket 推送。
