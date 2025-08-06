import httpx
from models.schemas import Provider
from typing import List, Optional

async def invoke_llm_with_fallback(preferred_provider: str, fallback_providers: List[str], input_text: str, task_type: Optional[str] = None, tenant: Optional[str] = None) -> str:
    all_providers = [preferred_provider] + fallback_providers

    for provider_name in all_providers:
        provider = await Provider.find_one(Provider.name == provider_name)
        if not provider:
            continue  # Skip if provider not found

        url = f"{provider.api_base.rstrip('/')}/chat/completions"
        payload = {
            "model": provider.models[0],
            "messages": [{"role": "user", "content": input_text}],
            "task_type": task_type or "default_task",
            "tenant": tenant or "default_tenant",
            "input_text": input_text
        }
        headers = {"Authorization": f"Bearer {provider.api_key}"} if provider.api_key else {}

        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(30.0, connect=10.0)) as client:
                response = await client.post(url, headers=headers, json=payload)
                print(f"[DEBUG] Provider '{provider_name}' responded with status {response.status_code}")
                print(f"[DEBUG] Response Body: {response.text}")

                response.raise_for_status()

                result = response.json()
                return result["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"[ERROR] Provider '{provider_name}' failed with error: {str(e)}")
            print(f"[DEBUG] URL: {url}")
            print(f"[DEBUG] Headers: {headers}")
            print(f"[DEBUG] Payload: {payload}")
            continue  # Try next fallback provider

    raise Exception(f"All providers failed for the request. Providers attempted: {all_providers}")