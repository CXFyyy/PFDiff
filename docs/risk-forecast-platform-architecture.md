# 在线预测预警系统与可视化平台设计（Vue + Java + Python/PyTorch）

## 1. 建设目标
构建一个**友好界面、可实时展示、可交互调用算法**的在线预测预警系统，支持两类典型场景：
- 公共卫生（疫情）风险演化与预警
- 金融风险演化与预警

系统需支持：
1. 时空态势展示（地图 + 时间轴）
2. 风险指标趋势展示（按时间/区域/行业）
3. 预警信号生成与解释（红黄蓝或多级阈值）
4. 算法库在线调用（前端选择参数，后端执行，返回结果）
5. 原始数据与算法结果统一展示（可追溯、可对比）

---

## 2. 总体架构
采用三层架构：

- **前端（Vue）**：可视化门户、交互控制台、算法调用入口
- **中端（Java）**：统一 API 网关 + 任务编排 + 权限/审计 + 实时推送
- **后端（Python）**：算法计算平台（支持 PyTorch），负责训练/推理/评估

推荐部署形态：
- 前端：Nginx + Vue 静态站点
- 中端：Spring Boot 微服务（可单体起步）
- 后端：FastAPI 推理服务 + Celery/RQ 异步任务 + GPU Worker
- 数据层：PostgreSQL + Redis + 对象存储（MinIO/S3）
- 流式数据：Kafka（可选，实时数据规模较大时启用）

---

## 3. 分层职责设计

### 3.1 前端（Vue）职责

#### 页面模块
1. **总览大屏**
   - 全国/区域风险热力地图（疫情病例增长率、金融波动风险指数）
   - 实时告警条（滚动列表）
   - 今日关键指标卡片（R 值、违约概率、波动率等）

2. **时空演化分析页**
   - 时间轴播放（回放风险扩散过程）
   - 地图图层切换（行政区、网格、行业）
   - 区域对比分析（A 区 vs B 区）

3. **指标趋势页**
   - 单指标/多指标折线图
   - 同比环比、移动平均、置信区间
   - 区域筛选 + 时间粒度（日/周/月）

4. **算法库页**
   - 算法列表（名称、分类、输入要求、计算复杂度、适用场景）
   - 参数配置面板（JSON Schema 自动生成表单）
   - 执行任务、查看日志、下载结果

5. **数据与结果页**
   - 原始数据表（分页、过滤、导出）
   - 算法结果表（版本号、模型、参数、输出时间）
   - 对比分析（不同算法/参数结果对比）

#### 技术建议
- Vue3 + TypeScript + Pinia + Vue Router
- 地图：ECharts GL / Mapbox / Leaflet
- 图表：ECharts
- 表格：Element Plus / Ant Design Vue
- 实时通信：WebSocket（告警与任务状态）

---

### 3.2 中端（Java）职责

中端是“前后端解耦”和“生产级治理”的核心。

#### 核心能力
1. **统一 API Gateway**
   - 对前端暴露统一接口，屏蔽 Python 后端细节
   - 接口鉴权、限流、熔断、重试

2. **任务编排与调度**
   - 将“算法执行请求”转化为任务单
   - 支持同步快速推理 + 异步长任务
   - 任务状态机：PENDING/RUNNING/SUCCEEDED/FAILED/CANCELLED

3. **算法注册中心（Algorithm Registry）**
   - 维护算法元数据：
     - 算法 ID、版本、输入输出 Schema
     - 支持领域（疫情/金融）
     - 资源需求（CPU/GPU）

4. **实时推送与告警总线**
   - 告警触发后向前端推送
   - 任务进度、日志实时更新

5. **审计与可追溯**
   - 记录“谁在何时用何参数执行了何算法”
   - 输出结果与输入数据版本绑定

#### 技术建议
- Spring Boot + Spring Security + Spring WebFlux
- MyBatis/JPA + PostgreSQL
- Redis（缓存 + 分布式锁）
- MQ（Kafka/RabbitMQ）用于任务解耦

---

### 3.3 后端（Python + PyTorch）职责

#### 核心能力
1. **算法服务化**
   - 每个算法提供标准化入口：`fit` / `predict` / `evaluate`
   - 支持传统时序模型 + 深度学习模型（LSTM/Transformer/Graph/扩散模型等）

2. **统一算法协议**
   - 输入：数据引用 + 参数 + 时间范围 + 区域范围
   - 输出：
     - 风险值序列
     - 预警等级
     - 可解释性信息（关键特征贡献）

3. **推理与训练资源管理**
   - GPU 队列调度
   - 批量推理与在线推理分离

4. **模型版本管理**
   - 模型注册、版本回滚、A/B 对比

#### 技术建议
- FastAPI + Pydantic（接口定义）
- PyTorch + PyTorch Lightning（可选）
- Celery + Redis（异步任务）
- MLflow（模型与实验管理，可选）

---

## 4. 关键业务流程

