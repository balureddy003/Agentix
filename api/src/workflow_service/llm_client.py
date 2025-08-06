import httpx

LLM_API_URL = "http://localhost:8001/llm/invoke"  # Service 2 URL

async def invoke_llm(input_text: str, task_type: str = None, tenant: str = None) -> dict:
    payload = {
        "model": "mistral",
        "messages": [{"role": "user", "content": input_text}],
        "task_type": task_type,
        "tenant": tenant,
        "input_text": input_text
    }

    async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
        response = await client.post(LLM_API_URL, json=payload)
        print(f"[LLM Client] Raw Response Status: {response.status_code}")
        print(f"[LLM Client] Raw Response Body: {response.text}")
        response.raise_for_status()
        data = response.json()
        if response.status_code == 422:
            print(f"[LLM Client ERROR] Received 422 Unprocessable Entity for payload: {payload}")
            return {"content": "Invalid request payload sent to LLM service."}

    print(f"[LLM Client] Payload Sent: {payload}")
    print(f"[LLM Client] Response Data: {data}")

    # Ollama Style Response
    if 'response' in data:
        return {"content": data['response']}

    # OpenAI Style Response
    if 'choices' in data and isinstance(data['choices'], list):
        choice = data['choices'][0]
        if 'message' in choice and 'content' in choice['message']:
            return {"content": choice['message']['content']}

    # Fallback to 'result' key
    if 'result' in data:
        return {"content": data['result']}

    print(f"[LLM Client ERROR] Unexpected response structure: {data}")
    return {"content": "LLM Response Parsing Failed"}