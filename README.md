# 电商素材工作台

一个面向电商商品素材生成的本地原型工具，支持商品信息录入、Excel 批量导入、AI 主图生成、标题/卖点文案生成和模板收藏。

## 功能

- 单个商品素材生成：标题、卖点文案、主图预览
- Excel 批量导入商品数据
- 本地模板库收藏与店铺筛选
- 本地 Python 代理调用火山方舟 Seedream 图片生成接口
- 健康检查与服务端错误处理

## 文件说明

- `work1.html`：前端页面
- `minimax_proxy.py`：本地图片生成接口代理和静态文件服务
- `work1.py`：启动入口
- `商品批量导入模板.xlsx`：批量导入模板

## 本地运行

1. 安装依赖：

```bash
python3 -m pip install -r requirements.txt
```

2. 设置 API Key：

```bash
export ARK_API_KEY=你的火山方舟_API_Key
```

也可以使用 `SEEDREAM_API_KEY` 作为环境变量名。

3. 启动服务：

```bash
python3 work1.py
```

4. 打开浏览器访问：

```text
http://localhost:5188
```

健康检查：

```bash
curl http://localhost:5188/health
```

## 测试

基础功能测试不依赖真实 API Key：

```bash
python3 -m unittest discover
```

测试覆盖首页静态资源、健康检查、无效接口、非法请求和未配置图片服务时的错误提示。真实 AI 图片生成仍需要有效的火山方舟 API Key。

## 使用说明

- 如果只想体验标题和文案生成，可以点击页面里的测试数据按钮，再点击“一键生成素材”。未配置 API Key 时，图片生成会失败，但页面仍会展示文字结果。
- 如果需要 AI 主图生成，必须配置有效的火山方舟 API Key。
- Excel 批量导入文件需为 `.xlsx`，建议使用仓库中的模板文件。
