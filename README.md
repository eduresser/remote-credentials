# remote-credentials

Remote token provider for webhooks with local cache.

## Installation

```bash
# Basic
pip install git+https://github.com/eduresser/remote-credentials.git

# With Google support
pip install "remote-credentials[google] @ git+https://github.com/eduresser/remote-credentials.git"

# With Azure support
pip install "remote-credentials[azure] @ git+https://github.com/eduresser/remote-credentials.git"

# Full
pip install "remote-credentials[all] @ git+https://github.com/eduresser/remote-credentials.git"
```

## Usage

You can obtain credentials in two ways:

1. **`request_config`**: A dictionary with parameters for `requests.request()` (method, url, headers, json, data, etc.)
2. **`fetch_func`**: A custom function that returns a dict with `access_token` and `exp`

### Basic (OpenAI, requests, etc.)

#### Using request_config

```python
from remote_credentials import RemoteTokenProvider

provider = RemoteTokenProvider(
    request_config={
        "method": "GET",
        "url": "<your-webhook-url>",
        "headers": {"Authorization": "Bearer secret"},
    },
    cache_key="openai",
)

token = provider.get_token()
```

#### Using fetch_func

```python
from remote_credentials import RemoteTokenProvider

def my_custom_fetch():
    # Your custom logic here
    return {"access_token": "...", "exp": 1234567890}

provider = RemoteTokenProvider(
    fetch_func=my_custom_fetch,
    cache_key="custom_api",
)

token = provider.get_token()
```

### Google Cloud

```python
from remote_credentials.adapters.google import GoogleRemoteCredentials
from google.cloud import bigquery

creds = GoogleRemoteCredentials(
    request_config={
        "method": "GET",
        "url": "<your-webhook-url>",
        "headers": {"Authorization": "Bearer secret"},
    },
    cache_key="bigquery",
)

client = bigquery.Client(credentials=creds)
```

### Azure / Microsoft Graph

```python
from remote_credentials.adapters.azure import AzureRemoteCredentials
from msgraph import GraphServiceClient

creds = AzureRemoteCredentials(
    request_config={
        "method": "GET",
        "url": "<your-webhook-url>",
        "headers": {"Authorization": "Bearer secret"},
    },
    cache_key="msgraph",
)

client = GraphServiceClient(credentials=creds)
```

### POST Request with Payload

```python
from remote_credentials import RemoteTokenProvider

provider = RemoteTokenProvider(
    request_config={
        "method": "POST",
        "url": "<your-webhook-url>",
        "headers": {"Authorization": "Bearer secret"},
        "json": {"scope": "read write"},
    },
    cache_key="myapi",
)
```

## Webhook Response

The webhook must return JSON with the following fields:

```json
{
  "access_token": "...",
  "exp": 1234567890
}
```

The `exp` field is optional for static tokens (no expiration). Additional fields may be present and will be ignored.

## Configuration

- `TOKEN_CACHE_DB`: Path to SQLite database for cache (default: `:memory:`)
