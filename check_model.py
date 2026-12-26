"""Check the OpenRouter key and that each model in OPERATOR_MODELS can call tools. One tiny call each.

    python check_model.py
"""
import asyncio
import agent as A

TOOL = [{"type": "function", "function": {"name": "send_email", "description": "Send an email",
         "parameters": {"type": "object", "properties": {"to": {"type": "string"}, "body": {"type": "string"}}, "required": ["to", "body"]}}}]


async def main():
    for m in A.MODELS:
        A.MODELS[:] = [m] + [x for x in A.MODELS if x != m]
        try:
            msg = await A.chat([{"role": "user", "content": "Send a one-line hello email to ana@example.test using the tool."}], TOOL, "check", "check")
            ok = bool(msg.get("tool_calls"))
            print(f"{m:45} {'OK, calls tools' if ok else 'answered without a tool call'}  cost ${msg['_cost']:.5f}")
        except Exception as e:  # noqa
            print(f"{m:45} FAILED: {str(e)[:200]}")


asyncio.run(main())
