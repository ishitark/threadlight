"""Run inside MindGalaxy with python3 connectors.py. No provider secrets required."""
import json
import subprocess

PROVIDERS = ("box", "pinecone", "deepgram", "github")


def discover():
    data = json.loads(subprocess.check_output(
        ["sprite-env", "connectors", "list"], text=True
    ))
    return summarize(data)


def summarize(data):
    result = {}
    for provider in PROVIDERS:
        def matching(bucket):
            return [item for item in data.get(bucket) or [] if item["provider"] == provider]
        active = matching("connections")
        if active:
            result[provider] = "connected" if any(item.get("gateway_base_url") for item in active) else "missing gateway"
        elif matching("restricted"):
            result[provider] = "restricted"
        elif matching("available"):
            result[provider] = "needs authorization"
        else:
            result[provider] = "unavailable"
    return result


if __name__ == "__main__":
    print(json.dumps(discover(), indent=2))
