# gateway-java（可运行示例）

这是一个 Java 中端示例（Spring Boot），负责把前端请求转发到 Python 算法后端。

## 启动

```bash
cd platform/gateway-java
mvn spring-boot:run
```

## 接口
- `GET /api/algorithms` -> 转发到 Python `/algorithms`
- `POST /api/tasks` -> 转发到 Python `/run`
- `GET /api/tasks/{taskId}/result` -> 转发到 Python `/tasks/{taskId}/result`

确保 Python 引擎已在 `http://127.0.0.1:8001` 启动。
