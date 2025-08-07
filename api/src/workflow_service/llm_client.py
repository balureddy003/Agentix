import httpx

LLM_API_URL = "http://localhost:8001/llm/invoke"  # Service 2 URL

async def invoke_llm(input_text: str, task_type: str = None, tenant: str = None, action: str = None) -> dict:
    payload = {
        "model": "mistral",
        "messages": [{"role": "user", "content": input_text}],
        "task_type": task_type,
        "tenant": tenant if tenant is not None else "",
        "input_text": input_text
    }

    print(f"[LLM Client] Invoking LLM with payload: {payload}")  # Debug log

    async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
        try:
            response = await client.post(LLM_API_URL, json=payload)
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPStatusError as http_err:
            print(f"[LLM Client] HTTP error occurred: {http_err} | Response: {response.text}")
            return {action if action else "response": "LLM API Error"}
        except Exception as err:
            print(f"[LLM Client] Unexpected error: {err}")
            return {action if action else "response": "LLM Invocation Failed"}

    response_content = data.get('response') or data.get('result')

    if not response_content and 'choices' in data and isinstance(data['choices'], list):
        choice = data['choices'][0]
        response_content = choice.get('message', {}).get('content') or choice.get('text')

    if not response_content:
        print(f"[LLM Client] Failed to parse valid response from LLM API response: {data}")
        response_content = "LLM Response Parsing Failed"

    # 🟢 This is the fix: dynamically use action name to map response
    key = action if action else "response"
    return {key: response_content}