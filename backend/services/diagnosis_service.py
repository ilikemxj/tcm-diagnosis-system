import requests
import time
import os

class DiagnosisService:
    def __init__(self):
        self.api_key = os.getenv('LLM_API_KEY', 'your-llm-api-key')
        self.api_url = os.getenv('LLM_API_URL', 'https://api.deepseek.com/v1/chat/completions')
        self.max_retries = 3          # 最大重试次数
        self.retry_delay = 2           # 重试间隔（秒）
        self.timeout = 60               # 请求超时时间（秒）

    def diagnose(self, prompt):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": "你是一位资深中医专家。"},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 2000          # 增大以确保结果完整
        }

        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=data,
                    timeout=self.timeout
                )
                if response.status_code == 200:
                    result = response.json()
                    return {
                        "success": True,
                        "result": result['choices'][0]['message']['content']
                    }
                else:
                    # 如果是服务器错误（5xx）且还有重试次数，则重试
                    if 500 <= response.status_code < 600 and attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay)
                        continue
                    else:
                        return {
                            "success": False,
                            "error": f"API调用失败：{response.status_code} - {response.text}"
                        }
            except requests.exceptions.Timeout:
                if attempt < self.max_retries - 1:
                    print(f"请求超时，{self.retry_delay}秒后重试（{attempt+1}/{self.max_retries}）")
                    time.sleep(self.retry_delay)
                else:
                    return {"success": False, "error": "请求超时，多次重试后仍失败"}
            except requests.exceptions.RequestException as e:
                return {"success": False, "error": f"请求异常：{str(e)}"}

        return {"success": False, "error": "未知错误"}