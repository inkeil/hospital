# AI 网关启动说明

当前目录是医院陪诊项目的 `FastAPI` AI 网关服务目录，默认通过 `uvicorn` 启动，默认端口按当前前端配置使用 `8100`。

## 目录说明

- 启动脚本：`start-nohup.sh`
- 应用入口：`app/main.py`
- 环境变量：`.env`
- 运行日志目录：`logs/`
- PID 文件目录：`run/`

## 启动前准备

1. 确保服务器已安装 `conda`
2. 确保当前目录下已经有 `.env`
3. 确保 `.env` 中至少配置了以下参数：

```env
DEEPSEEK_API_KEY=你的Key
DEEPSEEK_API_BASE=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

说明：

- 脚本不会手动 `source .env`
- 应用启动后会由 `app/config.py` 自动读取 `.env`
- 建议 `.env` 使用 `KEY=value` 写法，不要写成过于复杂的 shell 语法

## 首次执行

如果脚本文件是从 Windows 机器上传到 Linux，先把换行符转成 Linux 格式：

```bash
sed -i 's/\r$//' start-nohup.sh
```

如果你想用 `./start-nohup.sh` 这种方式执行，再补一个权限：

```bash
chmod +x start-nohup.sh
```

## 启动方式

脚本默认端口为 `8100`，默认主机为 `0.0.0.0`。

最常用启动命令：

```bash
sh start-nohup.sh 你的conda环境名
```

例如你当前环境名是 `navi_app`，就这样启动：

```bash
sh start-nohup.sh navi_app
```

如果你已经给了执行权限，也可以这样：

```bash
./start-nohup.sh navi_app
```

如果你想临时改端口或主机，可以这样：

```bash
HOST=0.0.0.0 PORT=8100 sh start-nohup.sh navi_app
```

## 启动成功后会输出什么

脚本启动成功后会输出：

- 当前运行端口
- 进程 PID
- 日志文件路径
- 健康检查地址

例如：

```text
AI 网关启动成功
运行端口：8100
进程 PID：12345
日志文件：/xxx/backend/ai-gateway/logs/ai-gateway-20260404-220000.log
健康检查：http://127.0.0.1:8100/health
```

## 查看日志

实时查看最新日志：

```bash
tail -f logs/ai-gateway-*.log
```

如果你已经知道具体日志文件名，也可以直接查看：

```bash
tail -f logs/ai-gateway-20260404-220000.log
```

## 查看运行状态

查看 PID：

```bash
cat run/ai-gateway.pid
```

查看健康检查：

```bash
curl http://127.0.0.1:8100/health
```

如果返回里 `ready` 为 `true`，说明服务已经能正常读取 Key 并可继续调用 AI。

## 停止服务

按 PID 停止：

```bash
kill $(cat run/ai-gateway.pid)
```

如果进程没有正常退出，再执行：

```bash
kill -9 $(cat run/ai-gateway.pid)
```

停止后建议手动删除旧 PID 文件：

```bash
rm -f run/ai-gateway.pid
```

## 重启服务

推荐方式：

1. 先停止旧进程
2. 再重新执行启动脚本

```bash
kill $(cat run/ai-gateway.pid)
rm -f run/ai-gateway.pid
sh start-nohup.sh navi_app
```

## 常见问题排查

如果你看到下面这类报错：

- `set: Illegal option -o pipefail`
- `$'\r': command not found`
- `/usr/bin/env: 'bash\r': No such file or directory`

基本可以判断是两个问题：

- 旧脚本使用了 `bash` 专属写法，但你是用 `sh` 在执行
- 文件带了 Windows 的 `CRLF` 换行符

现在仓库里的脚本已经改成了 `sh` 兼容版本，但如果服务器上还是旧文件，先执行：

```bash
sed -i 's/\r$//' start-nohup.sh
sh start-nohup.sh navi_app
```

## 和前端联调的注意事项

当前前端接口文件是：

- `E:\\desktop\\hospital\\HBuilderProjects\\frontend\\api\\ai.uts`

如果后端端口改了，这里的地址也要同步修改。

如果是真机调试，不要继续用 `127.0.0.1`，要改成服务器或宿主机的实际 IP，例如：

```text
http://192.168.1.100:8100
```

## 当前默认启动命令

脚本内部实际执行的是：

```bash
conda run --no-capture-output -n navi_app python -m uvicorn app.main:app --host 0.0.0.0 --port 8100
```

只是外面包了一层 `nohup`、日志输出、PID 文件和 `conda` 环境定位，方便长期运行和排查问题。