### 4.1 算法在线调用流程
1. 前端选择算法 + 配置参数 + 选择数据范围
2. 请求发送到 Java 中端 `/api/tasks`
3. 中端校验参数、创建任务、写入任务表
4. 中端调用 Python 服务 `/run`
5. Python 执行任务并回传进度
6. 中端通过 WebSocket 推送前端任务状态
7. 结果入库并在前端结果页展示

### 4.2 预警信号生成流程
1. 定时/实时接入最新数据
2. Python 模型计算未来窗口风险值
3. 根据预警规则引擎（阈值、分位数、趋势突变）生成告警
4. 告警写入数据库 + 推送前端
5. 前端展示告警级别、影响范围和建议动作

---

## 5. 核心数据模型（建议）

1. `raw_data`
   - `id`, `domain`, `region_code`, `timestamp`, `features(jsonb)`, `source`

2. `algorithm_registry`
   - `algorithm_id`, `name`, `version`, `domain`, `input_schema`, `output_schema`, `runtime`

3. `task_job`
   - `task_id`, `algorithm_id`, `params(jsonb)`, `status`, `creator`, `created_at`, `finished_at`, `log_url`

4. `prediction_result`
   - `result_id`, `task_id`, `region_code`, `timestamp`, `risk_score`, `warning_level`, `explain(jsonb)`

5. `warning_event`
   - `warning_id`, `domain`, `region_code`, `level`, `trigger_rule`, `detail`, `created_at`, `resolved_at`

---

## 6. API 契约示例

### 6.1 创建任务
`POST /api/tasks`

```json
{
  "algorithmId": "epidemic_transformer_v2",
  "domain": "epidemic",
  "dataQuery": {
    "regionCodes": ["110000", "310000"],
    "startTime": "2026-01-01T00:00:00Z",
    "endTime": "2026-03-01T00:00:00Z"
  },
  "params": {
    "horizon": 14,
    "batchSize": 64,
    "useGpu": true
  }
}
```

### 6.2 获取任务结果
`GET /api/tasks/{taskId}/result`

```json
{
  "taskId": "task_20260317_001",
  "status": "SUCCEEDED",
  "series": [
    {"timestamp": "2026-03-18", "regionCode": "110000", "riskScore": 0.78, "warningLevel": "ORANGE"}
  ],
  "explain": {
    "topFeatures": ["mobility_index", "hospital_load"]
  }
}
```

---

## 7. 前端交互与可视化建议

1. **颜色分级统一**：蓝（低）- 黄（中）- 橙（高）- 红（极高）
2. **可解释性透出**：每条告警可展开“触发依据”
3. **多视图联动**：点击地图区域联动趋势图与告警列表
4. **结果可追溯**：展示算法版本、运行时间、参数快照
5. **可导出能力**：支持 CSV/PNG/PDF 导出

---

## 8. 非功能要求

1. **性能**
   - 常规查询接口 < 500ms
   - 地图聚合接口 < 1s
   - 长任务异步化，支持队列

2. **可靠性**
   - 任务失败自动重试（可配置）
   - 服务健康检查 + 熔断降级

3. **安全性**
   - JWT/OAuth2 鉴权
   - 参数白名单校验（避免执行任意代码）
   - 数据权限（按地区/机构隔离）

4. **可观测性**
   - 全链路日志（Trace ID）
   - 指标监控（QPS、延迟、任务成功率）

---

## 9. 分阶段落地路线图

### 阶段 1（MVP，4~6 周）
- 完成 Vue 可视化看板（地图 + 趋势 + 告警列表）
- 打通 Java 中端与 Python 一个基础模型
- 支持任务提交、状态查询、结果展示

### 阶段 2（增强，6~10 周）
- 接入算法库管理与多算法并行对比
- 加入实时 WebSocket 告警推送
- 增加原始数据查询和导出

### 阶段 3（生产化，持续迭代）
- GPU 资源调度与多租户权限体系
- 模型版本管理、回滚、A/B 测试
- 规则引擎与解释性报告自动生成

---

## 10. 建议的最小代码骨架（目录级）

```text
platform/
  frontend-vue/
    src/
      views/
        Dashboard.vue
        SpatioTemporal.vue
        Indicators.vue
        Algorithms.vue
        DataResults.vue
      components/
      api/
      store/
  gateway-java/
    src/main/java/.../
      controller/
      service/
      task/
      websocket/
      registry/
  engine-python/
    app/
      api/
      algorithms/
      schemas/
      workers/
      services/
```

此结构可保证前端、中端、后端团队并行开发，并通过 API 契约协同。

---

## 11. 本仓库中的最小可运行代码位置

- Python 后端示例：`platform/engine-python`
- Java 中端示例：`platform/gateway-java`
- 启动与调用说明：`platform/README.md`

可按 `platform/README.md` 先完成“算法调用链路打通”（前端/脚本 -> Java -> Python -> 结果返回），再逐步接入真实业务模型和 Vue 前端页面。
